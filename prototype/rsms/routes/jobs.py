"""Job pages: job board and search, new job, job page, assignment, status update, receipt."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import login_required
from ..services import (auth_service, billing_service, clock, job_service, quote_service,
                        search_service, settings, staff_service, status_service)
from ..services.errors import ForbiddenError, NotFoundError, ValidationError

bp = Blueprint("jobs", __name__)


@bp.route("/")
@login_required()
def board():
    """Job board: search by job number, phone, status or technician; late jobs (FR6, BR8)."""
    args = {k: request.args.get(k, "") for k in ("q", "status", "technician_id", "when")}
    show_closed = request.args.get("show_closed") == "1"
    errors = {}
    try:
        jobs = search_service.search_jobs(args["q"], args["status"], show_closed,
                                          args["technician_id"], args["when"])
    except ValidationError as exc:
        errors, jobs = exc.errors, []
    exact_number = bool(args["q"]) and search_service.JOB_NUMBER_RE.match(args["q"].strip().upper())
    if len(jobs) == 1 and exact_number and not errors:
        return redirect(url_for("jobs.detail", job_id=jobs[0]["job_id"]))
    return render_template("job_board.html", jobs=jobs, args=args, show_closed=show_closed,
                           statuses=status_service.STATUSES, errors=errors,
                           technicians=staff_service.list_technicians(),
                           counts=search_service.due_counts(),
                           status_counts=search_service.status_counts(),
                           filtered=any(args.values()) or show_closed,
                           capped=len(jobs) >= search_service.SEARCH_LIMIT)


@bp.route("/jobs/find")
@login_required()
def find():
    """Job finder results, fetched by the box that opens with the / key on every page (FR6)."""
    text = request.args.get("q", "")
    return render_template("_finder_results.html", text=text.strip(),
                           jobs=search_service.quick_find(text),
                           min_length=search_service.FIND_MIN)


@bp.route("/jobs/new", methods=("GET", "POST"))
@login_required("create_job")
def new_job():
    """New job form (FR2, FR3), with Find for a returning customer (finding P1, AC2.2)."""
    form, errors, found = {}, {}, None
    if request.method == "POST":
        form = request.form
        if form.get("action") == "find":
            try:
                found = job_service.find_customer(form.get("phone", ""))
            except ValidationError as exc:
                errors = exc.errors
            if found is None and not errors:
                flash("New customer: this phone number is not registered yet.", "info")
        else:
            try:
                job = job_service.create_job(form, g.staff["staff_id"])
            except ValidationError as exc:
                errors = exc.errors
                found = _lookup_quietly(form.get("phone", ""))
            else:
                flash(f"Job {job['job_number']} created.", "success")
                if job_service.name_differs(form, job):
                    flash(f"Phone {job['phone']} is already registered to {job['customer_name']}, "
                          "so the job was added to that customer. If this is a different person, "
                          "use their own phone number.", "warning")
                return redirect(url_for("jobs.receipt", job_id=job["job_id"]))
    if found and not form.get("name"):
        form = {**form, "name": found["customer"]["name"]}
    return render_template("new_job.html", form=form, errors=errors, found=found,
                           device_types=job_service.DEVICE_TYPES,
                           technicians=staff_service.list_technicians(),
                           today=clock.today()), (400 if errors else 200)


def _lookup_quietly(phone):
    """Return the returning customer for a phone number, or None if it is new or not valid."""
    try:
        return job_service.find_customer(phone)
    except ValidationError:
        return None


def _render_detail(job_id, errors=None, form=None, status=200):
    """Render the job page, with any errors from a failed update. Other blueprints use it to
    show their errors on the job page."""
    try:
        job = job_service.get_job(job_id)
    except NotFoundError:
        abort(404)
    quote = quote_service.get_live_quote(job_id)
    bill = billing_service.get_bill(job_id)
    billable, bill_problem = None, None
    if bill is None and job["status"] in ("Ready for pickup", "Returned unrepaired") \
            and auth_service.may(g.staff, "bill"):
        try:
            billable = billing_service.prepare_bill(job_id)
        except ValidationError as exc:
            bill_problem = exc.errors.get("bill")
    blocked = [status_service.manual_block(job, to)
               for to, _ in status_service.allowed_next(job["status"])]
    return render_template("job_detail.html", job=job,
                           history=status_service.history(job_id),
                           latest_log_id=status_service.latest_log_id(job_id),
                           next_statuses=status_service.manual_next(job),
                           blocked_reason=next((b for b in blocked if b), None),
                           quote=quote, bill=bill, billable=billable, bill_problem=bill_problem,
                           how_answered=quote_service.HOW_ANSWERED,
                           can_prepare=(auth_service.may(g.staff, "prepare_quote") and
                                        quote_service.can_prepare(
                                            job, quote["quote"] if quote else None)),
                           note_required=status_service.NOTE_REQUIRED,
                           technicians=staff_service.list_technicians(),
                           can_assign=(auth_service.may(g.staff, "assign_technician")
                                       and job["status"] not in job_service.NO_ASSIGNMENT),
                           errors=errors or {}, form=form or {}), status


@bp.route("/jobs/<int:job_id>")
@login_required()
def detail(job_id):
    """Job page: details, technician, status update and history (FR4, FR5)."""
    return _render_detail(job_id)


@bp.route("/jobs/<int:job_id>/assign", methods=("POST",))
@login_required("assign_technician")
def assign(job_id):
    """Assign or replace the job's technician (FR5, UC5, BR6)."""
    try:
        job = job_service.assign_technician(job_id, request.form.get("technician_id"), g.staff)
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        return _render_detail(job_id, errors=exc.errors, form=request.form, status=400)
    flash(f"{job['technician_name']} is now the technician for {job['job_number']}.", "success")
    return redirect(url_for("jobs.detail", job_id=job_id))


@bp.route("/jobs/<int:job_id>/status", methods=("POST",))
@login_required("update_status")
def update_status(job_id):
    """Apply a status change and log it (FR4, BR6, BR7), leaving quote and bill moves to those
    sections (Increment 2)."""
    try:
        job = status_service.request_change(
            job_id, request.form.get("to_status", ""), g.staff["staff_id"],
            note=request.form.get("note", ""), technician_id=request.form.get("technician_id"),
            expected_log_id=request.form.get("last_log_id"))
    except NotFoundError:
        abort(404)
    except ForbiddenError:
        abort(403)
    except ValidationError as exc:
        return _render_detail(job_id, errors=exc.errors, form=request.form, status=400)
    flash(f"Job {job['job_number']} is now {job['status']}.", "success")
    return redirect(url_for("jobs.detail", job_id=job_id))


@bp.route("/jobs/<int:job_id>/receipt")
@login_required("print_receipt")
def receipt(job_id):
    """Printable intake receipt (FR3, BR10)."""
    try:
        job = job_service.get_job(job_id)
    except NotFoundError:
        abort(404)
    return render_template("receipt.html", job=job, shop=settings.get_settings(),
                           privacy=settings.privacy_notice())
