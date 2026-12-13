# 2. Project plan

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead) | Ishu Raj | 1.1, 1.3 | Week 1 (M1), refined Week 8 | Starter |

Source: `docs/project-plan.md`. Change the plan first, then this chapter.

## 2.1 Life cycle model: Incremental

The plan started with the Incremental model, changed to RAD on 9 December 2026 (change log C1) and returned to Incremental on 12 December 2026 (change log C6). The Increment 1 code was started early, in Week 1 (change log C3), and is finished against the frozen design in Weeks 8 and 9. The project uses no field work: nobody visits a repair shop, and a team member stands in for the shop owner (change log C4, C5).

The team uses the Incremental model: it gathers the requirements and analyses and designs the whole system up front, then builds and tests it in three increments, core features first. Each increment adds features to the one before and ends with a working build. The whole system is analysed and designed on paper, because the documentation carries the marks.

Why it fits:

- The core of a repair shop (intake, tracking, billing) is well understood from published research and existing products (chapter 3), so the whole system can be specified and designed up front. Parts and report details firm up once Increment 1 has been reviewed.
- Each increment ends with a working build. If time runs short, the later increments are dropped and a working core is still submitted, so scope bends and the deadline holds.
- It does not need a user every week. The project has no real shop owner (change log C5), so a model that rests on weekly user reviews, such as RAD or Scrum, loses its main strength. The Incremental model needs one review at the end of each increment, which a stand-in shop owner can give.
- The design is frozen in Week 7, before Increment 1 is finished, so the code follows the documents instead of running ahead of them.
- The increments group the nine modules in the size table, which pairs can build in parallel in a part-time student team.
- It borrows two ideas from other models: a Week 3 paper prototype of the main screens from prototyping, and test cases written beside each requirement from the V-model.

### 2.1.1 Phases

| Phase | Weeks | Work | Milestones |
| --- | --- | --- | --- |
| Requirements | 1 to 4 | Plan, feasibility study from published research, use cases, paper prototype checked by the stand-in shop owner in Week 3, SRS | M1 plan agreed, M2 SRS frozen |
| Analysis and design | 5 to 7 | Analysis and design models for the whole system, all three increments included; database schema and wireframes; design review | M3 design frozen |
| Increment 1 build and test | 8 to 10 | Finish the core flows against the frozen design; the stand-in shop owner reviews Increment 1 at the demo; test plan, test runs and defect fixes; Increment 2 only if the team is ahead | M4 prototype demo |
| Final delivery | 11 to 12 | Quality and maintenance chapters, user manual, final document and presentation | M5 final upload |

### 2.1.2 Increments

| Increment | Features | Build plan |
| --- | --- | --- |
| 1: Core | Login and roles, customers and devices, job cards, status tracking, technician assignment, search, receipt | Code started early, in Week 1 (change log C3); finished against the frozen design in Weeks 8 and 9; reviewed by the stand-in shop owner at the M4 demo; tested in Week 10 |
| 2: Parts and money | Quotes and approval, parts stock, part reservation, reorder list, billing with GST | Designed in full; built in Week 10 only if the team is ahead |
| 3: Service extras | Warranty, status alerts, price-change flags on open quotes, owner reports | Designed and documented only |

### 2.1.3 How the Incremental model's weak points are handled

The Incremental model has four known weak points. Each one has a response in this project.

| Weak point | Response in this project |
| --- | --- |
| The whole system must be understood well enough up front to split it into increments | Published research and existing products (chapter 3) settle the requirements by Week 4; the size table splits RSMS into nine modules, grouped into three increments |
| Working software is seen late, so mistakes in the screens can surface after the design is frozen | The stand-in shop owner checks the Week 3 paper prototype; the Increment 1 code already runs (change log C3), so the review at the M4 demo sees a full build; its findings feed Increment 2 through the change log |
| Later increments can expose problems in the design of earlier ones | The design covers all three increments before Increment 1 is finished, the layered architecture keeps modules apart, and every name comes from the data dictionary (risks R2, R8) |
| Each increment must be integrated and retested, which adds cost | The automated test suite is rerun after every change; only Increment 1 is built in this project |

