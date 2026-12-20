"""ACN6.1 (NFR6): every page fits a 360-pixel phone screen without sideways scrolling.

Runs the app on a local port and opens each page in a headless Chromium browser. Skipped when
the optional Playwright package or its browser is not installed (pip install playwright, then
playwright install chromium). Set RSMS_CHROMIUM to use a Chromium that is already installed.
"""
import os
import threading
from datetime import timedelta

import pytest
from werkzeug.serving import make_server

from rsms.data_access.db import get_db
from rsms.services import billing_service, parts_service

from .conftest import PASSWORD, TODAY, make_job, staff_id
from .inc2 import add_part, diagnosing_job, payments, ready_job, send_quote, set_shop, staff

sync_api = pytest.importorskip("playwright.sync_api")

PAGES = ["/", "/?when=late", "/jobs/new", "/jobs/1", "/jobs/1/receipt", "/staff", "/staff/new",
         "/staff/2", "/settings", "/account/password",
         # Increment 2: a sent quote, its revision form, a bill to fill in, an issued bill, parts
         "/jobs/3", "/jobs/3/quote", "/jobs/4", "/jobs/4/bill", "/jobs/5", "/jobs/5/bill/print",
         "/parts", "/parts/new", "/parts/1", "/suppliers", "/suppliers/1", "/reorders",
         "/reorders/1"]


@pytest.fixture
def server(app):
    with app.app_context():
        tech = staff_id("Technician")
        make_job(assigned_technician_id=str(tech),
                 condition_notes="Back scratched, no SIM, no case, charger left with the device")
        late = make_job(phone="9123456780", name="Venkata Subrahmanya Lakshminarayana",
                        brand="Lenovo", model="ThinkPad E14 Gen 5", device_type="Laptop")
        get_db().execute("UPDATE JobCard SET promised_date = ? WHERE job_id = ?",
                         ((TODAY - timedelta(days=2)).isoformat(), late["job_id"]))
        get_db().commit()
        set_shop()
        screen = add_part("Display assembly with frame, Galaxy A54 5G", stock=0, reorder=1)
        send_quote(diagnosing_job(phone="9000000003"), [(screen, 1)])
        ready_job(add_part("Battery", stock=2), phone="9000000004")
        done = ready_job(add_part("Charging port", stock=2), phone="9000000005")
        billing_service.issue_bill(done["job_id"], payments(("3540", "UPI"), confirmed="yes"),
                                   staff("Front desk"))
        parts_service.create_reorder_lists({f"include_{screen['part_id']}": "1",
                                            f"qty_{screen['part_id']}": "2"}, staff("Owner"))
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_acn6_1_pages_fit_360_pixels(server):
    with sync_api.sync_playwright() as p:
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("RSMS_CHROMIUM") or None)
        except sync_api.Error as error:
            pytest.skip(f"No Chromium browser for Playwright: {str(error).splitlines()[0]}")
        page = browser.new_page(viewport={"width": 360, "height": 740})
        page.goto(server + "/login")
        assert page.evaluate("document.documentElement.scrollWidth") <= 360
        page.fill("#username", "owner")
        page.fill("#password", PASSWORD)
        page.click("button[type=submit]")
        too_wide = {}
        for path in PAGES:
            page.goto(server + path)
            assert "Log in" not in page.title(), path
            width = page.evaluate("document.documentElement.scrollWidth")
            if width > 360:
                too_wide[path] = width
        browser.close()
    assert too_wide == {}
