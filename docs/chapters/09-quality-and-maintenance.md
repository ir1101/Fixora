# 9. Quality, maintenance and configuration management

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Samriddhi Shaw (quality), Dheeraj Rao (maintenance), Parth Bagwe (configuration management), Aruhi Sharma (user manual) | Parth Bagwe | 7.1 to 7.4 | Week 11 | Version 1.0, 13 December 2026, ahead of the baseline: metrics measured on the Increment 1 build, maintenance plan, configuration items and baselines, user manual with screenshots (`docs/user-manual/user-manual.md`). The effort and milestone rows of the metrics need the team's own records |

## 9.1 Quality metrics (WBS 7.1)

Measured on 13 December 2026 on the Increment 1 build in `prototype/`. Lines are counted without blank lines and comments. Complexity was measured with radon (`pip install radon`, then `python -m radon cc rsms -a`), which counts every simple condition, so its figures are higher than a flow graph with one node per decision (chapter 8, section 8.6).

**Product metrics**

| Metric | Measure | Value |
| --- | --- | --- |
| Size | Delivered code in `prototype/rsms` | 1,833 lines (Python 1,171; page templates 473; style sheet 114; SQL 75) |
| Size | Function points (chapter 5, section 5.8) | 68.4 for Increment 1; 220.5 for the whole system |
| Size | Lines per function point | 26.8 |
| Complexity | Cyclomatic complexity of the 103 functions | Mean 3.7. 86 functions from 1 to 5, 11 from 6 to 10, 3 from 11 to 20, and 3 above 20: `validate_job_input` 39, `change_status` 27, `search_jobs` 23 |
| Design | Layering rule (NFR7) | No violations (test ACN7.1) |
| Design | Names that differ between the data dictionary, schema, ER, class and DFD models and the prototype | 0 of 112 attributes (`tools/check_names.py`) |
| Documentation | Module-level public functions with a docstring (coding standard) | 98 of 98; the 7 helpers nested inside other functions have none |

**Defect and test metrics**

| Metric | Measure | Value |
| --- | --- | --- |
| Defects | Found from Week 8 to Week 11 (chapter 8, section 8.7) | 6: 4 in the product (1 design, 3 code) and 2 in the tests |
| Defects | By severity | 1 high, 1 medium, 4 low; none open |
| Defect density | Product defects per KLOC | 4 ÷ 1.833 = 2.2 |
| Defect density | Product defects per function point | 4 ÷ 68.4 = 0.06 |
| Defect removal efficiency | Defects found before release ÷ all defects (Pressman and Maxim, 2020) | 100% so far, since Increment 1 has not been released; to measure again after the M4 demo, counting what the demo finds as found after release |
| Test size | Automated tests; lines of test code | 344 tests; 1,272 lines, 0.69 lines of test for each line of code |
| Coverage | Statements and branches run by the tests | 98% of the prototype; 100% of `change_status` |
| Requirements coverage | Increment 1 acceptance criteria with a passing test case | 45 of 48 automated and passing; the other 3 (ACN2.1, ACN3.2, ACN6.2) are demo checks for M4. A check for this table found that AC1.4 and ACN4.1 had tests but no test case in section 8.4, so TC60 and TC61 were added |

**Process metrics**

| Metric | Measure | Value |
| --- | --- | --- |
| Effort | Hours logged against the 432 planned (chapter 7, section 7.3.1) | To fill in from the team's records |
| Schedule | Work packages finished by their baseline week | WBS 1.1, 1.2, 2.1 to 2.4, 3.1 to 3.3, 4.1 to 4.4, 5.1 to 5.3 and 6.1 to 6.4 finished by 13 December 2026, ahead of their baseline weeks; 1.3 (meeting log) runs to Week 12 |
| Schedule | Milestones signed off on time (of 5) | To fill in at the milestone meetings: M2, M3 and M4 have blank sign-off tables (chapter 4, section 4.11; chapter 6, section 6.8; chapter 8, section 8.5) |
| Change | Agreed changes to scope or plan | 8 (change log C1 to C8): one (C7) changed the wording of two requirements and one (C8) the data model; the rest changed the plan |
| Estimation | Size estimate against the size measured | Increment 1 estimated at 2.5 KLOC in Week 1; 1.8 KLOC built (chapter 7, section 7.1.1) |

