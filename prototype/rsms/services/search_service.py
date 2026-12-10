"""Search jobs (FR6) by job number, phone number or status."""
import re

from ..data_access import job_card_dao
from .errors import ValidationError
from .job_service import normalise_phone
from .status_service import STATUSES

JOB_NUMBER_RE = re.compile(r"^RS-\d{4}-\d{4}$")
SEARCH_LIMIT = 200   # most rows the job board shows at once


def search_jobs(query="", status="", include_closed=False):
    """Return jobs that match the query and status.

    The query is read as a job number when it looks like RS-2026-0001, otherwise as all or
    part of a phone number. Closed jobs are hidden unless asked for or searched by status.
    """
    query = (query or "").strip()
    status = (status or "").strip()
    errors = {}
    job_number = phone = None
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
    if errors:
        raise ValidationError(errors)
    show_closed = include_closed or bool(job_number) or status == "Closed"
    return job_card_dao.search(job_number=job_number, phone=phone, status=status or None,
                               include_closed=show_closed, limit=SEARCH_LIMIT)
