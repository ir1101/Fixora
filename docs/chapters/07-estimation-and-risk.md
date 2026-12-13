# 7. Estimation and risk management

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead), with Shravya Sinha | Ishu Raj | 1.2 | Week 8 | Version 1.0, 13 December 2026, ahead of the baseline: size checked with the function point count, COCOMO refined, schedule checked and risk register reviewed (Week 8). The first-cut estimates in sections 7.1 to 7.4 are from Week 1 and are kept as the baseline |

## 7.1 Size estimate

| Module | Estimated KLOC | Increment |
| --- | --- | --- |
| Job cards and status tracking | 1.4 | 1 |
| Customers and devices | 0.6 | 1 |
| User login and roles | 0.5 | 1 |
| Parts stock and supplier reorders | 1.2 | 2 |
| Billing with GST | 0.6 | 2 |
| Quotes and approvals | 0.5 | 2 |
| Owner reports | 0.5 | 3 |
| Status alerts | 0.4 | 3 |
| Warranty and returns | 0.3 | 3 |
| Total | 6.0 | |

This first cut (Week 1) was made by analogy, module by module, before the requirements were written.

### 7.1.1 Check against the function point count (Week 8)

Chapter 5, section 5.8 counts 220.5 adjusted function points for the whole system and 68.4 for Increment 1. Increment 1 is already written, so its size gives this team's own ratio of code to function points, which is safer than a ratio published for other languages and teams.

| Measure | Value | Source |
| --- | --- | --- |
| Increment 1 code, non-blank lines without comments | 1,833 (Python 1,171; page templates 473; style sheet 114; SQL 75) | `prototype/rsms`, counted on 13 December 2026; the 1,014 lines of tests are not delivered code and are left out |
| Increment 1 size | 68.4 adjusted function points | Section 5.8 |
| Lines per function point | 1,833 ÷ 68.4 = 26.8 | |
| Full system size | 220.5 × 26.8 = 5,909 lines, about 5.9 KLOC | |

| Scope | Week 1 estimate (KLOC) | Week 8 estimate (KLOC) | Difference |
| --- | --- | --- | --- |
| Increment 1 | 2.5 | 1.8 (measured) | 28% smaller |
| Increments 2 and 3 | 3.5 | 4.1 (152.1 × 26.8) | 17% larger |
| Full system | 6.0 | 5.9 | 2% smaller |

The total holds. The first cut put too much size into Increment 1: login and customer records turned out smaller than guessed, and billing, quotes and reports are larger, because they carry most of the calculated outputs (section 5.8). The ratio rests on one increment written in one language, and Increments 2 and 3 have more calculation per function point, so the Week 8 figure is a check on the first cut, not a replacement for it.

## 7.2 Effort and duration: Basic COCOMO, organic mode

Organic mode fits a small team working on a familiar kind of problem with flexible requirements (Boehm, 1981).

| Quantity | Formula | Result |
| --- | --- | --- |
| Effort | E = 2.4 × 6.0^1.05 | 15.75 person-months |
| Duration | D = 2.5 × 15.75^0.38 | 7.13 months |
| Average staffing | E ÷ D | 2.2 people |

These are rough guides, since COCOMO was calibrated on professional teams.

### 7.2.1 Refined with the Week 8 size

| Quantity | Formula | Week 1 (6.0 KLOC) | Week 8 (5.9 KLOC) |
| --- | --- | --- | --- |
| Effort | E = 2.4 × KLOC^1.05 | 15.75 person-months | 15.47 person-months |
| Duration | D = 2.5 × E^0.38 | 7.13 months | 7.08 months |
| Average staffing | E ÷ D | 2.2 people | 2.2 people |
| Staff cost at ₹62,000 a month | E × 62,000 | ₹9,76,500 | ₹9,59,140 |

The refined effort is 1.8% lower, well inside the 10% contingency, so the budget in section 7.3 and chapter 2 is not changed and no change log entry is needed. For Increment 1 alone (1.83 KLOC) the formula gives 4.53 person-months, against the team's 2.84 person-months for the whole project: COCOMO's calibration on professional projects, which include work a student project leaves out (Boehm, 1981), is the likely reason. The team's recorded effort is compared with these figures in the quality metrics (chapter 9, Week 11).

## 7.3 Budget

| Item | Amount (₹) | Basis |
| --- | --- | --- |
| Staff cost | 9,76,500 | 15.75 person-months × ₹62,000 per month |
| Contingency (10%) | 97,650 | Hosting, messaging gateway, test devices and estimating error |
| Total, full system | 10,74,150 | About ₹10.7 lakh |

The rate is the 2026 average base salary for an early-career software engineer in India, ₹7,44,413 a year (PayScale, 2026), divided by 12 and rounded. It covers salary only, so a company quote with overheads would be higher.

