"""Data access for the Customer table."""
from .db import get_db


def get_by_phone(phone):
    """Return the current (not erased) customer with this phone number, or None."""
    return get_db().execute(
        "SELECT * FROM Customer WHERE phone = ? AND erased_at IS NULL", (phone,)
    ).fetchone()


def insert(name, phone, email, created_at):
    """Insert a customer and return its customer_id."""
    cur = get_db().execute(
        "INSERT INTO Customer (name, phone, email, created_at) VALUES (?, ?, ?, ?)",
        (name, phone, email, created_at),
    )
    return cur.lastrowid


def set_email_if_blank(customer_id, email):
    """Store an email for a customer who has none yet."""
    get_db().execute(
        "UPDATE Customer SET email = ? WHERE customer_id = ? AND email IS NULL",
        (email, customer_id),
    )


def count_jobs(customer_id):
    """Return how many jobs the customer has had."""
    return get_db().execute(
        "SELECT COUNT(*) FROM JobCard j JOIN Device d ON d.device_id = j.device_id"
        " WHERE d.customer_id = ?", (customer_id,)
    ).fetchone()[0]
