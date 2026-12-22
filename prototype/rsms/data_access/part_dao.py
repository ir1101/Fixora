"""Data access for the Part table. Free stock is stock_quantity minus reserved_quantity."""
from .db import get_db

_PART_SELECT = """
    SELECT p.*, s.supplier_name, p.stock_quantity - p.reserved_quantity AS free_quantity,
           (p.stock_quantity - p.reserved_quantity <= p.reorder_level) AS is_low
    FROM Part p JOIN Supplier s ON s.supplier_id = p.supplier_id
"""


def insert(part_name, supplier_id, hsn_code, unit_price, stock_quantity, reorder_level):
    """Insert a part and return its part_id."""
    cur = get_db().execute(
        "INSERT INTO Part (part_name, supplier_id, hsn_code, unit_price, stock_quantity,"
        " reorder_level) VALUES (?, ?, ?, ?, ?, ?)",
        (part_name, supplier_id, hsn_code, unit_price, stock_quantity, reorder_level),
    )
    return cur.lastrowid


def update(part_id, part_name, supplier_id, hsn_code, unit_price, reorder_level,
           price_changed_at=None):
    """Change a part's details; price_changed_at is set only when the price changed."""
    get_db().execute(
        "UPDATE Part SET part_name = ?, supplier_id = ?, hsn_code = ?, unit_price = ?,"
        " reorder_level = ?, price_changed_at = COALESCE(?, price_changed_at)"
        " WHERE part_id = ?",
        (part_name, supplier_id, hsn_code, unit_price, reorder_level, price_changed_at, part_id),
    )


def get_by_id(part_id):
    """Return one part with its supplier name and free stock, or None."""
    return get_db().execute(_PART_SELECT + " WHERE p.part_id = ?", (part_id,)).fetchone()


def list_all():
    """Return every part: low parts first (AC8.2), then by name."""
    return get_db().execute(
        _PART_SELECT + " ORDER BY is_low DESC, p.part_name COLLATE NOCASE"
    ).fetchall()


def list_low():
    """Return the parts whose free stock is at or below their reorder level."""
    return get_db().execute(
        _PART_SELECT + " WHERE p.stock_quantity - p.reserved_quantity <= p.reorder_level"
        " ORDER BY p.part_name COLLATE NOCASE"
    ).fetchall()


def add_stock(part_id, quantity):
    """Add a delivery to a part's stock."""
    get_db().execute(
        "UPDATE Part SET stock_quantity = stock_quantity + ? WHERE part_id = ?",
        (quantity, part_id),
    )


def reserve(part_id, quantity):
    """Reserve `quantity` if that much stock is free. Returns True when it was reserved."""
    cur = get_db().execute(
        "UPDATE Part SET reserved_quantity = reserved_quantity + ?"
        " WHERE part_id = ? AND stock_quantity - reserved_quantity >= ?",
        (quantity, part_id, quantity),
    )
    return cur.rowcount == 1


def release(part_id, quantity):
    """Give back a reservation."""
    get_db().execute(
        "UPDATE Part SET reserved_quantity = reserved_quantity - ? WHERE part_id = ?",
        (quantity, part_id),
    )


def use(part_id, quantity):
    """Take reserved parts out of stock: stock and reserved both go down (BR11)."""
    get_db().execute(
        "UPDATE Part SET stock_quantity = stock_quantity - ?,"
        " reserved_quantity = reserved_quantity - ? WHERE part_id = ?",
        (quantity, quantity, part_id),
    )
