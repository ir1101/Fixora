# 7. Estimation and risk management

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead), with Shravya Sinha | Ishu Raj | 1.2 | Week 8 | Starter |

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

To do in Week 8: check the size against the function point count in section 5.8.

## 7.2 Effort and duration: Basic COCOMO, organic mode

Organic mode fits a small team working on a familiar kind of problem with flexible requirements (Boehm, 1981).

| Quantity | Formula | Result |
| --- | --- | --- |
| Effort | E = 2.4 × 6.0^1.05 | 15.75 person-months |
| Duration | D = 2.5 × 15.75^0.38 | 7.13 months |
| Average staffing | E ÷ D | 2.2 people |

These are rough guides, since COCOMO was calibrated on professional teams.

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

## 7.5 Risk register

| ID | Risk | Likelihood | Impact | Response |
| --- | --- | --- | --- | --- |
| R1 | A member is unavailable during exams or through illness | High | Medium | Every chapter has a named reviewer who can take over; Week 11 is a buffer |
| R2 | Names in the DFD, ER diagram, class diagram and database do not match | High | Medium | One shared data dictionary sets every name; design review in Week 7 |
| R3 | Scope creep from features seen in existing products or wanted by the team | Medium | High | SRS frozen at Week 4; every change goes through the change log and a team vote |
| R4 | Work is lost or versions get mixed up | Medium | High | One shared repository with version history; only the integrator edits the master file |
| R5 | No real shop owner takes part, so the requirements and the stand-in reviews of the paper prototype and Increment 1 may miss real needs | High | Medium | Requirements rest on published research (chapter 3, Appendix A); a team member who did not build the screen acts as the shop owner, with a persona and a heuristic review; the gap is stated as a limitation |
| R6 | The prototype stack is new to the team | Medium | Medium | Use a stack the team already knows; keep the prototype to three flows |
| R7 | Members upload different versions of the final document | Low | High | Freeze the final file, share it once in the team group and confirm every upload matches |
| R8 | The Increment 1 code, started before the design (change log C3), drifts from the documents | Medium | Medium | Design frozen at M3; in Weeks 8 and 9 the code is checked against the frozen design; changes after Week 7 go through the change log; names come from the data dictionary |

## 7.6 Risk monitoring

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
