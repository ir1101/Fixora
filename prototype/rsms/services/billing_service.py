"""Bills (FR11): fill in, check and issue a tax invoice, and record its payments (UC12).

The flow follows Figure 6.5. A repaired job is billed from its approved quote, so the amount
billed is the amount the customer approved (BR13, AC11.1). A device returned unrepaired is billed
one Diagnosis line when the shop's diagnosis charge is above zero, or the charge is waived with
a note (BR17). A bill is issued only after a confirmation step, and is never changed afterwards
(BR16). Warranty periods (FR12) come in Increment 3.
"""
import re
from datetime import date

from ..data_access import invoice_dao, job_card_dao, quote_dao
from ..data_access.db import transaction
from . import auth_service, clock, money, settings, status_service
from .errors import ForbiddenError, NotFoundError, ValidationError

PAYMENT_MODES = ("Cash", "UPI", "Card")
PAYMENT_ROWS = 3
NAME_AND_ADDRESS_FROM = money.to_paise("50000.00")      # BR15, rule 46(e)
GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")


def financial_year_prefix(day):
    """Return the invoice number prefix for the financial year of `day`: 1 April 2026 to
    31 March 2027 is INV-2627- (BR15)."""
    start = day.year if day.month >= 4 else day.year - 1
    return f"INV-{start % 100:02d}{(start + 1) % 100:02d}-"


def make_invoice_number(day, sequence):
    """Format an invoice number such as INV-2627-0001 (13 characters, at most 16)."""
    return f"{financial_year_prefix(day)}{sequence:04d}"


def _job(job_id):
    job = job_card_dao.get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found.")
    return job


def _sac(job, shop):
    """Return the SAC for labour and diagnosis: computers for laptops, otherwise phones and
    tablets (data dictionary, sac_phone and sac_laptop)."""
    return shop["sac_laptop"] if job["device_type"] == "Laptop" else shop["sac_phone"]


def prepare_bill(job_id):
    """Fill in the bill for a job (UC12 step 2). Returns the lines and totals, or raises
    ValidationError when the job cannot be billed now."""
    job = _job(job_id)
    shop = settings.get_settings()
    if invoice_dao.get_for_job(job_id) is not None:
        raise ValidationError({"bill": "This job already has a bill. A bill is never issued "
                                       "twice or changed (BR16)."})
    lines = []
    device = f"{job['brand']} {job['model']}"
    if job["status"] == "Ready for pickup":
        quote = quote_dao.get_live_for_job(job_id)
        if quote is None or quote["quote_status"] != "Approved":
            raise ValidationError({"bill": "This job has no approved quote to bill from."})
        for item in quote_dao.list_items(quote["quote_id"]):
            lines.append({"line_type": "Part", "part_id": item["part_id"],
                          "description": item["part_name"], "hsn_or_sac": item["hsn_code"],
                          "quantity": item["quantity"], "unit_price": item["unit_price"],
                          "gst_rate": quote["gst_rate"]})
        if quote["labour_charge"]:
            lines.append({"line_type": "Labour", "part_id": None,
                          "description": f"Repair labour, {device}"[:100],
                          "hsn_or_sac": _sac(job, shop), "quantity": 1,
                          "unit_price": quote["labour_charge"], "gst_rate": quote["gst_rate"]})
    elif job["status"] == "Returned unrepaired":
        charge = money.to_paise(shop["diagnosis_charge"])
        if not charge:
            raise ValidationError({"bill": "The shop's diagnosis charge is zero, so there is "
                                           "nothing to bill. Close the job from Update status."})
        lines.append({"line_type": "Diagnosis", "part_id": None,
                      "description": f"Diagnosis, {device}"[:100],
                      "hsn_or_sac": _sac(job, shop), "quantity": 1, "unit_price": charge,
                      "gst_rate": money.rate_from_text(str(shop["gst_rate"]))})
    else:
        raise ValidationError({"bill": f"A job is billed when it is Ready for pickup or "
                                       f"Returned unrepaired. This job is {job['status']}."})
    return {"job": job, **money.totals(lines)}


def read_payments(form):
    """Read up to PAYMENT_ROWS payments (amount and mode) from the bill form."""
    errors, payments = {}, []
    for n in range(PAYMENT_ROWS):
        raw = (form.get(f"amount_{n}") or "").strip()
        mode = form.get(f"mode_{n}") or ""
        if not raw:
            continue
        try:
            amount = money.parse_rupees(raw, allow_zero=False)
        except ValueError as exc:
            errors[f"amount_{n}"] = str(exc)
            continue
        if mode not in PAYMENT_MODES:
            errors[f"mode_{n}"] = "Choose Cash, UPI or Card."
            continue
        payments.append({"amount": amount, "payment_mode": mode})
    return payments, errors


