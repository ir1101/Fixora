"""Flow 3: search jobs (FR6, BR8) by job number, phone, status or technician; NFR1 timing."""
import time
from datetime import timedelta

import pytest

from rsms.data_access.db import get_db
from rsms.services import search_service
from rsms.services.errors import ValidationError
from rsms.services.search_service import search_jobs

from .conftest import FIXED_NOW, TODAY, force_status, make_job, staff_id

pytestmark = pytest.mark.usefixtures("ctx")


@pytest.fixture
def jobs():
    a = make_job()                                                  # RS-2026-0001, 9876543210
    b = make_job(phone="9123456780", name="Ravi Kumar", brand="Lenovo", model="ThinkPad E14",
                 device_type="Laptop")                              # RS-2026-0002
    c = make_job(phone="9000011111", name="Meena Shah")             # RS-2026-0003
    force_status(b["job_id"], "Awaiting parts")
    force_status(c["job_id"], "Closed")
    return a, b, c


def numbers(rows):
    return [r["job_number"] for r in rows]


def test_search_by_job_number_any_case(jobs):
    assert numbers(search_jobs("rs-2026-0002")) == ["RS-2026-0002"]


def test_search_by_full_partial_and_prefixed_phone(jobs):
    assert numbers(search_jobs("9123456780")) == ["RS-2026-0002"]
    assert numbers(search_jobs("4567")) == ["RS-2026-0002"]
    assert numbers(search_jobs("+91 91234 56780")) == ["RS-2026-0002"]


def test_search_by_status(jobs):
    assert numbers(search_jobs(status="Awaiting parts")) == ["RS-2026-0002"]
    assert numbers(search_jobs(status="Received")) == ["RS-2026-0001"]


def test_closed_jobs_hidden_unless_asked_for(jobs):
    assert numbers(search_jobs()) == ["RS-2026-0001", "RS-2026-0002"]
    assert "RS-2026-0003" in numbers(search_jobs(include_closed=True))
    assert numbers(search_jobs(status="Closed")) == ["RS-2026-0003"]
    assert numbers(search_jobs("RS-2026-0003")) == ["RS-2026-0003"]


def test_phone_and_status_combine(jobs):
    assert search_jobs("9876543210", status="Awaiting parts") == []


def test_no_match_returns_empty_list(jobs):
    assert search_jobs("RS-2026-0999") == []
    assert search_jobs("5555") == []


@pytest.mark.parametrize("query", ["123", "abcd", "RS-26-1"])
def test_invalid_query_is_rejected(jobs, query):
    with pytest.raises(ValidationError) as exc:
        search_jobs(query)
    assert "q" in exc.value.errors


def test_invalid_status_is_rejected(jobs):
    with pytest.raises(ValidationError):
        search_jobs(status="Lost")


def test_board_lists_jobs_and_opens_exact_job_number(client, jobs):
    page = client.get("/").get_data(as_text=True)
    assert "RS-2026-0001" in page and "RS-2026-0002" in page and "RS-2026-0003" not in page
    resp = client.get("/?q=RS-2026-0002")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith(f"/jobs/{jobs[1]['job_id']}")


def test_board_says_when_the_list_is_cut_short(client, jobs, monkeypatch):
    from rsms.services import search_service
    monkeypatch.setattr(search_service, "SEARCH_LIMIT", 2)
    page = client.get("/").get_data(as_text=True)
    assert "Showing the first 2 jobs" in page


def test_board_shows_search_error(client, jobs):
    assert "at least 4 digits" in client.get("/?q=12").get_data(as_text=True)