### 7.3.1 Student project cost

| Item | Cash cost (₹) | Note |
| --- | --- | --- |
| Team effort | 0 | 432 hours, or 2.84 person-months at 152 hours each; worth ₹1.76 lakh at the same rate |
| Hardware | 0 | Members' own laptops and lab PCs |
| Software | 0 | PlantUML or draw.io, Git, VS Code, Python, Flask and SQLite |
| Demo hosting | 0 | Lab PC or a member's laptop |
| Field visits | 0 | None: secondary research replaced the shop visits (change log C4) |

## 7.4 Effort against capacity

| Item | Person-months |
| --- | --- |
| Full system | 15.75 |
| Increment 1 alone (2.5 KLOC) | 6.3 |
| Team capacity | 2.84 (18% of the full system) |

## 7.5 Schedule check (Week 8)

The Gantt chart (Figure 2.2) and the activity network (Figure 2.3) were checked in Week 8 with a forward and a backward pass over the network. Times are in weeks from the start of Week 1, so a node that starts at 7 starts at the beginning of Week 8.

| Node | Duration | Earliest start | Earliest finish | Latest start | Latest finish | Float | Critical |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.1 Project plan | 1 | 0 | 1 | 0 | 1 | 0 | Yes |
| 2.1 Feasibility | 1 | 1 | 2 | 1 | 2 | 0 | Yes |
| 2.2 Use cases and paper prototype | 1 | 2 | 3 | 2 | 3 | 0 | Yes |
| 2.3 SRS | 1 | 3 | 4 | 3 | 4 | 0 | Yes |
| 6.1 Acceptance criteria | 1 | 3 | 4 | 7 | 8 | 4 | |
| 3.1 DFDs | 1 | 4 | 5 | 4 | 5 | 0 | Yes |
| 3.2 ER diagram and data dictionary | 1 | 4 | 5 | 4 | 5 | 0 | Yes |
| 3.3 Use case and activity diagrams | 1 | 5 | 6 | 5.5 | 6.5 | 0.5 | |
| 4.1 Architecture and UML | 1 | 5 | 6 | 5 | 6 | 0 | Yes |
| 4.2 Schema and wireframes | 0.5 | 6 | 6.5 | 6 | 6.5 | 0 | Yes |
| 4.3 Component and deployment | 0.5 | 6 | 6.5 | 6 | 6.5 | 0 | Yes |
| 4.4 Design review | 0.5 | 6.5 | 7 | 6.5 | 7 | 0 | Yes |
| 1.2 Estimation and risk | 1 | 7 | 8 | 9 | 10 | 2 | |
| 5.1 Environment set-up | 0.5 | 7 | 7.5 | 7 | 7.5 | 0 | Yes |
| 6.2 Test plan and black-box cases | 1 | 7 | 8 | 8 | 9 | 1 | |
| 5.2 Increment 1 build | 1.5 | 7.5 | 9 | 7.5 | 9 | 0 | Yes |
| 6.3 White-box tests and execution | 0.5 | 9 | 9.5 | 9 | 9.5 | 0 | Yes |
| 5.3 Defect fixes | 0.5 | 9.5 | 10 | 9.5 | 10 | 0 | Yes |
| 6.4 Defect log and test report | 0.5 | 9.5 | 10 | 9.5 | 10 | 0 | Yes |
| 7 Quality and maintenance | 1 | 10 | 11 | 10 | 11 | 0 | Yes |
| 8 Integration and submission | 1 | 11 | 12 | 11 | 12 | 0 | Yes |

The project takes 12 weeks and the critical path is the one stated in chapter 2, section 2.5. The pass shows two things the first cut did not: 1.2 has two weeks of float, not none, because nothing before Week 11 needs it; and 6.1 has four weeks, because the test plan is the first task that needs the acceptance criteria. The test plan (6.2) is planned at its latest start, in Week 9, so it now has no float left; this is noted under risk R9.

**Progress against the baseline on 13 December 2026.** WBS 1.1, 2.1 to 2.3, 6.1, 3.1 to 3.3, 4.1 to 4.4, 1.2, 5.1 and 5.2.1 are done ahead of their baseline weeks, and 5.2.2 and 5.2.3 are finished in code. The team's milestone sign-offs (M2, M3) are still to be recorded at the meetings in their baseline weeks. Finishing early does not move the baseline: the Gantt chart keeps its bars, and the weekly meetings and milestones stay where they are, so the extra time is held as a buffer before Week 12 rather than spent on extra scope (risk R3).

## 7.6 Risk register

Reviewed in Week 8. R2 and R8 are now less likely, because a script checks the names and the code was brought in line with the frozen design; R9 is new.