**What the metrics say.** The code is small and mostly simple, and the tests are thorough for its size. Three functions are complex: two check form input field by field, and `change_status` holds every status rule. They are the first candidates for preventive maintenance (section 9.2). Defect counts this small say little on their own; their value is as a baseline to compare with Increment 2.

## 9.2 Maintenance plan (WBS 7.2)

Dheeraj Rao. Once a shop uses RSMS, every change after the M5 delivery is maintenance. The four types, with what each means for RSMS:

| Maintenance type | Example for RSMS | How it is handled |
| --- | --- | --- |
| Corrective | A defect found in use, such as a page that fails on one browser | Logged in the defect log with a test that shows it, fixed, released as a patch |
| Adaptive | A change in the GST rate or the SAC codes; a new rule under the DPDP Act; a new browser, Python or Flask version | GST rate and codes are shop settings, so the owner changes them without a programmer; other changes go through the change process below |
| Perfective | Increments 2 and 3 (quotes, parts, billing, alerts, reports); usability findings from the M4 review | Planned as increments, each with its own design check, tests and stand-in review |
| Preventive | Split `validate_job_input` (complexity 39), `change_status` (27) and `search_jobs` (23) into smaller functions, each under 10; keep the dependencies up to date; test that a backup restores | Done between increments, with the full test suite run before and after; no change in behaviour |

**Change process.** Every change, whatever its type, follows the same steps:

| Step | What happens | Who |
| --- | --- | --- |
| 1. Request | Anyone writes the change or defect down: what, why, and who asked | Any member |
| 2. Impact analysis | The traceability matrix (chapter 4, section 4.10) shows the requirements, design elements and tests affected; `tools/check_names.py` shows the models affected by a data change; the estimate is in hours | Requirements analyst and developer |
| 3. Approval | A defect fix needs the project lead's agreement. A change to scope, a requirement, the design or the plan needs a team vote at the weekly meeting and a change log entry | Project lead; team |
| 4. Change | Made on its own branch, following the coding standard (prototype README); a defect gets a failing test first | Developer |
| 5. Test | The whole automated suite, plus the test cases of the requirements affected; a reviewer reads the change | Tester, reviewer |
| 6. Release | Merged by pull request; the README, user manual and documents updated; the shop takes a backup before the new version is installed | Developer, integrator |
| 7. Record | The defect log or change log closed with the version that carries the change | Tester or project lead |

**Regular tasks in the shop.**

| When | Task | Requirement |
| --- | --- | --- |
| Every evening | Back up to the USB drive (`flask --app rsms backup --to E:\rsms-backups`) | NFR3 |
| Every month | Restore last night's backup on another PC and check that it opens | NFR3 |
| Every month (once built) | Erase customers whose last job ended more than 3 years ago | BR18 |
| When the GST Council changes a rate | The owner updates the GST rate in the settings; quotes already sent keep their own rate | BR13 |
| Every year | Update Python, Flask and Waitress, run the tests, then install | NFR6, NFR7 |

**Known limits to keep in mind.** Job numbers allow 9,999 jobs a year; the session key must be set (`RSMS_SECRET_KEY`) or everyone is logged out when RSMS restarts; customers are not yet erased automatically (BR18); one PC holds all the data, so the daily backup matters.

## 9.3 Configuration management (WBS 7.3)

Parth Bagwe. Configuration management keeps track of which version of each item belongs together, so that the team can always rebuild a milestone and knows what changed since.

**Configuration items.**

