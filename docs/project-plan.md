# Fixora (Repair Shop Management System): Project Plan

Repository copy of the team plan doc, 9 December 2026. Team of 6, 12 weeks.

## How to use this plan

The team chose the Repair Shop Management System in its first lab session, and the 12-week plan below starts there.

The figures rest on these assumptions. If one changes, the schedule and budget are adjusted to match.

- Team of 6 members; two pairs share roles (see Team roles)
- 12 weeks from topic approval to final upload
- About 6 hours per member per week, lab sessions included
- Documentation, design and analysis carry the marks, so the code is a small prototype only
- The final write-up goes into the circulated template, one common document per team

The topic has neither NLP nor security at its core, so it does not overlap with the team's projects in other subjects.

## Project topic: Repair Shop Management System

The Repair Shop Management System (RSMS), product name Fixora, replaces paper job slips in a small phone and laptop repair shop with one web system that tracks every device from intake to delivery.

**Problem.** Small repair shops track jobs on paper slips, WhatsApp messages and memory. Devices get misplaced, customers phone repeatedly for updates and technicians wait for parts nobody ordered. Quotes also go stale when supplier prices rise, as they did during the chip shortage.

**Objectives**

1. Give every device a unique job number and a receipt at intake.
2. Track each job through defined stages that every staff member can see.
3. Build quotes from current part prices and record the customer's approval before work starts.
4. Keep spare-parts stock, reserve parts for each job and list reorders when stock runs low.
5. Produce bills, warranty records and weekly owner reports on turnaround time, revenue and slow-moving stock.

**Scope**

- In scope: one shop with up to 5 staff; customers and devices; job cards and status tracking; quotes; parts stock; supplier reorder lists; billing with GST; warranty; simulated SMS, WhatsApp or email alerts (change log C7); owner reports.
- Out of scope: online payments, more than one branch, GST filing and accounting, links to supplier systems, and a native mobile app (the web system works in a phone browser instead).

**Actors**

| Actor | Role in the system |
| --- | --- |
| Customer | Drops off the device, approves or rejects the quote, collects and pays |
| Front desk | Creates job cards, prints receipts, updates customers, takes payment |
| Technician | Diagnoses faults, lists parts needed, repairs, tests and updates job status |
| Owner (admin) | Manages users, prices and suppliers, and views reports |
| Parts supplier (external) | Receives reorder lists outside the system and delivers parts |
| Notification service (external) | Sends status messages; simulated in the prototype |

## Life cycle model: Incremental

The plan started with the Incremental model, changed to RAD on 9 December 2026 (change log C1) and returned to Incremental on 12 December 2026 (change log C6). The Increment 1 code was started early, in Week 1 (change log C3), and is finished against the frozen design in Weeks 8 and 9. The project uses no field work: nobody visits a repair shop, and a team member stands in for the shop owner (change log C4, C5).

Use the Incremental model: gather the requirements and analyse and design the whole system up front, then build and test it in three increments, core features first. Each increment adds features to the one before and ends with a working build. The whole system is analysed and designed on paper, because the documentation carries the marks.

**Why it fits**

- The core of a repair shop (intake, tracking, billing) is well understood from published research and existing products (chapter 3), so the whole system can be specified and designed up front. Parts and report details firm up once Increment 1 has been reviewed.
- Each increment ends with a working build. If time runs short, the later increments are dropped and a working core is still submitted, so scope bends and the deadline holds.
- It does not need a user every week. The project has no real shop owner (change log C5), so a model that rests on weekly user reviews, such as RAD or Scrum, loses its main strength. The Incremental model needs one review at the end of each increment, which a stand-in shop owner can give.
- The design is frozen in Week 7, before Increment 1 is finished, so the code follows the documents instead of running ahead of them.
- The increments group the nine modules in the size table, which pairs can build in parallel in a part-time student team.
- It borrows two ideas from other models: a Week 3 paper prototype of the main screens from prototyping, and test cases written beside each requirement from the V-model.

**Phases**

