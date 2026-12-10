"""Flow 2: update a job's status (FR4) against the job card state diagram."""
import itertools

import pytest

from rsms.data_access import status_log_dao
from rsms.services import status_service
from rsms.services.errors import NotFoundError, ValidationError
from rsms.services.status_service import STATUSES, TRANSITIONS, change_status

from .conftest import FIXED_NOW, force_status, make_job, staff_id

pytestmark = pytest.mark.usefixtures("ctx")


def tech_job():
    """A job that already has a technician."""
    return make_job(assigned_technician_id=str(staff_id("Technician")))


def test_full_repair_with_rework_loop_is_logged():
    job = make_job()
    tech = staff_id("Technician")
    path = ["Diagnosing", "Quote sent", "In repair", "Testing", "In repair", "Testing",
            "Ready for pickup", "Closed"]
    for i, to in enumerate(path):
        job = change_status(job["job_id"], to, tech, technician_id=str(tech) if i == 0 else None)
    assert job["status"] == "Closed"
    assert job["closed_at"] == FIXED_NOW.isoformat(sep=" ")
    log = status_log_dao.list_for_job(job["job_id"])
    assert [r["to_status"] for r in log] == ["Received"] + path
    assert all(r["changed_by"] in (tech, staff_id("Front desk")) for r in log)
    assert log[5]["note"] == "Test fails"     # default note is the trigger


@pytest.mark.parametrize("frm,to", sorted(TRANSITIONS))
def test_every_allowed_transition_works(frm, to):
    job = tech_job()
    force_status(job["job_id"], frm)
    updated = change_status(job["job_id"], to, staff_id("Technician"))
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
