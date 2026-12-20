"""Log in, roles, form tokens, sessions and staff accounts (FR1, BR3, NFR4).

Test names give the acceptance criteria they check (chapter 4, section 4.9).
"""
from datetime import timedelta

import pytest

from rsms.data_access import staff_dao
from rsms.data_access.db import get_db
from rsms.services import auth_service, clock, staff_service
from rsms.services.errors import ValidationError

from .conftest import FIXED_NOW, PASSWORD, USERNAMES, logged_in, make_job


def login(client, username, password):
    client.get("/login")
    return client.post("/login", data={"username": username, "password": password})


# ---- AC1.1 to AC1.4: log in and out ---------------------------------------------------------

def test_ac1_1_right_password_opens_board_with_role_menu(app):
    c = app.test_client()
    resp = login(c, "owner", PASSWORD)
    assert resp.status_code == 302 and resp.headers["Location"] == "/"
    page = c.get("/").get_data(as_text=True)
    assert "Job board" in page and "Shop owner" in page
    assert "Staff</a>" in page and "Settings</a>" in page          # the owner's menu


def test_ac1_1_menu_matches_role(app):
    page = logged_in(app, "Technician").get("/").get_data(as_text=True)
    assert "Job board" in page
    assert "New job</a>" not in page and "Staff</a>" not in page and "Settings</a>" not in page


@pytest.mark.parametrize("username,password", [("owner", "wrong-password"),
                                               ("nobody", PASSWORD), ("", "")])
def test_ac1_2_wrong_username_or_password_gives_one_message(app, username, password):
    c = app.test_client()
    resp = login(c, username, password)
    assert resp.status_code == 401
    assert "Wrong username or password." in resp.get_data(as_text=True)
    with c.session_transaction() as s:
        assert "staff_id" not in s
    assert c.get("/").status_code == 302                             # still not logged in


def test_ac1_3_inactive_account_cannot_log_in(app):
    with app.app_context():
        tech = staff_dao.get_by_username("tech1")
        staff_dao.update(tech["staff_id"], tech["name"], tech["role"], tech["skills"], False)
        get_db().commit()
    resp = login(app.test_client(), "tech1", PASSWORD)
    assert resp.status_code == 401 and "Wrong username or password." in resp.get_data(as_text=True)


def test_ac1_3_deactivated_while_logged_in_is_sent_to_login(app):
    c = logged_in(app, "Technician")
    with app.app_context():
        tech = staff_dao.get_by_username("tech1")
        staff_dao.update(tech["staff_id"], tech["name"], tech["role"], tech["skills"], False)
        get_db().commit()
    assert "/login" in c.get("/").headers["Location"]


def test_username_is_not_case_sensitive(app):
    assert login(app.test_client(), "OWNER", PASSWORD).status_code == 302


def test_ac1_4_log_out_ends_the_session(app):
    c = logged_in(app, "Front desk")
    resp = c.post("/logout")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/login")
    for url in ("/", "/jobs/new", "/jobs/1"):
        assert "/login" in c.get(url).headers["Location"]


def test_logout_needs_the_form_token(app):
    c = logged_in(app, "Front desk")
    assert c.post("/logout", csrf=False).status_code == 400
    assert c.get("/").status_code == 200                             # still logged in


@pytest.mark.parametrize("target", ["//evil.example", "/\\evil.example", "https://evil.example"])
def test_login_refuses_off_site_next(app, target):
    c = app.test_client()
    c.get("/login")
    resp = c.post("/login", data={"username": "owner", "password": PASSWORD, "next": target})
    assert resp.headers["Location"] == "/"


def test_login_returns_to_the_page_asked_for(app):
    c = app.test_client()
    resp = c.get("/jobs/new")
    assert resp.headers["Location"] == "/login?next=/jobs/new"
    c.get("/login")
    resp = c.post("/login", data={"username": "frontdesk", "password": PASSWORD,
                                  "next": "/jobs/new"})
    assert resp.headers["Location"] == "/jobs/new"


# ---- AC1.5 and ACN4.2: roles -----------------------------------------------------------------

OWNER_ONLY = ["/staff", "/staff/new", "/staff/1", "/settings"]
DESK_AND_OWNER = ["/jobs/new", "/jobs/{job}/receipt"]
EVERYONE = ["/", "/jobs/{job}", "/account/password"]


