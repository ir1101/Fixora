# Prototype (Increments 1 and 2)

Owner: Ishu Raj (UI designer and developer), with Shravya Sinha for the database. WBS 5.1 to 5.3. Construction started early, in Week 1, at the team's request (change log C3). In Week 8 it was brought in line with the frozen SRS (chapter 4) and design (chapter 6): the design review findings D1 to D4 and D10 to D12 are fixed here. It is finished for the M4 demo in Week 9, where a team member acting as the shop owner reviews it (change log C5, C6).

Increment 2 (quotes, parts and bills) was built on 20 December 2026, ahead of its planned weeks, from the frozen SRS and design (change log C10). The design and the Increment 1 code did not change for it, except where C10 says.

## Scope

The Increment 1 requirements:

| Flow | Requirements |
| --- | --- |
| Log in, staff accounts and shop settings | FR1, NFR4 |
| Create a job card | FR2, FR3 |
| Update its status | FR4 |
| Assign a technician | FR5 |
| Search jobs | FR6 |

The Increment 2 requirements:

| Flow | Requirements |
| --- | --- |
| Prepare and send a quote, record the customer's decision | FR7, BR12 to BR14 |
| Keep parts stock and suppliers | FR8 |
| Reserve parts for sent quotes and use them on repair | FR9, BR11 |
| Produce reorder lists by supplier | FR10 |
| Bill the customer and record the payments | FR11, BR13, BR15 to BR17 |

Warranties (FR12), alerts (FR13), price change flags (FR14) and reports (FR15) are Increment 3; they stay in the design documents.

## Technology

Python, Flask and SQLite, the stack the team already knows (risk R6, change log C2).

The screens use the "Loud brutal" look (change log C9): a yellow page, black outlines, status stickers and short animations. Motion stops when the device asks for reduced motion, and receipts print plain. The fonts are kept in `rsms/static/fonts` under the SIL Open Font License, so the app works without internet. Change C11 adds a job finder on every page (press `/`), filter stickers with counts on the job board, quotes and bills drawn as till roll with stamps, and stock bars on the Parts page.

## Run it

Needs Python 3.10 or later.

```
cd prototype
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (macOS, Linux)
pip install -r requirements.txt
flask --app rsms init-db              creates instance/rsms.sqlite (also done on first start)
flask --app rsms set-password owner   asks for the owner's password (8 to 128 characters)
flask --app rsms seed-demo            optional: two suppliers, five parts and four sample jobs
flask --app rsms run                  then open http://127.0.0.1:5000 and log in as owner
```

The seed accounts are `owner`, `frontdesk` and `tech1`. Each starts with an unusable random password: the owner's is set with the command above, and the owner then sets the others on the Staff page.

To use it from phones on the shop Wi-Fi, run it with Waitress, the server in the deployment diagram (Figure 6.14), not the Flask development server:

```
waitress-serve --listen=0.0.0.0:8080 --call rsms:create_app
```

Then open the PC's address on port 8080. Set `RSMS_SECRET_KEY` to any long random string so that staff stay logged in when the app restarts. `python run.py` starts the development server without the debugger; set `RSMS_DEBUG=1` only on a PC that no phone can reach, because the debugger runs any code typed into it.

The owner enters the shop's name, address, phone, diagnosis charge, GSTIN and GST rate on the Settings page; they are kept in `instance/settings.json`. A bill cannot be issued until the GSTIN is set (BR15). `seed-demo` fills in a made-up GSTIN in the right format if none is set; change it before real use.

A database made by Increment 1 gets the Increment 2 tables the first time the new version starts (`db.upgrade_db()`); no job or customer is changed. For a demonstration, `RSMS_SHOP_NAME`, `RSMS_SHOP_ADDRESS` and `RSMS_SHOP_PHONE` override the file.

Back up at closing time (NFR3):

```
flask --app rsms backup --to E:\rsms-backups     (any folder, for example a USB drive)
```

This copies the database and settings into dated files. To restore, stop RSMS and copy a backup over `instance/rsms.sqlite` and `instance/settings.json`.

