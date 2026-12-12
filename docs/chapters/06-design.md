# 6. Design

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Dheeraj Rao (system designer), with Ishu Raj (UI) and Shravya Sinha (database) | Shravya Sinha | 4.1 to 4.4 | Week 7 (M3: design frozen) | Sections 6.1 to 6.4 done in Week 6 (13 December 2026, ahead of the baseline), from SRS v1.0 and data dictionary version 0.2 |

The design covers the whole system, all three increments, before Increment 1 is finished (section 2.1). Every name in this chapter comes from `docs/data-dictionary.md`, every rule from the business rules in chapter 4 (section 4.3.2), and module names match the prototype in `prototype/rsms`, so that the code can be checked against the design in Weeks 8 and 9 (risk R8).

## 6.1 Architecture

![Figure 6.1: Architecture](../../diagrams/png/06-architecture.png)

Figure 6.1: Architecture (`diagrams/06-architecture.puml`). Modules in grey belong to Increments 2 and 3.

RSMS has three tiers: the browser client, the application server and the data files, all on the shop's own PC and Wi-Fi (section 4.2.1). The application server is itself split into three layers, so each piece of code has one job and the layers can be changed one at a time (NFR7).

| Tier or layer | Responsibility | Built from |
| --- | --- | --- |
| Browser client | HTML pages and forms for the counter PC and staff phones (NFR6). The receipt and bill are pages printed with the browser's print command | Jinja templates and one style sheet |
| Routes layer | Receives each request, checks that the user is logged in, that their role may use the page (BR3) and that a form carries its token (NFR4), calls one service and returns a page | Flask blueprints: `auth`, `jobs`, `staff`; later `quotes`, `parts`, `bills`, `reports` |
| Services layer | All business rules: allowed status transitions, the technician rule, search, GST, reservations, invoice numbers, alerts | Python modules: `auth_service`, `job_service`, `status_service`, `search_service`, `staff_service`, `settings`; later `quote_service`, `parts_service`, `billing_service`, `alert_service`, `report_service`, `retention_service` |
| Data access layer | Opens the database, runs each save in one transaction (NFR5) and holds every SQL statement | `db` and one DAO module per table |
| Data | The SQLite database file (16 tables), the settings file and the daily backups (NFR3) | SQLite, JSON |

**Design rules**

- A layer calls only the layer below it: routes call services, services call data access, and only data access runs SQL. A test checks this (ACN7.1).
- Every SQL statement is parameterised; no value is ever pasted into SQL text.
- Each save that writes more than one row runs inside one transaction that takes the write lock at the start (`BEGIN IMMEDIATE`), so two staff saving at once cannot both take the same job number or overwrite each other's status change (BR5, BR7).
- Every status change goes through one function, `status_service.change_status`, which checks the state diagram, writes the status log row and, in Increment 3, starts the alert (BR7, BR19).
- Money is held as a decimal in rupees and paise, never as a floating-point number, and GST is rounded with one rule (BR13).

**Why this architecture**

| Decision | Reason | Alternative not chosen |
| --- | --- | --- |
| Server-rendered pages, no single-page app | Works on any phone browser without a build step, and every rule stays on the server where it is tested | A JavaScript front end: more code, a second language for the team (risk R6) |
| Flask | Small, known to the team (change log C2), and enough for one shop | Django: more structure than three flows need |
| SQLite | One file on the shop PC, no server to run, and easily fast enough for one shop's 10 to 15 jobs a day (SQLite, n.d.); backup is a file copy | A database server such as MySQL: needs installing and running, for no gain at this size |
| One PC on the shop network | No hosting cost and no customer data on the internet (NFR8) | Cloud hosting: monthly cost, and the security work of a public site |
| Settings in a file, not a table | The shop's details and rates are one set of values, not records | A one-row settings table |

## 6.2 Class diagram

![Figure 6.2: Class diagram](../../diagrams/png/06-class-diagram.png)

Figure 6.2: Class diagram (`diagrams/06-class-diagram.puml`).

The class diagram shows the 16 domain classes with their attributes, methods and multiplicities. The attributes and associations match the data dictionary and the ER diagram (Figure 5.6) one for one. Values that are worked out rather than stored appear as methods, for example `Quote.amountPayable()`, `Part.freeStock()` and `JobCard.isLate()`.

