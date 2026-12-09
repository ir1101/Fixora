"""Shared fixtures: a fresh database per test, a fixed clock and helpers to make jobs."""
from datetime import datetime, timedelta

import pytest

from rsms import create_app
from rsms.data_access import job_card_dao, staff_dao
from rsms.services import clock, job_service

FIXED_NOW = datetime(2026, 12, 9, 10, 30, 0)
TODAY = FIXED_NOW.date()


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    """Freeze the clock at 9 December 2026, 10:30."""
    monkeypatch.setattr(clock, "now", lambda: FIXED_NOW)
    monkeypatch.setattr(clock, "today", lambda: TODAY)


@pytest.fixture
def app(tmp_path):
    """An app with its own empty database file."""
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"),
                       "SECRET_KEY": "test",
                       # a fast hash keeps the suite quick; the app itself uses scrypt
                       "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000"})


@pytest.fixture
def ctx(app):
    """An application context, for calling services directly."""
    with app.app_context():
        yield


@pytest.fixture
def client(app):
    """A browser client already working as the front desk user."""
    c = app.test_client()
    with app.app_context():
        front_desk = staff_dao.list_active(role="Front desk")[0]["staff_id"]
    with c.session_transaction() as s:
        s["staff_id"] = front_desk
    return c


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
    from rsms.data_access.db import get_db
    job_card_dao.update_status(job_id, status)
    get_db().commit()