## What each flow does

| Flow | Page | Rules |
| --- | --- | --- |
| Log in (FR1, NFR4) | Log in, Staff, Settings, Change password | Username and password; the same message for every failed log in; passwords stored as scrypt hashes; the session ends after 12 hours; each role sees only its own menu items and pages (BR1 to BR3); every form carries a CSRF token; the owner adds staff, resets passwords and deactivates accounts, and the shop always keeps one active owner |
| Create a job card (FR2, FR3) | New job | Staff type the phone number and press Find: a returning customer's name and earlier devices appear, and one can be chosen (AC2.2); otherwise the customer is created; a phone registered under another name keeps its first name and staff are told; condition notes go on the job (D13); a PIN or password in any text is refused (BR9); job number RS-YYYY-NNNN; status Received; first StatusLog row; a printable receipt with the shop's details, the diagnosis charge and the privacy notice (BR10, BR18) |
| Update its status (FR4) | Job page | Only the transitions in the state diagram are offered and accepted; Received to Diagnosing happens when the assigned technician starts diagnosis (D2); a note is required for rework and for returning a device unrepaired (BR7); a change is refused if someone else changed the job since the page was opened (AC4.6); every change writes a StatusLog row with who and when; Closed sets closed_at |
| Assign a technician (FR5) | Job page | The owner or front desk choose a technician at intake or on the job page, which shows each technician's open jobs (BR6); technicians cannot assign |
| Search jobs (FR6) | Job board | Job number (any case), all or part of a phone number (4 digits or more), status or technician; Late and Due today filters with counts; late jobs marked; closed jobs hidden unless asked for; at most 200 rows, with a message when the list is cut short |
| Quote (FR7, FR9) | Job page, Quote | The technician (or owner) picks parts from the parts list, with their free stock and price, and enters the labour charge. A draft reserves nothing (AC7.4). Sending it reserves each line with enough free stock, marks the rest "to order", sets the valid-until date to 7 days from sending and moves the job to Quote sent. GST is worked out per line and split into CGST and SGST, each rounded to the paisa (BR13). A revised quote replaces the sent one and gives back its parts first. The front desk records Approved or Rejected with how the customer answered (in person, by phone, on WhatsApp), which goes into the status note (BR14); an expired quote cannot be approved until it is sent again (BR12). Approved moves the job to In repair, or to Awaiting parts when a line is to order; Rejected releases the parts and moves it to Returned unrepaired |
| Parts (FR8, FR9) | Parts, Suppliers | Everyone sees the parts list with stock, reserved and free quantities, low parts first and marked LOW (AC8.2); only the owner adds or edits parts and suppliers (AC8.4). Stock is never typed over: a delivery adds to it and is reserved for the oldest job waiting in Awaiting parts first (AC9.5). Moving a job from In repair to Testing takes its reserved parts out of stock (AC9.4) |
| Reorder lists (FR10) | Reorder lists | Low parts and parts that waiting jobs need, grouped by supplier with a suggested quantity; the owner changes or unticks lines and saves one Draft list per supplier, sends it by phone or WhatsApp, marks it Sent and records the delivery, which marks it Received (AC10.1 to AC10.3) |
| Bill (FR11) | Job page, Bill | A job in Ready for pickup is billed from its approved quote, so the bill equals the quote (AC11.1); labour carries SAC 998716 (phones, tablets) or 998713 (laptops). The front desk records one to three payments in Cash, UPI or Card, which must add up to the total (AC11.5), checks the bill and confirms it. Issuing gives the next number for the financial year (INV-2627-0001, restarting each 1 April), closes the job and prints a tax invoice with every rule 46 item (BR15). From ₹50,000 the customer's name and address are required (AC11.7). An issued bill, its lines and payments can never be changed or deleted: database triggers refuse it (BR16). A device returned unrepaired is billed one Diagnosis line when the shop's charge is above zero, or the charge is waived with a note (BR17) |

## Prototype simplifications

