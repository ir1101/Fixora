"""Routes layer: handles requests and pages. Calls the service layer only."""
from functools import wraps

from flask import g, redirect, request, session, url_for

from ..services import staff_service


def staff_required(view):
    """Send the user to the staff picker until they say who they are."""
    @wraps(view)
    def wrapped(**kwargs):
        staff = staff_service.get_staff(session.get("staff_id"))
        if staff is None:
            session.pop("staff_id", None)
            return redirect(url_for("staff.choose", next=request.full_path))
        g.staff = staff
        return view(**kwargs)
    return wrapped
