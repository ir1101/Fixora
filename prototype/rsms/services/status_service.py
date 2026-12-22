"""Update a job's status (FR4) using the job card state diagram.

The states and transitions match diagrams/06-state-job-card.puml. change_status() is the one
place a status changes. From Increment 2 the job page calls request_change(), which leaves the
moves that a quote or a bill makes to those pages and uses a job's reserved parts when its
repair is done (BR11).
"""
from ..data_access import job_card_dao, quote_dao, staff_dao, status_log_dao
from ..data_access.db import transaction
from . import auth_service, clock, parts_service, settings
from .errors import ForbiddenError, NotFoundError, ValidationError

STATUSES = (
    "Received", "Diagnosing", "Quote sent", "Awaiting parts", "In repair",
    "Testing", "Ready for pickup", "Returned unrepaired", "Closed",
)

# Allowed transitions and their triggers, exactly as in chapter 4, section 4.3.1 and Figure 6.6.
TRANSITIONS = {
    ("Received", "Diagnosing"): "The assigned technician starts diagnosis",
    ("Diagnosing", "Quote sent"): "Fault found, quote prepared",
    ("Diagnosing", "Returned unrepaired"): "Cannot be repaired",
    ("Quote sent", "In repair"): "Approved, parts in stock",
    ("Quote sent", "Awaiting parts"): "Approved, parts not in stock",
    ("Quote sent", "Returned unrepaired"): "Customer rejects",
    ("Awaiting parts", "In repair"): "Parts arrive",
    ("In repair", "Testing"): "Repair done",
    ("Testing", "In repair"): "Test fails",
    ("Testing", "Ready for pickup"): "Test passes",
    ("Ready for pickup", "Closed"): "Paid and collected",
    ("Returned unrepaired", "Closed"): "Device collected",
}

NOTE_LIMIT = 300

# BR7: moves that need a note saying why.
NOTE_REQUIRED = {
    ("Testing", "In repair"): "Say which test failed.",
    ("Diagnosing", "Returned unrepaired"): "Say why the device cannot be repaired.",
    ("Quote sent", "Returned unrepaired"): "Say how the customer turned down the quote.",
}
STALE_MESSAGE = ("Another staff member has just changed this job. Check its status and try "
                 "again.")


def allowed_next(status):
    """Return the statuses a job in `status` may move to, with each trigger."""
    return [(to, trigger) for (frm, to), trigger in TRANSITIONS.items() if frm == status]


def can_move(from_status, to_status):
    """Return True when the state diagram allows this transition."""
    return (from_status, to_status) in TRANSITIONS


def change_status(job_id, to_status, changed_by, note="", technician_id=None,
                  expected_log_id=None):
    """Move a job to a new status and log who did it and when (FR4, NFR5).

    Moving from Received to Diagnosing needs an assigned technician (BR6); the owner or front
    desk may choose one in the same step. Moving back from Testing to In repair, or to Returned
    unrepaired, needs a note (BR7). `expected_log_id` is the latest status log entry the user's
    page showed: if the job has changed since, the move is refused (BR7, AC4.6).
    """
    job = job_card_dao.get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found.")
    staff = staff_dao.get_by_id(changed_by)
    if staff is None:
        raise NotFoundError("Unknown staff member.")

    errors = {}
    note = (note or "").strip()
    from_status = job["status"]
    if to_status not in STATUSES:
        errors["to_status"] = "Choose a valid status."
    elif not can_move(from_status, to_status):
        errors["to_status"] = f"A job cannot move from {from_status} to {to_status}."
    if len(note) > NOTE_LIMIT:
        errors["note"] = f"Note must be {NOTE_LIMIT} characters or fewer."
    elif not note and (from_status, to_status) in NOTE_REQUIRED:
        errors["note"] = "A note is required for this move. " + NOTE_REQUIRED[(from_status, to_status)]

    assign_to = None
    if not errors and to_status == "Diagnosing" and technician_id:
        if not auth_service.may(staff, "assign_technician"):
            raise ForbiddenError("Only the owner or front desk assigns technicians.")
        tid = str(technician_id)
        tech = staff_dao.get_by_id(int(tid)) if tid.isascii() and tid.isdigit() else None
        if tech is None or tech["role"] != "Technician":
            errors["technician_id"] = "Choose a technician from the list."
        else:
            assign_to = tech["staff_id"]
    elif not errors and to_status == "Diagnosing" and job["assigned_technician_id"] is None:
        errors["technician_id"] = "Assign a technician before diagnosing starts."
    if errors:
        raise ValidationError(errors)

    stamp = clock.now().isoformat(sep=" ")
    with transaction():
        # Someone else may have moved the job since the page was opened, or since it was read
        # above. The write lock taken by the transaction stops a third change slipping in.
        if job_card_dao.get_by_id(job_id)["status"] != from_status:
            raise ValidationError({"to_status": STALE_MESSAGE})
        if expected_log_id not in (None, "") and \
                str(status_log_dao.latest_id(job_id)) != str(expected_log_id).strip():
            raise ValidationError({"to_status": STALE_MESSAGE})
        if assign_to:
            job_card_dao.assign_technician(job_id, assign_to)
        job_card_dao.update_status(job_id, to_status, stamp if to_status == "Closed" else None)
        status_log_dao.insert(job_id, from_status, to_status, changed_by, stamp,
                              note or TRANSITIONS[(from_status, to_status)])
    return job_card_dao.get_by_id(job_id)


