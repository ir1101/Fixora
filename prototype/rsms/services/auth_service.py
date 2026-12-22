"""Log in, roles and passwords (FR1, BR3, NFR4)."""
from datetime import timedelta

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from ..data_access import staff_dao
from ..data_access.db import transaction
from . import clock
from .errors import NotFoundError, ValidationError

ROLES = ("Owner", "Front desk", "Technician")
PASSWORD_MIN, PASSWORD_MAX = 8, 128
LOGIN_FAILED = "Wrong username or password."

# Who may do what, from the role table in chapter 4, section 4.2.2 (BR3).
# The owner may do everything.
PERMISSIONS = {
    "view_jobs": {"Owner", "Front desk", "Technician"},          # UC7, job pages
    "update_status": {"Owner", "Front desk", "Technician"},      # UC6
    "create_job": {"Owner", "Front desk"},                       # UC2, UC3
    "print_receipt": {"Owner", "Front desk"},                    # UC4
    "assign_technician": {"Owner", "Front desk"},                # UC5, BR6
    "manage_staff": {"Owner"},                                   # FR1: staff accounts
    "manage_settings": {"Owner"},                                # shop details, BR17 charge
    # Increment 2
    "prepare_quote": {"Owner", "Technician"},                    # UC8
    "record_decision": {"Owner", "Front desk"},                  # UC9
    "view_parts": {"Owner", "Front desk", "Technician"},         # UC8 step 2: free stock
    "manage_parts": {"Owner"},                                   # UC10, AC8.4
    "manage_reorders": {"Owner"},                                # UC11
    "bill": {"Owner", "Front desk"},                             # UC12
}

# A hash that check_password_hash accepts, made once, so that a wrong username takes about as
# long to refuse as a wrong password and the two cannot be told apart by timing (AC1.2).
_DUMMY = {}


def may(staff, permission):
    """Return True when this staff member's role allows the permission."""
    return staff is not None and staff["role"] in PERMISSIONS[permission]


def hash_password(password):
    """Return a salted hash of the password (NFR4)."""
    return generate_password_hash(password, method=current_app.config["PASSWORD_HASH_METHOD"])


def check_new_password(password, field="password"):
    """Raise ValidationError unless the password meets the length rule."""
    if not PASSWORD_MIN <= len(password or "") <= PASSWORD_MAX:
        raise ValidationError({field: f"Use {PASSWORD_MIN} to {PASSWORD_MAX} characters."})


def authenticate(username, password):
    """Return the active staff member with this username and password.

    Raises ValidationError with the same message for a wrong username, a wrong password and an
    inactive account (AC1.2, AC1.3).
    """
    staff = staff_dao.get_by_username((username or "").strip())
    if staff is None:
        method = current_app.config["PASSWORD_HASH_METHOD"]
        if method not in _DUMMY:
            _DUMMY[method] = generate_password_hash("not a password", method=method)
        check_password_hash(_DUMMY[method], password or "")
        raise ValidationError({"login": LOGIN_FAILED})
    if not check_password_hash(staff["password_hash"], password or "") or not staff["is_active"]:
        raise ValidationError({"login": LOGIN_FAILED})
    return staff


def session_expired(login_at, hours):
    """Return True when a session that started at `login_at` is older than `hours` (ACN4.4)."""
    return login_at is None or clock.now() - login_at > timedelta(hours=hours)


def change_own_password(staff_id, current, new, confirm):
    """Let a logged-in staff member change their own password."""
    staff = staff_dao.get_by_id(staff_id)
    if staff is None:
        raise NotFoundError("Unknown staff member.")
    if not check_password_hash(staff["password_hash"], current or ""):
        raise ValidationError({"current": "That is not your current password."})
    check_new_password(new, "new")
    if new != confirm:
        raise ValidationError({"confirm": "The two new passwords do not match."})
    with transaction():
        staff_dao.set_password_hash(staff_id, hash_password(new))


def set_password(staff_id, new):
    """Set a staff member's password (the owner's reset, or the command line)."""
    if staff_dao.get_any(staff_id) is None:
        raise NotFoundError("Unknown staff member.")
    check_new_password(new)
    with transaction():
        staff_dao.set_password_hash(staff_id, hash_password(new))