| Phase | Weeks | Work | Milestones |
| --- | --- | --- | --- |
| Requirements | 1 to 4 | Plan, feasibility study from published research, use cases, paper prototype checked by the stand-in shop owner in Week 3, SRS | M1 plan agreed, M2 SRS frozen |
| Analysis and design | 5 to 7 | Analysis and design models for the whole system, all three increments included; database schema and wireframes; design review | M3 design frozen |
| Increment 1 build and test | 8 to 10 | Finish the core flows against the frozen design; the stand-in shop owner reviews Increment 1 at the demo; test plan, test runs and defect fixes; Increment 2 only if the team is ahead | M4 prototype demo |
| Final delivery | 11 to 12 | Quality and maintenance chapters, user manual, final document and presentation | M5 final upload |

**Increments**

| Increment | Features | Build plan |
| --- | --- | --- |
| 1: Core | Login and roles, customers and devices, job cards, status tracking, technician assignment, search, receipt | Code started early, in Week 1 (change log C3); finished against the frozen design in Weeks 8 and 9; reviewed by the stand-in shop owner at the M4 demo; tested in Week 10 |
| 2: Parts and money | Quotes and approval, parts stock, part reservation, reorder list, billing with GST | Designed in full; built in Week 10 only if the team is ahead |
| 3: Service extras | Warranty, status alerts, price-change flags on open quotes, owner reports | Designed and documented only |

**How the Incremental model's weak points are handled**

The Incremental model has four known weak points. Each one has a response in this project.

| Weak point | Response in this project |
| --- | --- |
| The whole system must be understood well enough up front to split it into increments | Published research and existing products (chapter 3) settle the requirements by Week 4; the size table splits RSMS into nine modules, grouped into three increments |
| Working software is seen late, so mistakes in the screens can surface after the design is frozen | The stand-in shop owner checks the Week 3 paper prototype; the Increment 1 code already runs (change log C3), so the review at the M4 demo sees a full build; its findings feed Increment 2 through the change log |
| Later increments can expose problems in the design of earlier ones | The design covers all three increments before Increment 1 is finished, the layered architecture keeps modules apart, and every name comes from the data dictionary (risks R2, R8) |
| Each increment must be integrated and retested, which adds cost | The automated test suite is rerun after every change; only Increment 1 is built in this project |

The stand-in shop owner is a team member who did not build the screen under review. They work through the use cases with a shop owner persona drawn from the Week 2 research and check the screens against usability heuristics (Nielsen and Molich, 1990). What a stand-in cannot catch is risk R5.

**How the seven process models compare for this project**

| Model | Fit | Reason |
| --- | --- | --- |
| Incremental | Chosen | Core first, extras later; scope can be cut without missing the deadline; needs one review per increment, which a stand-in shop owner can give |
| RAD | Poor | Used from 9 to 12 December 2026 (change log C1, C6). It rests on users reviewing prototypes every week; with no real shop owner its main strength is lost, and fast prototyping pulls the code ahead of the design |
| Waterfall | Partial | Clear phases suit a document-led project, but one delivery at the end leaves no fallback if time runs out |
| V-model | Partial | Strong test planning, borrowed here, but built for safety-critical systems with fixed requirements |
| Prototyping | Partial | Good for settling screens, used in Week 3, but costly as a whole life cycle because prototypes are thrown away |
| Agile (Scrum) | Partial | Workable, but needs a product owner every sprint and sprint meetings that a part-time team cannot keep up |
| Spiral | Poor | Formal risk analysis on every loop suits large, high-risk projects, not a 12-week student project |

## Project parameters: size, budget and duration

The full system is about 6.0 KLOC, which Basic COCOMO puts at 15.75 person-months over about 7 months, or ₹10.7 lakh at professional rates. The team has 2.84 person-months in 12 weeks, so the whole system is designed but only the main Increment 1 flows are built.

**Size**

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

**Effort and duration (Basic COCOMO, organic mode)**

Organic mode fits a small team working on a familiar kind of problem with flexible requirements.

- Effort: E = 2.4 × 6.0^1.05 = 15.75 person-months
- Duration: D = 2.5 × 15.75^0.38 = 7.13 months
- Average staffing: E ÷ D = 2.2 people

Treat these as rough guides, since COCOMO was calibrated on professional teams.

**Budget**

| Item | Amount (₹) | Basis |
| --- | --- | --- |
| Staff cost | 9,76,500 | 15.75 person-months × ₹62,000 per month |
| Contingency (10%) | 97,650 | Hosting, messaging gateway, test devices and estimating error |
| Total, full system | 10,74,150 | About ₹10.7 lakh |

The rate is the 2026 average base salary for an early-career software engineer in India, ₹7,44,413 a year (PayScale, 2026), divided by 12 and rounded. It covers salary only, so a company quote with overheads would be higher.