def history(job_id):
    """Return the status history of a job, oldest first."""
    return status_log_dao.list_for_job(job_id)


def latest_log_id(job_id):
    """Return the job's latest status log entry, which the job page sends back (AC4.6)."""
    return status_log_dao.latest_id(job_id)


# ---- Increment 2: the job page's status form (FR7, FR9, FR11) ---------------------------------

DECISION_MOVES = {("Quote sent", "In repair"), ("Quote sent", "Awaiting parts"),
                  ("Quote sent", "Returned unrepaired")}


def manual_block(job, to_status):
    """Return why the job page may not make this move itself, or None when it may.

    Sending a quote moves a job to Quote sent; the customer's decision moves it on; a bill
    closes a repaired job, and a device returned unrepaired is closed by billing or waiving the
    diagnosis charge (BR17). Jobs started before Increment 2 have no quote, so they keep the
    Increment 1 moves.
    """
    move = (job["status"], to_status)
    quote = quote_dao.get_live_for_job(job["job_id"])
    status = quote["quote_status"] if quote is not None else None
    if move == ("Diagnosing", "Quote sent"):
        return "Prepare and send the quote below: sending it moves the job to Quote sent."
    if move in DECISION_MOVES and status == "Sent":
        return "Record the customer's decision on the quote below."
    if move == ("Awaiting parts", "In repair") and status == "Approved":
        missing = [i["part_name"] for i in quote_dao.list_items(quote["quote_id"])
                   if not i["is_reserved"]]
        if missing:
            return ("Still waiting for " + ", ".join(missing) + ". The owner records the "
                    "delivery on the Parts page, which reserves it for this job.")
    if move == ("Ready for pickup", "Closed") and status == "Approved":
        return "Bill the job below: issuing the bill closes it (UC12)."
    if move == ("Returned unrepaired", "Closed") and settings.get_settings()["diagnosis_charge"] > 0:
        return "Bill the diagnosis charge below, or waive it with a note (BR17)."
    return None


def manual_next(job):
    """Return the statuses the job page offers, with each trigger (AC4.7)."""
    return [(to, trigger) for to, trigger in allowed_next(job["status"])
            if manual_block(job, to) is None]


def request_change(job_id, to_status, changed_by, note="", technician_id=None,
                   expected_log_id=None):
    """Change a job's status from the job page.

    Refuses a move that the quote or bill pages make. Moving from In repair to Testing uses the
    job's reserved parts (AC9.4), and a job that ends Returned unrepaired gives back any parts
    still reserved for it (AC9.3), in the same transaction as the status change (NFR5).
    """
    job = job_card_dao.get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found.")
    reason = manual_block(job, to_status) if can_move(job["status"], to_status) else None
    if reason:
        raise ValidationError({"to_status": reason})
    quote = quote_dao.get_live_for_job(job_id)
    with transaction():
        changed = change_status(job_id, to_status, changed_by, note=note,
                                technician_id=technician_id, expected_log_id=expected_log_id)
        if quote is not None and (job["status"], to_status) == ("In repair", "Testing"):
            parts_service.use_quote(quote["quote_id"])
        elif quote is not None and to_status == "Returned unrepaired":
            parts_service.release_quote(quote["quote_id"])
    return changed
