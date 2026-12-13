"""Data access for the Device table."""
from .db import get_db


def insert(customer_id, device_type, brand, model, serial_or_imei):
    """Insert a device and return its device_id."""
    cur = get_db().execute(
        "INSERT INTO Device (customer_id, device_type, brand, model, serial_or_imei)"
        " VALUES (?, ?, ?, ?, ?)",
        (customer_id, device_type, brand, model, serial_or_imei),
    )
    return cur.lastrowid


def get_by_id(device_id):
    """Return one device, or None."""
    return get_db().execute("SELECT * FROM Device WHERE device_id = ?", (device_id,)).fetchone()


def list_for_customer(customer_id):
    """Return a customer's devices, most recently repaired first, with their job count."""
    return get_db().execute(
        "SELECT d.*, COUNT(j.job_id) AS job_count, MAX(j.created_at) AS last_job_at"
        " FROM Device d LEFT JOIN JobCard j ON j.device_id = d.device_id"
        " WHERE d.customer_id = ?"
        " GROUP BY d.device_id ORDER BY last_job_at DESC, d.device_id DESC",
        (customer_id,),
    ).fetchall()