@pytest.mark.parametrize("role", ["Front desk", "Technician"])
@pytest.mark.parametrize("url", OWNER_ONLY)
def test_ac1_5_owner_pages_refused_to_other_roles(app, role, url):
    assert logged_in(app, role).get(url).status_code == 403


@pytest.mark.parametrize("url", OWNER_ONLY + DESK_AND_OWNER + EVERYONE)
def test_acn4_2_owner_may_open_every_page(app, url):
    c = logged_in(app, "Owner")
    with app.app_context():
        job = make_job()["job_id"]
    assert c.get(url.format(job=job)).status_code == 200


@pytest.mark.parametrize("url", DESK_AND_OWNER)
def test_acn4_2_technician_cannot_take_in_devices(app, url):
    c = logged_in(app, "Technician")
    with app.app_context():
        job = make_job()["job_id"]
    assert c.get(url.format(job=job)).status_code == 403


def test_acn4_2_technician_cannot_post_a_new_job(app):
    from .conftest import job_form
    c = logged_in(app, "Technician")
    assert c.post("/jobs/new", data=job_form()).status_code == 403


@pytest.mark.parametrize("url", OWNER_ONLY + DESK_AND_OWNER + EVERYONE)
def test_acn4_2_visitor_is_sent_to_login(app, url):
    resp = app.test_client().get(url.format(job=1))
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]


# ---- ACN4.1, ACN4.3, ACN4.4: passwords, tokens, sessions -------------------------------------

def test_acn4_1_only_a_salted_hash_is_stored(app):
    with app.app_context():
        hashes = [s["password_hash"] for s in staff_dao.list_all()]
    assert all(PASSWORD not in h and h.startswith("pbkdf2:sha256") for h in hashes)
    assert len(set(hashes)) == len(hashes)            # same password, different salts


def test_acn4_1_real_app_uses_scrypt(tmp_path):
    from rsms import create_app
    app = create_app({"DATABASE": str(tmp_path / "a.sqlite"),
                      "SETTINGS_FILE": str(tmp_path / "s.json")})
    with app.app_context():
        assert auth_service.hash_password("a-long-password").startswith("scrypt:")


@pytest.mark.parametrize("url,data", [
    ("/jobs/new", {"name": "x"}),
    ("/jobs/{job}/status", {"to_status": "Diagnosing"}),
    ("/jobs/{job}/assign", {"technician_id": "3"}),
    ("/settings", {"shop_name": "x"}),
    ("/staff/new", {"name": "x"}),
    ("/account/password", {"current": PASSWORD}),
    # Increment 2
    ("/jobs/{job}/quote", {"labour_charge": "500", "action": "send"}),
    ("/jobs/{job}/quote/decision", {"decision": "Approved", "how": "By phone"}),
    ("/jobs/{job}/bill", {"amount_0": "1", "action": "issue", "confirmed": "yes"}),
    ("/jobs/{job}/waive", {"waive_note": "x"}),
    ("/parts/new", {"part_name": "x"}),
    ("/suppliers/new", {"supplier_name": "x"}),
    ("/reorders", {}),
])
def test_acn4_3_form_without_token_is_refused(app, url, data):
    c = logged_in(app, "Owner")
    with app.app_context():
        job = make_job()["job_id"]
    resp = c.post(url.format(job=job), data=data, csrf=False)
    assert resp.status_code == 400 and "This form has expired" in resp.get_data(as_text=True)
    resp = c.post(url.format(job=job), data={**data, "csrf_token": "forged"}, csrf=False)
    assert resp.status_code == 400


def test_acn4_4_session_older_than_12_hours_asks_to_log_in_again(app, monkeypatch):
    c = logged_in(app, "Front desk")
    monkeypatch.setattr(clock, "now", lambda: FIXED_NOW + timedelta(hours=11, minutes=59))
    assert c.get("/").status_code == 200
    monkeypatch.setattr(clock, "now", lambda: FIXED_NOW + timedelta(hours=12, minutes=1))
    resp = c.get("/")
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]
    assert "Your session has ended" in c.get("/login").get_data(as_text=True)


# ---- Changing passwords and staff accounts (FR1) ----------------------------------------------

