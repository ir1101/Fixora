"""Update a job's status (FR4) using the job card state diagram.

The states and transitions match diagrams/06-state-job-card.puml.
"""
from ..data_access import job_card_dao, staff_dao, status_log_dao
from ..data_access.db import transaction
from . import clock
from .errors import NotFoundError, ValidationError

STATUSES = (
    "Received", "Diagnosing", "Quote sent", "Awaiting parts", "In repair",
    "Testing", "Ready for pickup", "Returned unrepaired", "Closed",
)

# Allowed transitions and their triggers, exactly as listed in docs/project-plan.md.
TRANSITIONS = {
    ("Received", "Diagnosing"): "Assigned to a technician",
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


def allowed_next(status):
    """Return the statuses a job in `status` may move to, with each trigger."""
    return [(to, trigger) for (frm, to), trigger in TRANSITIONS.items() if frm == status]


def can_move(from_status, to_status):
    """Return True when the state diagram allows this transition."""
    return (from_status, to_status) in TRANSITIONS


def change_status(job_id, to_status, changed_by, note="", technician_id=None):
    """Move a job to a new status and log who did it and when (FR4, NFR5).

    Moving from Received to Diagnosing needs a technician (the trigger is "Assigned to a
    technician"), so the technician can be chosen in the same step if none is assigned yet.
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

    assign_to = None
    if not errors and to_status == "Diagnosing":
        if technician_id:
            tid = str(technician_id)
            tech = staff_dao.get_by_id(int(tid)) if tid.isascii() and tid.isdigit() else None
            if tech is None or tech["role"] != "Technician":
                errors["technician_id"] = "Choose a technician from the list."
            else:
                assign_to = tech["staff_id"]
        elif job["assigned_technician_id"] is None:
            errors["technician_id"] = "Assign a technician before diagnosing starts."
    if errors:
        raise ValidationError(errors)

    stamp = clock.now().isoformat(sep=" ")
    with transaction():
        # Someone else may have moved the job since it was read above.
        if job_card_dao.get_by_id(job_id)["status"] != from_status:
            raise ValidationError({"to_status": "Another staff member has just changed this "
                                                "job. Check its status and try again."})
        if assign_to:
            job_card_dao.assign_technician(job_id, assign_to)
        job_card_dao.update_status(job_id, to_status, stamp if to_status == "Closed" else None)
        status_log_dao.insert(job_id, from_status, to_status, changed_by, stamp,
                              note or TRANSITIONS[(from_status, to_status)])
    return job_card_dao.get_by_id(job_id)


def history(job_id):
    """Return the status history of a job, oldest first."""
    return status_log_dao.list_for_job(job_id)
