"""Increment 2: bills (FR11, BR13, BR15 to BR17; AC11.1 to AC11.7; UC12)."""
import re
import sqlite3
from datetime import date, datetime

import pytest

from rsms import create_app
from rsms.data_access import invoice_dao, job_card_dao
from rsms.data_access.db import get_db
from rsms.services import billing_service, clock, money, quote_service, status_service
from rsms.services.errors import ForbiddenError, ValidationError

from .conftest import staff_id
from .inc2 import (add_part, diagnosing_job, payments, ready_job, send_quote, set_shop, staff)

pytestmark = pytest.mark.usefixtures("ctx")


def issue(job, *pairs, **extra):
    """Issue a bill for a job with these payments, as the front desk, confirmed."""
    return billing_service.issue_bill(job["job_id"], payments(*pairs, confirmed="yes", **extra),
                                      staff("Front desk"))


def returned_job(device_type="Phone"):
    """A job whose device could not be repaired."""
    job = diagnosing_job(device_type=device_type)
    return status_service.request_change(job["job_id"], "Returned unrepaired",
                                         staff_id("Technician"), note="Board beyond repair")


# ---- AC11.1: the bill equals the approved quote ------------------------------------------------

def test_ac11_1_bill_lines_and_total_equal_the_approved_quote():
    set_shop()
    job = ready_job(add_part("Screen, Galaxy A54", price="2500"), labour="500")
    quote = quote_service.get_live_quote(job["job_id"])
    bill = billing_service.prepare_bill(job["job_id"])
    assert [(l["line_type"], l["quantity"], l["unit_price"]) for l in bill["lines"]] == \
        [("Part", 1, 250000), ("Labour", 1, 50000)]
    assert (bill["taxable"], bill["cgst"], bill["sgst"], bill["total"]) == \
        (quote["taxable"], quote["cgst"], quote["sgst"], quote["total"]) == \
        (300000, 27000, 27000, 354000)


def test_ac11_1_the_quoted_price_is_billed_even_if_the_part_price_changed_since():
    set_shop()
    part = add_part(price="2500")
    job = ready_job(part)
    from rsms.services import parts_service
    form = {"part_name": part["part_name"], "supplier_id": str(part["supplier_id"]),
            "hsn_code": part["hsn_code"], "unit_price": "2800", "reorder_level": "1"}
    parts_service.save_part(form, staff("Owner"), part["part_id"])
    assert billing_service.prepare_bill(job["job_id"])["lines"][0]["unit_price"] == 250000


@pytest.mark.parametrize("device,sac", [("Phone", "998716"), ("Tablet", "998716"),
                                        ("Laptop", "998713")])
def test_br15_labour_carries_the_sac_for_the_device_and_parts_their_hsn(device, sac):
    set_shop()
    job = ready_job(add_part(hsn="85177900"), device_type=device)
    lines = billing_service.prepare_bill(job["job_id"])["lines"]
    assert [l["hsn_or_sac"] for l in lines] == ["85177900", sac]


# ---- AC11.2: every particular of rule 46 -------------------------------------------------------

def test_ac11_2_issued_bill_shows_every_particular_in_br15(client):
    set_shop()
    job = ready_job(add_part("Screen, Galaxy A54", price="2500"), labour="500")
    issue(job, ("3540", "UPI"), recipient_name="Anita Rao",
          recipient_address="Flat 4, Begumpet, Hyderabad")
    page = client.get(f"/jobs/{job['job_id']}/bill/print").get_data(as_text=True)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    checklist = [
        "Tax invoice",                                     # rule 46: the words "Tax invoice"
        "Sai Mobile Care", "12 Ameerpet Main Road, Hyderabad",
        "GSTIN: 36ABCDE1234F1Z5",                          # supplier's name, address, GSTIN
        "INV-2627-0001",                                   # consecutive number, 16 at most
        "09/12/2026",                                      # date of issue
        "Anita Rao", "Flat 4, Begumpet, Hyderabad",        # recipient, when asked or >= 50,000
        "Screen, Galaxy A54", "85177900", "998716",        # description, HSN, SAC
        "\u20b92,500.00", "\u20b9500.00",                  # unit prices, taxable values
        "CGST @ 9% \u20b9270.00", "SGST @ 9% \u20b9270.00",  # rates and amounts
        "Total \u20b93,540.00",
        "Reverse charge: No",
        "Authorised signatory",                            # signature
        "State: Telangana (36)",
    ]
    missing = [item for item in checklist if item not in text]
    assert missing == []


