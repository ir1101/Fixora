"""Data access for the JobCard table."""
from .db import get_db

# One query shape for every job list, joining the customer, device and staff names.
_JOB_SELECT = """
    SELECT j.*, d.device_type, d.brand, d.model, d.serial_or_imei,
           c.customer_id, c.name AS customer_name, c.phone, c.email,
           r.name AS received_by_name, t.name AS technician_name
    FROM JobCard j
    JOIN Device d ON d.device_id = j.device_id
    JOIN Customer c ON c.customer_id = d.customer_id
    JOIN Staff r ON r.staff_id = j.received_by
    LEFT JOIN Staff t ON t.staff_id = j.assigned_technician_id
"""


def next_sequence(year):
    """Return the next job sequence number for the given year."""
    row = get_db().execute(
        "SELECT MAX(CAST(substr(job_number, 9) AS INTEGER)) FROM JobCard WHERE job_number LIKE ?",
        (f"RS-{year}-%",),
    ).fetchone()
    return (row[0] or 0) + 1


def insert(job_number, device_id, received_by, assigned_technician_id, fault_description,
           condition_notes, promised_date, status, created_at):
    """Insert a job card and return its job_id."""
    cur = get_db().execute(
        "INSERT INTO JobCard (job_number, device_id, received_by, assigned_technician_id,"
        " fault_description, condition_notes, promised_date, status, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (job_number, device_id, received_by, assigned_technician_id, fault_description,
         condition_notes, promised_date, status, created_at),
    )
    return cur.lastrowid


def get_by_id(job_id):
    """Return one job with its customer, device and staff details, or None."""
    return get_db().execute(_JOB_SELECT + " WHERE j.job_id = ?", (job_id,)).fetchone()


def get_by_job_number(job_number):
    """Return one job by its printed job number, or None."""
    return get_db().execute(_JOB_SELECT + " WHERE j.job_number = ?", (job_number,)).fetchone()


def update_status(job_id, status, closed_at=None):
    """Set a job's status, and closed_at when it is given."""
    get_db().execute(
        "UPDATE JobCard SET status = ?, closed_at = COALESCE(?, closed_at) WHERE job_id = ?",
        (status, closed_at, job_id),
    )


def assign_technician(job_id, staff_id):
    """Set the technician assigned to a job."""
    get_db().execute(
        "UPDATE JobCard SET assigned_technician_id = ? WHERE job_id = ?", (staff_id, job_id)
    )


def search(job_number=None, phone=None, status=None, technician_id=None, include_closed=True,
           promised_before=None, promised_on=None, open_statuses=None, limit=200):
    """Return jobs matching every filter given, soonest promised date first.

    promised_before and promised_on, with open_statuses, pick out late jobs and jobs due today.
    """
    where, params = [], []
    if job_number:
        where.append("j.job_number = ?")
        params.append(job_number)
    if phone:
        where.append("c.phone LIKE ?")
        params.append(f"%{phone}%")
    if status:
        where.append("j.status = ?")
        params.append(status)
    if technician_id:
        where.append("j.assigned_technician_id = ?")
        params.append(technician_id)
    if promised_before:
        where.append("j.promised_date < ?")
        params.append(promised_before)
    if promised_on:
        where.append("j.promised_date = ?")
        params.append(promised_on)
    if open_statuses:
        where.append("j.status IN (%s)" % ", ".join("?" * len(open_statuses)))
        params.extend(open_statuses)
    if not include_closed:
        where.append("j.status != 'Closed'")
    sql = _JOB_SELECT
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY j.promised_date, j.job_number LIMIT ?"
    params.append(limit)
    return get_db().execute(sql, params).fetchall()


def count_due(open_statuses, promised_before=None, promised_on=None):
    """Count open jobs promised before a date (late) or on a date (due today)."""
    sql = ("SELECT COUNT(*) FROM JobCard WHERE status IN (%s)" % ", ".join("?" * len(open_statuses)))
    params = list(open_statuses)
    if promised_before:
        sql += " AND promised_date < ?"
        params.append(promised_before)
    if promised_on:
        sql += " AND promised_date = ?"
        params.append(promised_on)
    return get_db().execute(sql, params).fetchone()[0]


def open_job_counts(closed_statuses):
    """Return {technician staff_id: number of open jobs assigned to them}."""
    rows = get_db().execute(
        "SELECT assigned_technician_id, COUNT(*) FROM JobCard"
        " WHERE assigned_technician_id IS NOT NULL AND status NOT IN (%s)"
        " GROUP BY assigned_technician_id" % ", ".join("?" * len(closed_statuses)),
        list(closed_statuses),
    ).fetchall()
    return {r[0]: r[1] for r in rows}


def count_by_status():
    """Return {status: number of jobs in that status}, for the job board's filter stickers."""
    rows = get_db().execute("SELECT status, COUNT(*) FROM JobCard GROUP BY status").fetchall()
    return {r[0]: r[1] for r in rows}


def find(number_part=None, phone_part=None, limit=8):
    """Return jobs whose job number or customer phone contains the text given (job finder).

    Open jobs come first, soonest promised date first; closed jobs come last.
    """
    where, params = [], []
    if number_part:
        where.append("j.job_number LIKE ?")
        params.append(f"%{number_part}%")
    if phone_part:
        where.append("c.phone LIKE ?")
        params.append(f"%{phone_part}%")
    if not where:
        return []
    sql = (_JOB_SELECT + " WHERE " + " OR ".join(where)
           + " ORDER BY j.status = 'Closed', j.promised_date, j.job_number LIMIT ?")
    params.append(limit)
    return get_db().execute(sql, params).fetchall()
