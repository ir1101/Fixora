# 2. Project plan

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Member 1 (project lead) | Member 5 | 1.1, 1.3 | Week 1 (M1), refined Week 8 | Starter |

Source: `docs/project-plan.md`. Change the plan first, then this chapter.

## 2.1 Life cycle model: Incremental

The team analyses and designs the whole system up front, then builds and tests it in three increments, core features first.

Why it fits:

- The core of a repair shop (intake, tracking, billing) is well understood. Parts and report details will firm up once the owner sees Increment 1.
- Each increment ends with something usable. If time runs short, Increment 3 is dropped and a working core is still submitted, so scope bends and the deadline holds.
- Increments split naturally between sub-teams in a part-time student team.
- It borrows two ideas from other models: a Week 3 paper prototype from prototyping, and test cases written beside each requirement from the V-model.

### 2.1.1 Increments

| Increment | Features | Build plan |
| --- | --- | --- |
| 1: Core | Login and roles, customers and devices, job cards, status tracking, technician assignment, search, receipt | Prototype built in Weeks 8 to 9 |
| 2: Parts and money | Quotes and approval, parts stock, part reservation, reorder list, billing with GST | Designed in full; built in Week 10 only if the team is ahead |
| 3: Service extras | Warranty, status alerts, price-change flags on open quotes, owner reports | Designed and documented only |

### 2.1.2 Comparison of process models

| Model | Fit | Reason |
| --- | --- | --- |
| Incremental | Chosen | Core first, extras later; scope can be cut without missing the deadline |
| Waterfall | Partial | Clear phases suit a document-led project, but one delivery at the end leaves no fallback if time runs out |
| V-model | Partial | Strong test planning, borrowed here, but built for safety-critical systems with fixed requirements |
| Prototyping | Partial | Good for settling screens, used in Week 3, but costly as a whole life cycle because prototypes are thrown away |
| Agile (Scrum) | Partial | Workable, but needs frequent customer contact and sprint meetings that a busy shop owner and a part-time team cannot keep up |
| Spiral | Poor | Formal risk analysis on every loop suits large, high-risk projects, not a 12-week student project |
| RAD | Poor | Needs reusable components, strong tools and users available full time |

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

| Member | Name | Role | Chapters owned | Busiest weeks |
| --- | --- | --- | --- | --- |
| 1 | (to add) | Project lead and integrator | Introduction, project plan, estimation and risk, conclusion | 1, 8, 12 |
| 2 | (to add) | Requirements analyst | Feasibility study, SRS, user manual | 2 to 4, 6, 11 |
| 3 | (to add) | Analysis and data modeller | Analysis models, database design | 5, 7, 8 |
| 4 | (to add) | System designer | Design: architecture and UML | 6, 7, 11 |
| 5 | (to add) | UI designer and developer | User interface and prototype | 3, 7 to 10 |
| 6 | (to add) | Tester and quality lead | Testing; quality, maintenance and configuration management | 9 to 11 |

### 2.3.1 Review pairs

| Reviewer | Reviews | Author |
| --- | --- | --- |
| Member 1 | Testing and quality chapters | Member 6 |
| Member 6 | SRS, for testability | Member 2 |
| Member 2 | UI and prototype, against the requirements | Member 5 |
| Member 5 | Project plan and estimates | Member 1 |
| Members 3 and 4 | Each other's analysis and design chapters | Members 3 and 4 |

## 2.4 Work breakdown structure

Figure 2.1: WBS chart (`diagrams/02-wbs.puml`).

The project breaks into 8 areas and 28 work packages. The full table with deliverables is in `docs/project-plan.md`.

| WBS ID | Area | Lead | Weeks |
| --- | --- | --- | --- |
| 1 | Project management | Lead | 1 to 12 |
| 2 | Requirements | Analyst | 2 to 10 |
| 3 | Analysis | Data modeller | 5 to 6 |
| 4 | Design | Designer | 6 to 7 |
| 5 | Prototype | UI developer | 8 to 10 |
| 6 | Testing | Tester | 4 to 10 |
| 7 | Quality and maintenance | Tester | 11 |
| 8 | Integration and submission | Lead | 12 |

