"""Increment 2: parts stock, reservations and reorder lists (FR8 to FR10, BR11; AC8.1 to
AC10.3; UC10, UC11)."""
import pytest

from rsms.data_access import purchase_order_dao, quote_dao
from rsms.data_access.db import get_db
from rsms.services import parts_service, quote_service, status_service
from rsms.services.errors import ForbiddenError, ValidationError

from .conftest import staff_id
from .inc2 import (add_part, add_supplier, approve, diagnosing_job, send_quote, staff)

pytestmark = pytest.mark.usefixtures("ctx")


def free(part):
    return parts_service.get_part(part["part_id"])["free_quantity"]


def stock(part):
    p = parts_service.get_part(part["part_id"])
    return p["stock_quantity"], p["reserved_quantity"]


# ---- FR8: the parts list (AC8.1 to AC8.4) ------------------------------------------------------

def part_form(supplier, **overrides):
    form = {"part_name": "Battery, iPhone 11", "supplier_id": str(supplier["supplier_id"]),
            "hsn_code": "85076000", "unit_price": "1450", "stock_quantity": "4",
            "reorder_level": "2"}
    form.update(overrides)
    return form


@pytest.mark.parametrize("field,value", [("unit_price", "-1"), ("stock_quantity", "-3"),
                                         ("reorder_level", "-1"), ("hsn_code", "85A7"),
                                         ("hsn_code", "123"), ("part_name", ""),
                                         ("supplier_id", "99"), ("unit_price", "10.555")])
def test_ac8_1_negative_or_bad_values_are_refused(field, value):
    supplier = add_supplier()
    with pytest.raises(ValidationError) as exc:
        parts_service.save_part(part_form(supplier, **{field: value}), staff("Owner"))
    assert field in exc.value.errors
    assert parts_service.list_parts() == []


def test_ac8_1_valid_values_are_saved():
    part = parts_service.save_part(part_form(add_supplier()), staff("Owner"))
    assert (part["part_name"], part["unit_price"], part["stock_quantity"],
            part["reorder_level"]) == ("Battery, iPhone 11", 145000, 4, 2)


def test_ac8_1_editing_changes_details_but_not_stock_and_records_a_price_change():
    part = add_part(stock=5, price="2500")
    edited = parts_service.save_part(part_form(add_supplier(), unit_price="2600",
                                               stock_quantity="99"), staff("Owner"),
                                     part["part_id"])
    assert edited["unit_price"] == 260000 and edited["stock_quantity"] == 5
    assert edited["price_changed_at"] == "2026-12-09 10:30:00"


def test_ac8_2_low_parts_are_marked_and_listed_first():
    add_part("A healthy part", stock=10, reorder=2)
    low = add_part("Z low part", stock=2, reorder=2)
    parts = parts_service.list_parts()
    assert [p["part_name"] for p in parts] == ["Z low part", "A healthy part"]
    assert parts[0]["is_low"] and not parts[1]["is_low"]
    assert low["is_low"]


def test_ac8_2_reserved_stock_counts_against_the_reorder_level():
    part = add_part(stock=4, reorder=2)
    assert not parts_service.get_part(part["part_id"])["is_low"]
    send_quote(diagnosing_job(), [(part, 2)])
    assert parts_service.get_part(part["part_id"])["is_low"]


def test_ac8_2_parts_page_marks_low_parts(tech_client):
    add_part("Charging port", stock=0, reorder=1)
    page = tech_client.get("/parts").get_data(as_text=True)
    assert "LOW" in page and "Charging port" in page


def test_ac8_3_a_delivery_of_10_adds_10_to_stock():
    part = add_part(stock=3)
    parts_service.record_delivery(part["part_id"], "10", staff("Owner"))
    assert stock(part) == (13, 0)


