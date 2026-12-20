"""Increment 2: quotes (FR7, BR12 to BR14; AC7.1 to AC7.4; UC8, UC9)."""
from datetime import date, timedelta

import pytest

from rsms.data_access import quote_dao, status_log_dao
from rsms.data_access.db import get_db
from rsms.services import clock, money, parts_service, quote_service, status_service
from rsms.services.errors import ForbiddenError, ValidationError

from .conftest import FIXED_NOW, TODAY, force_status, make_job, staff_id
from .inc2 import (add_part, approve, diagnosing_job, quote_form, send_quote, set_shop, staff)

pytestmark = pytest.mark.usefixtures("ctx")


# ---- BR13: GST per line, split into CGST and SGST (AC7.1) -----------------------------------

def test_ac7_1_screen_and_labour_at_18_percent():
    set_shop()
    screen = add_part("Screen, Galaxy A54", price="2500")
    view = send_quote(diagnosing_job(), [(screen, 1)], labour="500")
    assert view["taxable"] == 300000                      # Rs 3,000.00
    assert (view["cgst"], view["sgst"]) == (27000, 27000)  # Rs 270.00 each
    assert view["total"] == 354000                         # Rs 3,540.00
    assert money.rupees(view["total"]) == "\u20b93,540.00"


@pytest.mark.parametrize("taxable,half", [(50, 5), (49, 4), (1, 0), (300000, 27000), (11111, 1000)])
def test_br13_each_half_rounds_to_the_nearest_paisa_half_up(taxable, half):
    assert money.split_gst(taxable, 1800) == (half, half)


def test_br13_quote_uses_the_shop_rate_set_by_the_owner():
    set_shop(gst_rate="12")
    view = send_quote(diagnosing_job(), [], labour="1000")
    assert view["quote"]["gst_rate"] == 1200
    assert (view["cgst"], view["sgst"], view["total"]) == (6000, 6000, 112000)


@pytest.mark.parametrize("amount,paise", [("2,500", 250000), ("2500.5", 250050), ("0", 0),
                                          ("\u20b91,00,000.00", 10000000)])
def test_amounts_typed_in_rupees_become_whole_paise(amount, paise):
    assert money.parse_rupees(amount) == paise


@pytest.mark.parametrize("amount", ["-1", "12.345", "abc", "NaN", "Infinity", "20000000"])
def test_amounts_that_are_not_valid_are_refused(amount):
    with pytest.raises(ValueError):
        money.parse_rupees(amount)


def test_rupees_are_grouped_the_indian_way():
    assert money.rupees(12345678901) == "\u20b912,34,56,789.01"
    assert money.rupees(5) == "\u20b90.05"


# ---- BR12: valid until (AC7.2) --------------------------------------------------------------

def test_ac7_2_quote_sent_today_is_valid_for_7_days():
    view = send_quote(diagnosing_job(), [], labour="500")
    assert view["quote"]["valid_until"] == (TODAY + timedelta(days=7)).isoformat()


def test_ac7_2_the_7_days_count_from_sending_not_from_the_draft(monkeypatch):
    job = diagnosing_job()
    quote_service.save_quote(job["job_id"], quote_form(labour="500"), staff("Technician"))
    monkeypatch.setattr(clock, "today", lambda: TODAY + timedelta(days=2))
    view = send_quote(job, [], labour="500")
    assert view["quote"]["valid_until"] == (TODAY + timedelta(days=9)).isoformat()


def test_ac7_2_technician_may_set_another_date():
    view = send_quote(diagnosing_job(), [], labour="500",
                      valid_until=(TODAY + timedelta(days=3)).isoformat())
    assert view["quote"]["valid_until"] == (TODAY + timedelta(days=3)).isoformat()


def test_ac7_2_expired_quote_cannot_be_approved_until_sent_again(monkeypatch):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    monkeypatch.setattr(clock, "today", lambda: TODAY + timedelta(days=8))
    with pytest.raises(ValidationError) as exc:
        approve(job)
    assert "Send the quote again" in exc.value.errors["decision"]
    assert quote_dao.get_live_for_job(job["job_id"])["quote_status"] == "Sent"
    send_quote(job, [], labour="500")                       # UC9 flow 2b: sent again
    assert approve(job)["status"] == "In repair"


def test_ac7_2_customer_may_still_reject_an_expired_quote(monkeypatch):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    monkeypatch.setattr(clock, "today", lambda: TODAY + timedelta(days=30))
    job = quote_service.record_decision(job["job_id"], "Rejected", "In person", "Too dear",
                                        staff("Front desk"))
    assert job["status"] == "Returned unrepaired"


# ---- BR14: the decision and how the customer answered (AC7.3) ------------------------------

def test_ac7_3_approval_by_phone_is_recorded_with_its_time_and_how():
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    job = approve(job, how="By phone")
    quote = quote_dao.get_live_for_job(job["job_id"])
    assert quote["quote_status"] == "Approved"
    assert quote["decided_at"] == FIXED_NOW.isoformat(sep=" ")
    last = status_log_dao.list_for_job(job["job_id"])[-1]
    assert (last["from_status"], last["to_status"]) == ("Quote sent", "In repair")
    assert last["note"] == "Customer approved the quote by phone"
    assert last["changed_by"] == staff_id("Front desk")


