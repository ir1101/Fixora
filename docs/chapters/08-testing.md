# 8. Testing

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Member 6 (tester and quality lead), with Member 2 | Member 1 | 6.1 to 6.4 | Weeks 9 to 10 | Starter |

## 8.1 Test approach

Test cases are written beside each requirement, an idea borrowed from the V-model. Under RAD, each weekly prototype iteration in Weeks 5 to 7 is also reviewed with the shop owner, and the findings are logged as informal acceptance feedback.

| Level or technique | What it covers | WBS |
| --- | --- | --- |
| Acceptance criteria | One or more per requirement in the SRS | 6.1 |
| Black-box: equivalence partitioning | Valid and invalid input classes for the three prototype flows | 6.2 |
| Black-box: boundary value analysis | Edges of each input, such as dates and field lengths | 6.2 |
| White-box: basis path testing | One module, with a control flow graph and cyclomatic complexity | 6.3 |
| Prototype reviews | Shop owner feedback on each weekly prototype iteration | 5.2 |
| Automated tests | The three prototype flows | 5.2 |

## 8.2 Test plan

| Item | Detail |
| --- | --- |
| Items under test | Timebox 1 prototype: create a job card, update its status, search jobs |
| Requirements covered | FR2, FR3, FR4, FR6, and NFR1, NFR2, NFR5 where measurable |
| Not tested | Timeboxes 2 and 3, which are design only |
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

## 8.6 Test report

To write in Week 10: cases run, passed, failed, defects found and fixed, and results of the automated tests.
