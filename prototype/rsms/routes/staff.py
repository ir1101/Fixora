"""Owner pages: staff accounts (FR1) and the shop's settings (BR10, BR17)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import login_required
from ..services import auth_service, settings, staff_service
from ..services.errors import NotFoundError, ValidationError

bp = Blueprint("staff", __name__)


@bp.route("/staff")
@login_required("manage_staff")
def staff_list():
    """Every staff account, active ones first."""
    return render_template("staff_list.html", staff=staff_service.list_all())


@bp.route("/staff/new", methods=("GET", "POST"))
@login_required("manage_staff")
def new_staff():
    """Add a staff account with a first password."""
    form, errors = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            staff = staff_service.create_staff(form)
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(f"Account {staff['username']} created for {staff['name']}.", "success")
            return redirect(url_for("staff.staff_list"))
    return render_template("staff_form.html", member=None, form=form, errors=errors,
                           roles=auth_service.ROLES), (400 if errors else 200)


@bp.route("/staff/<int:staff_id>", methods=("GET", "POST"))
@login_required("manage_staff")
def edit_staff(staff_id):
    """Change a staff member's details or whether they may log in; reset their password."""
    try:
        member = staff_service.get_any(staff_id)
    except NotFoundError:
        abort(404)
    form, errors = dict(member), {}
    form["is_active"] = "1" if member["is_active"] else ""
    if request.method == "POST":
        if request.form.get("action") != "password":
            form = request.form
        try:
            if request.form.get("action") == "password":
                auth_service.set_password(staff_id, request.form.get("password", ""))
                flash(f"Password reset for {member['name']}.", "success")
            else:
                staff_service.update_staff(staff_id, request.form, g.staff["staff_id"])
                flash(f"{request.form.get('name', '').strip() or member['name']} saved.", "success")
        except ValidationError as exc:
            errors = exc.errors
        else:
            return redirect(url_for("staff.staff_list"))
    return render_template("staff_form.html", member=member, form=form, errors=errors,
                           roles=auth_service.ROLES), (400 if errors else 200)


@bp.route("/settings", methods=("GET", "POST"))
@login_required("manage_settings")
def shop_settings():
    """The shop's name, address and phone number, the diagnosis charge, GSTIN and GST rate."""
    values = settings.get_settings()
    form, errors = {k: values[k] for k in (*settings.EDITABLE, "diagnosis_charge",
                                           *settings.TAX_SETTINGS)}, {}
    if request.method == "POST":
        form = request.form
        try:
            settings.save_shop_details(request.form)
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash("Settings saved.", "success")
            return redirect(url_for("staff.shop_settings"))
    return render_template("settings.html", form=form, errors=errors), (400 if errors else 200)
