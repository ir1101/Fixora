"""Flow 2: update a job's status (FR4) against the job card state diagram."""
import itertools
import re

import pytest

from rsms.data_access import staff_dao, status_log_dao
from rsms.services import job_service, status_service
from rsms.services.errors import NotFoundError, ValidationError
from rsms.services.status_service import STATUSES, TRANSITIONS, change_status

from .conftest import FIXED_NOW, force_status, make_job, staff_id

pytestmark = pytest.mark.usefixtures("ctx")


def tech_job():
    """A job that already has a technician."""
    return make_job(assigned_technician_id=str(staff_id("Technician")))


def test_full_repair_with_rework_loop_is_logged():
    job = tech_job()
    tech = staff_id("Technician")
    path = ["Diagnosing", "Quote sent", "In repair", "Testing", "In repair", "Testing",
            "Ready for pickup", "Closed"]
    for i, to in enumerate(path):
        job = change_status(job["job_id"], to, tech,
                            note="Speaker test failed" if i == 4 else "")
    assert job["status"] == "Closed"
    assert job["closed_at"] == FIXED_NOW.isoformat(sep=" ")
    log = status_log_dao.list_for_job(job["job_id"])
    assert [r["to_status"] for r in log] == ["Received"] + path
    assert all(r["changed_by"] in (tech, staff_id("Front desk")) for r in log)
    assert log[5]["note"] == "Speaker test failed"     # the note BR7 asks for
    assert log[4]["note"] == "Repair done"             # with no note, the trigger is logged


@pytest.mark.parametrize("frm,to", sorted(TRANSITIONS))
def test_every_allowed_transition_works(frm, to):
    job = tech_job()
    force_status(job["job_id"], frm)
    updated = change_status(job["job_id"], to, staff_id("Technician"), note="Reason given")
    assert updated["status"] == to


DISALLOWED = [(a, b) for a, b in itertools.product(STATUSES, STATUSES) if (a, b) not in TRANSITIONS]


@pytest.mark.parametrize("frm,to", DISALLOWED)
def test_every_disallowed_transition_is_rejected(frm, to):
    job = tech_job()
    force_status(job["job_id"], frm)
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], to, staff_id("Technician"))
    assert "to_status" in exc.value.errors
    assert len(status_log_dao.list_for_job(job["job_id"])) == 1   # nothing new logged


def test_unknown_status_is_rejected():
    with pytest.raises(ValidationError):
        change_status(make_job()["job_id"], "Lost", staff_id("Technician"))


def test_diagnosing_needs_a_technician():
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Front desk"))
    assert "technician_id" in exc.value.errors
    with pytest.raises(ValidationError):
        change_status(job["job_id"], "Diagnosing", staff_id("Front desk"),
                      technician_id=str(staff_id("Owner")))


def test_diagnosing_assigns_the_chosen_technician():
    job = make_job()
    tech2 = staff_id("Technician", 1)
    updated = change_status(job["job_id"], "Diagnosing", staff_id("Owner"),
                            technician_id=str(tech2))
    assert updated["assigned_technician_id"] == tech2
    assert status_log_dao.list_for_job(job["job_id"])[-1]["changed_by"] == staff_id("Owner")


def test_closed_job_has_no_next_status():
    assert status_service.allowed_next("Closed") == []


@pytest.mark.parametrize("length,ok", [(300, True), (301, False)])
def test_note_length_boundary(length, ok):
    job = tech_job()
    if ok:
        change_status(job["job_id"], "Diagnosing", staff_id("Technician"), note="n" * length)
        assert status_log_dao.list_for_job(job["job_id"])[-1]["note"] == "n" * length
    else:
        with pytest.raises(ValidationError):
            change_status(job["job_id"], "Diagnosing", staff_id("Technician"), note="n" * length)


def test_unknown_job_raises_not_found():
    with pytest.raises(NotFoundError):
        change_status(9999, "Diagnosing", staff_id("Technician"))


def test_change_made_meanwhile_by_someone_else_is_rejected(monkeypatch):
    """Two staff update the same job at once: the second save must not log a stale move."""
    job = tech_job()
    force_status(job["job_id"], "Diagnosing")          # the other person's change, already saved
    real_get = status_service.job_card_dao.get_by_id
    calls = []

    def stale_first_read(job_id):
        row = real_get(job_id)
        calls.append(job_id)
        return {**dict(row), "status": "Received"} if len(calls) == 1 else row

    monkeypatch.setattr(status_service.job_card_dao, "get_by_id", stale_first_read)
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Technician"))
    assert "just changed" in exc.value.errors["to_status"]
    assert [h["to_status"] for h in status_log_dao.list_for_job(job["job_id"])] == ["Received"]


