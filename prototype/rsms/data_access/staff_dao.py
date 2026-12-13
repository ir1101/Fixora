"""Data access for the Staff table."""
from .db import get_db


def get_by_id(staff_id):
    """Return one active staff member, or None."""
    return get_db().execute(
        "SELECT * FROM Staff WHERE staff_id = ? AND is_active = 1", (staff_id,)
    ).fetchone()


def get_any(staff_id):
    """Return one staff member, active or not, or None."""
    return get_db().execute("SELECT * FROM Staff WHERE staff_id = ?", (staff_id,)).fetchone()


def get_by_username(username):
    """Return the staff member with this username, active or not, or None."""
    return get_db().execute(
        "SELECT * FROM Staff WHERE username = ? COLLATE NOCASE", (username,)
    ).fetchone()


def list_active(role=None):
    """Return active staff, optionally only those with the given role."""
    if role:
        return get_db().execute(
            "SELECT * FROM Staff WHERE is_active = 1 AND role = ? ORDER BY name", (role,)
        ).fetchall()
    return get_db().execute(
        "SELECT * FROM Staff WHERE is_active = 1 ORDER BY role, name"
    ).fetchall()


def list_all():
    """Return every staff member, active ones first."""
    return get_db().execute(
        "SELECT * FROM Staff ORDER BY is_active DESC, role, name"
    ).fetchall()


def count_active(role):
    """Return the number of active staff with this role."""
    return get_db().execute(
        "SELECT COUNT(*) FROM Staff WHERE is_active = 1 AND role = ?", (role,)
    ).fetchone()[0]


def insert(name, username, password_hash, role, skills):
    """Insert a staff member and return the staff_id."""
    cur = get_db().execute(
        "INSERT INTO Staff (name, username, password_hash, role, skills) VALUES (?, ?, ?, ?, ?)",
        (name, username, password_hash, role, skills),
    )
    return cur.lastrowid


def update(staff_id, name, role, skills, is_active):
    """Change a staff member's details."""
    get_db().execute(
        "UPDATE Staff SET name = ?, role = ?, skills = ?, is_active = ? WHERE staff_id = ?",
        (name, role, skills, 1 if is_active else 0, staff_id),
    )


def set_password_hash(staff_id, password_hash):
    """Store a new password hash."""
    get_db().execute(
        "UPDATE Staff SET password_hash = ? WHERE staff_id = ?", (password_hash, staff_id)
    )
