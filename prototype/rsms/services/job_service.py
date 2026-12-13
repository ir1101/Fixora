"""Create a job card (FR2, FR3), find a returning customer (BR1) and assign a technician (FR5)."""
import re
from datetime import date

from ..data_access import customer_dao, device_dao, job_card_dao, staff_dao, status_log_dao
from ..data_access.db import transaction
from . import auth_service, clock
from .errors import ForbiddenError, NotFoundError, ValidationError

DEVICE_TYPES = ("Phone", "Laptop", "Tablet")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")

# BR9: an unlock code or password typed into a note, such as "PIN 1234" or "pattern: 14789".
UNLOCK_RE = re.compile(r"\b(pin|password|passcode|pass code|unlock(?: code)?|lock code|pattern)\b"
                       r"[^A-Za-z0-9]{0,3}\d{3,}", re.IGNORECASE)
UNLOCK_MESSAGE = ("Do not write an unlock code or password here (BR9). Ask the customer to remove "
                  "the lock, or to unlock the device when the technician calls.")

# BR6: once a job reaches Testing, its technician no longer changes.
NO_ASSIGNMENT = ("Testing", "Ready for pickup", "Returned unrepaired", "Closed")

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

    phone = normalise_phone(clean["phone"])
    if not phone:
        errors["phone"] = "Phone number is required."
    elif not PHONE_RE.match(phone):
        errors["phone"] = "Enter a 10-digit Indian mobile number starting with 6, 7, 8 or 9."
    clean["phone"] = phone

    # An earlier device of a returning customer (finding P1) replaces the device fields.
    device = None
    raw_device = (form.get("device_id") or "").strip()
    if raw_device:
        customer = customer_dao.get_by_phone(phone) if "phone" not in errors else None
        device = (device_dao.get_by_id(int(raw_device))
                  if raw_device.isascii() and raw_device.isdigit() else None)
        if customer is None or device is None or device["customer_id"] != customer["customer_id"]:
            errors["device_id"] = "Choose one of this customer's devices, or New device."
            device = None
        else:
            for key in ("device_type", "brand", "model", "serial_or_imei"):
                clean[key] = device[key] or ""
    clean["device_id"] = device["device_id"] if device else None

    required = [("name", "Customer name"), ("fault_description", "Fault description")]
    if device is None:
        required += [("brand", "Brand"), ("model", "Model")]
    for field, label in required:
        if not clean[field]:
            errors[field] = f"{label} is required."
    for field, limit in LIMITS.items():
        if len(clean[field]) > limit:
            errors[field] = f"Must be {limit} characters or fewer."
    for field in ("condition_notes", "fault_description"):
        if field not in errors and UNLOCK_RE.search(clean[field]):
            errors[field] = UNLOCK_MESSAGE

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
        staff = find_technician(tech)
        if staff is None:
            errors["assigned_technician_id"] = "Choose a technician from the list."
        clean["assigned_technician_id"] = staff["staff_id"] if staff else None
    else:
        clean["assigned_technician_id"] = None

    if errors:
        raise ValidationError(errors)
    for key in ("email", "serial_or_imei", "condition_notes"):
        clean[key] = clean[key] or None
    return clean


def find_technician(raw):
    """Return the active technician whose staff_id is the text `raw`, or None."""
    raw = str(raw or "").strip()
    staff = staff_dao.get_by_id(int(raw)) if raw.isascii() and raw.isdigit() else None
    return staff if staff is not None and staff["role"] == "Technician" else None


def find_customer(phone):
    """Look up a returning customer by phone number (finding P1, BR1, AC2.2).

    Returns None for a phone number that is not registered, or a dict with the customer, their
    devices (most recent first) and how many jobs they have had. Raises ValidationError for a
    phone number that is not valid.
    """
    phone = normalise_phone(phone)
    if not PHONE_RE.match(phone):
        raise ValidationError({"phone": "Enter a 10-digit Indian mobile number starting with "
                                        "6, 7, 8 or 9."})
    customer = customer_dao.get_by_phone(phone)
    if customer is None:
        return None
    return {"customer": customer, "devices": device_dao.list_for_customer(customer["customer_id"]),
            "job_count": customer_dao.count_jobs(customer["customer_id"])}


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
        device_id = clean["device_id"] or device_dao.insert(
            customer_id, clean["device_type"], clean["brand"], clean["model"],
            clean["serial_or_imei"])
        job_number = make_job_number(now.year, job_card_dao.next_sequence(now.year))
        job_id = job_card_dao.insert(
            job_number, device_id, received_by, clean["assigned_technician_id"],
            clean["fault_description"], clean["condition_notes"], clean["promised_date"],
            "Received", stamp)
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


def assign_technician(job_id, technician_id, by_staff):
    """Assign or replace the technician on a job (FR5, UC5, BR6).

    Only the owner or front desk may assign (BR3), only an active technician can be chosen, and
    not once the job has reached Testing or later (AC5.1 to AC5.5).
    """
    if not auth_service.may(by_staff, "assign_technician"):
        raise ForbiddenError("Only the owner or front desk assigns technicians.")
    job = get_job(job_id)
    if job["status"] in NO_ASSIGNMENT:
        raise ValidationError({"technician_id": "A technician cannot be assigned once the job "
                                                "has reached Testing."})
    tech = find_technician(technician_id)
    if tech is None:
        raise ValidationError({"technician_id": "Choose a technician from the list."})
    with transaction():
        job_card_dao.assign_technician(job_id, tech["staff_id"])
    return get_job(job_id)