The student project itself spends no cash:

| Item | Cash cost (₹) | Note |
| --- | --- | --- |
| Team effort | 0 | 6 members × 12 weeks × 6 hours = 432 hours, or 2.84 person-months at 152 hours each; worth ₹1.76 lakh at the same rate |
| Hardware | 0 | Members' own laptops and lab PCs |
| Software | 0 | Free tools: PlantUML or draw.io, Git, VS Code, Python, Flask and SQLite |
| Demo hosting | 0 | Run on a lab PC or a member's laptop |
| Field visits | 0 | None: secondary research replaced the shop visits (change log C4) |

**Duration**

12 weeks, Week 1 to Week 12, with five milestones (see the schedule).

**Scope reality check**

The team's 2.84 person-months is 18% of the 15.75 the full system needs. Even Increment 1 alone (2.5 KLOC) comes to 6.3 person-months. So the plan designs all three increments on paper and builds a prototype of three flows only: create a job card, update its status and search.

Six members still cover less than a fifth of the full effort, so the prototype stays at three flows. Chapter 2 records this decision: it shows the scope and time constraints being managed, not ignored.

## Team roles

Six members split the work six ways. Each person leads one area, owns at least one chapter, draws at least one diagram and reviews one chapter written by someone else. Names were added on 10 December 2026. Parth Bagwe and Shravya Sinha share the project lead and data modeller roles, and Aruhi Sharma and Samriddhi Shaw share the requirements analyst and tester roles. Within each pair, the member number shows who leads which chapters; the other backs them up.

| Member | Name | Role | Chapters owned | Main tasks and diagrams | Busiest weeks |
| --- | --- | --- | --- | --- | --- |
| 1 | Parth Bagwe | Project lead and data modeller | Introduction, project plan, estimation and risk, conclusion | Gantt chart, activity network (PERT or CPM), COCOMO estimate, risk register, meeting log, version control set-up, configuration management section, final merge and upload | 1, 8, 12 |
| 2 | Aruhi Sharma | Requirements analyst and tester | Feasibility study, SRS, user manual | Secondary research, use case diagram, activity diagram, traceability matrix | 2 to 4, 6, 11 |
| 3 | Shravya Sinha | Project lead and data modeller | Analysis models, database design | Context diagram, DFD levels 1 and 2, ER diagram, data dictionary, normalised schema, function point count | 5, 7, 8 |
| 4 | Dheeraj Rao | System designer | Design: architecture and UML | Class diagram, state diagram, sequence diagrams for the quote and billing flows, architecture diagram, maintenance plan section | 6, 7, 11 |
| 5 | Ishu Raj | UI designer and developer | User interface and prototype | Paper prototype, wireframes for five screens, sequence diagram for creating a job card, component and deployment diagrams, Increment 1 prototype, presentation slides | 3, 7 to 10 |
| 6 | Samriddhi Shaw | Requirements analyst and tester | Testing; quality, maintenance and configuration management | Test plan, black-box test cases, control flow graph for basis path testing, defect log, test report, quality metrics | 9 to 11 |

Outside their busiest weeks, members help whoever is busiest. The data modeller sets up the prototype database in Week 8, the designer helps fix defects in Week 10, and everyone presents their own part in Week 12.

**Review pairs**

- Parth Bagwe reviews the testing and quality chapters (Samriddhi Shaw)
- Samriddhi Shaw reviews the SRS for testability (Aruhi Sharma)
- Aruhi Sharma checks the UI and prototype against the requirements (Ishu Raj)
- Ishu Raj reviews the project plan and estimates (Parth Bagwe)
- Shravya Sinha and Dheeraj Rao review each other's analysis and design chapters, which keeps names consistent across diagrams

## Work breakdown structure

The project breaks into 8 areas and 28 work packages, with three Level 4 tasks (5.2.1 to 5.2.3) under the prototype build. Each area has a lead role, and each work package has an owner, a deliverable and weeks matching the Gantt chart. The WBS chart image is `diagrams/png/02-wbs.png`.

Each area maps to one or two chapters of the final document, so a finished area means a chapter ready for review.

