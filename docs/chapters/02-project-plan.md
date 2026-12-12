# 2. Project plan

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead) | Ishu Raj | 1.1, 1.3 | Week 1 (M1), refined Week 8 | Starter |

Source: `docs/project-plan.md`. Change the plan first, then this chapter.

## 2.1 Life cycle model: Rapid Application Development (RAD)

Changed from Incremental to RAD on 9 December 2026 at the team's request (change log C1). Prototype construction started early, in Week 1 (change log C3); the weekly prototype reviews from Week 5 refine the working build. The project uses no field work: nobody visits a repair shop, and a team member stands in for the shop owner (change log C4, C5).

The team uses RAD: it plans the requirements quickly from published research, designs the system with working prototypes that a stand-in shop owner reviews every week, builds in fixed timeboxes, then cuts over. The whole system is still analysed and designed on paper, because the documentation carries the marks.

Why it fits:

- The deadline is fixed at 12 weeks. RAD fixes time in timeboxes and cuts scope instead of letting dates slip.
- Working screens are reviewed from Week 5, not Week 9, so mistakes in the job card and search flows show up while they are still cheap to fix.
- The system splits into modules (job cards, customers, login, parts, billing, reports) that pairs can build in parallel.
- Free tools with ready-made parts (Python, Flask, its template engine and SQLite) make fast construction possible.
- It keeps two ideas from other models: the Week 3 paper prototype, and test cases written beside each requirement, from the V-model.

### 2.1.1 RAD phases

| Phase | Weeks | Work | Milestones |
| --- | --- | --- | --- |
| Requirements planning | 1 to 4 | Plan, feasibility study, requirements workshop within the team, based on the Week 2 research, use cases, SRS | M1 plan agreed, M2 SRS frozen |
| User design | 3 to 7 | Paper prototype in Week 3; analysis and design models; working prototype of the core flows from Week 5, reviewed each week by a stand-in shop owner | M3 design frozen |
| Construction | 8 to 10 | Timebox 1 finishes the core flows; Timebox 2 only if the team is ahead; testing and defect fixes | M4 prototype demo |
| Cutover | 11 to 12 | Final tests, user manual, quality and maintenance chapters, final document and demo | M5 final upload |

### 2.1.2 Timeboxes

| Timebox | Features | Build plan |
| --- | --- | --- |
| 1: Core | Login and roles, customers and devices, job cards, status tracking, technician assignment, search, receipt | Prototype iterations in Weeks 5 to 7 (user design), completed in Weeks 8 to 9 (construction) |
| 2: Parts and money | Quotes and approval, parts stock, part reservation, reorder list, billing with GST | Designed in full; built in Week 10 only if the team is ahead |
| 3: Service extras | Warranty, status alerts, price-change flags on open quotes, owner reports | Designed and documented only |

### 2.1.3 How RAD's weak points are handled

RAD has four known weak points. Each one has a response in this project.

| Weak point | Response in this project |
| --- | --- |
| Needs users available full time | The project uses no field work, so no real user takes part (change log C5). A team member who did not build the screen acts as the shop owner in a 30-minute review each week from Week 5, works through the use cases with a shop owner persona drawn from the Week 2 research, and checks the screens against usability heuristics (Nielsen and Molich, 1990). What a stand-in cannot catch is risk R5 |
| Needs reusable components and strong tools | Python, Flask, its template engine and SQLite; free diagram tools |
| Speed can weaken documentation and design | The full analysis and design are still documented, the design is frozen at M3, and every name comes from the data dictionary (risk R8) |
| Suits only systems that split into modules | The size table already splits RSMS into nine modules |

### 2.1.4 Comparison of process models

| Model | Fit | Reason |
| --- | --- | --- |
| RAD | Chosen | Fixed timeboxes protect the deadline; weekly prototype reviews settle the screens early |
| Incremental | Partial | Core first with a fallback, but nothing working is reviewed until Week 9, too late to change the design |
| Waterfall | Partial | Clear phases suit a document-led project, but one delivery at the end leaves no fallback if time runs out |
| V-model | Partial | Strong test planning, borrowed here, but built for safety-critical systems with fixed requirements |
| Prototyping | Partial | Good for settling screens, and RAD's user design phase uses it, but on its own it gives no timeboxes or cutover |
| Agile (Scrum) | Partial | Workable, but needs sprint meetings and a product owner every sprint, which a part-time team cannot keep up |
| Spiral | Poor | Formal risk analysis on every loop suits large, high-risk projects, not a 12-week student project |

## 2.2 Project parameters

