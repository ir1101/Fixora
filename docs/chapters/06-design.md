# 6. Design

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Dheeraj Rao (system designer), with Ishu Raj (UI) and Shravya Sinha (database) | Shravya Sinha | 4.1 to 4.4 | Week 7 (M3: design frozen) | Starter |

Every name in this chapter comes from `docs/data-dictionary.md`.

## 6.1 Architecture

Figure 6.1: `diagrams/06-architecture.puml`.

Three layers: browser client, application server and database. The application server is itself layered into routes, services and data access (NFR7).

| Layer | Responsibility |
| --- | --- |
| Browser client | Pages for desktop and phone browsers (NFR6) |
| Application server: routes | Receive requests, check the user's role (NFR4), return pages |
| Application server: services | Business rules, such as allowed status transitions and GST |
| Application server: data access | Read and write the database |
| Database | Tables from the normalised schema |

## 6.2 Class diagram

Figure 6.2: `diagrams/06-class-diagram.puml`. Attributes, methods and multiplicities. One customer owns one or more devices; one device has many job cards. Its associations match the relationships in the data dictionary and the ER diagram.

## 6.3 Sequence diagrams

| Figure | Flow | File | Requirements |
| --- | --- | --- | --- |
| 6.3 | Create a job card | `diagrams/06-sequence-create-job-card.puml` | FR2, FR3 |
| 6.4 | Prepare and approve a quote with part reservation | `diagrams/06-sequence-prepare-and-approve-quote.puml` | FR7, FR9 |
| 6.5 | Bill and deliver | `diagrams/06-sequence-bill-and-deliver.puml` | FR4, FR11, FR12 |

## 6.4 State diagram for the job card

Figure 6.6: `diagrams/06-state-job-card.puml`.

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

## 6.5 Database schema

Shravya Sinha, Week 7 (WBS 4.2). Normalised to third normal form. Table and column names match the data dictionary.

To do: one table per entity with keys and constraints, and a short note on each normal form step.

## 6.6 User interface

Wireframes for five key screens (Ishu Raj, WBS 4.2). They start from the Week 3 paper prototype after its stand-in review (chapter 4, Appendix C, Figures 4.2, 4.4, 4.6, 4.8 and 4.10). In Week 7, apply the review actions marked for the wireframes and add a wireframe of the receipt (finding P6).

| Figure | Screen | File |
| --- | --- | --- |
| 6.7 | New job | `diagrams/06-wireframe-new-job.puml` |
| 6.8 | Job board | `diagrams/06-wireframe-job-board.puml` |
| 6.9 | Quote | `diagrams/06-wireframe-quote.puml` |
| 6.10 | Parts stock | `diagrams/06-wireframe-parts-stock.puml` |
| 6.11 | Bill | `diagrams/06-wireframe-bill.puml` |

## 6.7 Component and deployment diagrams

| Figure | Diagram | File |
| --- | --- | --- |
| 6.12 | Component | `diagrams/06-component-diagram.puml` |
| 6.13 | Deployment | `diagrams/06-deployment-diagram.puml` |

The prototype runs on a lab PC or a member's laptop. It is built in Python with Flask and SQLite.

## 6.8 Design review

Week 7 (WBS 4.4). Check that names match across DFDs, ER diagram, class diagram and schema (risk R2).

| Item checked | Result | Action |
| --- | --- | --- |
| | | |