| WBS ID | Work package | Deliverable | Owner | Weeks |
| --- | --- | --- | --- | --- |
| **1** | **Project management** | Project plan and estimation chapters | Parth Bagwe | 1 to 12 |
| 1.1 | Project plan and WBS | Plan v0.1: life cycle, size, budget, duration, WBS (M1) | Parth Bagwe | 1 |
| 1.2 | Estimation and risk register | Function point count, COCOMO estimate, refined Gantt, activity network, risk register | Parth Bagwe, Shravya Sinha | 8 |
| 1.3 | Meeting log and tracking | Weekly meeting log and updated tracker | Parth Bagwe | 1 to 12 |
| **2** | **Requirements** | Feasibility study and SRS chapters | Aruhi Sharma | 2 to 10 |
| 2.1 | Feasibility and interviews | Feasibility report, secondary research notes (change log C4) | Aruhi Sharma, Samriddhi Shaw | 2 |
| 2.2 | Use cases and paper prototype | Use case list, sketches of five screens | Aruhi Sharma, Ishu Raj | 3 |
| 2.3 | SRS with MoSCoW priorities | SRS v1.0 (M2) | Aruhi Sharma | 4 |
| 2.4 | Traceability matrix | Matrix linking FR1 to FR15 to design elements and tests | Aruhi Sharma | 4 to 10 |
| **3** | **Analysis** | Analysis chapter | Shravya Sinha | 5 to 6 |
| 3.1 | Context diagram and DFDs | DFD levels 0, 1 and 2 | Shravya Sinha | 5 |
| 3.2 | ER diagram and data dictionary | ER diagram, data dictionary | Shravya Sinha | 5 |
| 3.3 | Use case and activity diagrams | Use case diagram, activity diagram with swimlanes | Aruhi Sharma | 6 |
| **4** | **Design** | Design chapter | Dheeraj Rao | 6 to 7 |
| 4.1 | Architecture and UML diagrams | Architecture, class, three sequence and state diagrams | Dheeraj Rao, Ishu Raj | 6 |
| 4.2 | Database schema and wireframes | Normalised schema, wireframes for five screens | Shravya Sinha, Ishu Raj | 7 |
| 4.3 | Component and deployment | Component and deployment diagrams | Ishu Raj | 7 |
| 4.4 | Design review | Design v1.0 (M3) | Dheeraj Rao with all members | 7 |
| **5** | **Prototype** | Implementation section and demo | Ishu Raj | 8 to 10 |
| 5.1 | Environment set-up | Code repository, database, coding standard | Shravya Sinha, Ishu Raj | 8 |
| 5.2 | Increment 1 build | Create job card, update status and search flows, finished against the frozen design and reviewed by the stand-in shop owner at the demo (M4) | Ishu Raj | 8 to 9 |
| 5.2.1 | Build create job card flow | Working flow that matches the frozen design | Ishu Raj | 8 |
| 5.2.2 | Build update status flow | Working flow that matches the frozen design | Ishu Raj | 9 |
| 5.2.3 | Build search jobs flow | Working flow that matches the frozen design; all three flows finished for the demo | Ishu Raj | 9 |
| 5.3 | Defect fixes | Corrected build | Ishu Raj, Dheeraj Rao | 10 |
| **6** | **Testing** | Testing chapter | Samriddhi Shaw | 4 to 10 |
| 6.1 | Acceptance criteria | Acceptance criteria for each requirement in the SRS | Samriddhi Shaw | 4 |
| 6.2 | Test plan and black-box cases | Test plan, equivalence and boundary value test cases | Samriddhi Shaw, Aruhi Sharma | 9 |
| 6.3 | White-box tests and execution | Basis path tests, executed test cases | Samriddhi Shaw | 10 |
| 6.4 | Defect log and test report | Defect log, test report | Samriddhi Shaw | 10 |
| **7** | **Quality and maintenance** | Quality and maintenance chapter | Samriddhi Shaw | 11 |
| 7.1 | Quality metrics | Size, defect and effort metrics | Samriddhi Shaw | 11 |
| 7.2 | Maintenance plan | Maintenance types and change process | Dheeraj Rao | 11 |
| 7.3 | Configuration management | Version and change control section | Parth Bagwe | 11 |
| 7.4 | User manual | User manual with screenshots | Aruhi Sharma | 11 |
| **8** | **Integration and submission** | Final document and presentation | Parth Bagwe | 12 |
| 8.1 | Merge into the template | Single master document | Parth Bagwe | 12 |
| 8.2 | Consistency check | Names, figures and references checked across chapters | All | 12 |
| 8.3 | Presentation and final upload | Slides, rehearsal, identical upload by every member (M5) | Ishu Raj with all members | 12 |

