"""Flow 1: create a job card (FR2, FR3). Equivalence partitions and boundary values."""
from datetime import datetime, timedelta

import pytest

from rsms.data_access import status_log_dao
from rsms.data_access.db import get_db
from rsms.services import clock, job_service
from rsms.services.errors import ValidationError

from .conftest import TODAY, job_form, make_job, staff_id

pytestmark = pytest.mark.usefixtures("ctx")


def count(table):
    return get_db().execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


# ---- valid partition ---------------------------------------------------------------------

def test_valid_job_gets_number_status_and_first_log_entry():
    job = make_job()
    assert job["job_number"] == "RS-2026-0001"
    assert job["status"] == "Received"
    assert job["customer_name"] == "Anita Rao"
    assert job["received_by"] == staff_id("Front desk")
    log = status_log_dao.list_for_job(job["job_id"])
    assert [(r["from_status"], r["to_status"]) for r in log] == [(None, "Received")]
    assert log[0]["changed_by"] == staff_id("Front desk")


def test_job_numbers_increase_and_restart_each_year(monkeypatch):
    assert make_job()["job_number"] == "RS-2026-0001"
    assert make_job()["job_number"] == "RS-2026-0002"
    monkeypatch.setattr(clock, "now", lambda: datetime(2027, 1, 2, 9, 0))
    monkeypatch.setattr(clock, "today", lambda: datetime(2027, 1, 2).date())
    assert make_job(promised_date="2027-01-05")["job_number"] == "RS-2027-0001"


def test_existing_phone_reuses_customer_and_adds_device():
    first = make_job()
    second = make_job(name="Anita R", brand="Apple", model="iPhone 13")
    assert first["customer_id"] == second["customer_id"]
    assert count("Customer") == 1 and count("Device") == 2


def test_existing_customer_gets_email_only_when_none_stored():
    first = make_job(email="")
    make_job(email="anita@example.com")
    make_job(email="other@example.com")              # an email already stored is kept
    assert job_service.get_job(first["job_id"])["email"] == "anita@example.com"


def test_unicode_digit_technician_is_rejected_not_a_crash():
    with pytest.raises(ValidationError) as exc:
        make_job(assigned_technician_id="²")       # superscript two
    assert "assigned_technician_id" in exc.value.errors


@pytest.mark.parametrize("raw", ["+91 98765 43210", "098765 43210", "98765-43210", "919876543210"])
def test_phone_formats_are_normalised(raw):
    assert make_job(phone=raw)["phone"] == "9876543210"


def test_optional_fields_may_be_blank():
    job = make_job(email="", serial_or_imei="", condition_notes="")
    assert job["email"] is None and job["serial_or_imei"] is None


def test_technician_can_be_assigned_at_intake():
    tech = staff_id("Technician")
    assert make_job(assigned_technician_id=str(tech))["assigned_technician_id"] == tech


# ---- invalid partitions ------------------------------------------------------------------

@pytest.mark.parametrize("phone", ["", "987654321", "98765432101", "5876543210", "98765abcde"])
def test_invalid_phone_is_rejected(phone):
    with pytest.raises(ValidationError) as exc:
        make_job(phone=phone)
    assert "phone" in exc.value.errors
    assert count("JobCard") == 0


@pytest.mark.parametrize("field", ["name", "brand", "model", "fault_description", "promised_date"])
def test_missing_mandatory_field_is_rejected(field):
    with pytest.raises(ValidationError) as exc:
        make_job(**{field: "   "})
    assert field in exc.value.errors


def test_invalid_device_type_and_email_are_rejected():
    with pytest.raises(ValidationError) as exc:
        make_job(device_type="Watch", email="not-an-email")
    assert set(exc.value.errors) == {"device_type", "email"}


def test_non_technician_cannot_be_assigned():
    with pytest.raises(ValidationError) as exc:
        make_job(assigned_technician_id=str(staff_id("Front desk")))
    assert "assigned_technician_id" in exc.value.errors


# ---- boundary values ---------------------------------------------------------------------

@pytest.mark.parametrize("field,limit", [("name", 100), ("brand", 50), ("model", 50),
                                         ("serial_or_imei", 30), ("fault_description", 500),
                                         ("condition_notes", 500)])
def test_text_length_limits(field, limit):
    make_job(**{field: "x" * limit})                      # on the limit: accepted
    with pytest.raises(ValidationError) as exc:
        make_job(**{field: "x" * (limit + 1)})            # one over: rejected
    assert field in exc.value.errors


@pytest.mark.parametrize("days,ok", [(-1, False), (0, True), (90, True), (91, False)])
def test_promised_date_boundaries(days, ok):
    form_date = (TODAY + timedelta(days=days)).isoformat()
    if ok:
        assert make_job(promised_date=form_date)["promised_date"] == form_date
    else:
        with pytest.raises(ValidationError):
            make_job(promised_date=form_date)


def test_unparseable_promised_date_is_rejected():
    with pytest.raises(ValidationError) as exc:
        make_job(promised_date="31/12/2026")
    assert "promised_date" in exc.value.errors


# ---- through the browser -----------------------------------------------------------------

def test_pages_need_a_staff_member(app):
    resp = app.test_client().get("/")
    assert resp.status_code == 302 and "/staff" in resp.headers["Location"]


def test_new_job_form_creates_job_and_shows_receipt(client):
    resp = client.post("/jobs/new", data=job_form(), follow_redirects=True)
    assert resp.status_code == 200
    page = resp.get_data(as_text=True)
    assert "RS-2026-0001" in page and "Repair intake receipt" in page and "Anita Rao" in page
    assert "Privacy:" in page and "already registered" not in page


def test_reused_phone_with_another_name_is_reported(client):
    client.post("/jobs/new", data=job_form())
    resp = client.post("/jobs/new", data=job_form(name="Ravi Rao"), follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert "already registered to Anita Rao" in page


def test_staff_picker_refuses_off_site_next(app):
    c = app.test_client()
    with app.app_context():
        sid = staff_id("Front desk")
    resp = c.post("/staff", data={"staff_id": sid, "next": "/\\evil.example"})
    assert resp.headers["Location"] == "/"


def test_new_job_form_shows_errors_and_keeps_input(client):
    resp = client.post("/jobs/new", data=job_form(phone="123", brand=""))
    page = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "10-digit Indian mobile number" in page and "Brand is required." in page
    assert "Galaxy A54" in page            # typed values are kept
    assert count("JobCard") == 0