# ---- AC11.3: invoice numbers by financial year --------------------------------------------------

@pytest.mark.parametrize("day,prefix", [(date(2026, 12, 9), "INV-2627-"),
                                        (date(2027, 3, 31), "INV-2627-"),
                                        (date(2027, 4, 1), "INV-2728-"),
                                        (date(2099, 4, 1), "INV-9900-")])
def test_ac11_3_financial_year_runs_from_1_april(day, prefix):
    assert billing_service.financial_year_prefix(day) == prefix
    assert len(billing_service.make_invoice_number(day, 9999)) <= 16


def test_ac11_3_numbers_run_on_within_a_year_and_restart_on_1_april(monkeypatch):
    set_shop()
    part = add_part(stock=10)
    jobs = [ready_job(part, phone=f"98765432{n:02d}") for n in range(4)]
    numbers = []
    for job, when in zip(jobs, [datetime(2027, 3, 31, 18, 0), datetime(2027, 3, 31, 19, 30),
                                datetime(2027, 4, 1, 10, 0), datetime(2027, 4, 1, 11, 0)]):
        monkeypatch.setattr(clock, "now", lambda when=when: when)
        numbers.append(issue(job, ("3540", "Cash"))["invoice"]["invoice_number"])
    assert numbers == ["INV-2627-0001", "INV-2627-0002", "INV-2728-0001", "INV-2728-0002"]
    assert len(set(numbers)) == 4 and all(len(n) <= 16 for n in numbers)


# ---- AC11.4: confirmation, and an issued bill never changes ---------------------------------

def test_ac11_4_a_bill_is_issued_only_after_the_confirmation_step():
    set_shop()
    job = ready_job()
    with pytest.raises(ValidationError) as exc:
        billing_service.issue_bill(job["job_id"], payments(("3540", "Cash")), staff("Front desk"))
    assert "confirm" in exc.value.errors["bill"]
    assert invoice_dao.get_for_job(job["job_id"]) is None


def test_ac11_4_an_issued_bill_cannot_be_changed_deleted_or_issued_again():
    set_shop()
    job = ready_job()
    bill = issue(job, ("3540", "Cash"))
    db = get_db()
    for statement in ("UPDATE Invoice SET recipient_name = 'X'", "DELETE FROM Invoice",
                      "UPDATE InvoiceItem SET unit_price = 1", "DELETE FROM InvoiceItem",
                      "UPDATE Payment SET amount = 1", "DELETE FROM Payment"):
        with pytest.raises(sqlite3.IntegrityError, match="BR16"):
            db.execute(statement)
    db.rollback()
    with pytest.raises(ValidationError):
        issue(job, ("3540", "Cash"))
    assert billing_service.get_bill(job["job_id"])["total"] == bill["total"] == 354000


def test_ac11_4_the_bill_page_offers_no_edit_once_issued(client):
    set_shop()
    job = ready_job()
    issue(job, ("3540", "Cash"))
    resp = client.get(f"/jobs/{job['job_id']}/bill")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/bill/print")
    resp = client.post(f"/jobs/{job['job_id']}/bill",
                       data=payments(("1", "Cash"), action="issue", confirmed="yes"))
    assert resp.status_code == 302                    # sent back to the job: already billed
    assert billing_service.get_bill(job["job_id"])["paid"] == 354000
    page = client.get(f"/jobs/{job['job_id']}/bill/print").get_data(as_text=True)
    assert "Edit" not in page and "Delete" not in page