The weeks above are the agreed baseline. WBS 2.1 and 2.2 were finished ahead of their baseline weeks, by 12 December 2026, and their weeks stay as planned. WBS 5.1 and 5.2.1 to 5.2.3 started early: the environment and all three flows were built in Week 1 (change log C3). In their baseline weeks (8 and 9) the code is checked against the frozen design and finished, and the stand-in shop owner reviews Increment 1 at the M4 demo in Week 9.

## 12-week schedule

The plan runs 12 weeks in four Incremental phases with five milestones. The whole system is designed first and the design is frozen at the end of Week 7. Increment 1 is then built in Weeks 8 and 9 and tested in Week 10. Its code was started early, in Week 1 (change log C3), so Weeks 8 and 9 finish a working build against the frozen design instead of starting from nothing.

The Gantt chart image is `diagrams/png/02-gantt-chart.png`. Dark bars span each WBS area, light bars show its work packages and diamonds mark the milestones. Week 11 is kept light so slipped work can catch up before the final week.

| Week | Work | Deliverable | Owner | Status |
| --- | --- | --- | --- | --- |
| 1 | Form the team, agree topic and roles, choose the life cycle model, make first-cut size, budget and duration estimates | Project plan v0.1 (M1: plan agreed) | Parth Bagwe with all members | Plan drafted; the M1 vote is to be recorded in the meeting log |
| 2 | Feasibility study (technical, economic, operational, schedule, legal); secondary research on existing repair shop software and published studies, in place of shop visits (change log C4) | Feasibility report, secondary research notes | Aruhi Sharma, Samriddhi Shaw | Done ahead of the baseline (feasibility report v0.3, 12 December 2026); team review at the Week 2 check-in |
| 3 | Use cases and user stories; paper prototype of five key screens; check them against a shop owner persona drawn from the Week 2 research | Use case list, screen sketches | Aruhi Sharma, Ishu Raj | Done ahead of the baseline (12 December 2026): chapter 4, sections 4.5 to 4.8 and Appendices B and C; team review at the Week 3 check-in |
| 4 | SRS in the IEEE 830 structure with MoSCoW priorities; start the traceability matrix; team review | SRS v1.0 (M2: SRS frozen) | Aruhi Sharma, Samriddhi Shaw | Done ahead of the baseline (13 December 2026): SRS v1.0 in chapter 4, with issues S1 to S12 settled as business rules, acceptance criteria (WBS 6.1) and the traceability matrix; candidate changes decided (change log C7). Team sign-off (M2) at the Week 4 check-in |
| 5 | Context diagram, DFD levels 1 and 2, ER diagram, data dictionary | Analysis chapter | Shravya Sinha | Done ahead of the baseline (13 December 2026): chapter 5, sections 5.1 to 5.3, 5.6 and 5.7; data dictionary version 0.2 with three new entities (change log C8) |
| 6 | Architecture; use case, class, sequence, activity and state diagrams | Design chapter draft | Dheeraj Rao, Aruhi Sharma, Ishu Raj | Done ahead of the baseline (13 December 2026): chapter 5, sections 5.4 and 5.5; chapter 6, sections 6.1 to 6.4 |
| 7 | Database schema, UI wireframes, component and deployment diagrams; design review | Design chapter v1.0 (M3: design frozen) | Shravya Sinha, Dheeraj Rao, Ishu Raj | Done ahead of the baseline (13 December 2026): chapter 6, sections 6.5 to 6.8, `docs/design/rsms-schema.sql`, data dictionary version 0.3. M3 sign-off to be recorded at the Week 7 meeting |
| 8 | Increment 1 build starts: set up the environment and bring the early core flows in line with the frozen design; refine size with function points and COCOMO; Gantt chart and activity network; risk register | Project management chapter | Parth Bagwe, Shravya Sinha, Ishu Raj | Done ahead of the baseline (13 December 2026): the Increment 1 code brought in line with the frozen design (findings D1 to D4, D10 to D12: login, roles, form tokens, assignment, settings, receipt, backup; 302 tests pass); function point count (chapter 5, section 5.8: 220.5 FP); size and COCOMO refined (5.9 KLOC, 15.47 person-months, budget unchanged); schedule check with float; risk register reviewed (R9 added) in chapter 7 |
| 9 | Finish Increment 1 (core prototype); the stand-in shop owner reviews it at the demo; test plan; black-box test cases (equivalence partitioning, boundary values) | Prototype (M4: demo), test plan | Ishu Raj, Samriddhi Shaw | Test plan and black-box cases done ahead of the baseline (13 December 2026): chapter 8, sections 8.1 to 8.4 (86 equivalence classes, 33 valid and 53 invalid; boundary values; state transitions; 61 test cases traced to the acceptance criteria; 18 more boundary tests, 320 in all). The M4 demo record (section 8.5: tasks, Week 3 findings recheck, timed trial, browsers, sign-off) is left blank for the demo |
| 10 | Run tests, log and fix defects, white-box test one module (basis path); Increment 2 only if ahead | Test report | Samriddhi Shaw, Ishu Raj | Done ahead of the baseline (13 December 2026): all 61 test cases run and passed; basis path test of `change_status` (V(G) = 15, 13 feasible paths, Figure 8.1); defect log DEF-1 to DEF-5, all fixed; test report (chapter 8, sections 8.6 to 8.9); 344 automated tests, 98% coverage. Increment 2 not started: the M4 demo checks come first |
| 11 | Quality metrics, maintenance plan, configuration management, user manual; catch up on slipped work | Quality and maintenance chapter | Samriddhi Shaw, Dheeraj Rao, Aruhi Sharma, Parth Bagwe | Done ahead of the baseline (13 December 2026): chapter 9 (metrics measured on the build: 1,833 lines, mean complexity 3.7, 2.2 product defects per KLOC, 98% coverage; maintenance plan and change process; configuration items and baseline tags M1 to M5) and the user manual with screenshots (`docs/user-manual/`). Effort hours and milestone dates are for the team to fill in |
| 12 | Merge everything into the template, check names and references, rehearse the presentation, upload | Final document (M5: final upload) | Parth Bagwe with all members | Started early (13 December 2026): `tools/check_consistency.py` checks citations, figures, section references, identifiers and the writing rules across the documents (0 problems); chapter 1 background and a chapter 10 draft written. Merging into the template, the slides, the rehearsal and the upload are for the team in Week 12 |

