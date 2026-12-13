"""Shared fixtures: a fresh database per test, a fixed clock, logged-in browser clients and
helpers to make jobs."""
from datetime import datetime, timedelta

import pytest
from flask.testing import FlaskClient

from rsms import create_app
from rsms.data_access import job_card_dao, staff_dao
from rsms.data_access.db import get_db
from rsms.services import auth_service, clock, job_service

FIXED_NOW = datetime(2026, 12, 9, 10, 30, 0)
TODAY = FIXED_NOW.date()
PASSWORD = "correct-horse-7"          # every seeded account gets this password in the tests
USERNAMES = {"Owner": "owner", "Front desk": "frontdesk", "Technician": "tech1"}


class TokenClient(FlaskClient):
    """A test browser that sends the session's form token with every POST, as a page would.

    Pass csrf=False to send a POST without it (ACN4.3).
    """

    def open(self, *args, **kwargs):
        send_token = kwargs.pop("csrf", True)
        if send_token and kwargs.get("method") == "POST":
            data = dict(kwargs.get("data") or {})
            if "csrf_token" not in data:
                with self.session_transaction() as s:
                    token = s.get("csrf_token")
                if token:
                    data["csrf_token"] = token
            kwargs["data"] = data
        return super().open(*args, **kwargs)


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    """Freeze the clock at 9 December 2026, 10:30."""
    monkeypatch.setattr(clock, "now", lambda: FIXED_NOW)
    monkeypatch.setattr(clock, "today", lambda: TODAY)


@pytest.fixture
def app(tmp_path):
    """An app with its own empty database and settings file; every seeded account has PASSWORD."""
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"),
                      "SETTINGS_FILE": str(tmp_path / "settings.json"),
                      "SECRET_KEY": "test",
                      # a fast hash keeps the suite quick; the app itself uses scrypt
                      "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000"})
    app.test_client_class = TokenClient
    with app.app_context():
        for s in staff_dao.list_all():
            staff_dao.set_password_hash(s["staff_id"], auth_service.hash_password(PASSWORD))
        get_db().commit()
    return app


@pytest.fixture
def ctx(app):
    """An application context, for calling services directly."""
    with app.app_context():
        yield


def logged_in(app, role="Front desk"):
    """Return a browser client logged in as the first seeded staff member with this role."""
    c = app.test_client()
    resp = c.post("/login", data={"username": USERNAMES[role], "password": PASSWORD},
                  csrf=False)
    assert resp.status_code == 400          # no form token yet: the login is refused (ACN4.3)
    c.get("/login")                         # the login page gives the session its token
    resp = c.post("/login", data={"username": USERNAMES[role], "password": PASSWORD})
    assert resp.status_code == 302, resp.get_data(as_text=True)
    return c


@pytest.fixture
def client(app):
    """A browser client logged in as the front desk user."""
    return logged_in(app, "Front desk")


@pytest.fixture
def owner_client(app):
    """A browser client logged in as the owner."""
    return logged_in(app, "Owner")


@pytest.fixture
def tech_client(app):
    """A browser client logged in as a technician."""
    return logged_in(app, "Technician")


def staff_id(role, index=0):
    """Return the staff_id of a seeded staff member with this role (needs an app context)."""
    return staff_dao.list_active(role=role)[index]["staff_id"]


def job_form(**overrides):
    """A valid new job form, with any fields replaced."""
    form = {
        "name": "Anita Rao", "phone": "9876543210", "email": "anita@example.com",
        "device_type": "Phone", "brand": "Samsung", "model": "Galaxy A54",
        "serial_or_imei": "356789012345678", "condition_notes": "Cracked screen, no case",
        "fault_description": "Screen cracked after a drop; touch not working",
        "promised_date": (TODAY + timedelta(days=3)).isoformat(), "assigned_technician_id": "",
    }
    form.update(overrides)
    return form


def make_job(**overrides):
    """Create a job through the service as the front desk user and return it."""
    return job_service.create_job(job_form(**overrides), staff_id("Front desk"))


def force_status(job_id, status):
    """Put a job straight into a status, for setting up transition tests."""
    get_db().execute("UPDATE JobCard SET status = ?, closed_at = ? WHERE job_id = ?",
                     (status, FIXED_NOW.isoformat(sep=" ") if status == "Closed" else None,
                      job_id))
    get_db().commit()
