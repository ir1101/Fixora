"""White-box test of status_service.change_status by basis path testing (WBS 6.3).

The control flow graph is Figure 8.1 (diagrams/08-flow-graph-change-status.puml) and the paths
are listed in chapter 8, section 8.6. Node numbers in the comments are the graph's nodes.
Cyclomatic complexity V(G) = 15; 13 feasible independent paths cover all 43 edges, because
the decisions after node 13 depend on whether an error was recorded earlier.
"""
import pytest

from rsms.data_access import job_card_dao, status_log_dao
from rsms.services import status_service
from rsms.services.errors import ForbiddenError, NotFoundError, ValidationError
from rsms.services.status_service import change_status

from .conftest import FIXED_NOW, force_status, make_job, staff_id

pytestmark = pytest.mark.usefixtures("ctx")


def statuses(job_id):
    return [r["to_status"] for r in status_log_dao.list_for_job(job_id)]


# ---- the basis set -------------------------------------------------------------------------

def test_bp01_baseline_desk_starts_diagnosis_and_assigns():
    # 1-3-5-7-9-11-13-14-16-18-21-23-25-27-28-29-E
    job = make_job()
    latest = status_service.latest_log_id(job["job_id"])
    tech = staff_id("Technician")
    updated = change_status(job["job_id"], "Diagnosing", staff_id("Front desk"),
                            technician_id=str(tech), expected_log_id=str(latest))
    assert updated["status"] == "Diagnosing"
    assert updated["assigned_technician_id"] == tech
    assert statuses(job["job_id"]) == ["Received", "Diagnosing"]


def test_bp02_unknown_job():
    # 1-2-E
    with pytest.raises(NotFoundError):
        change_status(9999, "Diagnosing", staff_id("Front desk"))


def test_bp03_unknown_staff_member():
    # 1-3-4-E
    job = make_job()
    with pytest.raises(NotFoundError):
        change_status(job["job_id"], "Diagnosing", 9999)
    assert statuses(job["job_id"]) == ["Received"]


def test_bp04_status_that_does_not_exist():
    # 1-3-5-6-9-11-13-19-21-22-E
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Fixed", staff_id("Front desk"))
    assert exc.value.errors == {"to_status": "Choose a valid status."}


def test_bp05_move_the_state_diagram_does_not_allow():
    # 1-3-5-7-8-9-11-13-19-21-22-E
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Closed", staff_id("Front desk"))
    assert "cannot move from Received to Closed" in exc.value.errors["to_status"]


def test_bp06_note_too_long():
    # 1-3-5-7-9-10-13-19-21-22-E
    job = make_job()
    force_status(job["job_id"], "In repair")
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Testing", staff_id("Technician"), note="x" * 301)
    assert list(exc.value.errors) == ["note"]


def test_bp07_note_missing_where_br7_needs_one():
    # 1-3-5-7-9-11-12-13-19-21-22-E
    job = make_job()
    force_status(job["job_id"], "Testing")
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "In repair", staff_id("Technician"))
    assert "Say which test failed." in exc.value.errors["note"]


def test_bp08_technician_may_not_assign_in_the_same_step():
    # 1-3-5-7-9-11-13-14-15-E
    job = make_job()
    tech = staff_id("Technician")
    with pytest.raises(ForbiddenError):
        change_status(job["job_id"], "Diagnosing", tech, technician_id=str(tech))
    assert statuses(job["job_id"]) == ["Received"]


def test_bp09_chosen_person_is_not_a_technician():
    # 1-3-5-7-9-11-13-14-16-17-21-22-E
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Front desk"),
                      technician_id=str(staff_id("Owner")))
    assert list(exc.value.errors) == ["technician_id"]


def test_bp10_diagnosis_with_no_technician_at_all():
    # 1-3-5-7-9-11-13-19-20-21-22-E
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Front desk"))
    assert exc.value.errors == {"technician_id": "Assign a technician before diagnosing starts."}


