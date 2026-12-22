"""Quotes (FR7, FR9): prepare, send and revise a quote, and record the customer's decision.

The flow follows Figure 6.4 and use cases UC8 and UC9. A quote starts as a Draft, which
reserves nothing (AC7.4). Sending it reserves the parts (BR11) and moves the job to Quote sent.
A revised quote replaces the sent one and releases its reservations first (UC8, flow 5b).
"""
from datetime import date, timedelta

from ..data_access import job_card_dao, part_dao, quote_dao
from ..data_access.db import transaction
from . import auth_service, clock, money, parts_service, settings, status_service
from .errors import ForbiddenError, NotFoundError, ValidationError

MAX_LINES = 10
MAX_VALID_DAYS = 90
HOW_ANSWERED = ("In person", "By phone", "On WhatsApp")      # BR14
DECISIONS = ("Approved", "Rejected")
EXPIRED_MESSAGE = ("This quote was valid until {date}. Send the quote again before recording "
                   "the decision (BR12).")


def _job(job_id):
    job = job_card_dao.get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found.")
    return job


def _id(raw):
    text = str(raw or "").strip()
    return int(text) if text.isascii() and text.isdigit() else None


def line_state(quote, item, job_status):
    """Say where a quoted part stands: Reserved, To order, Used or Released (BR11)."""
    if quote["quote_status"] == "Draft":
        return ""
    if item["is_reserved"]:
        return "Reserved"
    if quote["quote_status"] in ("Rejected", "Replaced") or job_status == "Returned unrepaired":
        return "Released"
    if quote["quote_status"] == "Sent" or job_status == "Awaiting parts":
        return "To order"
    return "Used"


def quote_view(quote, job_status=None):
    """Return a quote with its lines, labour and totals worked out the BR13 way, or None."""
    if quote is None:
        return None
    items = quote_dao.list_items(quote["quote_id"])
    lines = [{"kind": "Part", "description": i["part_name"], "code": i["hsn_code"],
              "quantity": i["quantity"], "unit_price": i["unit_price"],
              "gst_rate": quote["gst_rate"], "state": line_state(quote, i, job_status),
              "free_quantity": i["free_quantity"], "part_id": i["part_id"]} for i in items]
    if quote["labour_charge"]:
        lines.append({"kind": "Labour", "description": "Labour", "code": "",
                      "quantity": 1, "unit_price": quote["labour_charge"],
                      "gst_rate": quote["gst_rate"], "state": "",
                      "free_quantity": None, "part_id": None})
    figures = money.totals(lines)
    expired = quote["quote_status"] == "Sent" and \
        clock.today() > date.fromisoformat(quote["valid_until"])
    return {"quote": quote, "items": items, **figures,
            "to_order": [line for line in figures["lines"] if line["state"] == "To order"],
            "expired": expired, "revision": quote_dao.count_replaced(quote["job_id"]) + 1}


def get_live_quote(job_id):
    """Return the job's current quote, worked out for the job page, or None."""
    job = job_card_dao.get_by_id(job_id)
    return quote_view(quote_dao.get_live_for_job(job_id), job["status"] if job else None)


def can_prepare(job, quote):
    """Return True when a quote may be prepared or revised for this job now (UC8)."""
    if job["status"] == "Diagnosing":
        return quote is None or quote["quote_status"] == "Draft"
    return job["status"] == "Quote sent" and quote is not None and quote["quote_status"] == "Sent"


def read_form(form):
    """Read the quote form: up to MAX_LINES part lines, the labour charge and the valid-until
    date. Returns clean values with prices from the parts list, or raises ValidationError."""
    errors, lines, seen = {}, [], set()
    for n in range(MAX_LINES):
        raw_part, raw_qty = form.get(f"part_{n}", ""), (form.get(f"qty_{n}") or "").strip()
        if not str(raw_part).strip() and not raw_qty:
            continue
        part = part_dao.get_by_id(_id(raw_part)) if _id(raw_part) else None
        if part is None:
            errors[f"part_{n}"] = "Choose a part from the list."
            continue
        if not raw_qty.isascii() or not raw_qty.isdigit() or not 1 <= int(raw_qty) <= 100:
            errors[f"qty_{n}"] = "Quantity must be a whole number from 1 to 100."
            continue
        if part["part_id"] in seen:
            errors[f"part_{n}"] = f"{part['part_name']} is already on the quote. Change its quantity instead."
            continue
        seen.add(part["part_id"])
        lines.append({"part": part, "quantity": int(raw_qty)})
    try:
        labour = money.parse_rupees(form.get("labour_charge") or "0", money.to_rupees(
            money.to_paise("1000000.00")))
    except ValueError as exc:
        errors["labour_charge"] = str(exc)
        labour = None
    if not lines and not errors and not labour:
        errors["lines"] = "Add at least one part or a labour charge."
    valid_until = None
    raw_date = (form.get("valid_until") or "").strip()
    if raw_date:
        try:
            valid_until = date.fromisoformat(raw_date)
        except ValueError:
            errors["valid_until"] = "Enter a valid date."
        else:
            if valid_until < clock.today():
                errors["valid_until"] = "The valid-until date cannot be in the past."
            elif (valid_until - clock.today()).days > MAX_VALID_DAYS:
                errors["valid_until"] = f"A quote can be valid for at most {MAX_VALID_DAYS} days."
    if errors:
        raise ValidationError(errors)
    return {"lines": lines, "labour_charge": labour, "valid_until": valid_until}


def default_valid_until():
    """BR12: a quote is valid for 7 days from the day it is sent, unless the owner changes it."""
    return clock.today() + timedelta(days=int(settings.get_settings()["quote_valid_days"]))