@pytest.mark.parametrize("qty", ["0", "-2", "ten", ""])
def test_ac8_3_a_delivery_must_be_a_whole_number_above_zero(qty):
    part = add_part(stock=3)
    with pytest.raises(ValidationError):
        parts_service.record_delivery(part["part_id"], qty, staff("Owner"))
    assert stock(part) == (3, 0)


@pytest.mark.parametrize("role", ["Front desk", "Technician"])
def test_ac8_4_only_the_owner_edits_parts_and_prices(role):
    part = add_part()
    with pytest.raises(ForbiddenError):
        parts_service.save_part(part_form(add_supplier()), staff(role), part["part_id"])
    with pytest.raises(ForbiddenError):
        parts_service.record_delivery(part["part_id"], "5", staff(role))
    with pytest.raises(ForbiddenError):
        parts_service.save_supplier({"supplier_name": "X", "phone": "9000000000"}, staff(role))


@pytest.mark.parametrize("url", ["/parts/new", "/parts/{part}", "/suppliers", "/suppliers/new",
                                 "/reorders"])
def test_ac8_4_owner_pages_are_refused_to_other_roles(client, tech_client, url):
    part = add_part()
    url = url.format(part=part["part_id"])
    assert client.get(url).status_code == 403
    assert tech_client.get(url).status_code == 403
    if url != "/suppliers":                                    # a list page takes no POST
        assert client.post(url, data={"unit_price": "1"}).status_code == 403


def test_ac8_4_everyone_sees_the_parts_list_but_only_the_owner_gets_edit_links(
        client, owner_client):
    add_part("Speaker")
    assert "Add part" not in client.get("/parts").get_data(as_text=True)
    assert "Add part" in owner_client.get("/parts").get_data(as_text=True)


def test_owner_adds_a_supplier_and_a_part_on_the_pages(owner_client):
    resp = owner_client.get("/parts/new")
    assert resp.status_code == 302 and "/suppliers/new" in resp.headers["Location"]
    owner_client.post("/suppliers/new", data={"supplier_name": "Lamington Road Traders",
                                              "phone": "+91 98200 00000"})
    supplier = parts_service.list_suppliers()[0]
    resp = owner_client.post("/parts/new", data=part_form(supplier))
    assert resp.status_code == 302
    resp = owner_client.post("/parts/new", data=part_form(supplier, unit_price="-5"))
    assert resp.status_code == 400 and "cannot be negative" in resp.get_data(as_text=True)


@pytest.mark.parametrize("field,value", [("supplier_name", ""), ("phone", ""),
                                         ("phone", "call me"), ("email", "not-an-email")])
def test_supplier_form_is_checked(field, value):
    form = {"supplier_name": "Spares Co", "phone": "9000000000", "email": "", field: value}
    with pytest.raises(ValidationError) as exc:
        parts_service.save_supplier(form, staff("Owner"))
    assert field in exc.value.errors


# ---- FR9 and BR11: reservations (AC9.1 to AC9.5) -----------------------------------------------

def test_ac9_1_sending_a_quote_for_2_of_5_free_leaves_3_free():
    part = add_part(stock=5)
    view = send_quote(diagnosing_job(), [(part, 2)])
    assert stock(part) == (5, 2) and free(part) == 3
    assert view["items"][0]["is_reserved"] == 1


def test_ac9_2_a_part_with_no_free_stock_is_to_order_and_approval_waits_for_it():
    part = add_part(stock=0)
    job = diagnosing_job()
    view = send_quote(job, [(part, 1)])
    assert stock(part) == (0, 0)
    assert [line["state"] for line in view["lines"] if line["kind"] == "Part"] == ["To order"]
    assert approve(job)["status"] == "Awaiting parts"


def test_ac9_2_only_the_lines_without_stock_are_to_order():
    have, lack = add_part("Screen", stock=2), add_part("Frame", stock=0)
    job = diagnosing_job()
    view = send_quote(job, [(have, 1), (lack, 1)])
    assert [i["is_reserved"] for i in view["items"]] == [1, 0]
    assert stock(have) == (2, 1)


