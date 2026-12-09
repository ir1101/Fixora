"""Staff look-ups for the prototype's "working as" picker, which stands in for login (FR1)."""
from ..data_access import staff_dao


def get_staff(staff_id):
    """Return the active staff member with this id, or None."""
    if staff_id is None:
        return None
    try:
        return staff_dao.get_by_id(int(staff_id))
    except (TypeError, ValueError):
        return None


def list_staff():
    """Return every active staff member."""
    return staff_dao.list_active()


def list_technicians():
    """Return every active technician."""
    return staff_dao.list_active(role="Technician")