def gst_rate():
    """Return the shop's GST rate in hundredths of a per cent (BR13)."""
    return money.rate_from_text(str(settings.get_settings()["gst_rate"]))


def save_quote(job_id, form, staff, send=False):
    """Save the quote form as a Draft, or send it (UC8).

    On a job in Diagnosing the form fills in the job's Draft (or starts one). Sending reserves
    each line that has free stock, marks the rest "to order" and moves the job to Quote sent, all
    in one transaction (NFR5). On a job in Quote sent the form is a revised quote: it can only
    be sent, and it replaces the sent quote, whose reservations are released first (UC8 flow 5b,
    UC9 flow 2b). Returns the job's quote.
    """
    if not auth_service.may(staff, "prepare_quote"):
        raise ForbiddenError("Only a technician or the owner prepares quotes.")
    job = _job(job_id)
    live = quote_dao.get_live_for_job(job_id)
    if not can_prepare(job, live):
        raise ValidationError({"quote": f"A quote cannot be prepared while the job is "
                                        f"{job['status']}."})
    revising = live is not None and live["quote_status"] == "Sent"
    if revising and not send:
        raise ValidationError({"quote": "A revised quote replaces the one the customer has, so "
                                        "it is sent straight away. Choose Send quote."})
    clean = read_form(form)
    valid_until = clean["valid_until"] or default_valid_until()
    rate = gst_rate()
    stamp = clock.now().isoformat(sep=" ")
    with transaction():
        if live is not None and live["quote_status"] == "Draft":
            quote_id = live["quote_id"]
            quote_dao.update_draft(quote_id, staff["staff_id"], clean["labour_charge"], rate,
                                   valid_until.isoformat())
            quote_dao.clear_draft_items(quote_id)
        else:
            if revising:
                parts_service.release_quote(live["quote_id"])
                quote_dao.set_status(live["quote_id"], "Replaced", stamp)
            quote_id = quote_dao.insert(job_id, staff["staff_id"], clean["labour_charge"], rate,
                                        valid_until.isoformat(), stamp)
        for line in clean["lines"]:
            quote_dao.insert_item(quote_id, line["part"]["part_id"], line["quantity"],
                                  line["part"]["unit_price"])
        if send:
            to_order = parts_service.reserve_quote(quote_id)
            quote_dao.set_status(quote_id, "Sent", stamp)
            if not clean["valid_until"]:
                # BR12: 7 days from the day it is sent.
                quote_dao.set_valid_until(quote_id, default_valid_until().isoformat())
            figures = quote_view(quote_dao.get_by_id(quote_id), job["status"])
            note = f"Quote sent: {money.rupees(figures['total'])} to pay"
            if to_order:
                note += f", {to_order} part line{'s' if to_order != 1 else ''} to order"
            if not revising:
                # A revision keeps the job in Quote sent; the replaced quote stays on record.
                status_service.change_status(job_id, "Quote sent", staff["staff_id"], note=note)
    return get_live_quote(job_id)


def record_decision(job_id, decision, how, note, staff, quote_id=None):
    """Record the customer's answer to a Sent quote (UC9, BR14).

    Approved: the job moves to In repair when every line is reserved, or to Awaiting parts when
    a line is still to order (AC9.2). Rejected: the reservations are released and the job moves
    to Returned unrepaired (AC9.3). The status log note says how the customer answered. An
    expired quote cannot be approved (BR12, AC7.2). `quote_id` is the quote the user's page
    showed: if it has been revised since, the decision is refused, so the customer is never held
    to a price they were not told.
    """
    if not auth_service.may(staff, "record_decision"):
        raise ForbiddenError("Only the front desk or the owner records the customer's decision.")
    _job(job_id)
    view = get_live_quote(job_id)
    errors = {}
    if view is None or view["quote"]["quote_status"] != "Sent":
        raise ValidationError({"decision": "There is no sent quote waiting for a decision."})
    if quote_id not in (None, "") and str(quote_id).strip() != str(view["quote"]["quote_id"]):
        raise ValidationError({"decision": "The quote has been revised since this page was "
                                           "opened. Check the new quote with the customer."})
    if decision not in DECISIONS:
        errors["decision"] = "Choose Approved or Rejected."
    if how not in HOW_ANSWERED:
        errors["how"] = "Say how the customer answered: in person, by phone or on WhatsApp."
    note = " ".join((note or "").split())
    if len(note) > 200:
        errors["decision_note"] = "Note must be 200 characters or fewer."
    if not errors and decision == "Approved" and view["expired"]:
        errors["decision"] = EXPIRED_MESSAGE.format(date=view["quote"]["valid_until"])
    if errors:
        raise ValidationError(errors)
    quote = view["quote"]
    stamp = clock.now().isoformat(sep=" ")
    log_note = f"Customer {decision.lower()} the quote {how[0].lower() + how[1:]}"
    if note:
        log_note += f": {note}"
    with transaction():
        quote_dao.set_status(quote["quote_id"], decision, stamp)
        if decision == "Approved":
            missing = [i for i in quote_dao.list_items(quote["quote_id"]) if not i["is_reserved"]]
            to_status = "Awaiting parts" if missing else "In repair"
        else:
            parts_service.release_quote(quote["quote_id"])
            to_status = "Returned unrepaired"
        status_service.change_status(job_id, to_status, staff["staff_id"], note=log_note)
    return job_card_dao.get_by_id(job_id)


def form_from_quote(view):
    """Fill the quote form from an existing quote, for editing a draft or revising."""
    if view is None:
        return {}
    form = {"labour_charge": str(money.to_rupees(view["quote"]["labour_charge"]))}
    for n, item in enumerate(view["items"]):
        form[f"part_{n}"] = str(item["part_id"])
        form[f"qty_{n}"] = str(item["quantity"])
    return form