The stand-in shop owner is a team member who did not build the screen under review. They work through the use cases with a shop owner persona drawn from the Week 2 research and check the screens against usability heuristics (Nielsen and Molich, 1990). What a stand-in cannot catch is risk R5.

### 2.1.4 Comparison of process models

| Model | Fit | Reason |
| --- | --- | --- |
| Incremental | Chosen | Core first, extras later; scope can be cut without missing the deadline; needs one review per increment, which a stand-in shop owner can give |
| RAD | Poor | Used from 9 to 12 December 2026 (change log C1, C6). It rests on users reviewing prototypes every week; with no real shop owner its main strength is lost, and fast prototyping pulls the code ahead of the design |
| Waterfall | Partial | Clear phases suit a document-led project, but one delivery at the end leaves no fallback if time runs out |
| V-model | Partial | Strong test planning, borrowed here, but built for safety-critical systems with fixed requirements |
| Prototyping | Partial | Good for settling screens, used in Week 3, but costly as a whole life cycle because prototypes are thrown away |
| Agile (Scrum) | Partial | Workable, but needs a product owner every sprint and sprint meetings that a part-time team cannot keep up |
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

The team's 2.84 person-months is 18% of the 15.75 the full system needs. Even Increment 1 alone (2.5 KLOC) comes to 6.3 person-months. So the team designs all three increments on paper and builds a prototype of three flows only: create a job card, update its status and search jobs.

This decision shows the scope and time constraints being managed, not ignored.

## 2.3 Team roles

Parth Bagwe and Shravya Sinha share the project lead and data modeller roles, and Aruhi Sharma and Samriddhi Shaw share the requirements analyst and tester roles. Within each pair, the member number shows who leads which chapters; the other backs them up.

| Member | Name | Registration no. | Role | Chapters owned | Busiest weeks |
| --- | --- | --- | --- | --- | --- |
| 1 | Parth Bagwe | 24BDS0284 | Project lead and data modeller | Introduction, project plan, estimation and risk, conclusion | 1, 8, 12 |
| 2 | Aruhi Sharma | 24BCT0193 | Requirements analyst and tester | Feasibility study, SRS, user manual | 2 to 4, 6, 11 |
| 3 | Shravya Sinha | 24BCE2077 | Project lead and data modeller | Analysis models, database design | 5, 7, 8 |
| 4 | Dheeraj Rao | 24BCE0972 | System designer | Design: architecture and UML | 6, 7, 11 |
| 5 | Ishu Raj | 24BDS0255 | UI designer and developer | User interface and prototype | 3, 7 to 10 |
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

The project breaks into 8 areas and 28 work packages, with three Level 4 tasks (5.2.1 to 5.2.3) under the prototype build. The weeks are the agreed baseline. WBS 2.1 and 2.2 were finished ahead of their baseline weeks, by 12 December 2026. 5.1 and 5.2.1 to 5.2.3 started early, in Week 1 (change log C3), and in their baseline weeks (8 and 9) the code is checked against the frozen design and finished for the M4 demo. The Phase One submission (`docs/phase-1/`) holds the WBS document with the WBS dictionary and the Gantt chart workbook. The full table with deliverables is in `docs/project-plan.md`.

| WBS ID | Area | Lead | Weeks |
| --- | --- | --- | --- |
| 1 | Project management | Parth Bagwe | 1 to 12 |
| 2 | Requirements | Aruhi Sharma | 2 to 10 |
| 3 | Analysis | Shravya Sinha | 5 to 6 |
| 4 | Design | Dheeraj Rao | 6 to 7 |
| 5 | Prototype | Ishu Raj | 8 to 10 |
| 6 | Testing | Samriddhi Shaw | 4 to 10 |
| 7 | Quality and maintenance | Samriddhi Shaw | 11 |
| 8 | Integration and submission | Parth Bagwe | 12 |

## 2.5 Schedule

Figure 2.2: Gantt chart (`diagrams/02-gantt-chart.puml`; image `diagrams/png/02-gantt-chart.png`).