def test_ac11_4_check_then_confirm_on_the_pages(client):
    set_shop()
    job = ready_job()
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "Bill the customer" in page
    resp = client.post(f"/jobs/{job['job_id']}/bill",
                       data=payments(("2000", "UPI"), ("1540", "Cash"), action="check"))
    page = resp.get_data(as_text=True)
    assert resp.status_code == 200 and "Issue bill" in page and "Go back and correct" in page
    assert invoice_dao.get_for_job(job["job_id"]) is None        # nothing issued yet
    hidden = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', page))
    hidden.pop("csrf_token")
    back = client.post(f"/jobs/{job['job_id']}/bill", data={**hidden, "action": "back"})
    assert 'value="2000"' in back.get_data(as_text=True)          # UC12 flow 5a
    resp = client.post(f"/jobs/{job['job_id']}/bill", data={**hidden, "action": "issue"},
                       follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert "Bill INV-2627-0001 issued" in page and "Tax invoice" in page


# ---- AC11.5: payments -----------------------------------------------------------------------------

def test_ac11_5_upi_and_cash_that_add_up_pay_the_bill_and_close_the_job():
    set_shop()
    job = ready_job()
    bill = issue(job, ("2000", "UPI"), ("1540", "Cash"))
    assert [(p["payment_mode"], p["amount"]) for p in bill["payments"]] == \
        [("UPI", 200000), ("Cash", 154000)]
    assert bill["paid"] == bill["total"] == 354000
    job = job_card_dao.get_by_id(job["job_id"])
    assert job["status"] == "Closed" and job["closed_at"] == "2026-12-09 10:30:00"
    last = status_service.history(job["job_id"])[-1]
    assert last["note"] == ("Bill INV-2627-0001 issued for \u20b93,540.00; paid by "
                            "UPI \u20b92,000.00, Cash \u20b91,540.00")


@pytest.mark.parametrize("pairs", [[("2000", "UPI")], [("2000", "UPI"), ("2000", "Cash")],
                                   [("3540.01", "Card")], []])
def test_ac11_5_payments_that_do_not_add_up_are_refused(pairs):
    set_shop()
    job = ready_job()
    with pytest.raises(ValidationError):
        issue(job, *pairs)
    assert invoice_dao.get_for_job(job["job_id"]) is None
    assert job_card_dao.get_by_id(job["job_id"])["status"] == "Ready for pickup"


@pytest.mark.parametrize("pair,field", [(("-5", "Cash"), "amount_0"), (("0", "Cash"), "amount_0"),
                                        (("3540", "Cheque"), "mode_0")])
def test_ac11_5_each_payment_is_checked(pair, field):
    set_shop()
    with pytest.raises(ValidationError) as exc:
        billing_service.check_bill(ready_job()["job_id"], payments(pair))
    assert field in exc.value.errors


def test_ready_for_pickup_closes_through_the_bill_not_the_status_form(client):
    set_shop()
    job = ready_job()
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Closed"})
    assert resp.status_code == 400 and "issuing the bill closes it" in resp.get_data(as_text=True)


def test_a_job_from_increment_1_without_a_quote_still_closes_from_the_status_form(client):
    from .conftest import force_status, make_job
    job = make_job()
    force_status(job["job_id"], "Ready for pickup")
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Closed"})
    assert resp.status_code == 302


# ---- AC11.6: diagnosis charge (BR17) -----------------------------------------------------------

def test_ac11_6_a_device_returned_unrepaired_is_billed_one_diagnosis_line():
    set_shop(diagnosis_charge="200")
    job = returned_job()
    bill = billing_service.prepare_bill(job["job_id"])
    assert [(l["line_type"], l["unit_price"], l["hsn_or_sac"]) for l in bill["lines"]] == \
        [("Diagnosis", 20000, "998716")]
    assert bill["total"] == 23600
    issued = issue(job, ("236", "Cash"))
    assert issued["invoice"]["invoice_number"] == "INV-2627-0001"
    assert job_card_dao.get_by_id(job["job_id"])["status"] == "Closed"


def test_ac11_6_the_charge_can_be_waived_with_a_note_and_the_job_closes_without_a_bill(client):
    set_shop(diagnosis_charge="200")
    job = returned_job("Laptop")
    resp = client.post(f"/jobs/{job['job_id']}/waive", data={"waive_note": ""})
    assert resp.status_code == 400 and "Say why" in resp.get_data(as_text=True)
    resp = client.post(f"/jobs/{job['job_id']}/waive",
                       data={"waive_note": "Regular customer, owner agreed"})
    assert resp.status_code == 302
    assert job_card_dao.get_by_id(job["job_id"])["status"] == "Closed"
    assert invoice_dao.get_for_job(job["job_id"]) is None
    assert status_service.history(job["job_id"])[-1]["note"] == \
        "Diagnosis charge waived: Regular customer, owner agreed"


def test_ac11_6_with_a_charge_the_status_form_does_not_close_the_job(client):
    set_shop(diagnosis_charge="200")
    job = returned_job()
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Closed"})
    assert resp.status_code == 400 and "diagnosis charge" in resp.get_data(as_text=True)


def test_ac11_6_with_no_charge_the_job_closes_from_the_status_form_as_before(client):
    set_shop(diagnosis_charge="0")
    job = returned_job()
    with pytest.raises(ValidationError):
        billing_service.prepare_bill(job["job_id"])
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Closed"})
    assert resp.status_code == 302


# ---- AC11.7: name and address from Rs 50,000 ---------------------------------------------------

def test_ac11_7_a_bill_of_50000_or_more_needs_the_customer_name_and_address():
    set_shop()
    board = add_part("Motherboard, ThinkPad T14", price="42372.89", hsn="84733020")
    job = ready_job(board, labour="0", device_type="Laptop")
    bill = billing_service.prepare_bill(job["job_id"])
    assert bill["total"] == 5000001                         # Rs 50,000.01
    with pytest.raises(ValidationError) as exc:
        issue(job, ("50000.01", "Card"))
    assert {"recipient_name", "recipient_address"} <= set(exc.value.errors)
    issued = issue(job, ("50000.01", "Card"), recipient_name="Ravi Kumar",
                   recipient_address="Plot 9, Kukatpally, Hyderabad")
    assert issued["invoice"]["recipient_name"] == "Ravi Kumar"


def test_ac11_7_below_50000_the_name_is_optional():
    set_shop()
    issued = issue(ready_job(), ("3540", "Cash"))
    assert issued["invoice"]["recipient_name"] is None


def test_br15_a_customer_gstin_must_be_valid():
    set_shop()
    job = ready_job()
    with pytest.raises(ValidationError) as exc:
        issue(job, ("3540", "Cash"), recipient_gstin="12345")
    assert "recipient_gstin" in exc.value.errors
    issued = issue(job, ("3540", "Cash"), recipient_gstin="36aaacr5055k1zx")
    assert issued["invoice"]["recipient_gstin"] == "36AAACR5055K1ZX"


def test_br15_no_tax_invoice_without_the_shop_gstin():
    set_shop(shop_gstin="")
    job = ready_job()
    with pytest.raises(ValidationError) as exc:
        issue(job, ("3540", "Cash"))
    assert "GSTIN" in exc.value.errors["bill"]


# ---- roles, settings and the database upgrade -----------------------------------------------

def test_br3_technician_does_not_bill(tech_client):
    set_shop()
    job = ready_job()
    assert tech_client.get(f"/jobs/{job['job_id']}/bill").status_code == 403
    with pytest.raises(ForbiddenError):
        billing_service.issue_bill(job["job_id"], payments(("3540", "Cash"), confirmed="yes"),
                                   staff("Technician"))


@pytest.mark.parametrize("field,value", [("shop_gstin", "36ABCDE1234F1Z"), ("gst_rate", "-1"),
                                         ("gst_rate", "40"), ("gst_rate", "eighteen")])
def test_owner_tax_settings_are_checked(owner_client, field, value):
    from .inc2 import SHOP
    resp = owner_client.post("/settings", data={**SHOP, field: value})
    assert resp.status_code == 400


def test_increment_1_database_gets_the_increment_2_tables(app, tmp_path):
    from .conftest import make_job
    job = make_job()
    db = get_db()
    for trigger in ("trg_payment_no_delete", "trg_payment_no_update", "trg_invoiceitem_no_delete",
                    "trg_invoiceitem_no_update", "trg_invoice_no_delete", "trg_invoice_no_update"):
        db.execute(f"DROP TRIGGER {trigger}")
    for table in ("Payment", "InvoiceItem", "Invoice", "PurchaseOrderItem", "PurchaseOrder",
                  "QuoteItem", "Quote", "Part", "Supplier"):
        db.execute(f"DROP TABLE {table}")
    db.commit()
    again = create_app({**app.config, "TESTING": True})
    with again.app_context():
        names = {r[0] for r in get_db().execute("SELECT name FROM sqlite_master")}
        assert {"Supplier", "Part", "Quote", "QuoteItem", "PurchaseOrder", "PurchaseOrderItem",
                "Invoice", "InvoiceItem", "Payment", "trg_invoice_no_update",
                "uq_quote_live_per_job"} <= names
        assert job_card_dao.get_by_id(job["job_id"])["job_number"] == job["job_number"]


def test_money_never_uses_floating_point():
    source = (billing_service.__file__, money.__file__, quote_service.__file__)
    for path in source:
        assert "float(" not in open(path, encoding="utf-8").read()


def test_bill_and_quote_round_the_same_way():
    """BR13: the amount approved on the quote is the amount billed, for awkward prices too."""
    set_shop()
    part = add_part(price="333.33", stock=10)
    job = diagnosing_job()
    quote = send_quote(job, [(part, 3)], labour="111.11")
    from .inc2 import approve
    approve(job)
    for to in ("Testing", "Ready for pickup"):
        status_service.request_change(job["job_id"], to, staff_id("Technician"))
    assert billing_service.prepare_bill(job["job_id"])["total"] == quote["total"]
