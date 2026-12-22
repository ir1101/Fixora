"""Data access for the Quote and QuoteItem tables."""
from .db import get_db


def insert(job_id, prepared_by, labour_charge, gst_rate, valid_until, created_at):
    """Insert a Draft quote and return its quote_id."""
    cur = get_db().execute(
        "INSERT INTO Quote (job_id, prepared_by, labour_charge, gst_rate, valid_until, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (job_id, prepared_by, labour_charge, gst_rate, valid_until, created_at),
    )
    return cur.lastrowid


def update_draft(quote_id, prepared_by, labour_charge, gst_rate, valid_until):
    """Change a Draft quote's labour charge, rate and valid-until date."""
    get_db().execute(
        "UPDATE Quote SET prepared_by = ?, labour_charge = ?, gst_rate = ?, valid_until = ?"
        " WHERE quote_id = ? AND quote_status = 'Draft'",
        (prepared_by, labour_charge, gst_rate, valid_until, quote_id),
    )


def insert_item(quote_id, part_id, quantity, unit_price):
    """Add a part line to a quote and return its quote_item_id."""
    cur = get_db().execute(
        "INSERT INTO QuoteItem (quote_id, part_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
        (quote_id, part_id, quantity, unit_price),
    )
    return cur.lastrowid


def clear_draft_items(quote_id):
    """Remove the lines of a Draft quote before its new lines are saved."""
    get_db().execute(
        "DELETE FROM QuoteItem WHERE quote_id = ?"
        " AND quote_id IN (SELECT quote_id FROM Quote WHERE quote_status = 'Draft')",
        (quote_id,),
    )


def set_status(quote_id, quote_status, stamp):
    """Move a quote to Sent, Approved, Rejected or Replaced, stamping the time it happened."""
    db = get_db()
    if quote_status == "Sent":
        db.execute("UPDATE Quote SET quote_status = 'Sent', sent_at = ? WHERE quote_id = ?",
                   (stamp, quote_id))
    elif quote_status in ("Approved", "Rejected"):
        db.execute("UPDATE Quote SET quote_status = ?, decided_at = ? WHERE quote_id = ?",
                   (quote_status, stamp, quote_id))
    else:
        db.execute("UPDATE Quote SET quote_status = ? WHERE quote_id = ?",
                   (quote_status, quote_id))


def set_valid_until(quote_id, valid_until):
    """Set the date the quote is valid until."""
    get_db().execute("UPDATE Quote SET valid_until = ? WHERE quote_id = ?",
                     (valid_until, quote_id))


def set_reserved(quote_item_id, is_reserved):
    """Mark a quote line as reserved (1) or to order (0)."""
    get_db().execute("UPDATE QuoteItem SET is_reserved = ? WHERE quote_item_id = ?",
                     (1 if is_reserved else 0, quote_item_id))


def get_by_id(quote_id):
    """Return one quote with the name of the staff member who prepared it, or None."""
    return get_db().execute(
        "SELECT q.*, s.name AS prepared_by_name FROM Quote q"
        " JOIN Staff s ON s.staff_id = q.prepared_by WHERE q.quote_id = ?",
        (quote_id,),
    ).fetchone()


def get_live_for_job(job_id):
    """Return the job's quote that has not been replaced, or None (one at most per job)."""
    return get_db().execute(
        "SELECT q.*, s.name AS prepared_by_name FROM Quote q"
        " JOIN Staff s ON s.staff_id = q.prepared_by"
        " WHERE q.job_id = ? AND q.quote_status <> 'Replaced'",
        (job_id,),
    ).fetchone()


def count_replaced(job_id):
    """Return how many earlier quotes of the job were replaced by a revised one."""
    return get_db().execute(
        "SELECT COUNT(*) FROM Quote WHERE job_id = ? AND quote_status = 'Replaced'", (job_id,)
    ).fetchone()[0]


def list_items(quote_id):
    """Return a quote's part lines with the part's name, HSN code and free stock."""
    return get_db().execute(
        "SELECT i.*, p.part_name, p.hsn_code,"
        " p.stock_quantity - p.reserved_quantity AS free_quantity"
        " FROM QuoteItem i JOIN Part p ON p.part_id = i.part_id"
        " WHERE i.quote_id = ? ORDER BY i.quote_item_id",
        (quote_id,),
    ).fetchall()


def waiting_items_for_part(part_id):
    """Return unreserved lines for this part on approved quotes of jobs in Awaiting parts,
    oldest job first (BR11: a delivery goes to the oldest waiting job)."""
    return get_db().execute(
        "SELECT i.*, j.job_id, j.job_number FROM QuoteItem i"
        " JOIN Quote q ON q.quote_id = i.quote_id"
        " JOIN JobCard j ON j.job_id = q.job_id"
        " WHERE i.part_id = ? AND i.is_reserved = 0 AND q.quote_status = 'Approved'"
        " AND j.status = 'Awaiting parts'"
        " ORDER BY j.created_at, j.job_id",
        (part_id,),
    ).fetchall()


def waited_for_parts():
    """Return each part that jobs in Awaiting parts still wait for, with the quantity needed."""
    return get_db().execute(
        "SELECT i.part_id, SUM(i.quantity) AS quantity_waited,"
        " GROUP_CONCAT(j.job_number, ', ') AS job_numbers"
        " FROM QuoteItem i JOIN Quote q ON q.quote_id = i.quote_id"
        " JOIN JobCard j ON j.job_id = q.job_id"
        " WHERE i.is_reserved = 0 AND q.quote_status = 'Approved'"
        " AND j.status = 'Awaiting parts'"
        " GROUP BY i.part_id"
    ).fetchall()