| ID | Item | Where | Version scheme |
| --- | --- | --- | --- |
| CI1 | Project plan and WBS | `docs/project-plan.md`, `docs/phase-1/` | Phase One WBS document v1.x |
| CI2 | Chapters 1 to 10 | `docs/chapters/` | Version in each chapter's status row; 1.0 at its milestone |
| CI3 | SRS | `docs/chapters/04-srs.md` and the Word file | v0.x drafts; v1.0 frozen at M2 |
| CI4 | Data dictionary | `docs/data-dictionary.md` | v0.1, 0.2, 0.3, with a change table at the top |
| CI5 | Diagrams | `diagrams/*.puml` (source), `diagrams/png/` (exports) | With the chapter that uses them |
| CI6 | Database schema | `docs/design/rsms-schema.sql` | With the design, frozen at M3 |
| CI7 | Prototype code and tests | `prototype/` | Increment number; the Git commit identifies the build |
| CI8 | Test documents and results | `docs/chapters/08-testing.md`, `docs/testing/` | With chapter 8 |
| CI9 | Change log, meeting log | `docs/change-log.md`, `docs/meeting-log.md` | Appended, never rewritten |
| CI10 | Build tools | `tools/` | With the documents they build |
| CI11 | Word files for submission | `docs/feasibility/`, `docs/requirements/`, `docs/design/`, `docs/testing/` | Rebuilt from the sources, never edited by hand |

**Baselines.** A baseline is the set of items agreed at a milestone. After a baseline, its items change only through the change log. Each baseline gets a Git tag on `main`, made by the project lead after the sign-off, so it can be checked out again at any time (`git tag m3-design-v1.0 <commit>`, then `git push origin --tags`). For the commit numbers below to survive, the pull requests that carry them should be merged with a merge commit, not squashed.

| Baseline | Milestone | Configuration items | Commit to tag | Tag |
| --- | --- | --- | --- | --- |
| Plan | M1 (Week 1) | CI1, CI9 | The commit of the agreed plan, chosen by the team | m1-plan |
| Requirements | M2 (Week 4) | CI3, the traceability matrix, CI4 v0.1 | 2d8b93e (SRS v1.0) | m2-srs-v1.0 |
| Design | M3 (Week 7) | Chapters 5 and 6, CI4 v0.3, CI5, CI6 | 3d34d28 (design with finding D13) | m3-design-v1.0 |
| Prototype | M4 (Week 9) | CI7, CI8 | The commit demonstrated at M4 | m4-increment-1 |
| Final | M5 (Week 12) | Every item and the final document | The commit of the uploaded document | m5-final |

**Version control rules.**

- `main` holds the agreed version. Work goes on a branch and reaches `main` by pull request, read by one other member first.
- Every commit message starts with its WBS ID, for example `6.3: basis path test of change_status`.
- Sources are kept, outputs are rebuilt: the Word files come from the Markdown by the scripts in `tools/`, and the diagram images from the PlantUML files.
- Only the integrator edits the master document; others hand over chapter files weekly (WBS 8.1).
- Exported file names carry team number, project, version and date, for example Team07_RSMS_v1.0_2027-02-22.

**Status accounting and audits.** The plan's weekly table and the meeting log record what is done each week. Three checks act as audits of consistency and run in minutes: `python tools/check_names.py` (names across the models), `python -m pytest` in `prototype/` (behaviour) and the consistency check of WBS 8.2 in Week 12 (names, figures and references across the chapters).

## 9.4 User manual (WBS 7.4)

Aruhi Sharma. The user manual is `docs/user-manual/user-manual.md`, written for the shop's staff rather than for the team. It covers installing RSMS on the shop PC, logging in, each task of Increment 1 with a screenshot (taking in a device, printing the receipt, updating a status, assigning a technician, finding a job, the owner's staff and settings pages), the evening backup, and what each message means. The screenshots were taken from demo data on 13 December 2026; they need taking again if a page changes.
