"""Quote pages: prepare, save, send or revise a quote, and record the customer's decision
(FR7, FR9; UC8, UC9)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import login_required
from .jobs import _render_detail
from ..services import job_service, money, parts_service, quote_service
from ..services.errors import ForbiddenError, NotFoundError, ValidationError

bp = Blueprint("quotes", __name__)


@bp.route("/jobs/<int:job_id>/quote", methods=("GET", "POST"))
@login_required("prepare_quote")
def prepare(job_id):
    """The quote form: parts with their free stock and price, labour and valid-until date."""
    try:
        job = job_service.get_job(job_id)
    except NotFoundError:
        abort(404)
    current = quote_service.get_live_quote(job_id)
    if not quote_service.can_prepare(job, current["quote"] if current else None):
        flash(f"A quote cannot be prepared while the job is {job['status']}.", "warning")
        return redirect(url_for("jobs.detail", job_id=job_id))
    revising = current is not None and current["quote"]["quote_status"] == "Sent"
    form, errors = quote_service.form_from_quote(current), {}
    if request.method == "POST":
        form = request.form
        send = request.form.get("action") == "send"
        try:
            view = quote_service.save_quote(job_id, request.form, g.staff, send=send)
        except ForbiddenError:
            abort(403)
        except ValidationError as exc:
            errors = exc.errors
        else:
            if send:
                flash(f"Quote sent: the customer pays {money.rupees(view['total'])}. Tell them "
                      "in person, by phone or on WhatsApp.", "success")
            else:
                flash("Draft saved. Nothing is reserved until the quote is sent.", "success")
            return redirect(url_for("jobs.detail", job_id=job_id) + "#quote")
    used = sum(1 for n in range(quote_service.MAX_LINES) if form.get(f"part_{n}"))
    rows = min(quote_service.MAX_LINES, max(4, used + 2))
    return render_template("quote_form.html", job=job, current=current, revising=revising,
                           parts=parts_service.list_parts(), form=form, errors=errors, rows=rows,
                           valid_days=quote_service.default_valid_until()), \
        (400 if errors else 200)


@bp.route("/jobs/<int:job_id>/quote/decision", methods=("POST",))
@login_required("record_decision")
def decision(job_id):
    """Record Approved or Rejected and how the customer answered (UC9, BR14)."""
    try:
        job = quote_service.record_decision(
            job_id, request.form.get("decision", ""), request.form.get("how", ""),
            request.form.get("decision_note", ""), g.staff,
            quote_id=request.form.get("quote_id"))
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        return _render_detail(job_id, errors=exc.errors, form=request.form, status=400)
    flash(f"Decision recorded. Job {job['job_number']} is now {job['status']}.", "success")
    return redirect(url_for("jobs.detail", job_id=job_id))