def test_ac7_3_a_draft_quote_offers_no_decision(client):
    job = diagnosing_job()
    quote_service.save_quote(job["job_id"], quote_form(labour="500"), staff("Technician"))
    with pytest.raises(ValidationError):
        approve(job)
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "Draft" in page and "Customer's decision" not in page


@pytest.mark.parametrize("decision,how", [("Maybe", "By phone"), ("Approved", "By post"),
                                          ("Approved", "")])
def test_ac7_3_decision_and_how_must_be_from_the_lists(decision, how):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    with pytest.raises(ValidationError):
        quote_service.record_decision(job["job_id"], decision, how, "", staff("Front desk"))
    assert len(status_log_dao.list_for_job(job["job_id"])) == 3


def test_ac7_3_rejection_note_says_how_and_why():
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    job = quote_service.record_decision(job["job_id"], "Rejected", "On WhatsApp",
                                        "Will buy a new phone", staff("Front desk"))
    last = status_log_dao.list_for_job(job["job_id"])[-1]
    assert last["note"] == "Customer rejected the quote on WhatsApp: Will buy a new phone"
    assert job["status"] == "Returned unrepaired"


# ---- Drafts (AC7.4) and who may do what ------------------------------------------------------

def test_ac7_4_a_draft_reserves_nothing_and_the_job_stays_diagnosing():
    part = add_part(stock=5)
    job = diagnosing_job()
    view = quote_service.save_quote(job["job_id"], quote_form([(part, 2)]), staff("Technician"))
    assert view["quote"]["quote_status"] == "Draft"
    assert parts_service.get_part(part["part_id"])["reserved_quantity"] == 0
    assert status_service.history(job["job_id"])[-1]["to_status"] == "Diagnosing"


def test_ac7_4_saving_a_draft_again_replaces_its_lines():
    a, b = add_part("Screen"), add_part("Battery", price="900")
    job = diagnosing_job()
    quote_service.save_quote(job["job_id"], quote_form([(a, 1), (b, 1)]), staff("Technician"))
    view = quote_service.save_quote(job["job_id"], quote_form([(b, 2)], labour="300"),
                                    staff("Technician"))
    assert [(i["part_name"], i["quantity"]) for i in view["items"]] == [("Battery", 2)]
    assert view["quote"]["labour_charge"] == 30000
    assert get_db().execute("SELECT COUNT(*) FROM Quote").fetchone()[0] == 1


def test_uc8_quote_only_while_diagnosing():
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    with pytest.raises(ValidationError):
        send_quote(job, [], labour="500")


def test_br3_front_desk_does_not_prepare_quotes_and_technician_does_not_record_decisions():
    job = diagnosing_job()
    with pytest.raises(ForbiddenError):
        quote_service.save_quote(job["job_id"], quote_form(labour="500"), staff("Front desk"),
                                 send=True)
    send_quote(job, [], labour="500")
    with pytest.raises(ForbiddenError):
        quote_service.record_decision(job["job_id"], "Approved", "By phone", "",
                                      staff("Technician"))


@pytest.mark.parametrize("form,field", [
    ({"part_0": "999", "qty_0": "1"}, "part_0"),
    ({"part_0": "{part}", "qty_0": "0"}, "qty_0"),
    ({"part_0": "{part}", "qty_0": "two"}, "qty_0"),
    ({"part_0": "{part}", "qty_0": "1", "part_1": "{part}", "qty_1": "1"}, "part_1"),
    ({"labour_charge": "-100"}, "labour_charge"),
    ({"labour_charge": "0"}, "lines"),
    ({"labour_charge": "100", "valid_until": "2026-12-01"}, "valid_until"),
    ({"labour_charge": "100", "valid_until": "2027-06-01"}, "valid_until"),
])
def test_quote_form_is_checked(form, field):
    part = add_part()
    form = {k: v.replace("{part}", str(part["part_id"])) for k, v in form.items()}
    with pytest.raises(ValidationError) as exc:
        quote_service.save_quote(diagnosing_job()["job_id"], form, staff("Technician"), send=True)
    assert field in exc.value.errors


def test_quote_takes_each_part_price_from_the_parts_list():
    part = add_part(price="1234.50")
    view = send_quote(diagnosing_job(), [(part, 2)], labour="0")
    assert view["items"][0]["unit_price"] == 123450
    assert view["taxable"] == 246900


# ---- revising a quote (UC8 flow 5b) ------------------------------------------------------------

def test_uc8_5b_revised_quote_replaces_the_sent_one_and_releases_its_parts():
    part = add_part(stock=5)
    job = diagnosing_job()
    first = send_quote(job, [(part, 2)])
    assert parts_service.get_part(part["part_id"])["reserved_quantity"] == 2
    second = send_quote(job, [(part, 1)], labour="700")
    assert quote_dao.get_by_id(first["quote"]["quote_id"])["quote_status"] == "Replaced"
    assert second["quote"]["quote_status"] == "Sent" and second["revision"] == 2
    assert parts_service.get_part(part["part_id"])["reserved_quantity"] == 1
    assert status_service.history(job["job_id"])[-1]["to_status"] == "Quote sent"