def test_bp11_ordinary_move_without_assignment():
    # 1-3-5-7-9-11-13-19-21-23-25-27-29-E
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    force_status(job["job_id"], "In repair")
    updated = change_status(job["job_id"], "Testing", staff_id("Technician"))
    assert updated["status"] == "Testing"
    assert updated["assigned_technician_id"] == staff_id("Technician")


def test_bp12_status_changed_between_reading_and_saving(monkeypatch):
    # 1-3-5-7-9-11-13-19-21-23-24-E
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    force_status(job["job_id"], "Diagnosing")
    real_get = status_service.job_card_dao.get_by_id
    reads = []

    def first_read_is_old(job_id):
        reads.append(job_id)
        row = real_get(job_id)
        return {**dict(row), "status": "Received"} if len(reads) == 1 else row

    monkeypatch.setattr(status_service.job_card_dao, "get_by_id", first_read_is_old)
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Technician"))
    assert exc.value.errors["to_status"] == status_service.STALE_MESSAGE


def test_bp13_page_shows_an_older_history():
    # 1-3-5-7-9-11-13-19-21-23-25-26-E
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    first = status_service.latest_log_id(job["job_id"])
    change_status(job["job_id"], "Diagnosing", staff_id("Technician"))
    change_status(job["job_id"], "Quote sent", staff_id("Technician"))
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Returned unrepaired", staff_id("Front desk"),
                      note="Customer rejected the quote", expected_log_id=str(first))
    assert exc.value.errors["to_status"] == status_service.STALE_MESSAGE
    assert statuses(job["job_id"]) == ["Received", "Diagnosing", "Quote sent"]


# ---- each part of the compound conditions and the conditional expressions -----------------

@pytest.mark.parametrize("raw", ["999", "²", "abc"])
def test_c1_technician_number_that_finds_nobody(raw):
    # node 16: "tech is None" true, by an unknown number and by text that is not ASCII digits
    job = make_job()
    with pytest.raises(ValidationError) as exc:
        change_status(job["job_id"], "Diagnosing", staff_id("Front desk"), technician_id=raw)
    assert list(exc.value.errors) == ["technician_id"]


def test_c2_note_given_where_br7_needs_one_is_kept():
    # node 11: note present on a move that needs one
    job = make_job()
    force_status(job["job_id"], "Testing")
    change_status(job["job_id"], "In repair", staff_id("Technician"), note="Speaker test failed")
    assert status_log_dao.list_for_job(job["job_id"])[-1]["note"] == "Speaker test failed"


def test_c3_no_note_records_the_trigger_text():
    # node 29: "note or TRANSITIONS[...]" takes its second operand
    job = make_job()
    force_status(job["job_id"], "In repair")
    change_status(job["job_id"], "Testing", staff_id("Technician"))
    assert status_log_dao.list_for_job(job["job_id"])[-1]["note"] == "Repair done"


def test_c4_only_closed_sets_closed_at():
    # node 29: the conditional expression for closed_at, both ways
    job = make_job()
    force_status(job["job_id"], "Testing")
    change_status(job["job_id"], "Ready for pickup", staff_id("Technician"))
    assert job_card_dao.get_by_id(job["job_id"])["closed_at"] is None
    change_status(job["job_id"], "Closed", staff_id("Front desk"))
    assert job_card_dao.get_by_id(job["job_id"])["closed_at"] == FIXED_NOW.isoformat(sep=" ")


@pytest.mark.parametrize("given", ["", None])
def test_c5_no_page_log_number_skips_the_check(given):
    # node 25: "expected_log_id not in (None, '')" false
    job = make_job(assigned_technician_id=str(staff_id("Technician")))
    change_status(job["job_id"], "Diagnosing", staff_id("Technician"), expected_log_id=given)
    assert statuses(job["job_id"]) == ["Received", "Diagnosing"]
