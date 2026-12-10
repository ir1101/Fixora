"""Flow 3: search jobs (FR6) by job number, phone number or status, and NFR1 timing."""
import time

import pytest

from rsms.data_access.db import get_db
from rsms.services.errors import ValidationError
from rsms.services.search_service import search_jobs

from .conftest import FIXED_NOW, force_status, make_job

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
                   " promised_date, status, created_at)"
                   " VALUES (?, ?, ?, 'Fault', '2026-12-20', ?, ?)",
                   [(f"RS-2025-{i:04d}", i + 1, staff, statuses[i % 5], stamp)
                    for i in range(10_000)])
    db.commit()
    for query, status in [("RS-2025-5000", ""), ("9000005000", ""), ("", "Testing"), ("0000", "")]:
        start = time.perf_counter()
        search_jobs(query, status)
        assert time.perf_counter() - start < 2.0