def test_ac9_3_rejecting_releases_every_reservation():
    a, b = add_part("Screen", stock=3), add_part("Battery", stock=3)
    job = diagnosing_job()
    send_quote(job, [(a, 1), (b, 2)])
    quote_service.record_decision(job["job_id"], "Rejected", "By phone", "", staff("Front desk"))
    assert stock(a) == (3, 0) and stock(b) == (3, 0)


def test_ac9_3_replacing_releases_the_old_reservations():
    part = add_part(stock=3)
    job = diagnosing_job()
    send_quote(job, [(part, 3)])
    send_quote(job, [], labour="800")
    assert stock(part) == (3, 0)


def test_ac9_3_a_job_returned_unrepaired_from_the_job_page_holds_no_parts():
    part = add_part(stock=3)
    job = diagnosing_job()
    quote_service.save_quote(job["job_id"], {"part_0": str(part["part_id"]), "qty_0": "1"},
                             staff("Technician"))
    status_service.request_change(job["job_id"], "Returned unrepaired", staff_id("Technician"),
                                  note="Board damaged by water")
    assert stock(part) == (3, 0)


def test_ac9_4_moving_to_testing_uses_the_reserved_parts():
    part = add_part(stock=5)
    job = diagnosing_job()
    send_quote(job, [(part, 2)])
    approve(job)
    status_service.request_change(job["job_id"], "Testing", staff_id("Technician"))
    assert stock(part) == (3, 0)


def test_ac9_4_a_failed_test_and_second_repair_do_not_use_the_parts_twice():
    part = add_part(stock=5)
    job = diagnosing_job()
    send_quote(job, [(part, 2)])
    approve(job)
    tech = staff_id("Technician")
    status_service.request_change(job["job_id"], "Testing", tech)
    status_service.request_change(job["job_id"], "In repair", tech, note="Touch still dead")
    status_service.request_change(job["job_id"], "Testing", tech)
    assert stock(part) == (3, 0)


def test_ac9_5_a_delivery_goes_to_the_older_waiting_job_first():
    part = add_part(stock=0)
    older, newer = diagnosing_job(), diagnosing_job(phone="9123456780")
    for job in (older, newer):
        send_quote(job, [(part, 1)])
        approve(job)
    served = parts_service.record_delivery(part["part_id"], "1", staff("Owner"))
    assert served == [older["job_number"]]
    reserved = {q["job_id"]: quote_dao.list_items(q["quote_id"])[0]["is_reserved"]
                for q in (quote_dao.get_live_for_job(older["job_id"]),
                          quote_dao.get_live_for_job(newer["job_id"]))}
    assert reserved == {older["job_id"]: 1, newer["job_id"]: 0}
    assert stock(part) == (1, 1)


def test_br11_awaiting_parts_moves_to_in_repair_only_once_the_parts_are_reserved(client):
    part = add_part("Back glass", stock=0)
    job = diagnosing_job()
    send_quote(job, [(part, 1)])
    approve(job)
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "In repair"})
    assert resp.status_code == 400 and "Still waiting for Back glass" in resp.get_data(as_text=True)
    parts_service.record_delivery(part["part_id"], "2", staff("Owner"))
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "In repair"})
    assert resp.status_code == 302


def test_br11_the_database_refuses_more_reserved_than_in_stock():
    import sqlite3
    part = add_part(stock=1)
    with pytest.raises(sqlite3.IntegrityError):
        get_db().execute("UPDATE Part SET reserved_quantity = 2 WHERE part_id = ?",
                         (part["part_id"],))


# ---- FR10: reorder lists (AC10.1 to AC10.3) ----------------------------------------------------

