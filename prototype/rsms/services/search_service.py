"""Search jobs (FR6, BR8) by job number, phone number, status or technician; late jobs."""
import re

from ..data_access import job_card_dao
from . import clock
from .errors import ValidationError
from .job_service import find_technician, normalise_phone
from .status_service import STATUSES

JOB_NUMBER_RE = re.compile(r"^RS-\d{4}-\d{4}$")
SEARCH_LIMIT = 200   # most rows the job board shows at once

# A job is late when its promised date has passed and it is still being worked on (data
# dictionary, JobCard). These statuses mean the shop's part is done.
DONE = ("Ready for pickup", "Returned unrepaired", "Closed")
OPEN = tuple(s for s in STATUSES if s not in DONE)
WHEN = ("", "late", "today")
FIND_LIMIT = 8       # most jobs the job finder lists
FIND_MIN = 3         # characters to type before the job finder searches


def mark(job, today):
    """Return the job as a dict with `is_late` and `due_today` worked out (BR8, P7)."""
    row = dict(job)
    working = row["status"] in OPEN
    row["is_late"] = working and row["promised_date"] < today
    row["due_today"] = working and row["promised_date"] == today
    return row


def search_jobs(query="", status="", include_closed=False, technician_id="", when=""):
    """Return jobs that match every filter, earliest promised date first, with late marks.

    The query is read as a job number when it looks like RS-2026-0001 (any letter case),
    otherwise as all or part of a phone number of at least 4 digits. Closed jobs are hidden
    unless asked for, or searched by job number or by the Closed status. `when` is "late" for
    open jobs past their promised date, or "today" for open jobs due today.
    """
    query = (query or "").strip()
    status = (status or "").strip()
    technician_id = str(technician_id or "").strip()
    when = (when or "").strip()
    errors = {}
    job_number = phone = tech = None
    if query:
        if JOB_NUMBER_RE.match(query.upper()):
            job_number = query.upper()
        else:
            digits = normalise_phone(query)
            if not digits.isdigit() or len(digits) < 4:
                errors["q"] = ("Search by a job number such as RS-2026-0001, "
                               "or at least 4 digits of a phone number.")
            else:
                phone = digits
    if status and status not in STATUSES:
        errors["status"] = "Choose a valid status."
    if technician_id:
        tech = find_technician(technician_id)
        if tech is None:
            errors["technician_id"] = "Choose a technician from the list."
    if when not in WHEN:
        errors["when"] = "Choose Late or Due today."
    if errors:
        raise ValidationError(errors)
    today = clock.today().isoformat()
    show_closed = include_closed or bool(job_number) or status == "Closed"
    rows = job_card_dao.search(
        job_number=job_number, phone=phone, status=status or None,
        technician_id=tech["staff_id"] if tech else None, include_closed=show_closed,
        promised_before=today if when == "late" else None,
        promised_on=today if when == "today" else None,
        open_statuses=OPEN if when else None, limit=SEARCH_LIMIT)
    return [mark(r, today) for r in rows]


def due_counts():
    """Return the numbers of late jobs and of jobs due today, for the board's buttons."""
    today = clock.today().isoformat()
    return {"late": job_card_dao.count_due(OPEN, promised_before=today),
            "today": job_card_dao.count_due(OPEN, promised_on=today)}


def status_counts():
    """Return the number of jobs in each status, every status listed, for the board's stickers.

    "All open" counts every job that is not Closed, the same jobs the board shows by default.
    """
    found = job_card_dao.count_by_status()
    counts = {s: found.get(s, 0) for s in STATUSES}
    counts["All open"] = sum(n for s, n in counts.items() if s != "Closed")
    return counts


def quick_find(text):
    """Return up to FIND_LIMIT jobs for the job finder, which searches as staff type (FR6).

    The text is matched against any part of a job number (RS-2026-0007, 2026-00, 0007) and any
    part of a customer's phone number, so a few characters are enough. Closed jobs are included,
    after the open ones, so the front desk can find a returning customer's last job. Text shorter
    than FIND_MIN characters, or with no digits, finds nothing.
    """
    text = (text or "").strip().upper()
    if len(text) < FIND_MIN or not re.search(r"\d", text):
        return []
    number_part = text if re.fullmatch(r"[A-Z0-9-]+", text) else None
    digits = re.sub(r"\D", "", normalise_phone(text))
    phone_part = digits if len(digits) >= FIND_MIN else None
    today = clock.today().isoformat()
    rows = job_card_dao.find(number_part=number_part, phone_part=phone_part, limit=FIND_LIMIT)
    return [mark(r, today) for r in rows]