Login, role checks, CSRF tokens and technician assignment were simplified in the early build (change log C3) and are now as designed. What is still simpler than the full design:

| Item | In Increments 1 and 2 | In the full design |
| --- | --- | --- |
| Jobs started before Increment 2 | A job moved to Quote sent or Ready for pickup without a quote keeps the Increment 1 moves on the job page | Every job goes through a quote |
| Warranty (FR12) | Not on the bill yet | A warranty period chosen at billing (Increment 3) |
| Part price changes (FR14) | The time of the change is recorded; sent quotes are not flagged yet | Sent quotes that use the part are flagged (Increment 3) |
| Alerts (FR13) | None | Simulated SMS, WhatsApp or email message on status change (Increment 3) |
| Shop settings | Name, address, phone, diagnosis charge, GSTIN and GST rate are editable; SAC codes, quote validity, warranty periods and retention keep their defaults | All settings editable |
| Erasing customers (BR18) | Not yet; the columns exist | `Customer.erase()` clears the name, phone and email 3 years after the last job (`retention_service`, a later increment) |
| Job numbers | Four-digit sequence per year, so at most 9,999 jobs a year (`job_number` is Text (12)) | Enough for one shop: 10 jobs a day is about 3,100 a year |

## Structure

Layered, matching the architecture in chapter 6 and NFR7:

| Layer | Responsibility |
| --- | --- |
| Routes | Receive requests from the browser and return pages |
| Services | Business rules, such as the allowed status transitions |
| Data access | Read and write the database tables named in `docs/data-dictionary.md` |

```
prototype/
  run.py                    start with python run.py
  requirements.txt
  rsms/
    __init__.py             app factory
    cli.py                  seed-demo, set-password and backup commands, through the services
    routes/                 routes layer: __init__.py (log in check, CSRF, error pages),
                            auth.py, jobs.py, staff.py (staff accounts and settings),
                            quotes.py, parts.py (parts, suppliers, reorder lists), bills.py
    services/               service layer: auth_service.py, job_service.py, status_service.py,
                            search_service.py, staff_service.py, settings.py, money.py,
                            quote_service.py, parts_service.py, billing_service.py
    data_access/            data access layer: schema.sql (copied from the design schema),
                            db.py, one *_dao.py per table or per table and its lines
    templates/              Jinja pages: log in, job board, new job, job page, receipt, staff,
                            settings, change password, error, quote, bill, bill confirmation,
                            printed bill, parts, part, suppliers, supplier, reorder lists
    static/style.css        desktop and phone layout
  tests/                    one test module per flow, plus design and phone width checks
```

## Coding standard

| Area | Rule |
| --- | --- |
| Style | Follow PEP 8; 4-space indents; lines up to 100 characters |
| Names | Tables, columns and model fields use the exact names in `docs/data-dictionary.md`; functions and variables in snake_case; classes in PascalCase |
| Layers | Routes call services only; services call data access only; only data access runs SQL |
| SQL | Parameterised queries only, never string formatting |
| Schema | `data_access/schema.sql` holds the Increment 1 and 2 tables exactly as in `docs/design/rsms-schema.sql`; `tools/check_names.py` checks this |
| Status changes | Go through one service function that checks the allowed transitions and writes a `StatusLog` row (FR4, NFR5); a quote, decision or bill changes the status inside its own transaction |
| Money | Whole paise in the database and the services, shown in rupees with the `rupees` filter; never a floating-point number; GST through `money.split_gst` only (BR13) |
| Permissions | Every page names the permission it needs (`login_required("...")`); services check the role again before changing data |
| Forms | Every POST form includes `{{ token() }}`; a POST without a valid token is refused |
| Passwords | Stored only as hashes (NFR4); never logged, printed or shown |
| Comments | A short docstring on every public function; British English |
| Tests | One test module per flow, run with `pytest`; every new rule gets a test |
| Commits | Start with the WBS ID, for example `5.2: add job search` |

## Tests

```
cd prototype
python -m pytest
```