def test_ac10_1_one_draft_list_per_supplier_holds_exactly_the_parts_to_reorder():
    s1, s2 = add_supplier("Alpha Spares"), add_supplier("Beta Parts", "9000000002")
    low = add_part("Battery", stock=1, reorder=2, supplier=s1)
    add_part("Screen", stock=9, reorder=2, supplier=s1)                 # healthy: not listed
    waited = add_part("Camera", stock=0, reorder=0, supplier=s2)
    job = diagnosing_job()
    send_quote(job, [(waited, 1)])
    approve(job)
    candidates = parts_service.reorder_candidates()
    assert [(g["supplier_name"], [l["part"]["part_name"] for l in g["lines"]])
            for g in candidates] == [("Alpha Spares", ["Battery"]), ("Beta Parts", ["Camera"])]
    camera = candidates[1]["lines"][0]
    assert camera["jobs"] == job["job_number"] and camera["suggested"] == 1
    form = {f"include_{p['part_id']}": "1" for p in (low, waited)}
    form.update({f"qty_{low['part_id']}": "6", f"qty_{waited['part_id']}": "2"})
    made = parts_service.create_reorder_lists(form, staff("Owner"))
    orders = {purchase_order_dao.get_by_id(o)["supplier_name"]:
              [(i["part_name"], i["quantity_ordered"]) for i in purchase_order_dao.list_items(o)]
              for o in made}
    assert orders == {"Alpha Spares": [("Battery", 6)], "Beta Parts": [("Camera", 2)]}
    assert all(purchase_order_dao.get_by_id(o)["order_status"] == "Draft" for o in made)
    assert parts_service.reorder_candidates() == []           # not ordered twice


def test_ac10_1_an_unticked_line_is_left_out():
    s1 = add_supplier()
    a, b = add_part("A", stock=0, supplier=s1), add_part("B", stock=0, supplier=s1)
    made = parts_service.create_reorder_lists(
        {f"include_{a['part_id']}": "1", f"qty_{a['part_id']}": "3",
         f"qty_{b['part_id']}": "3"}, staff("Owner"))
    assert [i["part_name"] for i in purchase_order_dao.list_items(made[0])] == ["A"]


def test_ac10_2_nothing_to_reorder_says_so(owner_client):
    add_part(stock=10, reorder=2)
    assert parts_service.reorder_candidates() == []
    page = owner_client.get("/reorders").get_data(as_text=True)
    assert "Nothing needs reordering" in page


def test_ac10_3_recording_the_delivery_of_a_sent_list_marks_it_received(owner_client):
    part = add_part("Battery", stock=0, reorder=1)
    owner_client.post("/reorders", data={f"include_{part['part_id']}": "1",
                                         f"qty_{part['part_id']}": "5"})
    order = parts_service.list_orders()[0]
    oid = order["purchase_order_id"]
    item = purchase_order_dao.list_items(oid)[0]
    resp = owner_client.post(f"/reorders/{oid}/receive", data={})
    assert purchase_order_dao.get_by_id(oid)["order_status"] == "Draft"    # send it first
    owner_client.post(f"/reorders/{oid}/sent")
    assert purchase_order_dao.get_by_id(oid)["order_status"] == "Sent"
    resp = owner_client.post(f"/reorders/{oid}/receive",
                             data={f"received_{item['purchase_order_item_id']}": "4"})
    assert resp.status_code == 302
    assert purchase_order_dao.get_by_id(oid)["order_status"] == "Received"
    assert purchase_order_dao.list_items(oid)[0]["quantity_received"] == 4
    assert stock(part) == (4, 0)
    owner_client.post(f"/reorders/{oid}/receive", data={})
    assert stock(part) == (4, 0)                              # not recorded twice


def test_ac10_3_a_list_delivery_goes_to_waiting_jobs():
    part = add_part(stock=0, reorder=0)
    job = diagnosing_job()
    send_quote(job, [(part, 2)])
    approve(job)
    [oid] = parts_service.create_reorder_lists(
        {f"include_{part['part_id']}": "1", f"qty_{part['part_id']}": "2"}, staff("Owner"))
    parts_service.mark_order_sent(oid, staff("Owner"))
    served = parts_service.receive_order(oid, {}, staff("Owner"))
    assert served == [job["job_number"]] and stock(part) == (2, 2)


