"""Data access for the JobCard table."""
from .db import get_db

# One query shape for every job list, joining the customer, device and staff names.
_JOB_SELECT = """
    SELECT j.*, d.device_type, d.brand, d.model, d.serial_or_imei, d.condition_notes,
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
           promised_date, status, created_at):
    """Insert a job card and return its job_id."""
    cur = get_db().execute(
        "INSERT INTO JobCard (job_number, device_id, received_by, assigned_technician_id,"
        " fault_description, promised_date, status, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (job_number, device_id, received_by, assigned_technician_id, fault_description,
         promised_date, status, created_at),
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


def search(job_number=None, phone=None, status=None, include_closed=True, limit=200):
    """Return jobs matching every filter given, soonest promised date first."""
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
    if not include_closed:
        where.append("j.status != 'Closed'")
    sql = _JOB_SELECT
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY j.promised_date, j.job_number LIMIT ?"
    params.append(limit)
    return get_db().execute(sql, params).fetchall()