def test_status_form_updates_job(client):
    job = tech_job()
    resp = client.post(f"/jobs/{job['job_id']}/status",
                       data={"to_status": "Diagnosing", "note": "Checked"},
                       follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert resp.status_code == 200 and "is now Diagnosing" in page and "Checked" in page


def test_status_form_rejects_invalid_move(client):
    job = tech_job()
    resp = client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Closed"})
    assert resp.status_code == 400
    assert "cannot move from Received to Closed" in resp.get_data(as_text=True)


def test_missing_job_page_is_404(client):
    assert client.get("/jobs/9999").status_code == 404


# ---- BR7 notes and the job page (AC4.4, AC4.6, AC4.7) ----------------------------------------

@pytest.mark.parametrize("frm,to", sorted(status_service.NOTE_REQUIRED))
def test_ac4_4_moves_that_need_a_note_are_refused_without_one(frm, to):
    job = tech_job()
    force_status(job["job_id"], frm)
    for note in ("", "   "):
        with pytest.raises(ValidationError) as exc:
            change_status(job["job_id"], to, staff_id("Technician"), note=note)
        assert "A note is required" in exc.value.errors["note"]
    assert len(status_log_dao.list_for_job(job["job_id"])) == 1


def test_ac4_6_second_of_two_open_pages_is_refused(client):
    job = tech_job()
    page_a = status_service.latest_log_id(job["job_id"])       # both pages opened now
    page_b = page_a
    resp = client.post(f"/jobs/{job['job_id']}/status",
                       data={"to_status": "Diagnosing", "last_log_id": page_a})
    assert resp.status_code == 302
    resp = client.post(f"/jobs/{job['job_id']}/status",
                       data={"to_status": "Returned unrepaired", "note": "Not worth it",
                             "last_log_id": page_b})
    assert resp.status_code == 400 and "just changed this job" in resp.get_data(as_text=True)
    assert [h["to_status"] for h in status_log_dao.list_for_job(job["job_id"])] == \
        ["Received", "Diagnosing"]


def test_ac4_6_same_status_reached_by_someone_else_is_still_refused():
    """The page's log number catches a change even when the status looks the same again."""
    job = tech_job()
    seen = status_service.latest_log_id(job["job_id"])
    force_status(job["job_id"], "Testing")
    change_status(job["job_id"], "In repair", staff_id("Technician"), note="Fan noise")
    change_status(job["job_id"], "Testing", staff_id("Technician"))
    with pytest.raises(ValidationError):
        change_status(job["job_id"], "Ready for pickup", staff_id("Technician"),
                      expected_log_id=seen)


def test_ac4_7_job_page_offers_only_the_next_statuses(client):
    job = tech_job()
    force_status(job["job_id"], "Testing")
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    options = re.findall(r'<option value="([^"]+)"[^>]*>\1 \(', page)
    assert options == ["In repair", "Ready for pickup"]
    assert "Required for In repair: say why." in page


def test_trigger_text_matches_the_srs():
    """Finding D2: the Received to Diagnosing trigger (change log C7)."""
    assert TRANSITIONS[("Received", "Diagnosing")] == "The assigned technician starts diagnosis"


# ---- assigning a technician (FR5, BR6, AC5.1 to AC5.5) ---------------------------------------

def test_ac5_1_front_desk_assigns_on_the_job_page(client):
    job = make_job()
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "Technician 1 (0 open jobs)" in page
    resp = client.post(f"/jobs/{job['job_id']}/assign",
                       data={"technician_id": staff_id("Technician")}, follow_redirects=True)
    assert "Technician 1 is now the technician" in resp.get_data(as_text=True)
    assert "Technician 1" in client.get("/").get_data(as_text=True)


@pytest.mark.parametrize("role", ["Owner", "Front desk"])
def test_ac5_2_only_an_active_technician_can_be_assigned(role):
    job = make_job()
    for bad in (staff_id(role), "999", "", "x"):
        with pytest.raises(ValidationError):
            job_service.assign_technician(job["job_id"], bad, staff_dao.get_by_id(staff_id(role)))
    assert job_service.get_job(job["job_id"])["assigned_technician_id"] is None


def test_ac5_2_inactive_technician_cannot_be_assigned():
    job = make_job()
    tech = staff_dao.get_by_id(staff_id("Technician", 1))
    staff_dao.update(tech["staff_id"], tech["name"], tech["role"], tech["skills"], False)
    with pytest.raises(ValidationError):
        job_service.assign_technician(job["job_id"], tech["staff_id"],
                                      staff_dao.get_by_id(staff_id("Owner")))


def test_ac5_3_a_new_technician_replaces_the_old_one():
    job = tech_job()
    owner = staff_dao.get_by_id(staff_id("Owner"))
    updated = job_service.assign_technician(job["job_id"], staff_id("Technician", 1), owner)
    assert updated["assigned_technician_id"] == staff_id("Technician", 1)


@pytest.mark.parametrize("status", ["Testing", "Ready for pickup", "Returned unrepaired", "Closed"])
def test_ac5_4_no_assignment_from_testing_on(client, status):
    job = tech_job()
    force_status(job["job_id"], status)
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "/assign" not in page
    resp = client.post(f"/jobs/{job['job_id']}/assign",
                       data={"technician_id": staff_id("Technician", 1)})
    assert resp.status_code == 400
    assert job_service.get_job(job["job_id"])["assigned_technician_id"] == staff_id("Technician")


@pytest.mark.parametrize("status", ["Received", "Diagnosing", "In repair"])
def test_ac5_4_assignment_allowed_before_testing(status):
    job = tech_job()
    force_status(job["job_id"], status)
    owner = staff_dao.get_by_id(staff_id("Owner"))
    job_service.assign_technician(job["job_id"], staff_id("Technician", 1), owner)


def test_ac5_5_technician_cannot_assign(tech_client):
    job = make_job()
    page = tech_client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert "/assign" not in page and 'name="technician_id"' not in page
    resp = tech_client.post(f"/jobs/{job['job_id']}/assign",
                            data={"technician_id": staff_id("Technician")})
    assert resp.status_code == 403
    resp = tech_client.post(f"/jobs/{job['job_id']}/status",
                            data={"to_status": "Diagnosing",
                                  "technician_id": staff_id("Technician")})
    assert resp.status_code == 403
    assert job_service.get_job(job["job_id"])["assigned_technician_id"] is None


def test_assigned_technician_starts_diagnosis(tech_client):
    job = tech_job()
    resp = tech_client.post(f"/jobs/{job['job_id']}/status", data={"to_status": "Diagnosing"})
    assert resp.status_code == 302
    assert job_service.get_job(job["job_id"])["status"] == "Diagnosing"
