"""Choose which staff member is using the system (prototype stand-in for login, FR1)."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..services import staff_service

bp = Blueprint("staff", __name__)


def _safe_next(target):
    """Only allow redirects to pages on this site."""
    # Browsers read a backslash as a slash, so "/\\example.com" would leave the site.
    if (target and target.startswith("/") and not target.startswith("//")
            and "\\" not in target and target.isprintable()):
        return target
    return url_for("jobs.board")


@bp.route("/staff", methods=("GET", "POST"))
def choose():
    """Show the staff picker, or remember the chosen staff member."""
    next_url = _safe_next(request.values.get("next"))
    if request.method == "POST":
        staff = staff_service.get_staff(request.form.get("staff_id"))
        if staff is None:
            flash("Choose your name from the list.", "error")
        else:
            session["staff_id"] = staff["staff_id"]
            return redirect(next_url)
    return render_template("choose_staff.html", staff=staff_service.list_staff(), next_url=next_url)


@bp.route("/staff/switch")
def switch():
    """Forget the current staff member."""
    session.pop("staff_id", None)
    return redirect(url_for("staff.choose"))