| ID | Risk | Likelihood | Impact | Response |
| --- | --- | --- | --- | --- |
| R1 | A member is unavailable during exams or through illness | High | Medium | Every chapter has a named reviewer who can take over; Week 11 is a buffer |
| R2 | Names in the DFD, ER diagram, class diagram and database do not match | Low (was High) | Medium | One shared data dictionary sets every name; design review in Week 7; since Week 8 `tools/check_names.py` compares all the models and the prototype schema, and runs with the tests |
| R3 | Scope creep from features seen in existing products or wanted by the team | Medium | High | SRS frozen at Week 4; every change goes through the change log and a team vote |
| R4 | Work is lost or versions get mixed up | Medium | High | One shared repository with version history; only the integrator edits the master file |
| R5 | No real shop owner takes part, so the requirements and the stand-in reviews of the paper prototype and Increment 1 may miss real needs | High | Medium | Requirements rest on published research (chapter 3, Appendix A); a team member who did not build the screen acts as the shop owner, with a persona and a heuristic review; the gap is stated as a limitation |
| R6 | The prototype stack is new to the team | Medium | Medium | Use a stack the team already knows; keep the prototype to three flows |
| R7 | Members upload different versions of the final document | Low | High | Freeze the final file, share it once in the team group and confirm every upload matches |
| R8 | The Increment 1 code, started before the design (change log C3), drifts from the documents | Low (was Medium) | Medium | Design frozen at M3; in Week 8 the code was brought in line with the frozen design (findings D1 to D4, D10 to D12); changes after Week 7 go through the change log; names come from the data dictionary and are checked by script |
| R9 | Work finished ahead of its baseline week is reviewed by the team only at its milestone meeting, so a problem found then may mean rework in documents written after it | Medium | Medium | Every sign-off table stays blank until the meeting; a change after a sign-off goes through the change log; the name check and the tests are run again after any change; the time gained is kept as a buffer, not used for new scope |

## 7.7 Risk monitoring

To do: record each week whether any risk occurred or changed, with the meeting log as evidence.

| Week | Risk | What happened | Action taken |
| --- | --- | --- | --- |
| 2 | R5 | The team decided not to visit repair shops, so no shop owner is available for requirements | Secondary research on existing repair shop software and published studies replaced the interviews (change log C4) |
| 2 | R3, R5 | The team decided to use no field work at any stage, so no real shop owner reviews the prototype | A team member stands in for the shop owner, with a persona and a heuristic review; R3 and R5 reworded (change log C5) |
| 3 | R5 | The paper prototype was checked by a stand-in playing a persona, not by a shop owner | Walkthrough and heuristic review gave 26 findings; the limits are stated in chapter 4, Appendix C |
| 3 | R3 | The review suggested three features beyond FR1 to FR15 | Kept as candidate changes for the vote before M2; none added (chapter 4, section 4.8) |
| 4 | R3 | Five candidate changes had to be settled before the SRS was frozen | Two small ones accepted (technician filter, WhatsApp alerts), three left for future scope; all recorded as change log C7, and the SRS frozen with acceptance criteria for every requirement (chapter 4, sections 4.8.2 and 4.9) |
| 4 | R5 | Twelve open issues (S1 to S12) had no shop owner to settle them | Settled from published sources (GST rule 46, the DPDP Act and Rules, Week 2 findings) and recorded with their basis (chapter 4, section 4.8.1) |
| 5 | R2 | SRS v1.0 needed new data (bill lines, reorder lines, alerts) that the 13-entity model could not hold | Three entities added through change log C8, named in the data dictionary first and then in the ER diagram and DFDs |
| 7 | R2 | Five models (data dictionary, schema, ER diagram, class diagram, DFDs) had to agree before the design freeze | A script, `tools/check_names.py`, compares them; all 112 attributes matched. It found that the prototype's schema lags the design, which is fixed first in Week 8 (chapter 6, section 6.8, D1) |
| 7 | R8 | The early prototype had drifted from the frozen design (trigger text, assignment, notes, receipt, login) | Listed as design review findings D2 to D4 and D10 to D12, to be fixed before any new feature in Week 8 |
| 8 | R2, R8 | The early code did not match the frozen design in seven places, and building the returning-customer lookup showed that condition notes belonged to the job, not the device | Findings D1 to D4 and D10 to D12 fixed in the code with tests; the design fault fixed as D13 before the M3 sign-off; one schema check found faulty by a test (defect DEF-1, chapter 8) |
| 8 | R9 | Weeks 4 to 8 were finished ahead of the baseline, before the team's sign-offs | New risk R9 added; the M2 and M3 sign-off tables left blank for the meetings |