## 2.5 Schedule

Figure 2.2: Gantt chart (`diagrams/02-gantt-chart.puml`).
Figure 2.3: Activity network (`diagrams/02-activity-network.puml`).

| Week | Work | Deliverable |
| --- | --- | --- |
| 1 | Form the team, agree topic and roles, choose the life cycle model, first-cut estimates | Project plan v0.1 (M1: plan agreed) |
| 2 | Feasibility study; interview two repair shops | Feasibility report, interview notes |
| 3 | Use cases and user stories; paper prototype of five screens | Use case list, screen sketches |
| 4 | SRS in IEEE 830 structure with MoSCoW priorities; start traceability matrix | SRS v1.0 (M2: SRS frozen) |
| 5 | Context diagram, DFD levels 1 and 2, ER diagram, data dictionary | Analysis chapter |
| 6 | Architecture; use case, class, sequence, activity and state diagrams | Design chapter draft |
| 7 | Database schema, wireframes, component and deployment diagrams; design review | Design chapter v1.0 (M3: design frozen) |
| 8 | Function points and COCOMO; Gantt chart and activity network; risk register; start prototype | Project management chapter |
| 9 | Finish Increment 1 prototype; test plan; black-box test cases | Prototype (M4: demo), test plan |
| 10 | Run tests, fix defects, basis path testing; Increment 2 only if ahead | Test report |
| 11 | Quality metrics, maintenance plan, configuration management, user manual; catch-up buffer | Quality and maintenance chapter |
| 12 | Merge into the template, check names and references, rehearse, upload | Final document (M5: final upload) |

## 2.6 Constraint plan

The rule that matters most: cut scope, never the deadline.

| Constraint | Main threat | How the plan protects it |
| --- | --- | --- |
| Scope | The shop owner keeps adding features, and the full system is too big for 12 weeks | MoSCoW priorities, SRS frozen at Week 4, change log, prototype limited to Increment 1 |
| Time | Exams and other deadlines eat into weeks | Five milestones, Week 11 as a buffer, weekly check-ins, Increment 3 dropped before any date slips |
| Cost | No cash budget | Free tools only; full-system cost estimated on paper with COCOMO |
| Staff | Uneven skills and availability | Roles matched to strengths, an owner and a reviewer for every chapter |
| Resources | Limited lab hours, laptops and shop-owner time | Agenda before each lab session, two booked shop visits, diagrams reused across chapters |

## 2.7 Working practice

- Only the integrator edits the master document; others write in `docs/chapters/` and hand over weekly.
- Exported file names carry team number, project, version and date, for example Team07_RSMS_v0.3_2027-01-15.
- Diagram sources live in `diagrams/`, exports in `diagrams/png/`.
- Weekly check-ins are recorded in `docs/meeting-log.md`.

## 2.8 Contribution table

| Chapter | Written by | Reviewed by |
| --- | --- | --- |
| 1 Introduction | Member 1 | Member 5 |
| 2 Project plan | Member 1 | Member 5 |
| 3 Feasibility study | Member 2 | |
| 4 SRS | Member 2 | Member 6 |
| 5 Analysis models | Member 3 | Member 4 |
| 6 Design | Member 4, Member 5 | Member 3 |
| 7 Estimation and risk | Member 1 | Member 5 |
| 8 Testing | Member 6 | Member 1 |
| 9 Quality and maintenance | Member 6, Member 4 | Member 1 |
| 10 Conclusion | Member 1 | |

## To do

- [ ] Add member names in the first lab session.
- [ ] Refine the Gantt chart and activity network in Week 8 (WBS 1.2).
- [ ] Fill reviewers for chapters 3 and 10.
