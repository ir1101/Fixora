"""Data access for the Staff table."""
from .db import get_db


def get_by_id(staff_id):
    """Return one active staff member, or None."""
    return get_db().execute(
        "SELECT * FROM Staff WHERE staff_id = ? AND is_active = 1", (staff_id,)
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
