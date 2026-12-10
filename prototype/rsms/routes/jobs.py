"""Job pages: job board and search, new job, receipt, job detail and status update."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from . import staff_required
from ..services import job_service, search_service, staff_service, status_service
from ..services.errors import NotFoundError, ValidationError

bp = Blueprint("jobs", __name__)


@bp.route("/")
@staff_required
def board():
    """Job board with search by job number, phone number or status (FR6)."""
    q = request.args.get("q", "")
    status = request.args.get("status", "")
    show_closed = request.args.get("show_closed") == "1"
    errors = {}
    try:
        jobs = search_service.search_jobs(q, status, show_closed)
    except ValidationError as exc:
        errors, jobs = exc.errors, []
    exact_number = bool(q) and search_service.JOB_NUMBER_RE.match(q.strip().upper())
    if len(jobs) == 1 and exact_number and not errors:
        return redirect(url_for("jobs.detail", job_id=jobs[0]["job_id"]))
    return render_template("job_board.html", jobs=jobs, q=q, status=status, show_closed=show_closed,
                           statuses=status_service.STATUSES, errors=errors,
                           capped=len(jobs) >= search_service.SEARCH_LIMIT)


@bp.route("/jobs/new", methods=("GET", "POST"))
@staff_required
def new_job():
    """New job form (FR2, FR3)."""
    form, errors = {}, {}
    if request.method == "POST":
        form = request.form
        try:
            job = job_service.create_job(form, g.staff["staff_id"])
        except ValidationError as exc:
            errors = exc.errors
        else:
            flash(f"Job {job['job_number']} created.", "success")
            if job_service.name_differs(form, job):
                flash(f"Phone {job['phone']} is already registered to {job['customer_name']}, so the "
                      "job was added to that customer. If this is a different person, use their "
                      "own phone number.", "warning")
            return redirect(url_for("jobs.receipt", job_id=job["job_id"]))
    return render_template("new_job.html", form=form, errors=errors,
                           device_types=job_service.DEVICE_TYPES,
                           technicians=staff_service.list_technicians())


def _render_detail(job_id, errors=None, form=None):
    """Render the job detail page, with any errors from a failed status update."""
    try:
        job = job_service.get_job(job_id)
    except NotFoundError:
        abort(404)
    return render_template("job_detail.html", job=job,
                           history=status_service.history(job_id),
                           next_statuses=status_service.allowed_next(job["status"]),
                           technicians=staff_service.list_technicians(),
                           errors=errors or {}, form=form or {})


@bp.route("/jobs/<int:job_id>")
@staff_required
def detail(job_id):
    """Job detail with status history and the status update form (FR4)."""
    return _render_detail(job_id)


@bp.route("/jobs/<int:job_id>/status", methods=("POST",))
@staff_required
def update_status(job_id):
    """Apply a status change and log it (FR4)."""
    try:
        job = status_service.change_status(
            job_id, request.form.get("to_status", ""), g.staff["staff_id"],
            note=request.form.get("note", ""), technician_id=request.form.get("technician_id"))
    except NotFoundError:
        abort(404)
    except ValidationError as exc:
        return _render_detail(job_id, errors=exc.errors, form=request.form), 400
    flash(f"Job {job['job_number']} is now {job['status']}.", "success")
    return redirect(url_for("jobs.detail", job_id=job_id))


@bp.route("/jobs/<int:job_id>/receipt")
@staff_required
def receipt(job_id):
    """Printable intake receipt with the job number (FR3)."""
    try:
        job = job_service.get_job(job_id)
    except NotFoundError:
        abort(404)
    return render_template("receipt.html", job=job)