def check_bill(job_id, form):
    """Check the filled-in bill before the confirmation step (UC12 steps 3 to 5).

    The payments must add up to the total (BR16, AC11.5). The customer's name and address are
    needed from Rs 50,000 (BR15, AC11.7), and a customer GSTIN must be a valid one. Returns the
    bill to confirm, or raises ValidationError.
    """
    bill = prepare_bill(job_id)
    shop = settings.get_settings()
    payments, errors = read_payments(form)
    if not (shop["shop_gstin"] or "").strip():
        errors["bill"] = ("The shop's GSTIN is not set. The owner enters it in Settings before "
                          "a tax invoice can be issued (BR15).")
    paid = sum(p["amount"] for p in payments)
    if not errors and not payments:
        errors["amount_0"] = "Record how the customer paid."
    elif not errors and paid != bill["total"]:
        errors["payments"] = (f"The payments add up to {money.rupees(paid)}, but the bill is "
                              f"{money.rupees(bill['total'])}. They must be equal (BR16).")
    name = " ".join((form.get("recipient_name") or "").split())
    address = " ".join((form.get("recipient_address") or "").split())
    gstin = (form.get("recipient_gstin") or "").replace(" ", "").upper()
    if len(name) > 100:
        errors["recipient_name"] = "Must be 100 characters or fewer."
    if len(address) > 200:
        errors["recipient_address"] = "Must be 200 characters or fewer."
    if bill["total"] >= NAME_AND_ADDRESS_FROM:
        if not name:
            errors["recipient_name"] = ("A bill of \u20b950,000 or more must show the "
                                        "customer's name (BR15).")
        if not address:
            errors["recipient_address"] = ("A bill of \u20b950,000 or more must show the "
                                           "customer's address (BR15).")
    if gstin and not GSTIN_RE.match(gstin):
        errors["recipient_gstin"] = "Enter the customer's 15-character GSTIN, or leave it blank."
    if errors:
        raise ValidationError(errors)
    return {**bill, "payments": payments, "paid": paid, "recipient_name": name or None,
            "recipient_address": address or None, "recipient_gstin": gstin or None}


def issue_bill(job_id, form, staff):
    """Issue the bill once the front desk has confirmed it (UC12 steps 6 and 7, AC11.4).

    In one transaction: the next invoice number for the financial year, the bill and its lines,
    each payment, and the job moved to Closed with a status log note (NFR5). Returns the bill.
    """
    if not auth_service.may(staff, "bill"):
        raise ForbiddenError("Only the front desk or the owner issues bills.")
    if form.get("confirmed") != "yes":
        raise ValidationError({"bill": "Check the bill and confirm it before it is issued "
                                       "(BR16)."})
    bill = check_bill(job_id, form)
    job = bill["job"]
    now = clock.now()
    stamp = now.isoformat(sep=" ")
    prefix = financial_year_prefix(now.date())
    with transaction():
        number = f"{prefix}{invoice_dao.next_sequence(prefix):04d}"
        invoice_id = invoice_dao.insert(number, job_id, staff["staff_id"], stamp,
                                        bill["recipient_name"], bill["recipient_address"],
                                        bill["recipient_gstin"])
        for line in bill["lines"]:
            invoice_dao.insert_item(invoice_id, line["line_type"], line["part_id"],
                                    line["description"], line["hsn_or_sac"], line["quantity"],
                                    line["unit_price"], line["gst_rate"])
        for p in bill["payments"]:
            invoice_dao.insert_payment(invoice_id, p["amount"], p["payment_mode"],
                                       staff["staff_id"], stamp)
        paid = ", ".join(f"{p['payment_mode']} {money.rupees(p['amount'])}"
                         for p in bill["payments"])
        status_service.change_status(
            job_id, "Closed", staff["staff_id"],
            note=f"Bill {number} issued for {money.rupees(bill['total'])}; paid by {paid}",
            expected_log_id=form.get("last_log_id"))
    return get_bill(job["job_id"])


def waive_diagnosis(job_id, note, staff, expected_log_id=None):
    """Close a job returned unrepaired without billing the diagnosis charge (BR17, AC11.6).

    The front desk says why in the note, which goes into the status history.
    """
    if not auth_service.may(staff, "bill"):
        raise ForbiddenError("Only the front desk or the owner waives the diagnosis charge.")
    job = _job(job_id)
    if job["status"] != "Returned unrepaired":
        raise ValidationError({"waive_note": "Only a device returned unrepaired has a diagnosis "
                                             "charge to waive."})
    note = " ".join((note or "").split())
    if not note:
        raise ValidationError({"waive_note": "Say why the diagnosis charge is waived."})
    if len(note) > 250:
        raise ValidationError({"waive_note": "Note must be 250 characters or fewer."})
    with transaction():
        status_service.change_status(job_id, "Closed", staff["staff_id"],
                                     note=f"Diagnosis charge waived: {note}",
                                     expected_log_id=expected_log_id)
    return job_card_dao.get_by_id(job_id)


def get_bill(job_id):
    """Return the job's issued bill with its lines, taxes, totals and payments, or None."""
    invoice = invoice_dao.get_for_job(job_id)
    if invoice is None:
        return None
    lines = [dict(r) for r in invoice_dao.list_items(invoice["invoice_id"])]
    payments = invoice_dao.list_payments(invoice["invoice_id"])
    figures = money.totals(lines)
    by_rate = {}
    for line in figures["lines"]:
        tax = by_rate.setdefault(line["gst_rate"], {"rate": line["gst_rate"], "cgst": 0, "sgst": 0})
        tax["cgst"] += line["cgst"]
        tax["sgst"] += line["sgst"]
    return {"invoice": invoice, "job": job_card_dao.get_by_id(job_id), **figures,
            "payments": payments, "paid": sum(p["amount"] for p in payments),
            "taxes": [by_rate[r] for r in sorted(by_rate)],
            "issued_on": date.fromisoformat(invoice["issued_at"][:10])}
