# Core prototype (Increment 1)

Owner: Ishu Raj (UI designer and developer), with Shravya Sinha for the database. WBS 5.1 to 5.3. Construction started early, in Week 1, at the team's request (change log C3). In Weeks 8 and 9 it is checked against the frozen design and finished for the M4 demo in Week 9, where a team member acting as the shop owner reviews it (change log C5, C6).

## Scope

Three flows only:

| Flow | Requirements |
| --- | --- |
| Create a job card | FR2, FR3 |
| Update its status | FR4 |
| Search jobs | FR6 |

Everything else stays in the design documents.

## Technology

Python, Flask and SQLite, the stack the team already knows (risk R6, change log C2).

## Run it

Needs Python 3.10 or later.

```
cd prototype
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate   (macOS, Linux)
pip install -r requirements.txt
flask --app rsms init-db        creates instance/rsms.sqlite (also done on first start)
flask --app rsms seed-demo      optional: four sample jobs for a demo
flask --app rsms run            then open http://127.0.0.1:5000
```

To use it from a phone on the same Wi-Fi, run `flask --app rsms run --host 0.0.0.0` and open the PC's address on port 5000. Set `RSMS_SECRET_KEY` to any long random string so sessions survive a restart, and `RSMS_SHOP_NAME` to the name printed on the receipt. `python run.py` starts the app without the Flask debugger; set `RSMS_DEBUG=1` only on a PC that no phone can reach, because the debugger runs any code typed into it.

## What each flow does

| Flow | Page | Rules |
| --- | --- | --- |
| Create a job card (FR2, FR3) | New job | Customer found by phone number or created; if the phone is already registered under another name, staff are told which customer the job went to, and a missing email is filled in; device recorded; job number RS-YYYY-NNNN; status Received; first StatusLog row; printable receipt with a privacy line |
| Update its status (FR4) | Job page | Only the transitions in the state diagram are offered and accepted; Received to Diagnosing needs a technician; a change is refused if someone else changed the job first; every change writes a StatusLog row with who and when; Closed sets closed_at |
| Search jobs (FR6) | Job board | Job number (any case), all or part of a phone number (4 digits or more), or status; closed jobs hidden unless asked for; at most 200 rows, with a message when the list is cut short |

## Prototype simplifications

| Item | In the prototype | In the full design |
| --- | --- | --- |
| Login (FR1) | Staff pick their name from a list ("working as") so status changes record who made them. Seed accounts get random, unusable password hashes | Username and hashed password login with role checks (NFR4) |
| Technician assignment (FR5) | A technician can be chosen at intake or when a job moves to Diagnosing, because that transition's trigger is "Assigned to a technician" | A separate assignment screen for the owner and front desk |
| Quote sent and later states | Recorded as statuses only, with a note | Driven by the quote, parts and billing modules (Increment 2) |
| Alerts (FR13) | None | Simulated SMS or email on status change (Increment 3) |
| Form security | No CSRF tokens, because there is no login yet | CSRF tokens on every form, added with login (NFR4) |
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
    cli.py                  seed-demo command, which works through the services
    routes/                 routes layer: jobs.py, staff.py
    services/               service layer: job_service.py, status_service.py, search_service.py
    data_access/            data access layer: schema.sql, db.py, one *_dao.py per table
    templates/              Jinja pages: job board, new job, receipt, job detail
    static/style.css        desktop and phone layout
  tests/                    one test module per flow
```

## Coding standard

| Area | Rule |
| --- | --- |
| Style | Follow PEP 8; 4-space indents; lines up to 100 characters |
| Names | Tables, columns and model fields use the exact names in `docs/data-dictionary.md`; functions and variables in snake_case; classes in PascalCase |
| Layers | Routes call services only; services call data access only; only data access runs SQL |
| SQL | Parameterised queries only, never string formatting |
| Status changes | Go through one service function that checks the allowed transitions and writes a `StatusLog` row (FR4, NFR5) |
| Passwords | Stored only as hashes (NFR4) |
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
| `tests/test_create_job_card.py` | Create a job card | 39 | Equivalence partitions (valid and invalid phone, missing fields, device type, email, technician role), boundary values (text lengths, promised date from today to 90 days), reused phone numbers and the staff picker's redirect check |
| `tests/test_update_status.py` | Update its status | 93 | Every allowed transition (12), every disallowed status pair (69: 60 moves to another status plus 9 to the same status) and an unknown status, rework loop, technician rule, note length boundary, two staff changing one job at once |
| `tests/test_search_jobs.py` | Search jobs | 14 | Job number, phone and status partitions, invalid queries, closed jobs, the 200-row limit, and NFR1 timing with 10,000 jobs |

Result on 11 December 2026 with Python 3.13 and Flask 3.1: 146 passed, 0 failed. These results feed `docs/chapters/08-testing.md`.
