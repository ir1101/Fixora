"""Data access for the StatusLog table."""
from .db import get_db


def insert(job_id, from_status, to_status, changed_by, changed_at, note):
    """Insert one status change record and return its status_log_id."""
    cur = get_db().execute(
        "INSERT INTO StatusLog (job_id, from_status, to_status, changed_by, changed_at, note)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (job_id, from_status, to_status, changed_by, changed_at, note),
    )
    return cur.lastrowid


def latest_id(job_id):
    """Return the status_log_id of the job's latest status change, or None."""
    return get_db().execute(
        "SELECT MAX(status_log_id) FROM StatusLog WHERE job_id = ?", (job_id,)
    ).fetchone()[0]


def list_for_job(job_id):
    """Return a job's status history, oldest first, with the staff name."""
    return get_db().execute(
        "SELECT l.*, s.name AS changed_by_name FROM StatusLog l"
        " JOIN Staff s ON s.staff_id = l.changed_by"
        " WHERE l.job_id = ? ORDER BY l.changed_at, l.status_log_id",
        (job_id,),
    ).fetchall()