## Constraint plan: scope, time, cost, staff, resources

Each of the five constraints has one main threat in this project and a rule that protects it. The rule that matters most: cut scope, never the deadline.

| Constraint | Main threat | How the plan protects it | Evidence in the document |
| --- | --- | --- | --- |
| Scope | Features seen in existing products keep being added, and the full system is too big for 12 weeks | MoSCoW priorities, SRS frozen at Week 4, changes logged and agreed by the team, prototype limited to Increment 1 | SRS, change log |
| Time | Exams and other subject deadlines eat into weeks; late work loses value, as late oxygen did in the COVID example | Five milestones, increments that can be dropped without losing the working core, Week 11 kept light as a buffer, weekly check-ins, the Increment 2 build dropped before any date slips | Gantt chart, meeting log |
| Cost | No cash budget | Free tools only; the full-system cost is estimated on paper with COCOMO | Project parameters |
| Staff | Uneven skills and availability | Roles matched to strengths, an owner and a reviewer for every chapter, pairs on the harder diagrams | Team roles, contribution table |
| Resources | Limited lab hours and laptops; no access to a real repair shop | An agenda before each lab session, published research and a stand-in shop owner in place of field work (change log C4, C5), diagrams reused across chapters instead of redrawn | Meeting log, feasibility study |

**The same constraints inside the repair shop**

The five constraints also shape the system itself, which gives the SRS and design chapters something concrete to discuss.

- Scope: the system serves one shop, not a chain.
- Time: every job carries a promised date, and the owner report tracks turnaround time.
- Cost: part prices change, so quotes carry a validity date and open quotes are flagged when a price rises.
- Staff: jobs are assigned by technician skill, and workload reports stop one technician being overloaded.
- Resources: parts are reserved per job, and slow-moving stock is reported so money is not tied up on shelves.

## Requirements starter

These 23 requirements gave the SRS a head start. The Week 2 secondary research (chapter 3, Appendix A) confirmed them, and SRS v1.0 froze them in Week 4 (M2). Write the SRS in the IEEE 830 structure unless the circulated template sets another.

