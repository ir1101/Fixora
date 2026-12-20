"""Data access for the PurchaseOrder and PurchaseOrderItem tables (reorder lists, FR10)."""
from .db import get_db


def insert(supplier_id, created_by, created_at):
    """Insert a Draft reorder list and return its purchase_order_id."""
    cur = get_db().execute(
        "INSERT INTO PurchaseOrder (supplier_id, created_by, created_at) VALUES (?, ?, ?)",
        (supplier_id, created_by, created_at),
    )
    return cur.lastrowid


def insert_item(purchase_order_id, part_id, quantity_ordered):
    """Add a line to a reorder list."""
    get_db().execute(
        "INSERT INTO PurchaseOrderItem (purchase_order_id, part_id, quantity_ordered)"
        " VALUES (?, ?, ?)",
        (purchase_order_id, part_id, quantity_ordered),
    )


def set_status(purchase_order_id, order_status):
    """Move a reorder list to Sent or Received."""
    get_db().execute(
        "UPDATE PurchaseOrder SET order_status = ? WHERE purchase_order_id = ?",
        (order_status, purchase_order_id),
    )


def add_received(purchase_order_item_id, quantity):
    """Record the quantity of a line that arrived."""
    get_db().execute(
        "UPDATE PurchaseOrderItem SET quantity_received = quantity_received + ?"
        " WHERE purchase_order_item_id = ?",
        (quantity, purchase_order_item_id),
    )


def get_by_id(purchase_order_id):
    """Return one reorder list with its supplier's details, or None."""
    return get_db().execute(
        "SELECT o.*, s.supplier_name, s.phone AS supplier_phone, s.email AS supplier_email,"
        " st.name AS created_by_name FROM PurchaseOrder o"
        " JOIN Supplier s ON s.supplier_id = o.supplier_id"
        " JOIN Staff st ON st.staff_id = o.created_by WHERE o.purchase_order_id = ?",
        (purchase_order_id,),
    ).fetchone()


def list_all():
    """Return every reorder list, open lists first, newest first, with its line count."""
    return get_db().execute(
        "SELECT o.*, s.supplier_name, COUNT(i.purchase_order_item_id) AS line_count"
        " FROM PurchaseOrder o JOIN Supplier s ON s.supplier_id = o.supplier_id"
        " LEFT JOIN PurchaseOrderItem i ON i.purchase_order_id = o.purchase_order_id"
        " GROUP BY o.purchase_order_id"
        " ORDER BY o.order_status = 'Received', o.created_at DESC, o.purchase_order_id DESC"
    ).fetchall()


def list_items(purchase_order_id):
    """Return a reorder list's lines with each part's name."""
    return get_db().execute(
        "SELECT i.*, p.part_name, p.hsn_code FROM PurchaseOrderItem i"
        " JOIN Part p ON p.part_id = i.part_id"
        " WHERE i.purchase_order_id = ? ORDER BY p.part_name COLLATE NOCASE",
        (purchase_order_id,),
    ).fetchall()


def open_part_ids():
    """Return the part_ids already on a Draft or Sent reorder list."""
    rows = get_db().execute(
        "SELECT DISTINCT i.part_id FROM PurchaseOrderItem i"
        " JOIN PurchaseOrder o ON o.purchase_order_id = i.purchase_order_id"
        " WHERE o.order_status <> 'Received'"
    ).fetchall()
    return {r[0] for r in rows}
