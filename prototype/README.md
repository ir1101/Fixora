# Core prototype (Increment 1)

Owner: Ishu Raj (UI designer and developer), with Shravya Sinha for the database. WBS 5.1 to 5.3. Construction started early, in Week 1, at the team's request (change log C3). In Week 8 it was brought in line with the frozen SRS (chapter 4) and design (chapter 6): the design review findings D1 to D4 and D10 to D12 are fixed here. It is finished for the M4 demo in Week 9, where a team member acting as the shop owner reviews it (change log C5, C6).

## Scope

The Increment 1 requirements:

| Flow | Requirements |
| --- | --- |
| Log in, staff accounts and shop settings | FR1, NFR4 |
| Create a job card | FR2, FR3 |
| Update its status | FR4 |
| Assign a technician | FR5 |
| Search jobs | FR6 |

Quotes, parts, billing, alerts and reports are Increment 2 and later; they stay in the design documents.

## Technology

Python, Flask and SQLite, the stack the team already knows (risk R6, change log C2).

The screens use the "Loud brutal" look (change log C9): a yellow page, black outlines, status stickers and short animations. Motion stops when the device asks for reduced motion, and receipts print plain. The fonts are kept in `rsms/static/fonts` under the SIL Open Font License, so the app works without internet.

## Run it

Needs Python 3.10 or later.

```
cd prototype
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (macOS, Linux)
pip install -r requirements.txt
flask --app rsms init-db              creates instance/rsms.sqlite (also done on first start)
flask --app rsms set-password owner   asks for the owner's password (8 to 128 characters)
flask --app rsms seed-demo            optional: four sample jobs for a demo
flask --app rsms run                  then open http://127.0.0.1:5000 and log in as owner
```

The seed accounts are `owner`, `frontdesk` and `tech1`. Each starts with an unusable random password: the owner's is set with the command above, and the owner then sets the others on the Staff page.

To use it from phones on the shop Wi-Fi, run it with Waitress, the server in the deployment diagram (Figure 6.14), not the Flask development server:

```
waitress-serve --listen=0.0.0.0:8080 --call rsms:create_app
```

Then open the PC's address on port 8080. Set `RSMS_SECRET_KEY` to any long random string so that staff stay logged in when the app restarts. `python run.py` starts the development server without the debugger; set `RSMS_DEBUG=1` only on a PC that no phone can reach, because the debugger runs any code typed into it.

The owner enters the shop's name, address, phone and diagnosis charge on the Settings page; they are kept in `instance/settings.json`. For a demonstration, `RSMS_SHOP_NAME`, `RSMS_SHOP_ADDRESS` and `RSMS_SHOP_PHONE` override the file.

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

## Prototype simplifications

| Item | In the prototype | In the full design |
| --- | --- | --- |
Login, role checks, CSRF tokens and technician assignment were simplified in the early build (change log C3) and are now as designed. What is still simpler than the full design:

| Item | In Increment 1 | In the full design |
| --- | --- | --- |
| Quote sent and later states | Recorded as statuses only, with a note | Driven by the quote, parts and billing modules (Increment 2) |
| Alerts (FR13) | None | Simulated SMS, WhatsApp or email message on status change (Increment 3) |
| Shop settings | Name, address, phone and diagnosis charge are editable; GST, SAC codes, warranty periods and retention keep their defaults | All settings editable, with the GSTIN, when billing is built |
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
                            auth.py, jobs.py, staff.py (staff accounts and settings)
    services/               service layer: auth_service.py, job_service.py, status_service.py,
                            search_service.py, staff_service.py, settings.py
    data_access/            data access layer: schema.sql (copied from the design schema),
                            db.py, one *_dao.py per table
    templates/              Jinja pages: log in, job board, new job, job page, receipt, staff,
                            settings, change password, error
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
| Schema | `data_access/schema.sql` holds the Increment 1 tables exactly as in `docs/design/rsms-schema.sql`; `tools/check_names.py` checks this |
| Status changes | Go through one service function that checks the allowed transitions and writes a `StatusLog` row (FR4, NFR5) |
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
| `tests/test_login.py` | Log in, staff accounts, settings access | 67 | Valid and invalid log in partitions, the same failure message, session expiry, role permissions for every page (BR1 to BR3), CSRF, safe redirects, password length boundaries (7, 8, 128, 129), username rules, the last active owner |
| `tests/test_create_job_card.py` | Create a job card | 67 | Equivalence partitions (valid and invalid phone, missing fields, device type, email, technician role), boundary values (text lengths, promised date from today to 90 days), returning customer and earlier device, unlock codes (BR9), receipt items (BR10), settings form |
| `tests/test_update_status.py` | Update its status and assign | 114 | Every allowed transition (12), every disallowed status pair (69) and an unknown status, rework loop, notes required (BR7), trigger text, stale page refused (AC4.6), assignment rules (AC5.1 to AC5.5), note length boundary, two staff changing one job at once |
| `tests/test_search_jobs.py` | Search jobs | 23 | Job number, phone, status and technician partitions, invalid queries, closed jobs, late and due today filters, sort order, the 200-row limit, and NFR1 timing with 10,000 jobs |
| `tests/test_design.py` | Design checks | 27 | Names match the data dictionary (check_names), layering (ACN7.1), rollback (ACN5.1), immutable StatusLog (ACN5.2), schema checks |
| `tests/test_boundaries.py` | Boundary values | 18 | Limits the flow modules did not cover: email length, the phone's first digit, phone digits in a search, username and staff text lengths, diagnosis charge edges (chapter 8, section 8.3.2) |
| `tests/test_basis_path.py` | White-box test of `change_status` | 21 | The 13 basis paths of the control flow graph (Figure 8.1) and 5 tests for the parts of compound conditions; every statement and branch of the function runs |
| `tests/test_cli.py` | Shop PC commands | 3 | Demo data and set-password |
| `tests/test_backup.py` | Backup and restore | 3 | The backup command makes dated copies, and a restored copy starts with the same jobs and accepts a log in (ACN3.1) |
| `tests/test_phone_width.py` | Phone layout | 1 | Every page at 360 pixels wide without sideways scrolling (ACN6.1); needs `pip install playwright` and `playwright install chromium`, otherwise skipped |

Result on 13 December 2026 (Weeks 8 to 10 work, ahead of the baseline) with Python 3.13 and Flask 3.1: 344 passed, 0 failed (the phone width test run with a local Chromium). The full output is in `docs/testing/test-run-2026-12-13.txt` and the test report in `docs/chapters/08-testing.md`.

To measure coverage: `pip install coverage`, then `python -m coverage run --branch -m pytest` and `python -m coverage report`.