def test_staff_member_changes_own_password(app):
    c = logged_in(app, "Technician")
    resp = c.post("/account/password", data={"current": "wrong", "new": "new-password-1",
                                             "confirm": "new-password-1"})
    assert resp.status_code == 400 and "not your current password" in resp.get_data(as_text=True)
    resp = c.post("/account/password", data={"current": PASSWORD, "new": "short",
                                             "confirm": "short"})
    assert resp.status_code == 400
    resp = c.post("/account/password", data={"current": PASSWORD, "new": "new-password-1",
                                             "confirm": "new-password-2"})
    assert resp.status_code == 400 and "do not match" in resp.get_data(as_text=True)
    resp = c.post("/account/password", data={"current": PASSWORD, "new": "new-password-1",
                                             "confirm": "new-password-1"})
    assert resp.status_code == 302
    assert login(app.test_client(), "tech1", "new-password-1").status_code == 302
    assert login(app.test_client(), "tech1", PASSWORD).status_code == 401


@pytest.mark.parametrize("length,ok", [(7, False), (8, True), (128, True), (129, False)])
def test_password_length_boundaries(app, length, ok):
    with app.app_context():
        owner = staff_dao.get_by_username("owner")["staff_id"]
        if ok:
            auth_service.set_password(owner, "p" * length)
        else:
            with pytest.raises(ValidationError):
                auth_service.set_password(owner, "p" * length)


def test_owner_adds_a_technician_who_can_then_log_in(owner_client, app):
    resp = owner_client.post("/staff/new", data={
        "name": "Ravi Kumar", "username": "ravi", "role": "Technician",
        "skills": "Phones", "password": "first-password"})
    assert resp.status_code == 302
    assert "Ravi Kumar" in owner_client.get("/staff").get_data(as_text=True)
    assert login(app.test_client(), "ravi", "first-password").status_code == 302


@pytest.mark.parametrize("field,value,message", [
    ("username", "owner", "That username is taken."),
    ("username", "OWNER", "That username is taken."),
    ("username", "a b", "Use 3 to 30 letters"),
    ("role", "Manager", "Choose Owner, Front desk or Technician."),
    ("password", "short", "Use 8 to 128 characters."),
    ("name", "", "Name is required."),
])
def test_new_staff_form_is_checked(owner_client, field, value, message):
    data = {"name": "Meena", "username": "meena", "role": "Technician", "password": "first-password"}
    data[field] = value
    resp = owner_client.post("/staff/new", data=data)
    assert resp.status_code == 400 and message in resp.get_data(as_text=True)


def test_owner_deactivates_and_resets_a_password(owner_client, app):
    with app.app_context():
        tech = staff_dao.get_by_username("tech1")["staff_id"]
    resp = owner_client.post(f"/staff/{tech}", data={"name": "Technician 1",
                                                     "role": "Technician", "is_active": ""})
    assert resp.status_code == 302
    assert login(app.test_client(), "tech1", PASSWORD).status_code == 401
    owner_client.post(f"/staff/{tech}", data={"name": "Technician 1", "role": "Technician",
                                              "is_active": "1"})
    resp = owner_client.post(f"/staff/{tech}", data={"action": "password",
                                                     "password": "reset-password"})
    assert resp.status_code == 302
    assert login(app.test_client(), "tech1", "reset-password").status_code == 302


def test_shop_keeps_an_active_owner(app, owner_client):
    with app.app_context():
        owner = staff_dao.get_by_username("owner")["staff_id"]
        desk = staff_dao.get_by_username("frontdesk")["staff_id"]
    resp = owner_client.post(f"/staff/{owner}", data={"name": "Shop owner", "role": "Technician",
                                                      "is_active": "1"})
    assert resp.status_code == 400 and "your own owner access" in resp.get_data(as_text=True)
    with app.app_context():
        with pytest.raises(ValidationError) as exc:          # the last active owner
            staff_service.update_staff(owner, {"name": "Shop owner", "role": "Owner",
                                               "is_active": ""}, desk)
        assert "at least one active owner" in str(exc.value)
        second = staff_service.create_staff({"name": "Second owner", "username": "owner2",
                                             "role": "Owner", "password": "second-owner"})
        staff_service.update_staff(second["staff_id"], {"name": "Second owner", "role": "Owner",
                                                        "is_active": ""}, owner)
        assert not staff_dao.get_any(second["staff_id"])["is_active"]


def test_unknown_staff_page_is_404(owner_client):
    assert owner_client.get("/staff/999").status_code == 404