| Module | Flow | Tests | Techniques |
| --- | --- | --- | --- |
| `tests/test_login.py` | Log in, staff accounts, settings access | 74 | Valid and invalid log in partitions, the same failure message, session expiry, role permissions for every page (BR1 to BR3), CSRF, safe redirects, password length boundaries (7, 8, 128, 129), username rules, the last active owner |
| `tests/test_create_job_card.py` | Create a job card | 67 | Equivalence partitions (valid and invalid phone, missing fields, device type, email, technician role), boundary values (text lengths, promised date from today to 90 days), returning customer and earlier device, unlock codes (BR9), receipt items (BR10), settings form |
| `tests/test_update_status.py` | Update its status and assign | 114 | Every allowed transition (12), every disallowed status pair (69) and an unknown status, rework loop, notes required (BR7), trigger text, stale page refused (AC4.6), assignment rules (AC5.1 to AC5.5), note length boundary, two staff changing one job at once |
| `tests/test_search_jobs.py` | Search jobs | 23 | Job number, phone, status and technician partitions, invalid queries, closed jobs, late and due today filters, sort order, the 200-row limit, and NFR1 timing with 10,000 jobs |
| `tests/test_design.py` | Design checks | 39 | Names match the data dictionary (check_names), layering (ACN7.1), rollback (ACN5.1), immutable StatusLog (ACN5.2), schema checks |
| `tests/test_boundaries.py` | Boundary values | 18 | Limits the flow modules did not cover: email length, the phone's first digit, phone digits in a search, username and staff text lengths, diagnosis charge edges (chapter 8, section 8.3.2) |
| `tests/test_basis_path.py` | White-box test of `change_status` | 21 | The 13 basis paths of the control flow graph (Figure 8.1) and 5 tests for the parts of compound conditions; every statement and branch of the function runs |
| `tests/test_cli.py` | Shop PC commands | 4 | Demo data (through quotes) and set-password |
| `tests/test_quotes.py` | Quotes (Increment 2) | 55 | GST per line and its rounding (AC7.1), valid-until and expiry (AC7.2), decisions and how the customer answered (AC7.3), drafts (AC7.4), form partitions, revisions, a failed send storing nothing, roles and pages |
| `tests/test_parts.py` | Parts, reservations, reorder lists (Increment 2) | 52 | Part and supplier partitions (AC8.1), low parts (AC8.2), deliveries (AC8.3), owner-only pages (AC8.4), reserve, release, use and oldest job first (AC9.1 to AC9.5), reorder lists (AC10.1 to AC10.3) |
| `tests/test_billing.py` | Bills (Increment 2) | 41 | Bill equals quote (AC11.1), the rule 46 checklist on the printed bill (AC11.2), numbers across 31 March and 1 April (AC11.3), confirmation and immutability (AC11.4), split payments (AC11.5), diagnosis charge and waiver (AC11.6), name and address from ₹50,000 (AC11.7), the upgrade of an Increment 1 database |
| `tests/test_backup.py` | Backup and restore | 3 | The backup command makes dated copies, and a restored copy starts with the same jobs and accepts a log in (ACN3.1) |
| `tests/test_phone_width.py` | Phone layout | 1 | Every page, Increment 2 pages included, at 360 pixels wide without sideways scrolling (ACN6.1); needs `pip install playwright` and `playwright install chromium`, otherwise skipped |

Result on 13 December 2026 (Weeks 8 to 10 work, ahead of the baseline) with Python 3.13 and Flask 3.1: 344 passed, 0 failed (the phone width test run with a local Chromium). The full output is in `docs/testing/test-run-2026-12-13.txt` and the test report in `docs/chapters/08-testing.md`.

Result on 20 December 2026 with Increment 2, Python 3.13 and Flask 3.1: 512 passed, 0 failed (the phone width test run with a local Chromium). Statement coverage of the whole package is 96%. Chapter 8 has not been updated for Increment 2 yet.

To measure coverage: `pip install coverage`, then `python -m coverage run --branch -m pytest` and `python -m coverage report`.
