"""Bill pages: fill in, check, confirm and print a tax invoice, and waive a diagnosis charge
(FR11; UC12; BR13, BR15 to BR17)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import login_required
from .jobs import _render_detail
from ..services import billing_service, settings, status_service
from ..services.errors import ForbiddenError, NotFoundError, ValidationError

bp = Blueprint("bills", __name__)


def _bill_form(job_id, form, errors=None, status=200):
    try:
        bill = billing_service.prepare_bill(job_id)
    except NotFoundError:
        abort(404)
    except ValidationError as exc:
        flash(exc.errors.get("bill", "This job cannot be billed now."), "warning")
        return redirect(url_for("jobs.detail", job_id=job_id))
    return render_template("bill_form.html", bill=bill, job=bill["job"], form=form,
                           errors=errors or {}, modes=billing_service.PAYMENT_MODES,
                           rows=billing_service.PAYMENT_ROWS, shop=settings.get_settings(),
                           latest_log_id=status_service.latest_log_id(job_id),
                           name_from=billing_service.NAME_AND_ADDRESS_FROM), status


@bp.route("/jobs/<int:job_id>/bill", methods=("GET", "POST"))
@login_required("bill")
def bill(job_id):
    """Fill in the bill (UC12 steps 1 to 4), then confirm and issue it (steps 5 to 7)."""
    if request.method == "GET":
        if billing_service.get_bill(job_id) is not None:
            return redirect(url_for("bills.print_bill", job_id=job_id))
        return _bill_form(job_id, {"amount_0": ""})
    action = request.form.get("action")
    if action == "back":                                   # UC12 flow 5a: correct it first
        return _bill_form(job_id, request.form)
    if action == "issue":
        try:
            issued = billing_service.issue_bill(job_id, request.form, g.staff)
        except NotFoundError:
            abort(404)
        except ForbiddenError:
            abort(403)
        except ValidationError as exc:
            return _bill_form(job_id, request.form, exc.errors, 400)
        flash(f"Bill {issued['invoice']['invoice_number']} issued. Job "
              f"{issued['job']['job_number']} is now Closed.", "success")
        return redirect(url_for("bills.print_bill", job_id=job_id))
    try:
        checked = billing_service.check_bill(job_id, request.form)
    except NotFoundError:
        abort(404)
    except ValidationError as exc:
        return _bill_form(job_id, request.form, exc.errors, 400)
    return render_template("bill_confirm.html", bill=checked, job=checked["job"],
                           form=request.form, shop=settings.get_settings())


@bp.route("/jobs/<int:job_id>/waive", methods=("POST",))
@login_required("bill")
def waive(job_id):
    """Close a job returned unrepaired without billing the diagnosis charge (BR17)."""
    try:
        job = billing_service.waive_diagnosis(job_id, request.form.get("waive_note", ""), g.staff,
                                              expected_log_id=request.form.get("last_log_id"))
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        return _render_detail(job_id, errors=exc.errors, form=request.form, status=400)
    flash(f"Diagnosis charge waived. Job {job['job_number']} is now Closed.", "success")
    return redirect(url_for("jobs.detail", job_id=job_id))


@bp.route("/jobs/<int:job_id>/bill/print")
@login_required("bill")
def print_bill(job_id):
    """The issued tax invoice, ready to print (BR15, AC11.2)."""
    issued = billing_service.get_bill(job_id)
    if issued is None:
        abort(404)
    return render_template("bill_print.html", bill=issued, job=issued["job"],
                           shop=settings.get_settings())