**Functional requirements**

| ID | Requirement | Priority | Increment |
| --- | --- | --- | --- |
| FR1 | Staff log in with a role: owner, front desk or technician | Must | 1 |
| FR2 | Front desk registers a customer and a device (brand, model, serial or IMEI number, condition notes) | Must | 1 |
| FR3 | Front desk creates a job card with the fault and a promised date, and prints a receipt with the job number | Must | 1 |
| FR4 | Staff move a job through defined statuses, and each change records who made it and when | Must | 1 |
| FR5 | Owner or front desk assigns each job to a technician | Must | 1 |
| FR6 | Staff search jobs by job number, phone number, status or assigned technician | Must | 1 |
| FR7 | Technician prepares a quote from parts and labour; front desk records approval or rejection | Should | 2 |
| FR8 | Owner maintains parts stock with a reorder level for each part | Should | 2 |
| FR9 | The system reserves parts when a quote is sent and releases them if the quote is rejected | Should | 2 |
| FR10 | The system lists parts to reorder, grouped by supplier | Should | 2 |
| FR11 | Front desk generates a bill with GST and records the payment mode | Should | 2 |
| FR12 | The system records warranty periods and links a warranty return to its original job | Could | 3 |
| FR13 | The system sends status alerts by SMS, WhatsApp or email, simulated in the prototype | Could | 3 |
| FR14 | The system flags open quotes when a part price changes | Could | 3 |
| FR15 | Owner views reports on turnaround time, revenue, technician workload and slow-moving stock | Could | 3 |

Will not have this time: online payments, more than one branch, a customer mobile app, a tracking link for customers, barcode or QR labels, and photos or a condition checklist at intake (change log C7).

FR6 and FR13 were widened when the SRS was frozen (change log C7). SRS v1.0 (chapter 4) adds business rules BR1 to BR22, which say exactly what each requirement means, and acceptance criteria for every requirement.

**Non-functional requirements** (targets set by the team; no published source confirms them, chapter 3, section 3.8)

| ID | Type | Requirement |
| --- | --- | --- |
| NFR1 | Performance | A job search returns results within 2 seconds with 10,000 jobs stored |
| NFR2 | Usability | Front desk staff create a job card in under 3 minutes after 15 minutes of training |
| NFR3 | Availability | The system is usable throughout shop hours, with a daily backup |
| NFR4 | Security | Role-based access, hashed passwords, and revenue reports visible to the owner only |
| NFR5 | Reliability | No job record is lost, and every status change is logged |
| NFR6 | Portability | Runs in current desktop and phone browsers |
| NFR7 | Maintainability | Layered design and a written coding standard |
| NFR8 | Privacy | Stores only the customer data the shop needs, in line with the Digital Personal Data Protection Act 2023 |

## Analysis and design deliverables

The document needs 16 diagrams and models; tick each one off once it is drawn and reviewed.

- [x] Context diagram (DFD level 0): RSMS with customer, front desk, technician, owner, supplier and notification service
- [x] DFD level 1: six processes (register job, diagnose and quote, manage parts, repair and test, bill and deliver, report) and five data stores (customers, jobs, parts, suppliers, invoices)
- [x] DFD level 2 for the diagnose and quote process
- [x] ER diagram: Customer, Device, JobCard, Staff, Quote, QuoteItem, Part, Supplier, PurchaseOrder, Invoice, Payment, Warranty, StatusLog, and since change log C8 InvoiceItem, PurchaseOrderItem and StatusAlert
- [x] Data dictionary for every entity and attribute
- [x] Use case diagram: six actors and 15 use cases, with include and extend links (create job card includes print receipt); the owner specialises front desk and technician
- [x] Class diagram with attributes, methods and multiplicities (one customer owns many devices; one device has many job cards)
- [x] Three sequence diagrams: create a job card; prepare and approve a quote with part reservation; bill and deliver
- [x] Activity diagram with swimlanes for front desk, technician, owner and customer
- [x] State diagram for the job card (states and transitions below)
- [x] Architecture: three layers (browser client, application server, database)
- [x] Component and deployment diagrams
- [x] Database schema normalised to third normal form (`docs/design/rsms-schema.sql`)
- [x] Wireframes for five key screens: new job, job board, quote, parts stock, bill; and the printed receipt
- [x] Gantt chart and activity network (PERT or CPM) for the schedule (float for every node in chapter 7, section 7.5, Week 8)
- [x] Traceability matrix linking FR1 to FR15 to design elements and test cases (design elements filled in Week 7; test modules for Increment 1 in Week 8; test case numbers in Weeks 9 and 10; FR7 to FR15 get test cases when built)

