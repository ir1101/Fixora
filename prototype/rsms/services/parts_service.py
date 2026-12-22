"""Parts stock, suppliers, reservations and reorder lists (FR8, FR9, FR10, BR11).

Free stock is the stock on the shelf minus what sent quotes have reserved. A part is low when its
free stock is at or below its reorder level (AC8.2).
"""
import re

from ..data_access import part_dao, purchase_order_dao, quote_dao, supplier_dao
from ..data_access.db import transaction
from . import auth_service, clock, money
from .errors import ForbiddenError, NotFoundError, ValidationError

HSN_RE = re.compile(r"^\d{4,8}$")
PHONE_RE = re.compile(r"^[0-9+ -]{6,15}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_QUANTITY = 10000
MAX_PART_PRICE = money.to_paise("1000000.00")


def _require(staff, permission, message):
    if not auth_service.may(staff, permission):
        raise ForbiddenError(message)


def _whole_number(raw, field, label, errors, minimum=0):
    """Read a whole number of units from a form, adding an error when it is not valid."""
    text = str(raw if raw is not None else "").strip()
    if not text.isascii() or not text.isdigit():
        errors[field] = f"{label} must be a whole number of {minimum} or more."
        return None
    value = int(text)
    if value < minimum or value > MAX_QUANTITY:
        errors[field] = f"{label} must be from {minimum} to {MAX_QUANTITY:,}."
        return None
    return value


def _id(raw):
    text = str(raw or "").strip()
    return int(text) if text.isascii() and text.isdigit() else None


# ---- suppliers ------------------------------------------------------------------------------

def list_suppliers():
    """Return every supplier by name."""
    return supplier_dao.list_all()


def get_supplier(supplier_id):
    """Return one supplier, or raise NotFoundError."""
    supplier = supplier_dao.get_by_id(supplier_id)
    if supplier is None:
        raise NotFoundError("Supplier not found.")
    return supplier


def save_supplier(form, staff, supplier_id=None):
    """Add a supplier, or change one when supplier_id is given (owner only, BR3)."""
    _require(staff, "manage_parts", "Only the owner manages suppliers.")
    if supplier_id is not None:
        get_supplier(supplier_id)
    errors = {}
    name = " ".join((form.get("supplier_name") or "").split())
    phone = (form.get("phone") or "").strip()
    email = (form.get("email") or "").strip()
    if not name:
        errors["supplier_name"] = "Supplier name is required."
    elif len(name) > 100:
        errors["supplier_name"] = "Must be 100 characters or fewer."
    if not phone:
        errors["phone"] = "Phone number is required, so the reorder list can be sent."
    elif not PHONE_RE.match(phone):
        errors["phone"] = "Enter a phone number using digits, spaces, + or -."
    if email and (len(email) > 100 or not EMAIL_RE.match(email)):
        errors["email"] = "Enter a valid email address, or leave it blank."
    if errors:
        raise ValidationError(errors)
    with transaction():
        if supplier_id is None:
            supplier_id = supplier_dao.insert(name, phone, email or None)
        else:
            supplier_dao.update(supplier_id, name, phone, email or None)
    return supplier_dao.get_by_id(supplier_id)


# ---- parts ----------------------------------------------------------------------------------

def list_parts():
    """Return every part, low parts first and marked (AC8.2)."""
    return part_dao.list_all()


def get_part(part_id):
    """Return one part, or raise NotFoundError."""
    part = part_dao.get_by_id(part_id)
    if part is None:
        raise NotFoundError("Part not found.")
    return part


def validate_part(form, new=True):
    """Check the part form and return clean values, or raise ValidationError (AC8.1)."""
    errors, clean = {}, {}
    clean["part_name"] = " ".join((form.get("part_name") or "").split())
    if not clean["part_name"]:
        errors["part_name"] = "Part name is required."
    elif len(clean["part_name"]) > 100:
        errors["part_name"] = "Must be 100 characters or fewer."
    supplier_id = _id(form.get("supplier_id"))
    if supplier_id is None or supplier_dao.get_by_id(supplier_id) is None:
        errors["supplier_id"] = "Choose a supplier from the list."
    clean["supplier_id"] = supplier_id
    clean["hsn_code"] = (form.get("hsn_code") or "").replace(" ", "")
    if not HSN_RE.match(clean["hsn_code"]):
        errors["hsn_code"] = "Enter the HSN code: 4 to 8 digits."
    try:
        clean["unit_price"] = money.parse_rupees(form.get("unit_price"), money.to_rupees(MAX_PART_PRICE))
    except ValueError as exc:
        errors["unit_price"] = str(exc)
    if new:
        clean["stock_quantity"] = _whole_number(form.get("stock_quantity", "0") or "0",
                                                "stock_quantity", "Stock", errors)
    clean["reorder_level"] = _whole_number(form.get("reorder_level", "0") or "0",
                                           "reorder_level", "Reorder level", errors)
    if errors:
        raise ValidationError(errors)
    return clean


def save_part(form, staff, part_id=None):
    """Add a part, or change one when part_id is given (owner only, FR8, AC8.1, AC8.4).

    Stock is not typed over on an existing part: it changes only through deliveries and the
    parts used on repairs, so the reserved quantities stay right. A price change records its
    time (UC10, flow 3b); flagging the quotes that use the part is Increment 3 (FR14).
    """
    _require(staff, "manage_parts", "Only the owner changes parts and prices.")
    old = get_part(part_id) if part_id is not None else None
    clean = validate_part(form, new=old is None)
    with transaction():
        if old is None:
            part_id = part_dao.insert(clean["part_name"], clean["supplier_id"], clean["hsn_code"],
                                      clean["unit_price"], clean["stock_quantity"],
                                      clean["reorder_level"])
        else:
            changed = (clock.now().isoformat(sep=" ")
                       if clean["unit_price"] != old["unit_price"] else None)
            part_dao.update(part_id, clean["part_name"], clean["supplier_id"], clean["hsn_code"],
                            clean["unit_price"], clean["reorder_level"], changed)
    return part_dao.get_by_id(part_id)


def record_delivery(part_id, quantity, staff):
    """Add a delivery to stock, then reserve it for the oldest waiting jobs (UC10 3a, BR11).

    Returns the job numbers whose quote lines were reserved from this delivery.
    """
    _require(staff, "manage_parts", "Only the owner records deliveries.")
    get_part(part_id)
    errors = {}
    qty = _whole_number(quantity, "quantity", "Quantity received", errors, minimum=1)
    if errors:
        raise ValidationError(errors)
    with transaction():
        part_dao.add_stock(part_id, qty)
        return allocate_to_waiting_jobs(part_id)


def allocate_to_waiting_jobs(part_id):
    """Reserve free stock of a part for jobs in Awaiting parts, oldest job first (AC9.5)."""
    served = []
    for item in quote_dao.waiting_items_for_part(part_id):
        if not part_dao.reserve(part_id, item["quantity"]):
            break                       # the oldest job waits for the next delivery
        quote_dao.set_reserved(item["quote_item_id"], True)
        served.append(item["job_number"])
    return served


# ---- reservations (BR11): called by the quote and status services inside their transaction --

def reserve_quote(quote_id):
    """Reserve each line of a quote that has enough free stock; mark the rest "to order".

    Returns the number of lines left to order (AC9.1, AC9.2).
    """
    to_order = 0
    for item in quote_dao.list_items(quote_id):
        ok = part_dao.reserve(item["part_id"], item["quantity"])
        quote_dao.set_reserved(item["quote_item_id"], ok)
        to_order += 0 if ok else 1
    return to_order


def release_quote(quote_id):
    """Give back every reservation of a quote (AC9.3)."""
    for item in quote_dao.list_items(quote_id):
        if item["is_reserved"]:
            part_dao.release(item["part_id"], item["quantity"])
            quote_dao.set_reserved(item["quote_item_id"], False)


def use_quote(quote_id):
    """Take a quote's reserved parts out of stock when the repair is done (AC9.4).

    A used line is no longer reserved, so a repair that fails its test and goes back to In
    repair does not take the parts a second time.
    """
    for item in quote_dao.list_items(quote_id):
        if item["is_reserved"]:
            part_dao.use(item["part_id"], item["quantity"])
            quote_dao.set_reserved(item["quote_item_id"], False)


# ---- reorder lists (FR10, UC11) --------------------------------------------------------------

def reorder_candidates():
    """Return the parts to reorder, grouped by supplier (AC10.1).

    A part is listed when its free stock is at or below its reorder level, or when a job in
    Awaiting parts waits for it. The suggested quantity covers the waiting jobs and brings free
    stock up to twice the reorder level; the owner changes it as needed. Parts already on a Draft
    or Sent list are left out, so nothing is ordered twice.
    """
    waited = {r["part_id"]: r for r in quote_dao.waited_for_parts()}
    on_order = purchase_order_dao.open_part_ids()
    parts = {p["part_id"]: p for p in part_dao.list_low()}
    for part_id in waited:
        if part_id not in parts:
            parts[part_id] = part_dao.get_by_id(part_id)
    groups = {}
    for part_id, part in parts.items():
        if part_id in on_order:
            continue
        need = waited[part_id]["quantity_waited"] if part_id in waited else 0
        top_up = max(0, 2 * part["reorder_level"] - part["free_quantity"]) if part["is_low"] else 0
        line = {"part": part, "suggested": max(1, need + top_up),
                "jobs": waited[part_id]["job_numbers"] if part_id in waited else "",
                "reason": "Low stock" if part["is_low"] else "Waited for by a job"}
        if part["is_low"] and part_id in waited:
            line["reason"] = "Low stock; waited for by a job"
        groups.setdefault((part["supplier_name"].casefold(), part["supplier_id"]), []).append(line)
    return [{"supplier_id": key[1], "supplier_name": lines[0]["part"]["supplier_name"],
             "lines": sorted(lines, key=lambda l: l["part"]["part_name"].casefold())}
            for key, lines in sorted(groups.items())]


def create_reorder_lists(form, staff):
    """Save one Draft reorder list per supplier from the owner's choices (UC11 steps 3 and 4).

    The form has include_<part_id> for each ticked line and qty_<part_id> for its quantity.
    Returns the new purchase_order_ids.
    """
    _require(staff, "manage_reorders", "Only the owner produces reorder lists.")
    candidates = reorder_candidates()
    errors, chosen = {}, {}
    for group in candidates:
        for line in group["lines"]:
            pid = line["part"]["part_id"]
            if not form.get(f"include_{pid}"):
                continue
            qty = _whole_number(form.get(f"qty_{pid}"), f"qty_{pid}", "Quantity", errors, 1)
            if qty:
                chosen.setdefault(group["supplier_id"], []).append((pid, qty))
    if errors:
        raise ValidationError(errors)
    if not chosen:
        raise ValidationError({"lines": "Tick at least one part to order."})
    stamp = clock.now().isoformat(sep=" ")
    made = []
    with transaction():
        for supplier_id, lines in chosen.items():
            order_id = purchase_order_dao.insert(supplier_id, staff["staff_id"], stamp)
            for pid, qty in lines:
                purchase_order_dao.insert_item(order_id, pid, qty)
            made.append(order_id)
    return made


def list_orders():
    """Return every reorder list, open ones first."""
    return purchase_order_dao.list_all()


def get_order(order_id):
    """Return a reorder list and its lines, or raise NotFoundError."""
    order = purchase_order_dao.get_by_id(order_id)
    if order is None:
        raise NotFoundError("Reorder list not found.")
    return {"order": order, "items": purchase_order_dao.list_items(order_id)}


def mark_order_sent(order_id, staff):
    """Mark a Draft list Sent once the owner has sent it to the supplier (UC11 step 5)."""
    _require(staff, "manage_reorders", "Only the owner sends reorder lists.")
    order = get_order(order_id)["order"]
    if order["order_status"] != "Draft":
        raise ValidationError({"order": f"This list is already {order['order_status']}."})
    with transaction():
        purchase_order_dao.set_status(order_id, "Sent")


def receive_order(order_id, form, staff):
    """Record the delivery for a Sent list: stock goes up, the oldest waiting jobs get their
    parts, and the list becomes Received (UC11 5a, AC10.3).

    The form has received_<item_id> for each line (blank means all of it). Returns the job
    numbers that got parts.
    """
    _require(staff, "manage_reorders", "Only the owner records deliveries.")
    data = get_order(order_id)
    if data["order"]["order_status"] != "Sent":
        raise ValidationError({"order": "Mark the list Sent before recording its delivery."
                               if data["order"]["order_status"] == "Draft"
                               else "This delivery is already recorded."})
    errors, received = {}, []
    for item in data["items"]:
        raw = form.get(f"received_{item['purchase_order_item_id']}")
        if raw is None or str(raw).strip() == "":
            qty = item["quantity_ordered"]
        else:
            qty = _whole_number(raw, f"received_{item['purchase_order_item_id']}",
                                "Quantity received", errors)
        if qty is not None:
            received.append((item, qty))
    if errors:
        raise ValidationError(errors)
    served = []
    with transaction():
        for item, qty in received:
            if qty:
                purchase_order_dao.add_received(item["purchase_order_item_id"], qty)
                part_dao.add_stock(item["part_id"], qty)
                served += allocate_to_waiting_jobs(item["part_id"])
        purchase_order_dao.set_status(order_id, "Received")
    return served