def test_search_within_two_seconds_with_10000_jobs():
    """NFR1: a search returns within 2 seconds with 10,000 jobs stored."""
    db = get_db()
    stamp = FIXED_NOW.isoformat(sep=" ")
    staff = db.execute("SELECT staff_id FROM Staff WHERE role = 'Front desk'").fetchone()[0]
    statuses = ["Received", "Diagnosing", "In repair", "Testing", "Closed"]
    db.executemany("INSERT INTO Customer (name, phone, created_at) VALUES (?, ?, ?)",
                   [(f"Customer {i}", f"9{i:09d}", stamp) for i in range(10_000)])
    db.executemany("INSERT INTO Device (customer_id, device_type, brand, model)"
                   " VALUES (?, 'Phone', 'Brand', 'Model')",
                   [(i + 1,) for i in range(10_000)])
    db.executemany("INSERT INTO JobCard (job_number, device_id, received_by, fault_description,"
                   " promised_date, status, created_at, closed_at)"
                   " VALUES (?, ?, ?, 'Fault', '2026-12-20', ?, ?, ?)",
                   [(f"RS-2025-{i:04d}", i + 1, staff, statuses[i % 5], stamp,
                     stamp if statuses[i % 5] == "Closed" else None)
                    for i in range(10_000)])
    db.commit()
    db.execute("UPDATE JobCard SET assigned_technician_id = ? WHERE job_id % 3 = 0",
               (staff_id("Technician"),))
    db.commit()
    for query, status, tech in [("RS-2025-5000", "", ""), ("9000005000", "", ""),
                                ("", "Testing", ""), ("0000", "", ""),
                                ("", "", str(staff_id("Technician")))]:
        start = time.perf_counter()
        search_jobs(query, status, technician_id=tech)
        assert time.perf_counter() - start < 2.0


# ---- technician filter, sort order and late jobs (BR8, findings P7 and P11) -----------------

def dated(days, **overrides):
    """A job promised `days` from the fixed today, made a few days earlier."""
    job = make_job(**overrides)
    get_db().execute("UPDATE JobCard SET promised_date = ? WHERE job_id = ?",
                     ((TODAY + timedelta(days=days)).isoformat(), job["job_id"]))
    get_db().commit()
    return job


def test_ac6_4_technician_filter(jobs):
    tech1, tech2 = staff_id("Technician"), staff_id("Technician", 1)
    mine = make_job(phone="9555512345", assigned_technician_id=str(tech1))
    make_job(phone="9666612345", assigned_technician_id=str(tech2))
    assert numbers(search_jobs(technician_id=str(tech1))) == [mine["job_number"]]
    assert numbers(search_jobs("12345", technician_id=str(tech1))) == [mine["job_number"]]


@pytest.mark.parametrize("bad", ["owner", "999", "x"])
def test_technician_filter_must_name_a_technician(jobs, bad):
    value = str(staff_id("Owner")) if bad == "owner" else bad
    with pytest.raises(ValidationError) as exc:
        search_jobs(technician_id=value)
    assert "technician_id" in exc.value.errors


def test_ac6_5_sorted_by_promised_date_with_late_marked():
    late = dated(-2, phone="9111111111")
    today = dated(0, phone="9222222222")
    later = dated(5, phone="9333333333")
    done_late = dated(-3, phone="9444444444")
    force_status(done_late["job_id"], "Ready for pickup")          # finished: not late
    rows = search_jobs()
    assert numbers(rows) == [done_late["job_number"], late["job_number"],
                             today["job_number"], later["job_number"]]
    marks = {r["job_number"]: (r["is_late"], r["due_today"]) for r in rows}
    assert marks[late["job_number"]] == (True, False)
    assert marks[today["job_number"]] == (False, True)
    assert marks[later["job_number"]] == (False, False)
    assert marks[done_late["job_number"]] == (False, False)


def test_late_and_due_today_filters_and_counts():
    late = dated(-1, phone="9111111111")
    today = dated(0, phone="9222222222")
    dated(1, phone="9333333333")
    closed_late = dated(-5, phone="9444444444")
    force_status(closed_late["job_id"], "Closed")
    assert numbers(search_jobs(when="late")) == [late["job_number"]]
    assert numbers(search_jobs(when="today")) == [today["job_number"]]
    assert search_service.due_counts() == {"late": 1, "today": 1}
    with pytest.raises(ValidationError):
        search_jobs(when="tomorrow")


def test_board_marks_late_jobs_and_shows_the_buttons(client):
    dated(-1, phone="9111111111")
    page = client.get("/").get_data(as_text=True)
    assert "Late (1)" in page and "Due today (0)" in page
    assert '<span class="badge badge-late">Late</span>' in page
    assert "Late</span>" in client.get("/?when=late").get_data(as_text=True)


def test_ac6_6_no_match_keeps_the_search_text(client, jobs):
    page = client.get("/?q=5555").get_data(as_text=True)
    assert "No jobs match this search." in page and 'value="5555"' in page


def test_board_shows_phone_under_customer_name(client, jobs):
    page = client.get("/").get_data(as_text=True)
    assert 'href="tel:9876543210"' in page
