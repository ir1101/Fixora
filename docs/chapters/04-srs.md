# 4. Software requirements specification

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Aruhi Sharma (requirements analyst) | Samriddhi Shaw (testability) | 2.2, 2.3, 2.4 | Week 4 (M2: SRS frozen) | Starter |

Structure: IEEE 830 (IEEE, 1998), unless the circulated template sets another. Requirement IDs are fixed; never renumber them. Confirm or change the requirements after the Week 2 secondary research (chapter 3, Appendix A), then log changes in `docs/change-log.md` once the SRS is frozen.

## 4.1 Introduction

### 4.1.1 Purpose

This SRS defines the requirements for the Repair Shop Management System (RSMS).

### 4.1.2 Scope

See section 1.4.

### 4.1.3 Definitions

| Term | Meaning |
| --- | --- |
| Job card | The record of one repair job for one device |
| Quote | The price for a repair, built from parts and labour |
| GST | Goods and Services Tax |
| IMEI | International Mobile Equipment Identity, a phone's unique number |
| MoSCoW | Must, Should, Could, Will not have this time |

## 4.2 Overall description

### 4.2.1 Product perspective

A stand-alone web system for one shop. The notification service is external and simulated in the prototype. Parts suppliers receive reorder lists outside the system.

### 4.2.2 User classes

| Actor | Role in the system |
| --- | --- |
| Customer | Drops off the device, approves or rejects the quote, collects and pays |
| Front desk | Creates job cards, prints receipts, updates customers, takes payment |
| Technician | Diagnoses faults, lists parts needed, repairs, tests and updates job status |
| Owner (admin) | Manages users, prices and suppliers, and views reports |
| Parts supplier (external) | Receives reorder lists outside the system and delivers parts |
| Notification service (external) | Sends status messages; simulated in the prototype |

### 4.2.3 Constraints

- One shop, up to 5 staff.
- Runs in current desktop and phone browsers.
- No online payments, no GST filing, no links to supplier systems.

## 4.3 Functional requirements

| ID | Requirement | Priority | Increment |
| --- | --- | --- | --- |
| FR1 | Staff log in with a role: owner, front desk or technician | Must | 1 |
| FR2 | Front desk registers a customer and a device (brand, model, serial or IMEI number, condition notes) | Must | 1 |
| FR3 | Front desk creates a job card with the fault and a promised date, and prints a receipt with the job number | Must | 1 |
| FR4 | Staff move a job through defined statuses, and each change records who made it and when | Must | 1 |
| FR5 | Owner or front desk assigns each job to a technician | Must | 1 |
| FR6 | Staff search jobs by job number, phone number or status | Must | 1 |
| FR7 | Technician prepares a quote from parts and labour; front desk records approval or rejection | Should | 2 |
| FR8 | Owner maintains parts stock with a reorder level for each part | Should | 2 |
| FR9 | The system reserves parts when a quote is sent and releases them if the quote is rejected | Should | 2 |
| FR10 | The system lists parts to reorder, grouped by supplier | Should | 2 |
| FR11 | Front desk generates a bill with GST and records the payment mode | Should | 2 |
| FR12 | The system records warranty periods and links a warranty return to its original job | Could | 3 |
| FR13 | The system sends status alerts by SMS or email, simulated in the prototype | Could | 3 |
| FR14 | The system flags open quotes when a part price changes | Could | 3 |
| FR15 | Owner views reports on turnaround time, revenue, technician workload and slow-moving stock | Could | 3 |

Will not have this time: online payments, more than one branch and a customer mobile app.

### 4.3.1 Job statuses (FR4)

Received, Diagnosing, Quote sent, Awaiting parts, In repair, Testing, Ready for pickup, Returned unrepaired, Closed.

| From | To | Trigger |
| --- | --- | --- |
| (start) | Received | Job card created |
| Received | Diagnosing | Assigned to a technician |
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

## 4.4 Non-functional requirements

Targets to confirm with the shop.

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

## 4.5 Use cases

Use case diagram: `diagrams/05-use-case.puml` (six actors, about 12 use cases).

To do in Week 3: one short description per use case (actor, precondition, main flow, alternative flows, postcondition).

## 4.6 Acceptance criteria

Written by Samriddhi Shaw (WBS 6.1), one or more per requirement.

| Requirement | Acceptance criterion |
| --- | --- |
| FR1 | |
| FR2 | |
| FR3 | |
| FR4 | |
| FR5 | |
| FR6 | |

## 4.7 Traceability matrix

WBS 2.4, kept up to date from Week 4 to Week 10.

| Requirement | Use case | Design element | Test case |
| --- | --- | --- | --- |
| FR1 | | | |
| FR2 | | | |
| FR3 | | 06-sequence-create-job-card | |
| FR4 | | 06-state-job-card | |
| FR5 | | | |
| FR6 | | | |
| FR7 | | 06-sequence-prepare-and-approve-quote | |
| FR8 | | | |
| FR9 | | 06-sequence-prepare-and-approve-quote | |
| FR10 | | | |
| FR11 | | 06-sequence-bill-and-deliver | |
| FR12 | | 06-sequence-bill-and-deliver | |
| FR13 | | | |
| FR14 | | | |
| FR15 | | | |
