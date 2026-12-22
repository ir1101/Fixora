"""Routes layer: handles requests and pages. Calls the service layer only (NFR7).

Every page needs a logged-in user whose role may use it (FR1, BR3, NFR4). Every form that
changes data carries a token against cross-site request forgery (NFR4, ACN4.3), and a session
ends after the shop's session length, 12 hours by default (ACN4.4).
"""
import hmac
import secrets
from datetime import datetime
from functools import wraps

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from ..services import auth_service, clock, money, settings, staff_service


def csrf_token():
    """Return this session's form token, making one if needed."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def check_csrf():
    """Refuse a POST whose form token is missing or wrong."""
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        expected = session.get("csrf_token", "")
        if not expected or not hmac.compare_digest(sent, expected):
            abort(400, "This form has expired. Go back, reload the page and try again.")


def start_session(staff):
    """Log a staff member in, with a fresh session (FR1)."""
    session.clear()
    session["staff_id"] = staff["staff_id"]
    session["login_at"] = clock.now().isoformat()
    session.permanent = True
    csrf_token()


def current_staff():
    """Return the logged-in staff member, or None if there is none or the session expired."""
    staff = staff_service.get_staff(session.get("staff_id"))
    if staff is None:
        return None
    try:
        login_at = datetime.fromisoformat(session.get("login_at", ""))
    except ValueError:
        return None
    if auth_service.session_expired(login_at, settings.get_settings()["session_hours"]):
        return None
    return staff


def login_required(permission="view_jobs"):
    """Let the view run only for a logged-in user whose role has `permission` (BR3)."""
    def decorator(view):
        @wraps(view)
        def wrapped(**kwargs):
            staff = current_staff()
            if staff is None:
                expired = "staff_id" in session
                session.clear()
                if expired:
                    flash("Your session has ended. Please log in again.", "warning")
                return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
            g.staff = staff
            if not auth_service.may(staff, permission):
                abort(403)
            return view(**kwargs)
        return wrapped
    return decorator


def init_app(app):
    """Register the form token check, the template helpers and the error pages."""
    app.before_request(check_csrf)

    @app.context_processor
    def helpers():
        return {"csrf_token": csrf_token, "may": auth_service.may}

    # Amounts are whole paise in the services; pages show them in rupees (BR13).
    app.add_template_filter(money.rupees, "rupees")
    app.add_template_filter(money.rate_text, "rate")
    app.add_template_filter(money.half_rate_text, "half_rate")

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, message=error.description), 400

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403,
                               message="Your role does not allow this page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="Page not found."), 404
