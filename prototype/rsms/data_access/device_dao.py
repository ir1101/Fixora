"""Data access for the Device table."""
from .db import get_db


def insert(customer_id, device_type, brand, model, serial_or_imei, condition_notes):
    """Insert a device and return its device_id."""
    cur = get_db().execute(
        "INSERT INTO Device (customer_id, device_type, brand, model, serial_or_imei,"
        " condition_notes)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (customer_id, device_type, brand, model, serial_or_imei, condition_notes),
    )
    return cur.lastrowid