**Job card states and transitions**

Nine states, two early exits and one rework loop. These states are the statuses FR4 refers to.

| From | To | Trigger |
| --- | --- | --- |
| (start) | Received | Job card created |
| Received | Diagnosing | The assigned technician starts diagnosis |
| Diagnosing | Quote sent | Fault found, quote prepared |
| Diagnosing | Returned unrepaired | Cannot be repaired |
| Quote sent | In repair | Approved, parts in stock |
| Quote sent | Awaiting parts | Approved, parts not in stock |
| Quote sent | Returned unrepaired | Customer rejects |
| Awaiting parts | In repair | Parts arrive |
| In repair | Testing | Repair done |
| Testing | In repair | Test fails |
| Testing | Ready for pickup | Test passes |
| Ready for pickup | Closed | Paid and collected |
| Returned unrepaired | Closed | Device collected |
| Closed | (end) | |

## Risk register

Eight risks need watching. The most likely are a member dropping out during exams, diagrams that use different names for the same thing, and requirements and reviews that miss real needs because no real shop owner takes part.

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

This is the baseline register. It was reviewed in Week 8: R2 and R8 are now less likely and R9 (work finished ahead of its sign-off) was added. The current register is in chapter 7, section 7.6.

## Working on one common document

One person, the integrator, owns the master copy in the circulated template. Everyone else writes their sections separately and hands them over by an agreed day each week.

- **Master file:** only the integrator edits it. Others write in their own chapter files in `docs/chapters/`, and the integrator merges once a week.
- **File names:** team number, project, version and date in every exported file name, for example Team07_RSMS_v0.3_2027-01-15.
- **Diagrams:** keep each diagram's editable source (PlantUML or draw.io) in `diagrams/` and its PNG export in `diagrams/png/`.
- **Names:** the data dictionary decides every entity and attribute name, so the DFDs, ER diagram, class diagram and database use the same words.
- **Weekly check-in (15 minutes in the lab):** what each member finished, what is next, blockers and decisions. Keep these notes in `docs/meeting-log.md`; it doubles as evidence for the project management chapter.
- **Contribution table:** record who wrote and who reviewed each chapter, so any discussion about marks rests on facts.
- **Final upload:** freeze the file in Week 12, export it in the required format, post that one file in the team group, and have every member upload exactly that file on the same day.

**Where each chapter comes from**

The integrator matches these to the headings in the circulated template.

1. Introduction: problem, objectives and scope (Project topic)
2. Project plan: life cycle model, size, budget, duration, schedule and roles (Weeks 1 and 8)
3. Feasibility study (Week 2)
4. Software requirements specification (Weeks 3 to 4)
5. Analysis models: DFDs, ER diagram and data dictionary (Week 5)
6. Design: architecture, UML diagrams, database and user interface (Weeks 6 to 7)
7. Estimation and risk management (Week 8)
8. Testing: plan, test cases and results (Weeks 9 to 10)
9. Quality, maintenance and configuration management (Week 11)
10. Conclusion, future scope and references (Week 12)

## References

Boehm, B.W. (1981) *Software engineering economics*. Englewood Cliffs, NJ: Prentice-Hall.

IEEE (1998) *IEEE recommended practice for software requirements specifications* (IEEE Std 830-1998). New York: IEEE.

ISO/IEC/IEEE (2018) *ISO/IEC/IEEE 29148:2018 Systems and software engineering: life cycle processes: requirements engineering*. Geneva: International Organization for Standardization.

Nielsen, J. and Molich, R. (1990) 'Heuristic evaluation of user interfaces', in *Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '90)*. New York: ACM, pp. 249-256.

PayScale (2026) *Average early-career software engineer salary in India*. Available at: https://www.payscale.com/research/IN/Job=Software_Engineer/Salary/3d540d01/Early-Career (Accessed: 8 December 2026).

Pressman, R.S. and Maxim, B.R. (2020) *Software engineering: a practitioner's approach*. 9th edn. New York: McGraw-Hill Education.

Sommerville, I. (2016) *Software engineering*. 10th edn. Harlow: Pearson.