def test_uc8_5b_a_revised_quote_cannot_be_kept_as_a_draft():
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    with pytest.raises(ValidationError):
        quote_service.save_quote(job["job_id"], quote_form(labour="600"), staff("Technician"))


def test_decision_from_a_page_showing_the_old_quote_is_refused():
    job = diagnosing_job()
    old = send_quote(job, [], labour="500")["quote"]["quote_id"]
    send_quote(job, [], labour="900")
    with pytest.raises(ValidationError) as exc:
        quote_service.record_decision(job["job_id"], "Approved", "By phone", "",
                                      staff("Front desk"), quote_id=old)
    assert "revised" in exc.value.errors["decision"]


def test_acn5_1_a_send_that_fails_part_way_stores_nothing(monkeypatch):
    part = add_part(stock=5)
    job = diagnosing_job()

    def broken(*args, **kwargs):
        raise RuntimeError("disk full")
    monkeypatch.setattr(quote_service.status_service, "change_status", broken)
    with pytest.raises(RuntimeError):
        send_quote(job, [(part, 2)])
    assert get_db().execute("SELECT COUNT(*) FROM Quote").fetchone()[0] == 0
    assert parts_service.get_part(part["part_id"])["reserved_quantity"] == 0


# ---- the pages ---------------------------------------------------------------------------------

def test_job_page_leaves_quote_sent_to_the_quote_section(tech_client):
    job = diagnosing_job()
    page = tech_client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "Prepare quote" in page and '<option value="Quote sent"' not in page
    resp = tech_client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Quote sent"})
    assert resp.status_code == 400 and "sending it moves the job" in resp.get_data(as_text=True)


def test_technician_prepares_and_sends_a_quote_on_the_quote_page(tech_client):
    part = add_part(stock=3)
    job = diagnosing_job()
    assert tech_client.get(f"/jobs/{job['job_id']}/quote").status_code == 200
    resp = tech_client.post(f"/jobs/{job['job_id']}/quote",
                            data={**quote_form([(part, 1)]), "action": "send"})
    assert resp.status_code == 302
    page = tech_client.get(resp.headers["Location"]).get_data(as_text=True)
    assert "Quote sent: the customer pays \u20b93,540.00" in page
    assert "Reserved" in page and "Revise quote" in page


def test_quote_page_shows_errors_and_keeps_the_form(tech_client):
    job = diagnosing_job()
    resp = tech_client.post(f"/jobs/{job['job_id']}/quote",
                            data={"labour_charge": "-5", "action": "send"})
    assert resp.status_code == 400
    page = resp.get_data(as_text=True)
    assert "cannot be negative" in page and 'value="-5"' in page


def test_front_desk_records_the_decision_on_the_job_page(client):
    job = diagnosing_job()
    quote_id = send_quote(job, [], labour="500")["quote"]["quote_id"]
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "Customer's decision" in page
    resp = client.post(f"/jobs/{job['job_id']}/quote/decision",
                       data={"decision": "Approved", "how": "In person", "quote_id": quote_id},
                       follow_redirects=True)
    assert "Decision recorded" in resp.get_data(as_text=True)
    assert status_service.history(job["job_id"])[-1]["to_status"] == "In repair"


def test_decision_without_how_shows_the_error_on_the_job_page(client):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    resp = client.post(f"/jobs/{job['job_id']}/quote/decision", data={"decision": "Approved"})
    assert resp.status_code == 400 and "how the customer answered" in resp.get_data(as_text=True)


def test_job_page_offers_no_manual_decision_while_a_quote_is_sent(client):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    resp = client.post(f"/jobs/{job['job_id']}/status",
                       data={"to_status": "In repair", "note": "ok"})
    assert resp.status_code == 400 and "decision on the quote" in resp.get_data(as_text=True)


def test_role_checks_on_the_quote_pages(client, tech_client):
    job = diagnosing_job()
    assert client.get(f"/jobs/{job['job_id']}/quote").status_code == 403
    send_quote(job, [], labour="500")
    resp = tech_client.post(f"/jobs/{job['job_id']}/quote/decision",
                            data={"decision": "Approved", "how": "By phone"})
    assert resp.status_code == 403


def test_jobs_from_increment_1_keep_their_manual_moves():
    """A job moved to Quote sent before Increment 2 has no quote, so the job page may move it."""
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    force_status(job["job_id"], "Quote sent")
    assert [to for to, _ in status_service.manual_next(status_service.job_card_dao.get_by_id(
        job["job_id"]))] == ["In repair", "Awaiting parts", "Returned unrepaired"]


def test_quote_valid_until_is_a_date():
    view = send_quote(diagnosing_job(), [], labour="500")
    assert date.fromisoformat(view["quote"]["valid_until"]) > TODAY