| Class | Main methods | Rules |
| --- | --- | --- |
| JobCard | `allowedNext()`, `changeStatus()`, `assignTechnician()`, `isLate()` | BR6, BR7, BR8 |
| Staff | `checkPassword()`, `mayUse()`, `openJobCount()` | BR3, NFR4, UC5 |
| Quote | `taxableTotal()`, `cgst()`, `sgst()`, `amountPayable()`, `send()`, `approve()`, `reject()`, `isValidOn()` | BR12 to BR14 |
| Part | `freeStock()`, `reserve()`, `release()`, `use()`, `receive()`, `isLow()`, `changePrice()` | BR11, BR21 |
| Invoice | `nextNumber()`, `taxableValue()`, `cgst()`, `sgst()`, `total()`, `balanceDue()`, `needsRecipient()` | BR13, BR15, BR16 |
| Customer | `findByPhone()`, `erase()` | BR1, BR18 |
| Warranty | `isValidOn()` | BR20, UC13 |

The prototype is written in plain Python modules rather than one class per entity: the services hold the methods and the DAOs hold the attributes as table rows. The class diagram is therefore a design model of the domain; the module structure is in the component diagram (section 6.7).

## 6.3 Sequence diagrams

| Figure | Flow | File | Requirements | Increment |
| --- | --- | --- | --- | --- |
| 6.3 | Create a job card | `diagrams/06-sequence-create-job-card.puml` | FR2, FR3, FR5 | 1 |
| 6.4 | Prepare and approve a quote with part reservation | `diagrams/06-sequence-prepare-and-approve-quote.puml` | FR7, FR9, FR13 | 2 |
| 6.5 | Bill and deliver | `diagrams/06-sequence-bill-and-deliver.puml` | FR4, FR11, FR12 | 2, 3 |

![Figure 6.3: Create a job card](../../diagrams/png/06-sequence-create-job-card.png)

Figure 6.3: Create a job card. The participants are the prototype's own modules. The front desk first looks the phone number up, so a returning customer's name and earlier devices are shown (finding P1, BR1). All the rows are written in one transaction.

![Figure 6.4: Prepare and approve a quote](../../diagrams/png/06-sequence-prepare-and-approve-quote.png)

Figure 6.4: Prepare and approve a quote with part reservation. Sending reserves each line that has enough free stock and marks the rest "to order"; a rejection releases every reservation (BR11). A quote past its valid-until date cannot be approved (BR12).

![Figure 6.5: Bill and deliver](../../diagrams/png/06-sequence-bill-and-deliver.png)

Figure 6.5: Bill and deliver. The bill is filled in from the approved quote, or holds one Diagnosis line for a device returned unrepaired (BR17). It is issued only after a confirmation step, with its payments, warranty and the move to Closed in one transaction (BR16).

## 6.4 State diagram for the job card

![Figure 6.6: State diagram for the job card](../../diagrams/png/06-state-job-card.png)

Figure 6.6: State diagram for the job card (`diagrams/06-state-job-card.puml`). Labels read "trigger [guard] / action".

Nine states, two early exits and one rework loop. These states are the statuses FR4 refers to (chapter 4, section 4.3.1). The guards and actions come from the business rules:

| From | To | Trigger | Guard | Action |
| --- | --- | --- | --- | --- |
| (start) | Received | Job card created | | First status log row |
| Received | Diagnosing | The assigned technician starts diagnosis | A technician is assigned (BR6) | |
| Diagnosing | Quote sent | Fault found, quote prepared | | Reserve parts (BR11); alert (BR19) |
| Diagnosing | Returned unrepaired | Cannot be repaired | A note says why (BR7) | Alert |
| Quote sent | In repair | Approved, parts in stock | Quote still valid (BR12); all lines reserved | |
| Quote sent | Awaiting parts | Approved, parts not in stock | Quote still valid; some lines "to order" | Alert |
| Quote sent | Returned unrepaired | Customer rejects | | Release reserved parts; alert |
| Awaiting parts | In repair | Parts arrive | All lines reserved | |
| In repair | Testing | Repair done | | Use reserved parts: stock goes down (BR11) |
| Testing | In repair | Test fails | A note says why (BR7) | |
| Testing | Ready for pickup | Test passes | | Alert |
| Ready for pickup | Closed | Paid and collected | Bill issued and paid (BR16) | Set closed_at |
| Returned unrepaired | Closed | Device collected | Diagnosis charge billed or waived (BR17) | Set closed_at |
| Closed | (end) | | | |

Any other move is refused and nothing is logged. In Increment 1 the guards that need quotes, parts or bills cannot yet be checked, so staff make those moves on the job page with a note (UC6, flow 3b).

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
