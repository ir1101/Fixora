"""Parts pages: the parts list, parts and suppliers, deliveries and reorder lists
(FR8, FR10; UC10, UC11)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import login_required
from ..services import money, parts_service
from ..services.errors import ForbiddenError, NotFoundError, ValidationError

bp = Blueprint("parts", __name__)


def _served_message(served):
    if not served:
        return ""
    return " Reserved for " + ", ".join(dict.fromkeys(served)) + " (oldest job first)."


@bp.route("/parts")
@login_required("view_parts")
def parts_list():
    """Every part with its stock, reserved and free quantities; low parts first (AC8.2)."""
    parts = parts_service.list_parts()
    return render_template("parts_list.html", parts=parts,
                           low_count=sum(1 for p in parts if p["is_low"]))


@bp.route("/parts/new", methods=("GET", "POST"))
@bp.route("/parts/<int:part_id>", methods=("GET", "POST"))
@login_required("manage_parts")
def edit_part(part_id=None):
    """Add or change a part (owner only, AC8.1, AC8.4)."""
    part = None
    if part_id is not None:
        try:
            part = parts_service.get_part(part_id)
        except NotFoundError:
            abort(404)
    form, errors = {}, {}
    if part is not None:
        form = {"part_name": part["part_name"], "supplier_id": str(part["supplier_id"]),
                "hsn_code": part["hsn_code"], "unit_price": str(money.to_rupees(part["unit_price"])),
                "reorder_level": str(part["reorder_level"])}
    if request.method == "POST":
        form = request.form
        try:
            saved = parts_service.save_part(request.form, g.staff, part_id)
        except ForbiddenError:
            abort(403)
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(f"{saved['part_name']} saved.", "success")
            return redirect(url_for("parts.parts_list"))
    suppliers = parts_service.list_suppliers()
    if not suppliers:
        flash("Add a supplier first: every part has one.", "info")
        return redirect(url_for("parts.edit_supplier"))
    return render_template("part_form.html", part=part, form=form, errors=errors,
                           suppliers=suppliers), (400 if errors else 200)


@bp.route("/parts/<int:part_id>/delivery", methods=("POST",))
@login_required("manage_parts")
def delivery(part_id):
    """Record a delivery: stock goes up and waiting jobs get their parts (UC10 3a, AC8.3)."""
    try:
        part = parts_service.get_part(part_id)
        served = parts_service.record_delivery(part_id, request.form.get("quantity"), g.staff)
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        flash(exc.errors.get("quantity", "Delivery not recorded."), "error")
        return redirect(url_for("parts.edit_part", part_id=part_id))
    flash(f"Delivery of {part['part_name']} recorded.{_served_message(served)}", "success")
    return redirect(url_for("parts.parts_list"))


@bp.route("/suppliers")
@login_required("manage_parts")
def suppliers():
    """Every supplier, with how many parts each supplies."""
    return render_template("suppliers.html", suppliers=parts_service.list_suppliers())


@bp.route("/suppliers/new", methods=("GET", "POST"))
@bp.route("/suppliers/<int:supplier_id>", methods=("GET", "POST"))
@login_required("manage_parts")
def edit_supplier(supplier_id=None):
    """Add or change a supplier (owner only)."""
    supplier, form, errors = None, {}, {}
    if supplier_id is not None:
        try:
            supplier = parts_service.get_supplier(supplier_id)
        except NotFoundError:
            abort(404)
        form = {k: supplier[k] or "" for k in ("supplier_name", "phone", "email")}
    if request.method == "POST":
        form = request.form
        try:
            saved = parts_service.save_supplier(request.form, g.staff, supplier_id)
        except ForbiddenError:
            abort(403)
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(f"{saved['supplier_name']} saved.", "success")
            return redirect(url_for("parts.suppliers"))
    return render_template("supplier_form.html", supplier=supplier, form=form,
                           errors=errors), (400 if errors else 200)


@bp.route("/reorders", methods=("GET", "POST"))
@login_required("manage_reorders")
def reorders():
    """Parts to reorder, grouped by supplier, and the saved reorder lists (UC11, AC10.1)."""
    candidates, errors, form = parts_service.reorder_candidates(), {}, {}
    if request.method == "POST":
        form = request.form
        try:
            made = parts_service.create_reorder_lists(request.form, g.staff)
        except ForbiddenError:
            abort(403)
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(f"{len(made)} reorder list{'s' if len(made) != 1 else ''} saved as Draft. Send "
                  "each one to its supplier, then mark it Sent.", "success")
            return redirect(url_for("parts.reorders"))
    return render_template("reorders.html", candidates=candidates, orders=parts_service.list_orders(),
                           form=form, errors=errors, posted=request.method == "POST"), \
        (400 if errors else 200)


@bp.route("/reorders/<int:order_id>")
@login_required("manage_reorders")
def reorder(order_id):
    """One reorder list: its lines, its supplier's phone number and what to do next."""
    try:
        data = parts_service.get_order(order_id)
    except NotFoundError:
        abort(404)
    return render_template("reorder_detail.html", **data)


@bp.route("/reorders/<int:order_id>/sent", methods=("POST",))
@login_required("manage_reorders")
def reorder_sent(order_id):
    """Mark a Draft list Sent (UC11 step 5)."""
    try:
        parts_service.mark_order_sent(order_id, g.staff)
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        flash(exc.errors["order"], "error")
    else:
        flash("Reorder list marked Sent.", "success")
    return redirect(url_for("parts.reorder", order_id=order_id))


@bp.route("/reorders/<int:order_id>/receive", methods=("POST",))
@login_required("manage_reorders")
def reorder_receive(order_id):
    """Record the delivery for a Sent list, which becomes Received (UC11 5a, AC10.3)."""
    try:
        served = parts_service.receive_order(order_id, request.form, g.staff)
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        flash(" ".join(exc.errors.values()), "error")
        return redirect(url_for("parts.reorder", order_id=order_id))
    flash(f"Delivery recorded and stock updated.{_served_message(served)}", "success")
    return redirect(url_for("parts.reorder", order_id=order_id))
