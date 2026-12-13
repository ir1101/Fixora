"""Boundary values that the black-box catalogue (chapter 8, section 8.3) needs and the flow
modules did not already cover: each limit is tried on the edge and one step past it."""
import pytest

from rsms.services.errors import ValidationError
from rsms.services.search_service import search_jobs

from .conftest import make_job


def email_of_length(n):
    return "a" * (n - len("@shop.in")) + "@shop.in"


@pytest.mark.parametrize("length,ok", [(100, True), (101, False)])
def test_email_length_boundary(ctx, length, ok):
    email = email_of_length(length)
    assert len(email) == length
    if ok:
        make_job(email=email)
    else:
        with pytest.raises(ValidationError) as exc:
            make_job(email=email)
        assert "email" in exc.value.errors


@pytest.mark.parametrize("phone,ok", [("6000000000", True), ("9999999999", True),
                                      ("5999999999", False), ("0000000000", False)])
def test_phone_first_digit_boundary(ctx, phone, ok):
    if ok:
        assert make_job(phone=phone)["job_number"]
    else:
        with pytest.raises(ValidationError):
            make_job(phone=phone)


@pytest.mark.parametrize("digits,ok", [("456", False), ("4567", True)])
def test_phone_search_needs_four_digits(ctx, digits, ok):
    make_job(phone="9123456780")
    if ok:
        assert len(search_jobs(digits)) == 1
    else:
        with pytest.raises(ValidationError):
            search_jobs(digits)


def staff_form(**overrides):
    form = {"name": "Meena", "username": "meena", "role": "Technician", "password": "first-password"}
    form.update(overrides)
    return form


@pytest.mark.parametrize("username,ok", [("ab", False), ("abc", True), ("a" * 30, True),
                                         ("a" * 31, False)])
def test_username_length_boundary(owner_client, username, ok):
    resp = owner_client.post("/staff/new", data=staff_form(username=username))
    assert resp.status_code == (302 if ok else 400)


@pytest.mark.parametrize("field,limit", [("name", 100), ("skills", 200)])
def test_staff_text_length_boundary(owner_client, field, limit):
    assert owner_client.post("/staff/new", data=staff_form(
        username="edge", **{field: "x" * limit})).status_code == 302
    assert owner_client.post("/staff/new", data=staff_form(
        username="over", **{field: "x" * (limit + 1)})).status_code == 400


@pytest.mark.parametrize("charge", ["0", "0.01", "100000.00", "1,00,000"])
def test_diagnosis_charge_accepted_on_the_edges(owner_client, charge):
    resp = owner_client.post("/settings", data={"shop_name": "Sai Mobile Care", "shop_address": "",
                                                "shop_phone": "", "diagnosis_charge": charge})
    assert resp.status_code == 302
