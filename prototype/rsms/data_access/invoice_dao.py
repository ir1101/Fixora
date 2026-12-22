"""Data access for the Invoice, InvoiceItem and Payment tables (FR11).

An issued bill is only ever inserted and read: triggers in schema.sql refuse any change or
deletion (BR16).
"""
from .db import get_db


def next_sequence(prefix):
    """Return the next invoice sequence for a financial year prefix such as INV-2627-."""
    row = get_db().execute(
        "SELECT MAX(CAST(substr(invoice_number, ?) AS INTEGER)) FROM Invoice"
        " WHERE invoice_number LIKE ?",
        (len(prefix) + 1, prefix + "%"),
    ).fetchone()
    return (row[0] or 0) + 1


def insert(invoice_number, job_id, issued_by, issued_at, recipient_name, recipient_address,
           recipient_gstin):
    """Insert an issued bill and return its invoice_id."""
    cur = get_db().execute(
        "INSERT INTO Invoice (invoice_number, job_id, issued_by, issued_at, recipient_name,"
        " recipient_address, recipient_gstin) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (invoice_number, job_id, issued_by, issued_at, recipient_name, recipient_address,
         recipient_gstin),
    )
    return cur.lastrowid


def insert_item(invoice_id, line_type, part_id, description, hsn_or_sac, quantity, unit_price,
                gst_rate):
    """Add a line to a bill."""
    get_db().execute(
        "INSERT INTO InvoiceItem (invoice_id, line_type, part_id, description, hsn_or_sac,"
        " quantity, unit_price, gst_rate) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (invoice_id, line_type, part_id, description, hsn_or_sac, quantity, unit_price, gst_rate),
    )


def insert_payment(invoice_id, amount, payment_mode, received_by, paid_at):
    """Record one payment against a bill."""
    get_db().execute(
        "INSERT INTO Payment (invoice_id, amount, payment_mode, received_by, paid_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (invoice_id, amount, payment_mode, received_by, paid_at),
    )


def get_for_job(job_id):
    """Return the job's bill with the issuer's name, or None."""
    return get_db().execute(
        "SELECT i.*, s.name AS issued_by_name FROM Invoice i"
        " JOIN Staff s ON s.staff_id = i.issued_by WHERE i.job_id = ?",
        (job_id,),
    ).fetchone()


def list_items(invoice_id):
    """Return a bill's lines in the order they were added."""
    return get_db().execute(
        "SELECT * FROM InvoiceItem WHERE invoice_id = ? ORDER BY invoice_item_id", (invoice_id,)
    ).fetchall()


def list_payments(invoice_id):
    """Return a bill's payments in the order they were recorded."""
    return get_db().execute(
        "SELECT * FROM Payment WHERE invoice_id = ? ORDER BY payment_id", (invoice_id,)
    ).fetchall()