def test_reorder_list_needs_at_least_one_line():
    add_part(stock=0)
    with pytest.raises(ValidationError) as exc:
        parts_service.create_reorder_lists({}, staff("Owner"))
    assert "lines" in exc.value.errors


# ---- the owner's pages ---------------------------------------------------------------------------

def test_owner_edits_a_part_and_records_a_delivery_on_its_page(owner_client):
    part = add_part("Earpiece", stock=1, reorder=0)
    page = owner_client.get(f"/parts/{part['part_id']}").get_data(as_text=True)
    assert "Record a delivery" in page and 'value="Earpiece"' in page
    resp = owner_client.post(f"/parts/{part['part_id']}/delivery", data={"quantity": "ten"},
                             follow_redirects=True)
    assert "whole number" in resp.get_data(as_text=True) and stock(part) == (1, 0)
    resp = owner_client.post(f"/parts/{part['part_id']}/delivery", data={"quantity": "4"},
                             follow_redirects=True)
    assert "Delivery of Earpiece recorded" in resp.get_data(as_text=True)
    assert stock(part) == (5, 0)
    assert owner_client.get("/parts/999").status_code == 404
    assert owner_client.post("/parts/999/delivery", data={"quantity": "1"}).status_code == 404


def test_delivery_page_says_which_jobs_got_the_part(owner_client):
    part = add_part("Back glass", stock=0)
    job = diagnosing_job()
    send_quote(job, [(part, 1)])
    approve(job)
    resp = owner_client.post(f"/parts/{part['part_id']}/delivery", data={"quantity": "1"},
                             follow_redirects=True)
    assert f"Reserved for {job['job_number']}" in resp.get_data(as_text=True)


def test_owner_edits_a_supplier(owner_client):
    supplier = add_supplier("Old Name")
    page = owner_client.get(f"/suppliers/{supplier['supplier_id']}").get_data(as_text=True)
    assert 'value="Old Name"' in page
    resp = owner_client.post(f"/suppliers/{supplier['supplier_id']}",
                             data={"supplier_name": "New Name", "phone": "9000000009"})
    assert resp.status_code == 302
    assert "New Name" in owner_client.get("/suppliers").get_data(as_text=True)
    resp = owner_client.post(f"/suppliers/{supplier['supplier_id']}",
                             data={"supplier_name": "", "phone": "9000000009"})
    assert resp.status_code == 400
    assert owner_client.get("/suppliers/999").status_code == 404


def test_reorder_pages_from_draft_to_received(owner_client):
    part = add_part("Battery", stock=0, reorder=2)
    page = owner_client.get("/reorders").get_data(as_text=True)
    assert "To reorder, by supplier" in page and "Low stock" in page
    resp = owner_client.post("/reorders", data={f"include_{part['part_id']}": "1",
                                                f"qty_{part['part_id']}": "0"})
    assert resp.status_code == 400
    resp = owner_client.post("/reorders", data={f"include_{part['part_id']}": "1",
                                                f"qty_{part['part_id']}": "4"},
                             follow_redirects=True)
    assert "1 reorder list saved as Draft" in resp.get_data(as_text=True)
    oid = parts_service.list_orders()[0]["purchase_order_id"]
    page = owner_client.get(f"/reorders/{oid}").get_data(as_text=True)
    assert "Mark as sent" in page and "9000000001" in page
    owner_client.post(f"/reorders/{oid}/sent")
    resp = owner_client.post(f"/reorders/{oid}/sent", follow_redirects=True)
    assert "already Sent" in resp.get_data(as_text=True)
    assert "Record delivery" in owner_client.get(f"/reorders/{oid}").get_data(as_text=True)
    owner_client.post(f"/reorders/{oid}/receive", data={})
    page = owner_client.get("/reorders").get_data(as_text=True)
    assert "Received" in page
    assert owner_client.get("/reorders/999").status_code == 404
