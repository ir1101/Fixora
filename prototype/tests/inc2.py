"""Helpers for the Increment 2 tests: the shop's tax settings, suppliers, parts and jobs at each
step of the quote and bill flow. Call them inside an application context."""
from rsms.data_access import staff_dao
from rsms.services import parts_service, quote_service, settings, status_service

from .conftest import make_job, staff_id

SHOP = {"shop_name": "Sai Mobile Care", "shop_address": "12 Ameerpet Main Road, Hyderabad",
        "shop_phone": "040 2345 6789", "diagnosis_charge": "0", "shop_gstin": "36ABCDE1234F1Z5",
        "gst_rate": "18"}


def staff(role, index=0):
    """Return the seeded staff row for a role, as the services expect."""
    return staff_dao.get_by_id(staff_id(role, index))


def set_shop(**overrides):
    """Save the shop's details, GSTIN and GST rate, with any value replaced."""
    return settings.save_shop_details({**SHOP, **overrides})


def add_supplier(name="Mobile Spares Hyderabad", phone="9000000001"):
    return parts_service.save_supplier({"supplier_name": name, "phone": phone},
                                       staff("Owner"))


def add_part(name="Screen, Galaxy A54", price="2500", stock=5, reorder=1, supplier=None,
             hsn="85177900"):
    supplier = supplier or add_supplier()
    return parts_service.save_part(
        {"part_name": name, "supplier_id": str(supplier["supplier_id"]), "hsn_code": hsn,
         "unit_price": price, "stock_quantity": str(stock), "reorder_level": str(reorder)},
        staff("Owner"))


def diagnosing_job(**overrides):
    """A job with a technician, moved to Diagnosing."""
    job = make_job(assigned_technician_id=str(staff_id("Technician")), **overrides)
    return status_service.request_change(job["job_id"], "Diagnosing", staff_id("Technician"))


def quote_form(lines=(), labour="500", valid_until=""):
    """A quote form from (part, quantity) pairs."""
    form = {"labour_charge": labour, "valid_until": valid_until}
    for n, (part, qty) in enumerate(lines):
        form[f"part_{n}"] = str(part["part_id"])
        form[f"qty_{n}"] = str(qty)
    return form


def send_quote(job, lines=(), labour="500", **kw):
    """Send a quote for a job in Diagnosing (or revise a sent one) and return its view."""
    return quote_service.save_quote(job["job_id"], quote_form(lines, labour, **kw),
                                    staff("Technician"), send=True)


def approve(job, how="By phone"):
    return quote_service.record_decision(job["job_id"], "Approved", how, "", staff("Front desk"))


def ready_job(part=None, qty=1, labour="500", **overrides):
    """A job repaired from an approved quote and waiting in Ready for pickup."""
    part = part or add_part()
    job = diagnosing_job(**overrides)
    send_quote(job, [(part, qty)], labour)
    approve(job)
    tech = staff_id("Technician")
    for to in ("Testing", "Ready for pickup"):
        job = status_service.request_change(job["job_id"], to, tech)
    return job


def payments(*pairs, **extra):
    """A bill form with (amount, mode) payments."""
    form = dict(extra)
    for n, (amount, mode) in enumerate(pairs):
        form[f"amount_{n}"] = amount
        form[f"mode_{n}"] = mode
    return form