Figure 2.3: Activity network (`diagrams/02-activity-network.puml`). The critical path runs through 1.1, 2.1, 2.2, 2.3, 3.1 and 3.2, 4.1, 4.2 and 4.3, 4.4, 5.1, 5.2, 6.3, then 5.3 and 6.4, 7 and 8, and takes the full 12 weeks: Increment 1 cannot start until the design is frozen. The test plan (6.2) could start in Week 8 and is planned for Week 9, which gives it one week of float. Chapter 7, section 7.5 lists the earliest and latest times and the float of every node (Week 8).

| Week | Phase | Work | Deliverable |
| --- | --- | --- | --- |
| 1 | Requirements | Form the team, agree topic and roles, choose the life cycle model, first-cut estimates | Project plan v0.1 (M1: plan agreed) |
| 2 | Requirements | Feasibility study; secondary research on existing repair shop software and published studies (change log C4) | Feasibility report, secondary research notes |
| 3 | Requirements | Use cases and user stories; paper prototype of five screens, checked by the stand-in shop owner | Use case list, screen sketches |
| 4 | Requirements | SRS in IEEE 830 structure with MoSCoW priorities; start traceability matrix | SRS v1.0 (M2: SRS frozen) |
| 5 | Analysis and design | Context diagram, DFD levels 1 and 2, ER diagram, data dictionary | Analysis chapter |
| 6 | Analysis and design | Architecture; use case, class, sequence, activity and state diagrams | Design chapter draft |
| 7 | Analysis and design | Database schema, wireframes, component and deployment diagrams; design review | Design chapter v1.0 (M3: design frozen) |
| 8 | Increment 1 build and test | Set up the environment and bring the early core flows in line with the frozen design; function points and COCOMO; Gantt chart and activity network; risk register | Project management chapter |
| 9 | Increment 1 build and test | Finish Increment 1; the stand-in shop owner reviews it at the demo; test plan; black-box test cases | Prototype (M4: demo), test plan |
| 10 | Increment 1 build and test | Run tests, fix defects, basis path testing; Increment 2 features only if ahead | Test report |
| 11 | Final delivery | Quality metrics, maintenance plan, configuration management, user manual; catch-up buffer | Quality and maintenance chapter |
| 12 | Final delivery | Merge into the template, check names and references, rehearse, upload | Final document (M5: final upload) |

## 2.6 Constraint plan

The rule that matters most: cut scope, never the deadline.

| Constraint | Main threat | How the plan protects it |
| --- | --- | --- |
| Scope | Features seen in existing products keep being added, and the full system is too big for 12 weeks | MoSCoW priorities, SRS frozen at Week 4, change log, prototype limited to Increment 1 |
| Time | Exams and other deadlines eat into weeks | Five milestones, increments that can be dropped without losing the working core, Week 11 as a buffer, weekly check-ins, the Increment 2 build dropped before any date slips |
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
| 4 SRS | Aruhi Sharma, with Ishu Raj for the paper prototype | Samriddhi Shaw |
| 5 Analysis models | Shravya Sinha | Dheeraj Rao |
| 6 Design | Dheeraj Rao, Ishu Raj | Shravya Sinha |
| 7 Estimation and risk | Parth Bagwe | Ishu Raj |
| 8 Testing | Samriddhi Shaw | Parth Bagwe |
| 9 Quality and maintenance | Samriddhi Shaw, Dheeraj Rao | Parth Bagwe |
| 10 Conclusion | Parth Bagwe | |

## To do

- [x] Add member names in the first lab session.
- [x] Refine the Gantt chart and activity network in Week 8 (WBS 1.2): forward and backward pass, float and progress in chapter 7, section 7.5; float added to Figure 2.3; the Gantt baseline is unchanged.
- [ ] Fill reviewers for chapters 3 and 10 (agenda item for the Week 1 check-in).
- [x] Export every diagram to `diagrams/png/` (`python tools/export_diagrams.py`; first export 11 December 2026).
- [ ] Re-export any changed diagram before M3 (Week 7), and tidy the use case diagram layout.
