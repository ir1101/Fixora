"""Data access for the Customer table."""
from .db import get_db


def get_by_phone(phone):
    """Return the customer with this phone number, or None."""
    return get_db().execute("SELECT * FROM Customer WHERE phone = ?", (phone,)).fetchone()


def insert(name, phone, email, created_at):
    """Insert a customer and return its customer_id."""
    cur = get_db().execute(
        "INSERT INTO Customer (name, phone, email, created_at) VALUES (?, ?, ?, ?)",
        (name, phone, email, created_at),
    )
    return cur.lastrowid