Full detail of the size and cost estimates is in chapter 7.

| Parameter | Value |
| --- | --- |
| Size | About 6.0 KLOC |
| Effort | 15.75 person-months (Basic COCOMO, organic mode) |
| Duration (commercial) | 7.13 months, about 2.2 people |
| Budget (commercial) | ₹10,74,150, about ₹10.7 lakh |
| Duration (this project) | 12 weeks |
| Team capacity | 6 members × 12 weeks × 6 hours = 432 hours = 2.84 person-months |
| Cash spent | ₹0, free tools only |

### 2.2.1 Scope reality check

The team's 2.84 person-months is 18% of the 15.75 the full system needs. Even Timebox 1 alone (2.5 KLOC) comes to 6.3 person-months. So the team designs all three timeboxes on paper and builds a prototype of three flows only: create a job card, update its status and search jobs.

This decision shows the scope and time constraints being managed, not ignored.

## 2.3 Team roles

Parth Bagwe and Shravya Sinha share the project lead and data modeller roles, and Aruhi Sharma and Samriddhi Shaw share the requirements analyst and tester roles. Within each pair, the member number shows who leads which chapters; the other backs them up.

| Member | Name | Registration no. | Role | Chapters owned | Busiest weeks |
| --- | --- | --- | --- | --- | --- |
| 1 | Parth Bagwe | 24BDS0284 | Project lead and data modeller | Introduction, project plan, estimation and risk, conclusion | 1, 8, 12 |
| 2 | Aruhi Sharma | 24BCT0193 | Requirements analyst and tester | Feasibility study, SRS, user manual | 2 to 4, 6, 11 |
| 3 | Shravya Sinha | 24BCE2077 | Project lead and data modeller | Analysis models, database design | 5, 7, 8 |
| 4 | Dheeraj Rao | 24BCE0972 | System designer | Design: architecture and UML | 6, 7, 11 |
| 5 | Ishu Raj | 24BDS0255 | UI designer and developer | User interface and prototype | 3, 5 to 10 |
| 6 | Samriddhi Shaw | 24BCE0472 | Requirements analyst and tester | Testing; quality, maintenance and configuration management | 9 to 11 |

### 2.3.1 Review pairs

| Reviewer | Reviews | Author |
| --- | --- | --- |
| Parth Bagwe | Testing and quality chapters | Samriddhi Shaw |
| Samriddhi Shaw | SRS, for testability | Aruhi Sharma |
| Aruhi Sharma | UI and prototype, against the requirements | Ishu Raj |
| Ishu Raj | Project plan and estimates | Parth Bagwe |
| Shravya Sinha and Dheeraj Rao | Each other's analysis and design chapters | Shravya Sinha and Dheeraj Rao |

## 2.4 Work breakdown structure

Figure 2.1: WBS chart (`diagrams/png/02-wbs.png`; PlantUML source `diagrams/02-wbs.puml`).

The project breaks into 8 areas and 28 work packages, with three Level 4 tasks (5.2.1 to 5.2.3) under the prototype build. The weeks are the agreed baseline; 5.1 and 5.2.1 to 5.2.3 started early, in Week 1 (change log C3), and their baseline weeks (5 to 9) are spent on prototype reviews and refinement. The Phase One submission (`docs/phase-1/`) holds the WBS document with the WBS dictionary and the Gantt chart workbook. The full table with deliverables is in `docs/project-plan.md`.

| WBS ID | Area | Lead | Weeks |
| --- | --- | --- | --- |
| 1 | Project management | Parth Bagwe | 1 to 12 |
| 2 | Requirements | Aruhi Sharma | 2 to 10 |
| 3 | Analysis | Shravya Sinha | 5 to 6 |
| 4 | Design | Dheeraj Rao | 6 to 7 |
| 5 | Prototype | Ishu Raj | 5 to 10 |
| 6 | Testing | Samriddhi Shaw | 4 to 10 |
| 7 | Quality and maintenance | Samriddhi Shaw | 11 |
| 8 | Integration and submission | Parth Bagwe | 12 |

## 2.5 Schedule

Figure 2.2: Gantt chart (`diagrams/02-gantt-chart.puml`; image `diagrams/png/02-gantt-chart.png`).

Figure 2.3: Activity network (`diagrams/02-activity-network.puml`). The critical path runs through 1.1, 2.1, 2.2, 2.3, 5.1, 5.2, 6.3, then 5.3 and 6.4, 7 and 8, and takes the full 12 weeks. Analysis and design finish in Week 7, which gives the test plan (6.2) one week of float.

