"""Data access for the Supplier table."""
from .db import get_db


def insert(supplier_name, phone, email):
    """Insert a supplier and return its supplier_id."""
    cur = get_db().execute(
        "INSERT INTO Supplier (supplier_name, phone, email) VALUES (?, ?, ?)",
        (supplier_name, phone, email),
    )
    return cur.lastrowid


def update(supplier_id, supplier_name, phone, email):
    """Change a supplier's details."""
    get_db().execute(
        "UPDATE Supplier SET supplier_name = ?, phone = ?, email = ? WHERE supplier_id = ?",
        (supplier_name, phone, email, supplier_id),
    )


def get_by_id(supplier_id):
    """Return one supplier, or None."""
    return get_db().execute(
        "SELECT * FROM Supplier WHERE supplier_id = ?", (supplier_id,)
    ).fetchone()


def list_all():
    """Return every supplier by name, with how many parts each supplies."""
    return get_db().execute(
        "SELECT s.*, COUNT(p.part_id) AS part_count FROM Supplier s"
        " LEFT JOIN Part p ON p.supplier_id = s.supplier_id"
        " GROUP BY s.supplier_id ORDER BY s.supplier_name COLLATE NOCASE"
    ).fetchall()
