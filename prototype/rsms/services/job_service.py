"""Create a job card (FR2, FR3): register the customer and device, then open the job."""
import re
from datetime import date

from ..data_access import customer_dao, device_dao, job_card_dao, staff_dao, status_log_dao
from ..data_access.db import transaction
from . import clock
from .errors import NotFoundError, ValidationError

DEVICE_TYPES = ("Phone", "Laptop", "Tablet")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Field limits from docs/data-dictionary.md
LIMITS = {
    "name": 100, "email": 100, "brand": 50, "model": 50, "serial_or_imei": 30,
    "condition_notes": 500, "fault_description": 500,
}


def normalise_phone(raw):
    """Strip spaces, dashes and a leading +91 or 0 from an Indian mobile number."""
    digits = re.sub(r"[\s\-()]", "", raw or "")
    if digits.startswith("+91"):
        digits = digits[3:]
    elif digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    return digits


def validate_job_input(form, today=None):
    """Check the new job form and return clean values, or raise ValidationError."""
    today = today or clock.today()
    errors = {}
    clean = {k: (form.get(k) or "").strip() for k in (
        "name", "phone", "email", "device_type", "brand", "model", "serial_or_imei",
        "condition_notes", "fault_description", "promised_date", "assigned_technician_id")}

    for field, label in (("name", "Customer name"), ("brand", "Brand"), ("model", "Model"),
                         ("fault_description", "Fault description")):
        if not clean[field]:
            errors[field] = f"{label} is required."
    for field, limit in LIMITS.items():
        if len(clean[field]) > limit:
            errors[field] = f"Must be {limit} characters or fewer."

    phone = normalise_phone(clean["phone"])
    if not phone:
        errors["phone"] = "Phone number is required."
    elif not re.fullmatch(r"[6-9]\d{9}", phone):
        errors["phone"] = "Enter a 10-digit Indian mobile number starting with 6, 7, 8 or 9."
    clean["phone"] = phone

    if clean["email"] and not EMAIL_RE.match(clean["email"]):
        errors["email"] = "Enter a valid email address, or leave it blank."

    if clean["device_type"] not in DEVICE_TYPES:
        errors["device_type"] = "Choose Phone, Laptop or Tablet."

    if not clean["promised_date"]:
        errors["promised_date"] = "Promised date is required."
    else:
        try:
            promised = date.fromisoformat(clean["promised_date"])
        except ValueError:
            errors["promised_date"] = "Enter a valid date."
        else:
            if promised < today:
                errors["promised_date"] = "Promised date cannot be in the past."
            elif (promised - today).days > 90:
                errors["promised_date"] = "Promised date must be within 90 days."

    tech = clean["assigned_technician_id"]
    if tech:
        staff = staff_dao.get_by_id(int(tech)) if tech.isascii() and tech.isdigit() else None
        if staff is None or staff["role"] != "Technician":
            errors["assigned_technician_id"] = "Choose a technician from the list."
        clean["assigned_technician_id"] = int(tech) if staff else None
    else:
        clean["assigned_technician_id"] = None

    if errors:
        raise ValidationError(errors)
    for key in ("email", "serial_or_imei", "condition_notes"):
        clean[key] = clean[key] or None
    return clean


def make_job_number(year, sequence):
    """Format a job number such as RS-2026-0001."""
    return f"RS-{year}-{sequence:04d}"


def create_job(form, received_by):
    """Create a job card from the new job form and return the new job.

    Reuses the customer if the phone number is already registered, keeping the registered
    name and adding the email only if none is stored yet (see name_differs). The job starts
    in Received, and the first StatusLog row records who received it (FR4, NFR5).
    """
    if staff_dao.get_by_id(received_by) is None:
        raise NotFoundError("Unknown staff member.")
    clean = validate_job_input(form)
    now = clock.now()
    stamp = now.isoformat(sep=" ")
    with transaction():
        customer = customer_dao.get_by_phone(clean["phone"])
        if customer is None:
            customer_id = customer_dao.insert(clean["name"], clean["phone"], clean["email"], stamp)
        else:
            customer_id = customer["customer_id"]
            if clean["email"]:
                customer_dao.set_email_if_blank(customer_id, clean["email"])
        device_id = device_dao.insert(
            customer_id, clean["device_type"], clean["brand"], clean["model"],
            clean["serial_or_imei"], clean["condition_notes"])
        job_number = make_job_number(now.year, job_card_dao.next_sequence(now.year))
        job_id = job_card_dao.insert(
            job_number, device_id, received_by, clean["assigned_technician_id"],
            clean["fault_description"], clean["promised_date"], "Received", stamp)
        status_log_dao.insert(job_id, None, "Received", received_by, stamp, "Job card created")
    return job_card_dao.get_by_id(job_id)


def name_differs(form, job):
    """Return True when the name typed on the form is not the registered customer's name.

    This happens when the phone number already belongs to a customer, so staff can be told
    which customer the job was added to.
    """
    typed = " ".join((form.get("name") or "").split()).casefold()
    return bool(typed) and typed != " ".join(job["customer_name"].split()).casefold()


def get_job(job_id):
    """Return one job, or raise NotFoundError."""
    job = job_card_dao.get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found.")
    return job