| Week | RAD phase | Work | Deliverable |
| --- | --- | --- | --- |
| 1 | Requirements planning | Form the team, agree topic and roles, choose the life cycle model, first-cut estimates | Project plan v0.1 (M1: plan agreed) |
| 2 | Requirements planning | Feasibility study; secondary research on existing repair shop software and published studies (change log C4) | Feasibility report, secondary research notes |
| 3 | Requirements planning, user design | Use cases and user stories; paper prototype of five screens | Use case list, screen sketches |
| 4 | Requirements planning | SRS in IEEE 830 structure with MoSCoW priorities; start traceability matrix | SRS v1.0 (M2: SRS frozen) |
| 5 | User design | Context diagram, DFD levels 1 and 2, ER diagram, data dictionary; prototype environment; prototype iteration 1 (create a job card) reviewed by the stand-in shop owner | Analysis chapter, prototype iteration 1 |
| 6 | User design | Architecture; use case, class, sequence, activity and state diagrams; prototype iteration 2 (update status) reviewed by the stand-in shop owner | Design chapter draft, prototype iteration 2 |
| 7 | User design | Database schema, wireframes, component and deployment diagrams; prototype iteration 3 (search) reviewed by the stand-in shop owner; design review | Design chapter v1.0 (M3: design frozen) |
| 8 | Construction (Timebox 1) | Finish the core flows against the frozen design; function points and COCOMO; Gantt chart and activity network; risk register | Project management chapter |
| 9 | Construction (Timebox 1) | Finish the core prototype; test plan; black-box test cases | Prototype (M4: demo), test plan |
| 10 | Construction | Run tests, fix defects, basis path testing; Timebox 2 features only if ahead | Test report |
| 11 | Cutover | Quality metrics, maintenance plan, configuration management, user manual; catch-up buffer | Quality and maintenance chapter |
| 12 | Cutover | Merge into the template, check names and references, rehearse, upload | Final document (M5: final upload) |

## 2.6 Constraint plan

The rule that matters most: cut scope, never the deadline.

| Constraint | Main threat | How the plan protects it |
| --- | --- | --- |
| Scope | Features seen in existing products keep being added, and the full system is too big for 12 weeks | MoSCoW priorities, SRS frozen at Week 4, change log, prototype limited to Timebox 1 |
| Time | Exams and other deadlines eat into weeks | Fixed RAD timeboxes, five milestones, Week 11 as a buffer, weekly check-ins, Timebox 2 dropped before any date slips |
| Cost | No cash budget | Free tools only; full-system cost estimated on paper with COCOMO |
| Staff | Uneven skills and availability | Roles matched to strengths, an owner and a reviewer for every chapter |
| Resources | Limited lab hours and laptops; no access to a real repair shop | Agenda before each lab session, published research and a stand-in shop owner in place of field work (change log C4, C5), diagrams reused across chapters |

## 2.7 Working practice

- Only the integrator edits the master document; others write in `docs/chapters/` and hand over weekly.
- Exported file names carry team number, project, version and date, for example Team07_RSMS_v0.3_2027-01-15.
- Diagram sources live in `diagrams/`, exports in `diagrams/png/`.
- Weekly check-ins are recorded in `docs/meeting-log.md`.

## 2.8 Contribution table

| Chapter | Written by | Reviewed by |
| --- | --- | --- |
| 1 Introduction | Parth Bagwe | Ishu Raj |
| 2 Project plan | Parth Bagwe | Ishu Raj |
| 3 Feasibility study | Aruhi Sharma | |
| 4 SRS | Aruhi Sharma | Samriddhi Shaw |
| 5 Analysis models | Shravya Sinha | Dheeraj Rao |
| 6 Design | Dheeraj Rao, Ishu Raj | Shravya Sinha |
| 7 Estimation and risk | Parth Bagwe | Ishu Raj |
| 8 Testing | Samriddhi Shaw | Parth Bagwe |
| 9 Quality and maintenance | Samriddhi Shaw, Dheeraj Rao | Parth Bagwe |
| 10 Conclusion | Parth Bagwe | |

## To do

- [x] Add member names in the first lab session.
- [ ] Refine the Gantt chart and activity network in Week 8 (WBS 1.2).
- [ ] Fill reviewers for chapters 3 and 10 (agenda item for the Week 1 check-in).
- [x] Export every diagram to `diagrams/png/` (`python tools/export_diagrams.py`; first export 11 December 2026).
- [ ] Re-export any changed diagram before M3 (Week 7), and tidy the use case diagram layout.
