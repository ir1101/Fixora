"""Staff accounts (FR1: the owner sets them up) and technician look-ups (FR5)."""
import re

from ..data_access import job_card_dao, staff_dao
from ..data_access.db import transaction
from . import auth_service
from .errors import NotFoundError, ValidationError

# Statuses in which a job no longer counts as open work for its technician.
NOT_OPEN = ("Ready for pickup", "Returned unrepaired", "Closed")
USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,30}$")


def get_staff(staff_id):
    """Return the active staff member with this id, or None."""
    if staff_id is None:
        return None
    try:
        return staff_dao.get_by_id(int(staff_id))
    except (TypeError, ValueError):
        return None


def get_any(staff_id):
    """Return a staff member, active or not, or raise NotFoundError."""
    staff = staff_dao.get_any(staff_id)
    if staff is None:
        raise NotFoundError("Staff member not found.")
    return staff


def list_staff():
    """Return every active staff member."""
    return staff_dao.list_active()


def list_all():
    """Return every staff member, active ones first (owner's staff page)."""
    return staff_dao.list_all()


def list_technicians():
    """Return every active technician, each with their number of open jobs (UC5, AC5.1)."""
    counts = job_card_dao.open_job_counts(NOT_OPEN)
    return [{**dict(t), "open_jobs": counts.get(t["staff_id"], 0)}
            for t in staff_dao.list_active(role="Technician")]


def _validate(form, creating):
    errors, clean = {}, {}
    clean["name"] = " ".join((form.get("name") or "").split())
    if not clean["name"]:
        errors["name"] = "Name is required."
    elif len(clean["name"]) > 100:
        errors["name"] = "Must be 100 characters or fewer."
    clean["role"] = form.get("role") or ""
    if clean["role"] not in auth_service.ROLES:
        errors["role"] = "Choose Owner, Front desk or Technician."
    clean["skills"] = " ".join((form.get("skills") or "").split()) or None
    if clean["skills"] and len(clean["skills"]) > 200:
        errors["skills"] = "Must be 200 characters or fewer."
    if creating:
        clean["username"] = (form.get("username") or "").strip()
        if not USERNAME_RE.match(clean["username"]):
            errors["username"] = "Use 3 to 30 letters, digits, dots, dashes or underscores."
        elif staff_dao.get_by_username(clean["username"]) is not None:
            errors["username"] = "That username is taken."
        try:
            auth_service.check_new_password(form.get("password") or "")
        except ValidationError as exc:
            errors.update(exc.errors)
    else:
        clean["is_active"] = form.get("is_active") == "1"
    return errors, clean


def create_staff(form):
    """Add a staff account with a first password (owner only, FR1)."""
    errors, clean = _validate(form, creating=True)
    if errors:
        raise ValidationError(errors)
    with transaction():
        staff_id = staff_dao.insert(clean["name"], clean["username"],
                                    auth_service.hash_password(form["password"]),
                                    clean["role"], clean["skills"])
    return staff_dao.get_any(staff_id)


def update_staff(staff_id, form, by_staff_id):
    """Change a staff member's name, role, skills or whether they may log in (owner only).

    The shop must always keep one active owner, so the last one cannot be demoted or
    deactivated, and owners cannot lock themselves out.
    """
    staff = get_any(staff_id)
    errors, clean = _validate(form, creating=False)
    if not errors and staff["role"] == "Owner" and staff["is_active"] \
            and (clean["role"] != "Owner" or not clean["is_active"]):
        if staff["staff_id"] == by_staff_id:
            errors["role"] = "You cannot remove your own owner access."
        elif staff_dao.count_active("Owner") <= 1:
            errors["role"] = "The shop must keep at least one active owner."
    if errors:
        raise ValidationError(errors)
    with transaction():
        staff_dao.update(staff_id, clean["name"], clean["role"], clean["skills"],
                         clean["is_active"])
    return staff_dao.get_any(staff_id)
