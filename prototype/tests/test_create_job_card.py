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

def test_new_job_form_creates_job_and_shows_receipt(client):
    resp = client.post("/jobs/new", data=job_form(), follow_redirects=True)
    assert resp.status_code == 200
    page = resp.get_data(as_text=True)
    assert "RS-2026-0001" in page and "Job receipt" in page and "Anita Rao" in page
    assert "Privacy:" in page and "already registered" not in page


def test_reused_phone_with_another_name_is_reported(client):
    client.post("/jobs/new", data=job_form())
    resp = client.post("/jobs/new", data=job_form(name="Ravi Rao"), follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert "already registered to Anita Rao" in page


def test_new_job_form_shows_errors_and_keeps_input(client):
    resp = client.post("/jobs/new", data=job_form(phone="123", brand=""))
    page = resp.get_data(as_text=True)
    assert resp.status_code == 400
    assert "10-digit Indian mobile number" in page and "Brand is required." in page
    assert "Galaxy A54" in page            # typed values are kept
    assert count("JobCard") == 0


# ---- returning customer (finding P1, AC2.2) --------------------------------------------------

def test_ac2_2_find_shows_returning_customer_and_earlier_devices(client):
    make_job()
    resp = client.post("/jobs/new", data={"action": "find", "phone": "98765 43210"})
    page = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "Returning customer" in page and "Anita Rao" in page and "1 earlier job" in page
    assert "Samsung Galaxy A54, ending 5678" in page


def test_find_for_a_new_number_says_so(client):
    page = client.post("/jobs/new", data={"action": "find", "phone": "9123456780"},
                       follow_redirects=True).get_data(as_text=True)
    assert "New customer" in page and "Returning customer" not in page


def test_find_with_a_bad_number_shows_the_phone_rule(client):
    resp = client.post("/jobs/new", data={"action": "find", "phone": "12345"})
    assert resp.status_code == 400 and "10-digit Indian mobile number" in resp.get_data(as_text=True)


def test_ac2_2_earlier_device_is_reused_and_condition_kept_per_job():
    first = make_job(condition_notes="Back scratched")
    second = make_job(device_id=str(first["device_id"]), brand="", model="", device_type="",
                      serial_or_imei="", condition_notes="Back scratched, screen now cracked")
    assert second["device_id"] == first["device_id"]
    assert second["customer_id"] == first["customer_id"]
    assert count("Customer") == 1 and count("Device") == 1 and count("JobCard") == 2
    assert job_service.get_job(first["job_id"])["condition_notes"] == "Back scratched"
    assert second["condition_notes"] == "Back scratched, screen now cracked"
    assert second["brand"] == "Samsung" and second["serial_or_imei"] == "356789012345678"


@pytest.mark.parametrize("device_id", ["999", "abc", "²"])
def test_unknown_earlier_device_is_refused(device_id):
    make_job()
    with pytest.raises(ValidationError) as exc:
        make_job(device_id=device_id)
    assert "device_id" in exc.value.errors


def test_another_customers_device_is_refused():
    other = make_job(phone="9123456780", name="Ravi Kumar")
    with pytest.raises(ValidationError) as exc:
        make_job(device_id=str(other["device_id"]))
    assert "device_id" in exc.value.errors
    assert count("JobCard") == 1


# ---- BR9: no unlock codes --------------------------------------------------------------------

@pytest.mark.parametrize("text", ["PIN 1234", "password: 4321", "unlock code 123456",
                                  "Pattern - 14789", "passcode 0000"])
def test_br9_unlock_code_in_notes_is_refused(text):
    with pytest.raises(ValidationError) as exc:
        make_job(condition_notes=f"Screen fine. {text}")
    assert "unlock code" in exc.value.errors["condition_notes"]
    with pytest.raises(ValidationError):
        make_job(fault_description=f"Will not start. {text}")
    assert count("JobCard") == 0


@pytest.mark.parametrize("text", ["Charging pin bent", "Pattern lock forgotten, customer will reset",
                                  "Password screen shows after boot", "Battery at 12%"])
def test_br9_ordinary_notes_are_accepted(text):
    assert make_job(condition_notes=text)["condition_notes"] == text


def test_new_job_page_warns_about_unlock_codes(client):
    assert "Never write the unlock code or password" in client.get("/jobs/new").get_data(as_text=True)


# ---- receipt (BR10, AC3.4, AC3.5, ACN8.2) and shop settings --------------------------------

def test_ac3_4_receipt_shows_every_br10_item(client, owner_client):
    owner_client.post("/settings", data={"shop_name": "Sai Mobile Care",
                                         "shop_address": "12 MG Road, Hyderabad",
                                         "shop_phone": "040 2345 6789",
                                         "diagnosis_charge": "200"})
    client.post("/jobs/new", data=job_form())
    page = client.get("/jobs/1/receipt").get_data(as_text=True)
    for item in ("Sai Mobile Care", "12 MG Road, Hyderabad", "040 2345 6789",      # the shop
                 "RS-2026-0001", "2026-12-09 10:30",                               # job, date
                 "Anita Rao", "9876543210",                                        # customer
                 "Phone, Samsung Galaxy A54", "356789012345678",                   # device
                 "Cracked screen, no case",                                        # condition
                 "Screen cracked after a drop", "2026-12-12",                      # fault, date
                 "diagnosis charge of Rs 200.00",                                  # BR17
                 "We delete them 3 years after your last repair"):                 # BR18
        assert item in page, item


def test_acn8_2_receipt_with_no_charge_still_has_the_privacy_notice(client):
    client.post("/jobs/new", data=job_form(condition_notes=""))
    page = client.get("/jobs/1/receipt").get_data(as_text=True)
    assert "No charge if the device cannot be repaired" in page
    assert ("We keep your name and phone number to manage your repair and to tell you its "
            "status.") in page
    assert "Condition</dt><dd>Not noted" in page


def test_ac3_5_receipt_can_be_printed_again_from_the_job_page(client):
    client.post("/jobs/new", data=job_form())
    assert "/jobs/1/receipt" in client.get("/jobs/1").get_data(as_text=True)
    assert client.get("/jobs/1/receipt").status_code == 200


@pytest.mark.parametrize("field,value", [("shop_name", ""), ("shop_name", "x" * 101),
                                         ("shop_phone", "call me"), ("diagnosis_charge", "-1"),
                                         ("diagnosis_charge", "12.345"),
                                         ("diagnosis_charge", "100000.01"),
                                         ("diagnosis_charge", "NaN")])
def test_settings_form_is_checked(owner_client, field, value):
    data = {"shop_name": "Sai Mobile Care", "shop_address": "", "shop_phone": "",
            "diagnosis_charge": "0"}
    data[field] = value
    assert owner_client.post("/settings", data=data).status_code == 400


def test_settings_keep_other_values_and_survive_a_restart(app, owner_client):
    owner_client.post("/settings", data={"shop_name": "Sai Mobile Care", "shop_address": "",
                                         "shop_phone": "", "diagnosis_charge": "1,500.5"})
    from rsms.services import settings
    with app.app_context():
        values = settings.get_settings()
    assert values["shop_name"] == "Sai Mobile Care"
    assert str(values["diagnosis_charge"]) == "1500.50" and values["gst_rate"] == "18.00"


def test_technician_list_shows_open_job_counts(client):
    tech = staff_id("Technician")
    make_job(assigned_technician_id=str(tech))
    make_job(assigned_technician_id=str(tech), phone="9123456780")
    page = client.get("/jobs/new").get_data(as_text=True)
    assert "Technician 1 (2 open jobs)" in page and "Technician 2 (0 open jobs)" in page
