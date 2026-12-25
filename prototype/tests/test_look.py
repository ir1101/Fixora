"""Change C11: the job finder, the board's filter stickers, the till-roll quote and bill with their
stamps, and the stock bars on the Parts page."""
import pytest

from rsms.services import billing_service, quote_service, search_service
from rsms.services.search_service import quick_find

from .conftest import force_status, make_job
from .inc2 import add_part, diagnosing_job, payments, ready_job, send_quote, set_shop, staff

pytestmark = pytest.mark.usefixtures("ctx")


@pytest.fixture
def jobs():
    a = make_job()                                                  # RS-2026-0001, 9876543210
    b = make_job(phone="9123456780", name="Ravi Kumar")             # RS-2026-0002
    c = make_job(phone="9000011111", name="Meena Shah")             # RS-2026-0003
    force_status(b["job_id"], "Awaiting parts")
    force_status(c["job_id"], "Closed")
    return a, b, c


def numbers(rows):
    return [r["job_number"] for r in rows]


def issue_bill(job, *pairs):
    return billing_service.issue_bill(job["job_id"], payments(*pairs, confirmed="yes"),
                                      staff("Front desk"))


# ---- Job finder (FR6) ----------------------------------------------------------------------------

def test_finder_matches_any_part_of_a_job_number_or_phone(jobs):
    assert numbers(quick_find("0002")) == ["RS-2026-0002"]
    assert numbers(quick_find("45678")) == ["RS-2026-0002"]
    assert numbers(quick_find("+91 91234")) == ["RS-2026-0002"]


def test_finder_lists_closed_jobs_after_open_ones(jobs):
    assert numbers(quick_find("rs-2026-000")) == ["RS-2026-0001", "RS-2026-0002", "RS-2026-0003"]
    assert numbers(quick_find("9000011")) == ["RS-2026-0003"]


def test_finder_needs_three_characters_and_a_digit(jobs):
    assert quick_find("") == [] and quick_find("00") == []
    assert quick_find("RS-") == [] and quick_find("Ravi") == []


def test_finder_reads_wildcards_as_plain_text(jobs):
    assert quick_find("20%6") == [] and quick_find("%2026") == []


def test_finder_stops_at_its_limit():
    for n in range(search_service.FIND_LIMIT + 2):
        make_job(phone=f"98765{n:05d}")
    assert len(quick_find("98765")) == search_service.FIND_LIMIT


def test_finder_page_links_each_job_with_its_status(client, jobs):
    page = client.get("/jobs/find?q=0002").get_data(as_text=True)
    assert f'href="/jobs/{jobs[1]["job_id"]}"' in page
    assert '<span class="badge badge-awaiting-parts">Awaiting parts</span>' in page
    assert "1 job found" in page and "Ravi Kumar" in page


def test_finder_page_explains_short_text_and_no_match(client, jobs):
    assert "Type at least 3 characters" in client.get("/jobs/find?q=9").get_data(as_text=True)
    page = client.get("/jobs/find?q=<b>99999").get_data(as_text=True)
    assert 'contains "&lt;b&gt;99999"' in page and "<b>99999" not in page


def test_finder_needs_a_login(app):
    resp = app.test_client().get("/jobs/find?q=0001")
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]


def test_finder_box_is_on_pages_for_logged_in_staff_only(app, client):
    # The login page first: the tests share one application context, so g keeps the staff
    # member of an earlier request.
    assert 'id="finder"' not in app.test_client().get("/login").get_data(as_text=True)
    page = client.get("/").get_data(as_text=True)
    assert 'id="finder"' in page and 'aria-keyshortcuts="/"' in page
    assert 'data-url="/jobs/find"' in page


# ---- Filter stickers on the job board ------------------------------------------------------------

def test_status_counts_list_every_status(jobs):
    counts = search_service.status_counts()
    assert counts["Received"] == 1 and counts["Awaiting parts"] == 1 and counts["Closed"] == 1
    assert counts["All open"] == 2 and counts["In repair"] == 0


def test_board_shows_stickers_for_statuses_with_jobs(client, jobs):
    page = client.get("/").get_data(as_text=True)
    assert 'aria-current="true">All open (2)</a>' in page
    assert ">Received (1)</a>" in page and ">Awaiting parts (1)</a>" in page
    assert "In repair (" not in page and "Closed (" not in page


def test_a_sticker_that_is_on_links_back_to_the_full_board(client, jobs):
    page = client.get("/?status=Awaiting+parts").get_data(as_text=True)
    assert ('<a class="sticker badge-awaiting-parts on" href="/" aria-current="true">'
            "Awaiting parts (1)</a>") in page
    assert 'href="/?status=Received">Received (1)</a>' in page
    assert 'href="/?when=late">Late (0)</a>' in page


# ---- Quotes and bills as till roll ---------------------------------------------------------------

def test_approved_quote_and_issued_bill_carry_stamps(client):
    set_shop()
    job = ready_job()
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert 'class="card money-card tape" id="quote"' in page
    assert '<span class="tape-stamp stamp-approved" aria-hidden="true">Approved</span>' in page
    assert "stamp-paid" not in page
    issue_bill(job, ("3540", "Cash"))
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert '<span class="tape-stamp stamp-paid" aria-hidden="true">Paid</span>' in page
    page = client.get(f"/jobs/{job['job_id']}/bill/print").get_data(as_text=True)
    assert 'class="tape-stamp stamp-paid no-print"' in page


def test_sent_quote_has_no_stamp_and_rejected_one_does(client):
    job = diagnosing_job()
    send_quote(job, [], labour="500")
    assert "tape-stamp" not in client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    quote_service.record_decision(job["job_id"], "Rejected", "By phone", "", staff("Front desk"))
    page = client.get(f"/jobs/{job['job_id']}").get_data(as_text=True)
    assert 'class="tape-stamp stamp-rejected"' in page


def test_stamp_lands_right_after_the_decision(client):
    job = diagnosing_job()
    quote_id = send_quote(job, [], labour="500")["quote"]["quote_id"]
    resp = client.post(f"/jobs/{job['job_id']}/quote/decision",
                       data={"decision": "Approved", "how": "In person", "quote_id": quote_id},
                       follow_redirects=True)
    assert 'class="tape-stamp stamp-approved now"' in resp.get_data(as_text=True)


# ---- Stock bars on the Parts page (FR8, BR11) ----------------------------------------------------

def test_stock_bars_show_free_reserved_and_reorder_level(owner_client):
    screen = add_part(stock=5, reorder=1)
    add_part(name="Battery, iPhone 11", stock=1, reorder=2)
    page = owner_client.get("/parts").get_data(as_text=True)
    assert "--free: 100.0%; --held: 0.0%; --reorder: 20.0%" in page      # scale: the stock, 5
    assert "--free: 25.0%; --held: 0.0%; --reorder: 50.0%" in page       # scale: 2 x reorder, 4
    send_quote(diagnosing_job(), [(screen, 2)])                          # reserves 2 (BR11)
    page = owner_client.get("/parts").get_data(as_text=True)
    assert "--free: 60.0%; --held: 40.0%; --reorder: 20.0%" in page
