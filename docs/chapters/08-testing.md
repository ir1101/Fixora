# 8. Testing

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Samriddhi Shaw (tester and quality lead), with Aruhi Sharma | Parth Bagwe | 6.1 to 6.4 | Weeks 9 to 10 | Starter |

## 8.1 Test approach

Test cases are written beside each requirement, an idea borrowed from the V-model. At the end of Increment 1 (the M4 demo in Week 9), the build is also reviewed by a stand-in shop owner (a team member who did not build the screen) and checked against usability heuristics (Nielsen and Molich, 1990), with the same persona and method as the Week 3 paper prototype review (chapter 4, Appendix C). The findings are logged as informal acceptance feedback and feed the Increment 2 design through the change log. Because each increment adds to a working build, the automated tests are rerun after every change as regression tests.

| Level or technique | What it covers | WBS |
| --- | --- | --- |
| Acceptance criteria | One or more per requirement in the SRS: AC1.1 to AC15.3 and ACN1.1 to ACN8.2, written in Week 4 (chapter 4, section 4.9) | 6.1 |
| Black-box: equivalence partitioning | Valid and invalid input classes for the three prototype flows | 6.2 |
| Black-box: boundary value analysis | Edges of each input, such as dates and field lengths | 6.2 |
| White-box: basis path testing | One module, with a control flow graph and cyclomatic complexity | 6.3 |
| Increment review | Stand-in shop owner walkthrough and heuristic review of Increment 1 at the M4 demo | 5.2 |
| Automated tests | The three prototype flows, rerun after every change as regression tests | 5.2 |

## 8.2 Test plan

| Item | Detail |
| --- | --- |
| Items under test | Increment 1 prototype: create a job card, update its status, search jobs |
| Requirements covered | FR2, FR3, FR4, FR6, and NFR1, NFR2, NFR5 where measurable |
| Not tested | Increments 2 and 3, which are design only |
| Environment | Lab PC or member's laptop, desktop and phone browser |
| Entry criteria | Prototype build complete (M4) |
| Exit criteria | All Must test cases run; no open high-severity defect |
| Schedule | Plan in Week 9; execution in Week 10 |

## 8.3 Black-box test cases

| ID | Requirement | Technique | Input | Expected result | Actual result | Pass or fail |
| --- | --- | --- | --- | --- | --- | --- |
| TC01 | FR3 | | | | | |

Ideas to cover: missing mandatory fields, a promised date in the past, an invalid status transition (for example Received to Closed), search by an unknown job number.

## 8.4 White-box test

Module: to choose (the status transition check is a good candidate, since it has many branches).

| Item | Value |
| --- | --- |
| Control flow graph | Figure 8.1 |
| Cyclomatic complexity | |
| Independent paths | |

## 8.5 Defect log

| ID | Found in | Description | Severity | Status | Fixed by |
| --- | --- | --- | --- | --- | --- |
| D01 | | | | | |

## 8.6 Automated test results

The prototype has an automated `pytest` suite, one module per flow (`prototype/tests/`).

| Module | Flow | Requirements | Tests | Passed | Failed |
| --- | --- | --- | --- | --- | --- |
| test_create_job_card.py | Create a job card | FR2, FR3 | 39 | 39 | 0 |
| test_update_status.py | Update its status | FR4, NFR5 | 93 | 93 | 0 |
| test_search_jobs.py | Search jobs | FR6, NFR1 | 14 | 14 | 0 |
| Total | | | 146 | 146 | 0 |

Run on 11 December 2026 with Python 3.13 and Flask 3.1. Highlights:

- Equivalence partitions for the new job form: valid and invalid phone numbers (empty, 9 digits, 11 digits, starting with 5, letters), missing mandatory fields, invalid device type and email, non-technician assignment.
- Boundary values: each text field at its data dictionary limit and one over; promised date at yesterday, today, today plus 90 days and today plus 91 days; status note at 300 and 301 characters.
- State diagram coverage: all 12 allowed transitions pass, and all 69 disallowed status pairs (60 moves to another status and 9 to the same status) are rejected with nothing logged.
- Concurrent use: a status change is refused when another staff member changed the job first, and a phone number already registered under another name is reported to the front desk.
- NFR1: searches by job number, phone and status each return in under 2 seconds with 10,000 jobs stored.

Known prototype limitations, by design: no login or role checks (FR1, NFR4; change log C3), so there are no CSRF tokens on forms yet; job numbers allow 9,999 jobs a year; status alerts are not built (FR13).

## 8.7 Test report

To write in Week 10: cases run, passed, failed, defects found and fixed, including the automated results above.
