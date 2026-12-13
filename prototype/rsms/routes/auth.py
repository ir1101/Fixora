"""Log in, log out and change your own password (FR1, UC1)."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from . import current_staff, login_required, start_session
from ..services import auth_service
from ..services.errors import ValidationError

bp = Blueprint("auth", __name__)


def safe_next(target):
    """Only allow redirects to pages on this site."""
    # Browsers read a backslash as a slash, so "/\\example.com" would leave the site.
    if (target and target.startswith("/") and not target.startswith("//")
            and "\\" not in target and target.isprintable()):
        return target
    return url_for("jobs.board")


@bp.route("/login", methods=("GET", "POST"))
def login():
    """Log in with a username and password (AC1.1 to AC1.3)."""
    next_url = safe_next(request.values.get("next"))
    if current_staff() is not None and request.method == "GET":
        return redirect(next_url)
    error, username = None, ""
    if request.method == "POST":
        username = request.form.get("username", "")
        try:
            staff = auth_service.authenticate(username, request.form.get("password", ""))
        except ValidationError as exc:
            error = exc.errors["login"]
        else:
            start_session(staff)
            return redirect(next_url)
    return render_template("login.html", error=error, username=username, next_url=next_url), \
        (401 if error else 200)


@bp.route("/logout", methods=("POST",))
def logout():
    """End the session (AC1.4)."""
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("auth.login"))


@bp.route("/account/password", methods=("GET", "POST"))
@login_required()
def change_password():
    """Change your own password."""
    errors = {}
    if request.method == "POST":
        try:
            auth_service.change_own_password(
                g.staff["staff_id"], request.form.get("current", ""),
                request.form.get("new", ""), request.form.get("confirm", ""))
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash("Your password has been changed.", "success")
            return redirect(url_for("jobs.board"))
    return render_template("password.html", errors=errors), (400 if errors else 200)
