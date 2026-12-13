# 4. Software requirements specification

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Aruhi Sharma (requirements analyst), with Ishu Raj for the paper prototype and Samriddhi Shaw for the acceptance criteria | Samriddhi Shaw (testability) | 2.2, 2.3, 2.4, 6.1 | Week 3 (use cases and paper prototype), Week 4 (M2: SRS frozen) | SRS v1.0, frozen on 13 December 2026, ahead of the Week 4 baseline. The team's sign-off (M2) and the vote on change log C7 are to be recorded at the Week 4 check-in |

Structure: IEEE 830 (IEEE, 1998), unless the circulated template sets another. Requirement IDs are fixed; never renumber them. The Week 2 secondary research (chapter 3, Appendix A) confirmed FR1 to FR15; the Week 3 use cases and paper prototype review (sections 4.5 to 4.7) raised twelve issues, which SRS v1.0 settles in section 4.8 as business rules (section 4.3.2). The SRS is now frozen: any change to a requirement needs a team vote and an entry in `docs/change-log.md` (risk R3).

**Version history**

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 0.1 | 9 December 2026 | Aruhi Sharma | Starter: FR1 to FR15, NFR1 to NFR8 and the job statuses from the project plan |
| 0.2 | 12 December 2026 | Aruhi Sharma, Ishu Raj | Week 3: use cases, user stories, persona, paper prototype review and issues S1 to S12 |
| 1.0 | 13 December 2026 | Aruhi Sharma, Samriddhi Shaw | Week 4: issues S1 to S12 settled as business rules; candidate changes decided (change log C7); external interfaces; measurable targets for NFR1 to NFR8; acceptance criteria; traceability matrix; testability review. Frozen (M2) |

## 4.1 Introduction

### 4.1.1 Purpose

This SRS defines the requirements for the Repair Shop Management System (RSMS), product name Fixora. It is written for the project team, who design, build and test RSMS from it, and for the course assessors. Version 1.0 is the requirements baseline (M2): the analysis and design chapters (5 and 6) and the test cases (chapter 8) trace back to it.

### 4.1.2 Scope

RSMS replaces paper job slips in one small phone and laptop repair shop with one web system that tracks every device from intake to delivery: job cards, status tracking, technician assignment, quotes, parts stock and reorder lists, bills with GST, warranty, simulated status alerts and owner reports. It serves up to 5 staff and works in a desktop or phone browser. The full scope, and what is out of scope, is in section 1.4. Increment 1 (FR1 to FR6) is built in this project; Increments 2 and 3 are specified and designed but not built (section 2.1.2).

### 4.1.3 Definitions

| Term | Meaning |
| --- | --- |
| Job card | The record of one repair job for one device |
| Job number | The number printed on the receipt, for example RS-2027-0001 |
| Quote | The price for a repair, built from parts and labour |
| Free stock | Units of a part on the shelf that no sent quote holds: stock minus reserved |
| Late job | An open job whose promised date is before today and which is not yet Ready for pickup, Returned unrepaired or Closed |
| Open job | A job whose status is not Closed |
| GST | Goods and Services Tax. Within one state it is charged as CGST (central) and SGST (state), each half of the rate |
| GSTIN | GST identification number of a registered business |
| HSN code, SAC | Harmonised System of Nomenclature code for goods; Services Accounting Code for services |
| Tax invoice | The bill that a GST-registered business must issue, with the particulars in rule 46 of the CGST Rules (Government of India, 2017) |
| IMEI | International Mobile Equipment Identity, a phone's unique number |
| MoSCoW | Must, Should, Could, Will not have this time |
| BR | Business rule: a detailed rule that a functional requirement must follow (section 4.3.2) |
| AC | Acceptance criterion: a test that shows a requirement is met (section 4.9) |

### 4.1.4 References

The sources this SRS relies on are listed in the references of chapter 10. The main ones are IEEE Std 830-1998 for the structure (IEEE, 1998), the CGST Rules 2017 for the tax invoice (Government of India, 2017), the Digital Personal Data Protection Act 2023 and its Rules for personal data (Government of India, 2023; MeitY, 2025), the Week 2 secondary research (chapter 3, Appendix A), the shop owner persona (Appendix B) and the paper prototype review (Appendix C).

### 4.1.5 Overview

Section 4.2 describes the product, its users and the assumptions behind it. Section 4.3 states the functional requirements, the job statuses and the business rules; section 4.4 the non-functional requirements and external interfaces. Sections 4.5 and 4.6 hold the use cases and user stories, and section 4.7 the paper prototype review. Section 4.8 records how the Week 3 issues and candidate changes were settled. Section 4.9 gives the acceptance criteria, section 4.10 the traceability matrix and section 4.11 the testability review and sign-off.

## 4.2 Overall description

### 4.2.1 Product perspective

A stand-alone web system for one shop. The notification service is external and simulated in the prototype. Parts suppliers receive reorder lists outside the system. RSMS runs on one PC in the shop; staff use it from that PC's browser or from their phones on the shop's Wi-Fi, so it needs no internet connection except for the alerts of Increment 3.

### 4.2.2 User classes

| Actor | Role in the system |
| --- | --- |
| Customer | Drops off the device, approves or rejects the quote, collects and pays |
| Front desk | Creates job cards, prints receipts, updates customers, takes payment |
| Technician | Diagnoses faults, lists parts needed, repairs, tests and updates job status |
| Owner (admin) | Manages users, prices and suppliers, and views reports |
| Parts supplier (external) | Receives reorder lists outside the system and delivers parts |
| Notification service (external) | Sends status messages; simulated in the prototype |

Role access (BR3, settled from issue S3). The owner covers the counter and the bench in a small shop, so the owner role includes every front desk and technician use case (finding P25 in Appendix C).

| Role | Use cases it may carry out |
| --- | --- |
| Front desk | UC1 to UC7, UC9, UC12, UC13 |
| Technician | UC1, UC6, UC7, UC8 |
| Owner | All of the above, plus UC10, UC11 and UC15, and setting up staff accounts |

UC14 has no human actor: the system starts it after a status change.

### 4.2.3 User characteristics

Small repair shops are informal, and most technicians learn on the job without formal training (chapter 3, Appendix A, finding F1). Users therefore need short screens in plain words, usable after 15 minutes of training (NFR2). Shops already update customers on WhatsApp (F6), and technicians work at the bench away from the counter PC, so every screen must also work in a phone browser (NFR6).

No real shop owner takes part (change log C5). A persona stands in for one: Prakash Naidu, a fictional owner of a four-person shop who works both the counter and the bench, built from the Week 2 research. He is described in Appendix B (`docs/requirements/persona.md`) and is used in the paper prototype review (section 4.7) and in the Increment 1 review at the M4 demo.

### 4.2.4 Constraints

- One shop, up to 5 staff.
- Runs in current desktop and phone browsers.
- No online payments, no GST filing, no links to supplier systems.
- Built with Python, Flask and SQLite (change log C2), free tools only.
- Bills follow rule 46 of the CGST Rules 2017; personal data follows the Digital Personal Data Protection Act 2023 (chapter 3, section 3.7).

### 4.2.5 Assumptions and dependencies

| No. | Assumption | If it is wrong |
| --- | --- | --- |
| A1 | The shop is registered for GST as a regular taxpayer, so it issues tax invoices and charges GST | A shop below the registration threshold, or in the composition scheme, issues a bill of supply without GST. The bill layout would change; the rest of RSMS would not |
| A2 | Customers are walk-in buyers in the same state as the shop, so each bill is an intra-state supply taxed as CGST plus SGST | A bill to another state would need IGST and the place of supply. Out of scope |
| A3 | Repair services and the phone and laptop parts the shop sells are taxed at 18%: the standard rate for services, and the rate for mobile phones and most of their parts, which the September 2025 rate changes left at 18% (Business Standard, 2025; Zoho, 2025) | The owner changes the rate setting; nothing is hard-coded (BR13) |
| A4 | The shop has one PC, a 58 mm receipt printer and Wi-Fi, as costed in chapter 3 | Without a printer, the front desk writes the job number on the device label and reprints later (UC4, flow 2a) |
| A5 | Staff phones have a current browser | The counter PC is used instead |
| A6 | The SMS, WhatsApp or email gateway for alerts is chosen only if Increment 3 is built; this project simulates it | None for this project |

### 4.2.6 Product functions

The nine modules of the Phase One WBS document (section 3) group the functions. The use cases in section 4.5 describe each one in detail.

| Module | Functions | Requirements | Increment |
| --- | --- | --- | --- |
| MOD1 User login and roles | Log in and out; role-based access; staff accounts | FR1 | 1 |
| MOD2 Customers and devices | Register customer and device; find a returning customer by phone | FR2 | 1 |
| MOD3 Job cards and status tracking | Create job card, print receipt, assign technician, update status with log, search jobs | FR3 to FR6 | 1 |
| MOD4 Quotes and approvals | Prepare quote, record the customer's decision, flag price changes | FR7, FR14 | 2 (flags: 3) |
| MOD5 Parts stock and supplier reorders | Parts list, reservations, deliveries, reorder lists by supplier | FR8 to FR10 | 2 |
| MOD6 Billing with GST | Tax invoice from the approved quote, payments | FR11 | 2 |
| MOD7 Warranty and returns | Warranty on the bill; link a warranty return to its original job | FR12 | 3 |
| MOD8 Status alerts | Simulated SMS, WhatsApp or email on chosen status changes | FR13 | 3 |
| MOD9 Owner reports | Turnaround time, revenue, technician workload, slow-moving stock | FR15 | 3 |

## 4.3 Functional requirements

FR6 and FR13 were widened at the freeze by change log C7 (section 4.8.2). The other thirteen are worded as in the plan.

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

Will not have this time: online payments, more than one branch, a customer mobile app, a tracking link for customers, barcode or QR labels, and photos or a condition checklist at intake (section 4.8.2).

### 4.3.1 Job statuses (FR4)

Received, Diagnosing, Quote sent, Awaiting parts, In repair, Testing, Ready for pickup, Returned unrepaired, Closed.

The trigger for Received to Diagnosing was reworded at the freeze (issue S2, change log C7): a technician can be assigned at intake, so assignment alone no longer moves the job.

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

Every other move, including a move to the same status, is refused and nothing is logged.

### 4.3.2 Business rules

The business rules state exactly what the functional requirements mean. Most settle an issue from section 4.8; the rest record rules that the use cases already imply. Each rule has acceptance criteria in section 4.9.

| ID | Rule | Requirements | Settles | Increment |
| --- | --- | --- | --- | --- |
| BR1 | A customer is identified by a 10-digit Indian mobile number starting with 6, 7, 8 or 9. Spaces, dashes and a leading +91, 91 or 0 are ignored. One phone number belongs to one customer: a returning customer is found by it and their name and earlier devices are shown (finding P1) | FR2, FR6 | | 1 |
| BR2 | Required at intake: customer name, phone number, device type (Phone, Laptop or Tablet), brand, model, fault and promised date. Optional: email, serial or IMEI number, condition notes and technician. Text limits are those in the data dictionary | FR2, FR3 | | 1 |
| BR3 | Roles: the front desk, technician and owner may use the use cases in the role table in section 4.2.2. The owner may use every use case. Only the owner sees revenue and reports, changes part prices and sets up staff accounts | FR1, NFR4 | S3 | 1 |
| BR4 | The promised date is today or later, and no more than 90 days ahead. The new job form offers Today, Tomorrow and +3 days (finding P2) | FR3 | | 1 |
| BR5 | Job numbers have the form RS-YYYY-NNNN: the year the job was created and a sequence that restarts at 0001 each calendar year. A job number is never reused | FR3 | | 1 |
| BR6 | A job cannot move from Received to Diagnosing until it has an assigned technician. The owner or front desk assigns the technician at intake, on the job page (UC5) or in the same step as the move. Only an active technician can be assigned, and only while the job is open and has not reached Testing | FR4, FR5 | S2 | 1 |
| BR7 | Each status change records the old status, the new status, who made it, when, and a note of up to 300 characters. Moving back from Testing to In repair, or to Returned unrepaired, needs a note saying why. A change is refused if another staff member changed the job after the page was opened | FR4, NFR5 | | 1 |
| BR8 | Search reads the text as a job number when it has the form RS-YYYY-NNNN (any letter case), otherwise as all or part of a phone number of at least 4 digits. Results can also be limited to one status and one technician. Closed jobs are hidden unless asked for, or unless the search is by job number or by the Closed status. Results are sorted by promised date, earliest first, and late jobs are marked (findings P7, P11) | FR6 | | 1 |
| BR9 | The system never stores a device's unlock code or password. The new job form says so. The customer either removes the lock before leaving the device or unlocks it when the technician asks | FR2, NFR8 | S4 | 1 |
| BR10 | The receipt shows: the shop's name, address and phone number; the job number and date received; the customer's name and phone number; the device type, brand, model and serial or IMEI number; the condition notes; the fault; the promised date; the diagnosis charge if the device cannot be repaired (BR17); and the privacy notice in BR18 | FR3, NFR8 | S12 | 1 |
| BR11 | Parts leave stock in three steps. When a quote is sent, each line with enough free stock is reserved (reserved quantity goes up); a line without enough free stock is marked "to order". When the quote is rejected or replaced, or the job ends Returned unrepaired, its reservations are released. When the job moves from In repair to Testing, the reserved parts are used: stock and reserved quantity both go down by the quantity quoted. A delivery is reserved for the oldest job waiting in Awaiting parts first | FR8, FR9, FR10 | S1 | 2 |
| BR12 | A quote shows each part line and the labour charge, the taxable total, CGST and SGST, and the amount the customer pays. It is valid for 7 days from the day it is sent unless the technician sets another date. A quote past its valid-until date cannot be approved until it is sent again (UC9, flow 2b) | FR7 | S7 | 2 |
| BR13 | GST is worked out per line at the shop's rate (18% unless the owner changes it), split equally into CGST and SGST, each rounded to the nearest paisa. The same rule is used for the quote and the bill, so the amount approved on the quote is the amount billed | FR7, FR11 | S6, S7 | 2 |
| BR14 | The customer's decision on a quote is recorded with the quote (Approved or Rejected, and the time) and as the note on the status change, which says how the customer answered: in person, by phone or on WhatsApp. No new data item is needed | FR7 | S10 | 2 |
| BR15 | A bill is a tax invoice under rule 46 of the CGST Rules 2017 for an intra-state sale. It shows: the words "Tax invoice"; the shop's name, address and GSTIN; a consecutive invoice number of up to 16 characters, unique in the financial year (for example INV-2627-0001 for 2026-27, restarting each 1 April); the date; for each line the description, HSN code (parts) or SAC (labour), quantity, unit price and taxable value; the CGST and SGST rates and amounts; the total; "Reverse charge: No"; and a signature line. The customer's name and address are printed when the bill is ₹50,000 or more, or when the customer asks, and the customer's GSTIN when the customer is a registered business (rule 46(d) to (f)) | FR11 | S6 | 2 |
| BR16 | An issued bill is never changed or deleted, and its invoice number is never reused. A bill is issued only after a confirmation step (finding P22). One bill can take several payments in Cash, UPI or Card, which together equal the total | FR11 | | 2 |
| BR17 | The owner sets one diagnosis charge for the shop, which may be zero. When a device is Returned unrepaired and the charge is above zero, the front desk bills it (UC12) with one Diagnosis line before the job closes; the front desk may waive it with a note. The charge is printed on the receipt, so the customer knows it at intake | FR11 | S9 | 2 |
| BR18 | Personal data is kept to the customer's name, phone number and optional email. The receipt carries this privacy notice: "We keep your name and phone number to manage your repair and to tell you its status. We delete them 3 years after your last repair. Ask at the counter to see or correct them." Three years after a customer's last job closes, the system removes the customer's name, phone number and email and keeps the job and device records without them. Bills keep their own copy of any name, address or GSTIN printed on them, for the 72 months after the annual return that GST law requires (Central Goods and Services Tax Act 2017, section 36) | NFR8 | S5 | 3 |
| BR19 | Status alerts are sent when a job moves to Quote sent, Awaiting parts, Ready for pickup or Returned unrepaired. The message gives the job number, the new status and the shop's phone number, and nothing else about the device or the fault | FR13 | S8 | 3 |
| BR20 | The owner sets the warranty periods the shop offers, by default none, 30, 90 and 180 days. The front desk picks one on the bill; it starts on the bill date, and its end date and terms are printed on the bill. The default terms cover the same fault and the parts replaced, and exclude physical or liquid damage after collection and devices opened elsewhere. A device returned unrepaired gets no warranty | FR12 | S11 | 3 |
| BR21 | When the owner changes a part's price, every quote with status Sent that holds the part is flagged, and the job page shows the old and new prices until the quote is sent again or decided | FR14 | | 3 |
| BR22 | Reports cover a date range chosen by the owner. Turnaround time is the number of days from a job's creation to Ready for pickup or Returned unrepaired, shown as an average and a maximum. Revenue is the total of bills issued, split into parts, labour and GST, and by payment mode. Technician workload is the number of open jobs and of jobs finished per technician. Slow-moving stock is every part with stock on the shelf that no job has used for 90 days | FR15 | | 3 |

## 4.4 Non-functional requirements

Targets set by the team. No published source confirms or contradicts them (chapter 3, section 3.8), so each now has a measure that can be tested on Increment 1. The acceptance criteria in section 4.9 say how each is checked.

| ID | Type | Requirement | Measure (fit criterion) |
| --- | --- | --- | --- |
| NFR1 | Performance | A job search returns results within 2 seconds with 10,000 jobs stored | Searches by job number, part of a phone number, status and technician each return in under 2 seconds on the lab PC with 10,000 jobs stored |
| NFR2 | Usability | Front desk staff create a job card in under 3 minutes after 15 minutes of training | After 15 minutes of training, the stand-in user creates a job card for a new customer in under 3 minutes, in at least 2 of 3 timed tries |
| NFR3 | Availability | The system is usable throughout shop hours, with a daily backup | Usable from 9:00 to 21:00 every day on the shop PC without internet; the owner makes a backup in one step, and a backup restores to a working system |
| NFR4 | Security | Role-based access, hashed passwords, and revenue reports visible to the owner only | Passwords stored only as salted hashes; every page checks the user's role (BR3); every form that changes data carries a token against cross-site request forgery; a session ends at log out or after 12 hours |
| NFR5 | Reliability | No job record is lost, and every status change is logged | Each save runs in one database transaction, so it is kept whole or not at all; every status change has a status log row; no function deletes a job card or status log row |
| NFR6 | Portability | Runs in current desktop and phone browsers | Every Increment 1 page works in current Chrome, Edge and Firefox on a PC and Chrome on Android, at screen widths from 360 pixels, without sideways scrolling |
| NFR7 | Maintainability | Layered design and a written coding standard | Routes call services only, services call data access only, and only data access runs SQL; the coding standard in the prototype README is followed and checked at review |
| NFR8 | Privacy | Stores only the customer data the shop needs, in line with the Digital Personal Data Protection Act 2023 | Only the fields in BR2 are stored about a customer; no unlock codes (BR9); the privacy notice is on every receipt (BR10); old records are removed as in BR18 |

### 4.4.1 External interface requirements

| Interface | Requirement |
| --- | --- |
| User interface | Pages in plain English with the shop's own words (job, quote, parts, bill), large tap targets for phones, required fields marked, and only the actions allowed next shown. The five key screens follow the reviewed sketches (Appendix C) and the wireframes in chapter 6 |
| Hardware | A shop PC that runs Python; a 58 mm thermal receipt printer on the PC, used through the browser's print command; staff phones on the shop's Wi-Fi |
| Software | Python 3.10 or later with Flask; SQLite database in one file on the shop PC; current desktop and Android browsers (NFR6) |
| Communications | The browser reaches the application over HTTP on the shop's own network. In Increment 3 the system passes alerts to an SMS, WhatsApp or email gateway; in this project the gateway is simulated by an alert log (FR13) |

## 4.5 Use cases

WBS 2.2, Week 3, written by Aruhi Sharma on 12 December 2026, ahead of the Week 3 baseline. Figure 5.4 (`diagrams/05-use-case.puml`) draws the same fifteen use cases and six actors. The descriptions follow the usual fields of a use case (Cockburn, 2001): actors, precondition, main flow, alternative flows and postcondition. They cover all three increments, because the Incremental model specifies the whole system before Increment 1 is finished.

| ID | Use case | Primary actor | Other actors | Requirements | Increment |
| --- | --- | --- | --- | --- | --- |
| UC1 | Log in | Front desk, technician or owner | | FR1, NFR4 | 1 |
| UC2 | Register customer and device | Front desk | | FR2, NFR8 | 1 |
| UC3 | Create job card | Front desk | Customer | FR3, FR5, NFR2 | 1 |
| UC4 | Print receipt | Front desk | | FR3 | 1 |
| UC5 | Assign technician | Front desk or owner | | FR5 | 1 |
| UC6 | Update job status | Technician or front desk | | FR4, NFR5 | 1 |
| UC7 | Search jobs | Front desk, technician or owner | | FR6, NFR1 | 1 |
| UC8 | Prepare quote | Technician | | FR7, FR9 | 2 |
| UC9 | Record quote decision | Front desk | Customer | FR7, FR9, FR14 | 2 (price flags: 3) |
| UC10 | Manage parts stock | Owner | | FR8, FR14 | 2 (price flags: 3) |
| UC11 | Produce reorder list | Owner | Parts supplier | FR10 | 2 |
| UC12 | Generate bill | Front desk | Customer | FR11, FR12 | 2 (warranty: 3) |
| UC13 | Record warranty return | Front desk | | FR12 | 3 |
| UC14 | Send status alert | (the system, after UC6) | Notification service | FR13 | 3 |
| UC15 | View owner reports | Owner | | FR15, NFR4 | 3 |

Links between use cases:

- UC3 Create job card always includes UC2 Register customer and device and UC4 Print receipt.
- UC13 Record warranty return extends UC3, when the customer says the fault comes from an earlier repair.
- UC14 Send status alert extends UC6, when the new status is one the customer is told about.

The owner can also carry out every front desk and technician use case, because in a shop of up to five people the owner covers the counter and the bench (finding P25 in Appendix C; BR3). The role table in section 4.2.2 shows who may use what.

### 4.5.1 UC1 Log in

| Field | Detail |
| --- | --- |
| Primary actor | Front desk, technician or owner |
| Requirements | FR1, NFR4 |
| Precondition | The staff member has an active account, set up by the owner |
| Postcondition | The staff member is logged in with one role, and every later action records their staff number |

Main flow:

1. The staff member opens Fixora in a browser.
2. The system shows the login page.
3. The staff member enters their username and password.
4. The system checks the password against the stored hash and checks that the account is active.
5. The system opens the job board with the menu for the staff member's role.

Alternative flows:

- 4a. The username or password is wrong: the system shows one message that does not say which was wrong, and the staff member tries again.
- 4b. The account is no longer active: the system refuses the login.
- 5a. The staff member chooses Log out: the system ends the session and shows the login page.

Note: the Increment 1 prototype uses a "working as" list instead of passwords (change log C3). Password login is built when Increment 1 is finished against the frozen design.

### 4.5.2 UC2 Register customer and device

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Requirements | FR2, NFR8 |
| Precondition | The user is logged in as front desk or owner, and the customer is at the counter. Included in UC3 |
| Postcondition | The customer and the device are recorded, with only the personal data the shop needs: name, phone number and an optional email |

Main flow:

1. The front desk enters the customer's phone number.
2. The system looks the number up and finds no customer with it.
3. The front desk enters the customer's name and, if the customer wants alerts by email, their email address.
4. The front desk enters the device type, brand, model, serial or IMEI number and condition notes. The condition notes field prompts for the usual checks: screen, body, buttons, camera, liquid damage and whether the device powers on. The form says that unlock codes are never recorded (BR9).
5. The system checks the required fields and saves the customer and the device.

Alternative flows:

- 2a. The number belongs to a returning customer: the system says so and shows the customer's name and earlier devices. The front desk picks one of those devices or adds a new one, and the flow continues at step 5.
- 5a. A required field is empty or a value is not valid: the system marks the field, keeps everything typed so far and does not save.

### 4.5.3 UC3 Create job card

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Other actors | Customer |
| Requirements | FR3, FR5, NFR2 |
| Precondition | The user is logged in as front desk or owner, and the customer is at the counter with the device |
| Postcondition | A job card exists with status Received, the first status log entry records who created it and when, and the customer has a receipt |

Main flow:

1. The front desk chooses New job.
2. The front desk registers the customer and the device (includes UC2).
3. The front desk enters the fault as the customer describes it and the promised date.
4. The front desk chooses a technician, or leaves the job unassigned for now.
5. The front desk saves the job card.
6. The system gives the job the next job number, sets its status to Received and records the user and time in the status log.
7. The system prints the receipt (includes UC4).
8. The front desk gives the receipt to the customer and labels the device with the job number.

Alternative flows:

- 3a. The promised date is before today: the system refuses it and asks for today or a later date.
- 3b. The customer says the fault comes from an earlier repair at the shop: Record warranty return (UC13) runs, then the flow continues at step 4.
- 5a. The customer leaves before the job card is saved: the front desk cancels and nothing is saved.

### 4.5.4 UC4 Print receipt

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Requirements | FR3 |
| Precondition | The job card has been saved. Included in UC3 |
| Postcondition | The customer holds a receipt with the job number |

Main flow:

1. The system lays out the receipt with the items in BR10: the shop's name, address and phone number, the job number, the date received, the customer's name and phone number, the device, the condition notes, the fault, the promised date, the diagnosis charge and the privacy notice (chapter 3, section 3.7).
2. The front desk prints it.
3. The customer keeps the receipt.

Alternative flows:

- 2a. The printer is not working: the front desk writes the job number on the device label, and reprints the receipt later from the job page.
- 2b. The customer has lost the receipt: the front desk finds the job (UC7) and reprints it from the job page.

The full list of receipt contents is in BR10, settled from issue S12.

### 4.5.5 UC5 Assign technician

| Field | Detail |
| --- | --- |
| Primary actor | Front desk or owner |
| Requirements | FR5 |
| Precondition | The job is open and has not reached Testing |
| Postcondition | The job shows the chosen technician on the job board |

Main flow:

1. The front desk opens the job page from the job board.
2. The system lists the active technicians, with the number of open jobs each one has.
3. The front desk chooses a technician.
4. The system saves the assignment, and the job board shows the technician's name.

Alternative flows:

- 1a. The job is being created: the technician is chosen at step 4 of UC3.
- 3a. The job already has a technician: the new choice replaces the old one.

### 4.5.6 UC6 Update job status

| Field | Detail |
| --- | --- |
| Primary actor | Technician or front desk |
| Requirements | FR4, NFR5 |
| Precondition | The user is logged in, and the job is not Closed |
| Postcondition | The job has its new status, and the status log records the old status, the new status, who changed it and when |

Main flow:

1. The staff member opens the job page from the job board or from a search.
2. The system shows the job's current status and only the statuses allowed next (section 4.3.1).
3. The staff member chooses the new status and, if needed, adds a note.
4. The system saves the status and writes the status log entry.
5. The job board shows the new status.

Alternative flows:

- 2a. The job is Received and has no technician: the system asks for a technician (UC5) before it offers Diagnosing.
- 3a. The job goes back from Testing to In repair, or ends as Returned unrepaired: the staff member adds a note saying why.
- 3b. The new status follows a quote decision or a bill: once Increment 2 is built, UC9 sets Quote sent to In repair, Awaiting parts or Returned unrepaired, and UC12 sets Ready for pickup to Closed. Until then, staff choose these statuses here.
- 4a. Another staff member changed the job a moment earlier: the system does not save, and shows the job's current status instead.
- 5a. The new status is one the customer is told about: Send status alert (UC14) runs.

### 4.5.7 UC7 Search jobs

| Field | Detail |
| --- | --- |
| Primary actor | Front desk, technician or owner |
| Requirements | FR6, NFR1 |
| Precondition | The user is logged in |
| Postcondition | None: the search changes no data |

Main flow:

1. The staff member types a job number or all or part of a phone number, chooses a status or a technician, or any of these together (BR8; the technician filter was added by change log C7).
2. The system lists the matching open jobs with job number, customer and phone number, device, status, technician and promised date, the earliest promised date first, and marks late jobs (finding P7).
3. The staff member opens the job page of the job they want.

Alternative flows:

- 1a. The staff member asks to include closed jobs: the system adds them to the list.
- 2a. No job matches: the system says so and keeps the search text, so that it can be corrected.

### 4.5.8 UC8 Prepare quote

| Field | Detail |
| --- | --- |
| Primary actor | Technician |
| Requirements | FR7, FR9 |
| Precondition | The job is Diagnosing and the technician has found the fault |
| Postcondition | The quote is Sent, its parts are reserved, and the job is Quote sent |

Main flow:

1. The technician opens the job page and chooses Prepare quote.
2. The technician adds each part from the parts list, with its quantity. The system shows each part's free stock and current price.
3. The technician enters the labour charge.
4. The system shows the total before GST, the GST and the amount the customer pays, and fills in the valid-until date.
5. The technician sends the quote.
6. The system reserves the parts (FR9), sets the quote to Sent and moves the job to Quote sent (UC6).
7. The front desk tells the customer the price in person, by phone or on WhatsApp.

Alternative flows:

- 2a. A part has no free stock: the technician still adds it, and the system marks it "to order"; if the customer approves, the job goes to Awaiting parts.
- 2b. The part is not in the parts list: the owner adds it first (UC10).
- 5a. The technician saves a draft instead: nothing is reserved and the job stays Diagnosing.
- 5b. The quote replaces an earlier one: the system releases the earlier quote's reserved parts.

### 4.5.9 UC9 Record quote decision

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Other actors | Customer |
| Requirements | FR7, FR9, FR14 |
| Precondition | The quote is Sent |
| Postcondition | The quote is Approved or Rejected, with the time of the decision, and the job's new status is logged |

Main flow:

1. The customer gives their answer, in person, by phone or on WhatsApp.
2. The front desk opens the job page and records Approved, with a note of how and when the customer answered.
3. The system records the decision and its time.
4. Every quoted part is in stock, so the system moves the job to In repair.

Alternative flows:

- 2a. The customer rejects the quote: the system releases the reserved parts and moves the job to Returned unrepaired.
- 2b. The quote is past its valid-until date: the system warns the front desk, and the technician prepares a new quote (UC8) before the decision is recorded.
- 2c. The quote is flagged because a part price has changed (FR14, Increment 3): the system shows the old and new prices; the technician revises the quote, or the front desk confirms the new price with the customer.
- 4a. A quoted part is not in stock: the job moves to Awaiting parts, and the part appears on the reorder list (UC11).

### 4.5.10 UC10 Manage parts stock

| Field | Detail |
| --- | --- |
| Primary actor | Owner |
| Requirements | FR8, FR14 |
| Precondition | The user is logged in as owner |
| Postcondition | The parts list holds the new details, and any part at or below its reorder level is marked |

Main flow:

1. The owner opens Parts.
2. The system lists each part with its supplier, price, stock, reserved quantity, free stock and reorder level, and marks parts whose free stock is at or below the reorder level.
3. The owner adds a part, or edits a part's details.
4. The system checks the values and saves them.

Alternative flows:

- 3a. A delivery arrives from a supplier: the owner records the quantity received, and the stock goes up. If the delivery answers a reorder list, that list is marked Received (UC11).
- 3b. The owner changes a part's price: the system says how many sent quotes use the part, records the time of the change and flags those quotes (FR14, Increment 3).
- 4a. A value is not valid, such as a negative quantity: the system refuses it and keeps the form.

### 4.5.11 UC11 Produce reorder list

| Field | Detail |
| --- | --- |
| Primary actor | Owner |
| Other actors | Parts supplier, outside the system |
| Requirements | FR10 |
| Precondition | The user is logged in as owner |
| Postcondition | One reorder list is recorded for each supplier, ready to send |

Main flow:

1. The owner chooses Reorder list by supplier.
2. The system lists the parts whose free stock is at or below the reorder level, and the parts waited for by jobs in Awaiting parts, grouped by supplier.
3. The owner enters the quantity to order for each line and removes any line not needed.
4. The system saves one reorder list for each supplier, with status Draft.
5. The owner sends each list to its supplier by phone or WhatsApp, outside the system, and marks it Sent.

Alternative flows:

- 2a. Nothing needs reordering: the system says so.
- 5a. The parts arrive: the owner records the delivery (UC10, alternative flow 3a), which marks the list Received.

### 4.5.12 UC12 Generate bill

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Other actors | Customer |
| Requirements | FR11, FR12 |
| Precondition | The job is Ready for pickup and the customer has come to collect the device |
| Postcondition | A bill with the next invoice number and its payments are recorded, the warranty is recorded, and the job is Closed |

Main flow:

1. The front desk finds the job (UC7) and chooses Bill.
2. The system fills in the bill from the approved quote: each part and the labour, with tax, and the total.
3. The front desk chooses the warranty period (FR12, Increment 3) and records the payment mode and amount.
4. The front desk checks the bill.
5. The system shows the total and the payments once more and asks for confirmation.
6. The front desk confirms.
7. The system gives the bill the next invoice number, records the payment, closes the job and logs the change.
8. The system prints the bill, and the customer collects the device.

Alternative flows:

- 3a. The customer pays in two ways, for example part by UPI and part in cash: the front desk records each payment.
- 5a. Something is wrong: the front desk goes back and corrects it before the bill is issued. An issued bill is never deleted.

Devices returned unrepaired are closed through UC6. If the shop's diagnosis charge is above zero, UC12 first bills it with one Diagnosis line, unless the front desk waives it with a note (BR17, settled from issue S9).

### 4.5.13 UC13 Record warranty return

| Field | Detail |
| --- | --- |
| Primary actor | Front desk |
| Requirements | FR12 |
| Precondition | A customer brings back a device that the shop repaired before. Extends UC3 at step 3 |
| Postcondition | The new job card is linked to the original job |

Main flow:

1. The customer says the fault comes from the earlier repair.
2. The front desk finds the original job by job number or phone number (UC7).
3. The system shows the original job's warranty and whether today is within it.
4. The front desk links the new job card to the original job.
5. The job card is created as in UC3, and the bill (UC12) charges nothing for work under warranty.

Alternative flows:

- 3a. The warranty has ended, or the job had none: the system says so, and the job goes ahead as a normal, charged job.

### 4.5.14 UC14 Send status alert

| Field | Detail |
| --- | --- |
| Primary actor | None: the system starts it after UC6 |
| Other actors | Notification service |
| Requirements | FR13 |
| Precondition | A job has moved to a status the customer is told about: Quote sent, Awaiting parts, Ready for pickup or Returned unrepaired (BR19). Extends UC6 |
| Postcondition | The alert is recorded as sent or failed |

Main flow:

1. The system writes the message: the job number, the new status and the shop's phone number.
2. The system passes it to the notification service by SMS, WhatsApp or email (change log C7). In the prototype this is simulated by writing it to the alert log.
3. The system records the alert.

Alternative flows:

- 2a. The customer has no email address and SMS is not set up, or sending fails: the system records the failure and shows it on the job page, so that the front desk can phone instead.

### 4.5.15 UC15 View owner reports

| Field | Detail |
| --- | --- |
| Primary actor | Owner |
| Requirements | FR15, NFR4 |
| Precondition | The user is logged in as owner |
| Postcondition | None: reports change no data |

Main flow:

1. The owner opens Reports.
2. The owner chooses a report (turnaround time, revenue, technician workload or slow-moving stock) and a date range; the last seven days are filled in.
3. The system shows the report.
4. The owner prints it if needed.

Alternative flows:

- 1a. A user who is not the owner tries to open Reports: the system refuses (NFR4).
- 3a. No data falls in the date range: the system says so.

## 4.6 User stories

WBS 2.2, Week 3. Each story states one need in the user's words (Cohn, 2004) and points to its requirement and use case. The priority is that of the requirement. Acceptance criteria for the stories are written with those for each requirement in Week 4 (WBS 6.1, section 4.9).

| ID | User story | Requirements | Use case | Priority |
| --- | --- | --- | --- | --- |
| US1 | As a staff member, I want to log in with my own role, so that I see only what my work needs | FR1, NFR4 | UC1 | Must |
| US2 | As the owner, I want my login to open the front desk and technician screens too, so that I can cover the counter or the bench on a busy day | FR1 | UC1 | Must |
| US3 | As front desk, I want to find a returning customer by phone number, so that I do not type their details again | FR2 | UC2 | Must |
| US4 | As front desk, I want to create a job card and print the receipt in one step, so that the customer leaves with a job number | FR3 | UC3, UC4 | Must |
| US5 | As front desk, I want the promised date on the receipt, so that the customer knows when to come back without phoning | FR3 | UC4 | Must |
| US6 | As front desk, I want to give a new job to a technician and see how many jobs each one has, so that no device sits forgotten on the shelf | FR5 | UC5 | Must |
| US7 | As a technician, I want to move a job to its next status in two taps on my phone, so that updating it does not slow my repairs | FR4 | UC6 | Must |
| US8 | As the owner, I want every status change to show who made it and when, so that I can trace a misplaced device | FR4, NFR5 | UC6 | Must |
| US9 | As front desk, I want to find a job from part of a phone number while the customer is on the line, so that I can answer "is it ready?" at once | FR6 | UC7 | Must |
| US10 | As the owner, I want late jobs to stand out on the job board, so that I can act before the customer arrives | FR3, FR6 | UC7 | Must |
| US11 | As a technician, I want to build a quote from the parts list with current prices and GST, so that the price I give is the price the customer pays | FR7 | UC8 | Should |
| US12 | As a technician, I want the parts held for my job once the quote is sent, so that they are still there when the customer approves | FR9 | UC8, UC9 | Should |
| US13 | As front desk, I want to record how and when the customer approved the quote, so that no work starts without approval and a dispute can be settled | FR7 | UC9 | Should |
| US14 | As the owner, I want parts at or below their reorder level listed by supplier, so that I can order with one call to each supplier | FR8, FR10 | UC10, UC11 | Should |
| US15 | As front desk, I want the bill to be filled in from the approved quote, so that the customer pays what was agreed | FR11 | UC12 | Should |
| US16 | As the owner, I want each repair's warranty recorded and found again when the device comes back, so that I can honour it and earn customers' trust | FR12 | UC12, UC13 | Could |
| US17 | As a customer, I want a message when my device is ready, so that I do not have to phone or visit to ask | FR13 | UC14 | Could |
| US18 | As the owner, I want sent quotes flagged when a part price rises, so that I do not repair at a loss | FR14 | UC9, UC10 | Could |
| US19 | As the owner, I want weekly figures for turnaround time, revenue, workload and slow-moving stock, so that I can see how the shop is doing | FR15 | UC15 | Could |

## 4.7 Paper prototype and stand-in review

WBS 2.2, Week 3. Ishu Raj sketched the five key screens (new job, job board, quote, parts stock and bill), and Samriddhi Shaw, who did not draw them, played the shop owner. She worked through six tasks in character, using the persona in Appendix B, and checked each sketch against Nielsen's ten heuristics. The sketches, the method and all the findings are in Appendix C (`docs/requirements/paper-prototype-review.md`); the persona is in Appendix B (`docs/requirements/persona.md`).

| Result | Count |
| --- | --- |
| Findings | 26 (7 major, 13 minor, 6 cosmetic; none catastrophic) |
| Fixed in the redrawn sketches | 21 |
| Settled in SRS v1.0 (section 4.8) | 9 |
| Candidate changes for the vote before M2 | 3 (P5, P11, P26) |
| Carried to the Week 7 wireframes or data dictionary | 3 (P6, P12, P21) |
| Checked in the Increment 1 code in Weeks 8 and 9 | 2 (P1, P7) |
| Changed in the use case list and diagram now | 1 (P25) |

Some findings go to more than one place, so the counts add up to more than 26.

The main lessons:

- The owner works the counter and the bench, so the owner role must include the front desk and technician tasks (P25).
- Quotes must show the amount the customer will pay, with GST, so that the bill holds no surprise (P12).
- The bill must meet the tax invoice rules, including the split into central and state GST (P21).
- Late jobs must stand out on the job board (P7), and status changes must happen on a page that names the job (P8).

Section 4.8 records how the issues and candidate changes from this review were settled in SRS v1.0.

## 4.8 Issues settled in SRS v1.0

Writing the use cases and reviewing the paper prototype raised twelve issues (S1 to S12) and five candidate changes. SRS v1.0 settles them all, in Week 4, before the SRS is frozen (M2). Aruhi Sharma drafted each decision from the sources named; the team confirms them at the Week 4 check-in.

### 4.8.1 Issues S1 to S12

| No. | Issue | Raised by | Decision in SRS v1.0 | Basis | Now in |
| --- | --- | --- | --- | --- | --- |
| S1 | When do reserved parts leave stock? FR9 says when parts are reserved and released, but not when they are used | UC8, UC9, UC12 | Parts are used, and leave stock, when the job moves from In repair to Testing ("Repair done"). Reservations are released when a quote is rejected or replaced or the job ends Returned unrepaired. A delivery is reserved for the oldest waiting job first | The repair is the point at which the part is fitted; the test that follows does not use parts. A product in the Week 2 research also deducts parts "when used" (Appendix A, FR9) | BR11 |
| S2 | The state table gives "Assigned to a technician" as the trigger for Received to Diagnosing, but a technician can be assigned at intake, while the job is still Received (change log C3) | P9, UC5, UC6 | Trigger reworded to "The assigned technician starts diagnosis". A technician is required before Diagnosing and can be chosen in the same step | Finding P9; keeps assignment (FR5) and status (FR4) as separate acts | BR6; section 4.3.1; change log C7 |
| S3 | Which roles may use which use cases? | P25 | As in the role table in section 4.2.2: the owner may do everything the front desk and technicians do, plus parts, reorders, reports and staff accounts | Finding P25; the persona works the counter and the bench (Appendix B) | BR3 |
| S4 | Does the system store device unlock codes? (chapter 3, section 3.7) | P4 | No. The customer removes the lock or unlocks the device when the technician asks; nothing is stored, and the form says so | An unlock code opens all the personal data on the device; storing none follows the data minimisation in NFR8 and the duty to protect personal data (Government of India, 2023, section 8(5)) | BR9 |
| S5 | How long are customer records kept after a job closes? (chapter 3, section 3.7) | Chapter 3 | Three years after the customer's last job closes, then the name, phone number and email are removed. Bills keep their own copy of what was printed on them for the 72 months that GST law requires | The Act says personal data is erased once its purpose is no longer served, unless another law requires it to be kept (Government of India, 2023, section 8(7)). The Rules set three years for large platforms only (MeitY, 2025, Third Schedule); the team uses the same period, which covers the longest warranty (180 days) and repeat visits. GST records are kept for 72 months after the annual return is due (Central Goods and Services Tax Act 2017, section 36) | BR18; privacy notice in BR10 |
| S6 | Which fields must the bill show? | P21 | Every particular in rule 46 that applies to an intra-state sale to a walk-in customer, listed in BR15. Labour carries the SAC for repair of telephone equipment (998716) or of computers (998713); parts carry the HSN code the owner enters for each part | Government of India (2017, rule 46); SAC codes from ClearTax (n.d.). The persona's shop is assumed to be a regular GST taxpayer (assumption A1) | BR13, BR15 |
| S7 | What does a quote show, and how long is it valid? | P12, P15 | Each part and the labour, the taxable total, CGST and SGST, and the amount the customer pays; valid for seven days unless the technician sets another date | Findings P12 and P15; F4 (customers find repairs costly, so the price agreed must be the price paid); F2 (part prices change weekly, so a short validity) | BR12, BR13 |
| S8 | Which status changes send an alert (FR13)? | UC14 | Quote sent, Awaiting parts, Ready for pickup and Returned unrepaired: the moments the customer must act or wait | RepairDesk's alerts for "ready for pickup" and "waiting for parts" (Appendix A, A.5); Quote sent needs the customer's answer; Returned unrepaired needs collection | BR19 |
| S9 | Is a device returned unrepaired charged for, and does it get a bill? | UC6, UC12 | The owner sets one diagnosis charge, which may be zero. If it is above zero, UC12 bills it before the job closes; the front desk may waive it with a note. The charge is printed on the receipt | A charge the customer did not know about would feed the cost complaints in F4, so it is stated at intake; a zero charge keeps the choice with the shop | BR17; BR10 |
| S10 | How is the customer's quote decision recorded? | P14 | With the quote (Approved or Rejected, and the time) and as the note on the status change, saying how the customer answered: in person, by phone or on WhatsApp | Finding P14; needs no new data item | BR14 |
| S11 | Which warranty periods does the shop offer, and what do they cover? | P23 | A list set by the owner, by default none, 30, 90 and 180 days, starting on the bill date, with the terms printed on the bill | Finding P23; F3 (customers trust a shop that gives a warranty); RepairDesk and PhoneMistri register a warranty at delivery (Appendix A, A.5) | BR20 |
| S12 | What does the receipt show? | P6 | The list in BR10: shop details, job number and date, customer, device, condition notes, fault, promised date, diagnosis charge and the privacy notice | Finding P6; the persona's need for the promised date and the shop's phone number (Appendix B); chapter 3's call for a privacy notice | BR10 |

### 4.8.2 Candidate changes

Chapter 3 (section 3.8) and the paper prototype review raised five features beyond FR1 to FR15. Each was weighed against the persona's goals, the Week 2 evidence, the cost to build and the time left (only Increment 1 is built). Two are accepted, as change log C7; three are recorded as Will not have this time and listed as future scope in chapter 10.

| Candidate | Seen in or raised by | Decision | Reason |
| --- | --- | --- | --- |
| A technician filter on the job board | P11 | Accepted: FR6 now reads "by job number, phone number, status or assigned technician" | Small (one more search field), in Increment 1, and it serves the technicians who use their phones at the bench (persona B.5) |
| WhatsApp as a channel for status alerts | PhoneMistri; F6; P26 | Accepted: FR13 now reads "by SMS, WhatsApp or email" | Shops already update customers on WhatsApp (F6) and the Indian product uses it. FR13 is simulated and designed only (Increment 3), so the change costs only design work |
| A tracking link the customer opens without logging in | PhoneMistri, RepairShopr; P26 | Will not have this time | RSMS runs on one PC on the shop's own network (section 4.2.1). A public link needs internet hosting and its own security, which the project cannot build or test. The alerts in FR13 answer the same need (F5) |
| Barcode or QR labels on devices | RepairDesk, PhoneMistri | Will not have this time | Needs a label printer or a scanner and a new requirement. The job number written on the device label (UC3, step 8) and search (FR6) cover the need in a shop of 10 to 15 jobs a day |
| Photos and a condition checklist at intake | RepairDesk; P5 | Will not have this time | Photos of a device can show the customer's personal data, so they add storage and privacy duties (NFR8). Instead the condition notes field prompts for the usual checks (screen, body, buttons, camera, liquid, powers on), and the condition notes are printed on the receipt for the customer to see (BR10). No requirement changes for this |

## 4.9 Acceptance criteria

WBS 6.1, written by Samriddhi Shaw beside each requirement, an idea borrowed from the V-model (section 2.1). Each criterion is a test that the requirement passes or fails. "Given" states the starting data, "when" the action and "then" the result that must be seen. The Check column says how it is checked: **Auto** by an automated test in the prototype suite, **Demo** by hand at the M4 demo, **Insp** by inspecting a page, printout or the code. Criteria for Increments 2 and 3 are checked only if those increments are built; until then they guide the design and the test cases in chapter 8.

### 4.9.1 Increment 1: FR1 to FR6

| ID | Requirement | Acceptance criterion | Check |
| --- | --- | --- | --- |
| AC1.1 | FR1 | Given an active account, when the staff member enters the right username and password, then the job board opens with the menu for their role | Auto |
| AC1.2 | FR1 | Given a wrong username or a wrong password, when the staff member logs in, then the same message is shown in both cases and no session starts | Auto |
| AC1.3 | FR1 | Given an account that is no longer active, when the right password is entered, then the login is refused | Auto |
| AC1.4 | FR1 | Given a logged-in user, when they choose Log out, then the session ends and every page asks them to log in again | Auto |
| AC1.5 | FR1, BR3 | Given a front desk or technician user, when they open an owner-only page by its address, then access is refused | Auto |
| AC2.1 | FR2 | Given a phone number not yet registered, when the front desk saves a complete new job form, then exactly one customer and one device are stored | Auto |
| AC2.2 | FR2, BR1 | Given a phone number already registered, when the front desk looks it up, then "Returning customer", the customer's name and earlier devices are shown, and saving adds the job to that customer without creating a second one | Auto |
| AC2.3 | FR2, BR1 | Given the phone numbers "98480 12345", "+91 9848012345" and "09848012345", when saved, then each is stored as 9848012345. Given 9 or 11 digits, letters, or a first digit below 6, then the form is refused with a message beside the phone field | Auto |
| AC2.4 | FR2, BR2 | Given a required field left empty, or a text one character over its data dictionary limit, when the form is saved, then nothing is stored, the field is marked and everything typed is kept. At exactly the limit, the form is accepted | Auto |
| AC2.5 | FR2, BR2 | Given an email without "@" or a domain, then the form is refused; given an empty email, it is accepted | Auto |
| AC3.1 | FR3, BR5 | Given a valid form, when it is saved, then the job gets the next number of the form RS-YYYY-NNNN, status Received, and one status log row that names the user and time | Auto |
| AC3.2 | FR3, BR5 | Given the last job of a year, when the first job of the next year is created, then its sequence is 0001 | Auto |
| AC3.3 | FR3, BR4 | Given a promised date of yesterday or of today plus 91 days, then the form is refused; given today or today plus 90 days, it is accepted | Auto |
| AC3.4 | FR3, BR10 | Given a saved job, when its receipt is printed, then it shows every item listed in BR10, including the privacy notice | Insp |
| AC3.5 | FR3 | Given a saved job, when the front desk opens it from the job board, then the receipt can be printed again | Auto |
| AC4.1 | FR4 | Given a job in each status, when it is moved along each of the 12 allowed transitions, then the move succeeds and one status log row records the old status, the new status, the user and the time | Auto |
| AC4.2 | FR4 | Given a job in each status, when it is moved to any status not allowed next (the other 69 pairs, including the same status), then the move is refused and nothing is logged | Auto |
| AC4.3 | FR4, BR6 | Given a Received job with no technician, when it is moved to Diagnosing, then the move is refused; when a technician is chosen in the same step, the move succeeds and the technician is saved | Auto |
| AC4.4 | FR4, BR7 | Given a job in Testing, when it is moved back to In repair, or a job is moved to Returned unrepaired, without a note, then the move is refused | Auto |
| AC4.5 | FR4, BR7 | Given a note of 300 characters, the move is accepted; given 301 characters, it is refused | Auto |
| AC4.6 | FR4, BR7 | Given two staff members with the same job page open, when both change its status, then the first change is saved, the second is refused with a message, and only one log row is written | Auto |
| AC4.7 | FR4 | Given a job page, then it offers only the statuses allowed next from the job's current status | Auto |
| AC5.1 | FR5 | Given an open job before Testing, when the front desk or owner chooses a technician on the job page, then the job board shows that technician's name, and the list showed each active technician with their number of open jobs | Auto |
| AC5.2 | FR5 | Given a staff member who is not an active technician, when they are chosen, then the assignment is refused | Auto |
| AC5.3 | FR5 | Given a job that already has a technician, when another is chosen, then the new one replaces the old one | Auto |
| AC5.4 | FR5 | Given a job in Testing or a later status, then the job page offers no assignment, and a request to assign is refused | Auto |
| AC5.5 | FR5, BR3 | Given a technician user, then the job page offers no assignment, and a request to assign is refused | Auto |
| AC6.1 | FR6, BR8 | Given a job number in any letter case, when it is searched, then that job is found and its page opens, even if the job is Closed | Auto |
| AC6.2 | FR6, BR8 | Given 4 or more digits of a phone number, when searched, then every open job whose customer's phone contains them is listed; given 3 digits or a word, then a message explains the search and the text is kept | Auto |
| AC6.3 | FR6, BR8 | Given a status filter, then only jobs in that status are listed; Closed jobs appear only when asked for or when the filter is Closed | Auto |
| AC6.4 | FR6, BR8 | Given a technician filter, then only jobs assigned to that technician are listed | Auto |
| AC6.5 | FR6, BR8 | Given open jobs with different promised dates, then the list is sorted by promised date, earliest first, and jobs past their promised date are marked Late | Auto |
| AC6.6 | FR6 | Given a search that matches nothing, then the system says so and keeps the search text | Auto |

### 4.9.2 Increments 2 and 3: FR7 to FR15

| ID | Requirement | Acceptance criterion | Check |
| --- | --- | --- | --- |
| AC7.1 | FR7, BR13 | Given a quote with one screen at ₹2,500.00 and labour of ₹500.00 at 18%, then it shows a taxable total of ₹3,000.00, CGST 9% ₹270.00, SGST 9% ₹270.00 and ₹3,540.00 to pay | Auto |
| AC7.2 | FR7, BR12 | Given a quote sent today, then its valid-until date is today plus 7 days; given a quote past that date, then Approved is refused until the quote is sent again | Auto |
| AC7.3 | FR7, BR14 | Given a Sent quote, when the front desk records Approved with "By phone", then the quote holds Approved and the time, and the status log note says how the customer answered. A Draft quote offers no decision | Auto |
| AC7.4 | FR7 | Given a quote saved as Draft, then nothing is reserved and the job stays Diagnosing | Auto |
| AC8.1 | FR8 | Given the owner, when a part is added or edited with a negative price, stock or reorder level, then it is refused; with valid values, it is saved | Auto |
| AC8.2 | FR8 | Given parts whose free stock is at or below their reorder level, then the parts list marks them LOW and lists them first | Auto |
| AC8.3 | FR8 | Given a delivery of 10 units, when the owner records it, then the part's stock goes up by 10 | Auto |
| AC8.4 | FR8, BR3 | Given a front desk or technician user, then parts and prices cannot be edited | Auto |
| AC9.1 | FR9, BR11 | Given a part with 5 free units, when a quote for 2 is sent, then reserved goes up by 2 and free stock goes down to 3 | Auto |
| AC9.2 | FR9, BR11 | Given a part with no free units, when a quote for it is sent, then the line is marked "to order", nothing is reserved, and on approval the job goes to Awaiting parts | Auto |
| AC9.3 | FR9, BR11 | Given a sent quote with reserved lines, when it is rejected or replaced, or the job ends Returned unrepaired, then every reservation is released | Auto |
| AC9.4 | FR9, BR11 | Given a job In repair with 2 units reserved, when it moves to Testing, then stock and reserved quantity both go down by 2 | Auto |
| AC9.5 | FR9, BR11 | Given two jobs waiting for the same part, when a delivery arrives, then the older job's line is reserved first | Auto |
| AC10.1 | FR10 | Given low parts and parts waited for by jobs in Awaiting parts, when the owner produces the reorder list, then one Draft list per supplier holds exactly those parts | Auto |
| AC10.2 | FR10 | Given nothing to reorder, then the system says so | Auto |
| AC10.3 | FR10 | Given a Sent list, when its delivery is recorded, then the list becomes Received | Auto |
| AC11.1 | FR11, BR13 | Given an approved quote, when the bill is filled in, then its lines and total equal the quote's lines and amount to pay | Auto |
| AC11.2 | FR11, BR15 | Given an issued bill, then it shows every particular in BR15 (checked against a rule 46 checklist) | Insp |
| AC11.3 | FR11, BR15 | Given bills issued across 31 March and 1 April, then the numbers are consecutive within each financial year, restart on 1 April, are unique and are at most 16 characters | Auto |
| AC11.4 | FR11, BR16 | Given a filled-in bill, then it is issued only after the confirmation step; an issued bill offers no edit or delete, and a request to change it is refused | Auto |
| AC11.5 | FR11, BR16 | Given a bill of ₹3,540.00, when ₹2,000.00 by UPI and ₹1,540.00 in cash are recorded, then the bill is paid and the job closes; payments that do not add up to the total are refused | Auto |
| AC11.6 | FR11, BR17 | Given a device Returned unrepaired and a diagnosis charge above zero, then the bill has one Diagnosis line; if the front desk waives it with a note, the job closes without a bill | Auto |
| AC11.7 | FR11, BR15 | Given a bill of ₹50,000.00 or more, then it cannot be issued without the customer's name and address | Auto |
| AC12.1 | FR12, BR20 | Given a 90-day warranty chosen on a bill dated 1 March, then the warranty ends on 30 May and the end date and terms are printed on the bill | Auto |
| AC12.2 | FR12 | Given a warranty return within the warranty, then the new job is linked to the original and its bill charges nothing; outside the warranty, the job is charged as normal | Auto |
| AC12.3 | FR12, BR20 | Given a device Returned unrepaired, then no warranty can be chosen | Auto |
| AC13.1 | FR13, BR19 | Given a job moved to Quote sent, Awaiting parts, Ready for pickup or Returned unrepaired, then one alert is logged with the job number, the new status and the shop's phone number; a move to any other status logs none | Auto |
| AC13.2 | FR13 | Given an alert that cannot be sent, then the failure is recorded and shown on the job page | Auto |
| AC14.1 | FR14, BR21 | Given a part price change, then every Sent quote holding the part is flagged, and Draft, Approved and Rejected quotes are not | Auto |
| AC14.2 | FR14, BR21 | Given a flagged quote, then its job page shows the old and new prices until the quote is sent again or decided | Auto |
| AC15.1 | FR15, BR22 | Given a fixed set of test jobs, bills and parts, then each of the four reports shows the figures worked out by hand for the chosen date range | Auto |
| AC15.2 | FR15, BR3 | Given a user who is not the owner, then Reports is refused | Auto |
| AC15.3 | FR15 | Given a date range with no data, then the report says so | Auto |

### 4.9.3 Non-functional requirements

| ID | Requirement | Acceptance criterion | Check |
| --- | --- | --- | --- |
| ACN1.1 | NFR1 | Given 10,000 jobs stored, then a search by job number, by part of a phone number, by status and by technician each returns in under 2 seconds | Auto |
| ACN2.1 | NFR2 | Given the stand-in user after 15 minutes of training, when they create a job card for a new customer three times, then at least two tries take under 3 minutes | Demo |
| ACN3.1 | NFR3 | Given a running system, when the owner runs the backup, then a dated copy of the database is made; when that copy is restored, the system starts with the same jobs | Auto |
| ACN3.2 | NFR3 | Given the shop PC with no internet connection, then every Increment 1 page works | Demo |
| ACN4.1 | NFR4 | Given any staff account, then the database holds only a salted hash of its password | Auto |
| ACN4.2 | NFR4, BR3 | Given each page, then a user whose role may not use it is refused, and a visitor who is not logged in is sent to the login page | Auto |
| ACN4.3 | NFR4 | Given a form that changes data, when it is sent without its token, then the request is refused | Auto |
| ACN4.4 | NFR4 | Given a session older than 12 hours, then the next page asks the user to log in again | Auto |
| ACN5.1 | NFR5 | Given a save that fails part-way, then none of its rows are stored | Auto |
| ACN5.2 | NFR5 | Given any job, then it has one status log row for its creation and one for each status change, and no page or function deletes a job card or a status log row | Auto, Insp |
| ACN6.1 | NFR6 | Given each Increment 1 page at a width of 360 pixels, then nothing needs sideways scrolling | Auto |
| ACN6.2 | NFR6 | Given current Chrome, Edge and Firefox on a PC and Chrome on Android, then the three flows work | Demo |
| ACN7.1 | NFR7 | Given the prototype code, then no route module imports the data access layer and only the data access layer runs SQL | Auto |
| ACN8.1 | NFR8, BR2, BR9 | Given the database, then the only personal data stored about a customer is name, phone number and email, and there is no field for an unlock code | Auto, Insp |
| ACN8.2 | NFR8, BR10 | Given any receipt, then the privacy notice in BR18 is printed on it | Auto |

## 4.10 Traceability matrix

WBS 2.4, kept up to date from Week 4 to Week 10. Week 3 filled the use case column; Week 4 adds the user stories, business rules and acceptance criteria. Week 7 fills the design element column from the frozen design (chapter 6): figures, modules and tables. Week 8 fills the test column for every Increment 1 requirement with the automated test modules in `prototype/tests` or the demonstration that checks it, Week 9 adds the numbers of the test cases in chapter 8, section 8.4 (TC) and of the demo tasks in section 8.5 (R), and Week 10 the basis paths in section 8.6 (BP). Every Increment 1 requirement now has at least one test case; FR7 to FR15 get theirs when their increments are built.

| Requirement | Use case | User stories | Business rules | Acceptance criteria | Design element | Test |
| --- | --- | --- | --- | --- | --- | --- |
| FR1 | UC1 | US1, US2 | BR3 | AC1.1 to AC1.5 | auth, auth_service; Staff table (6.5) | TC01 to TC04, TC07 to TC10, TC54, TC60; test_login.py |
| FR2 | UC2 | US3 | BR1, BR2, BR9 | AC2.1 to AC2.5 | Figures 6.3, 6.7; job_service; Customer, Device tables | TC12, TC14 to TC20, TC23 to TC26; R1; test_create_job_card.py |
| FR3 | UC3, UC4 | US4, US5 | BR4, BR5, BR10 | AC3.1 to AC3.5 | Figures 6.3, 6.12; job_service; JobCard table | TC12, TC13, TC21, TC22, TC27; R1; test_create_job_card.py |
| FR4 | UC6 | US7, US8 | BR6, BR7 | AC4.1 to AC4.7 | Figures 6.6, 6.8; status_service; StatusLog table | TC28 to TC36; BP01 to BP13; R2, R4; test_update_status.py, test_basis_path.py |
| FR5 | UC3, UC5 | US6 | BR3, BR6 | AC5.1 to AC5.5 | Figures 6.7, 6.8; status_service, staff_service | TC37 to TC40; R5; test_update_status.py; test_create_job_card.py (at intake) |
| FR6 | UC7 | US9, US10 | BR1, BR8 | AC6.1 to AC6.6 | Figure 6.8; search_service; job status index (6.5.3) | TC41 to TC50; R2, R3, R5; test_search_jobs.py |
| FR7 | UC8, UC9 | US11, US13 | BR12, BR13, BR14 | AC7.1 to AC7.4 | Figures 6.4, 6.9; quote_service; Quote, QuoteItem tables | |
| FR8 | UC10 | US14 | BR3 | AC8.1 to AC8.4 | Figure 6.10; parts_service; Part table | |
| FR9 | UC8, UC9 | US12 | BR11 | AC9.1 to AC9.5 | Figure 6.4; parts_service; QuoteItem.is_reserved | |
| FR10 | UC11 | US14 | BR11 | AC10.1 to AC10.3 | Figure 6.10; parts_service; PurchaseOrder, PurchaseOrderItem tables | |
| FR11 | UC12 | US15 | BR13, BR15, BR16, BR17 | AC11.1 to AC11.7 | Figures 6.5, 6.11; billing_service; Invoice, InvoiceItem, Payment tables | |
| FR12 | UC12, UC13 | US16 | BR20 | AC12.1 to AC12.3 | Figures 6.5, 6.11; billing_service; Warranty table | |
| FR13 | UC14 | US17 | BR19 | AC13.1, AC13.2 | Figure 6.13; alert_service; StatusAlert table | |
| FR14 | UC9, UC10 | US18 | BR21 | AC14.1, AC14.2 | Figures 6.9, 6.10; parts_service; Quote.price_change_flag | |
| FR15 | UC15 | US19 | BR3, BR22 | AC15.1 to AC15.3 | Figure 6.13; report_service | |
| NFR1 | UC7 | US9 | | ACN1.1 | search_service; indexes (6.5.3) | TC51; test_search_jobs.py (timing) |
| NFR2 | UC3 | US4 | BR4 | ACN2.1 | Figure 6.7 | Timed trial at the M4 demo (section 8.5) |
| NFR3 | | | | ACN3.1, ACN3.2 | Figure 6.14; cli backup command | TC55; test_backup.py; ACN3.2 at the M4 demo (section 8.5) |
| NFR4 | UC1, UC15 | US1 | BR3 | ACN4.1 to ACN4.4 | Figure 6.1; auth_service | TC05 to TC07, TC10, TC11, TC61; test_login.py |
| NFR5 | UC6 | US8 | BR7 | ACN5.1, ACN5.2 | Figure 6.6; db.transaction; StatusLog triggers (6.5.3) | TC36, TC56; test_update_status.py, test_design.py |
| NFR6 | All | US7 | | ACN6.1, ACN6.2 | Figures 6.7 to 6.12; style.css | TC57; test_phone_width.py; ACN6.2 at the M4 demo (section 8.5) |
| NFR7 | | | | ACN7.1 | Figures 6.1, 6.13 | TC58; test_design.py |
| NFR8 | UC2, UC4 | | BR2, BR9, BR10, BR18 | ACN8.1, ACN8.2 | Figure 6.12; retention_service; Customer.erased_at | TC23, TC59; test_design.py, test_create_job_card.py; erasing old customers (BR18) comes in a later increment |

## 4.11 Testability review and sign-off

### 4.11.1 Testability review

Samriddhi Shaw reviewed SRS v0.2 for testability (review pairs, section 2.3.1), before the acceptance criteria were written. She looked for words that cannot be tested ("current", "defined", "throughout"), for rules a tester would have to guess, and for requirements with no measure. Every finding is fixed in v1.0.

| No. | Finding in v0.2 | Fix in v1.0 |
| --- | --- | --- |
| T1 | NFR1 to NFR8 had targets but no way to measure some of them, such as "throughout shop hours" and "current browsers" | A measure for each in section 4.4 and criteria ACN1.1 to ACN8.2 |
| T2 | FR1 did not say what each role may do | Role table in section 4.2.2 and BR3 |
| T3 | FR2 did not say which fields are required, or what a valid phone number is | BR1 and BR2 |
| T4 | FR3 gave no limits for the promised date and no format for the job number | BR4 and BR5 |
| T5 | FR4's "defined statuses" did not say what happens to a move that is not allowed | Section 4.3.1 now says every other move is refused and not logged; BR7 adds the note and concurrent-change rules |
| T6 | FR5 did not say whether a job can be reassigned, or until when | UC5 precondition, AC5.3 and AC5.4 |
| T7 | FR6 did not say whether part of a phone number is enough | BR8: at least 4 digits |
| T8 | FR7 did not say what the front desk records, and FR9 did not say when parts are used | BR11 and BR14 |
| T9 | FR11's "bill with GST" did not list what the bill shows | BR13, BR15 and BR16 |
| T10 | FR12 and FR13 left the warranty periods and the alert statuses open | BR19 and BR20 |
| T11 | FR15's "turnaround time" and "slow-moving stock" had no definition | BR22 |
| T12 | NFR8's "the customer data the shop needs" named no fields and no retention period | BR2, BR9 and BR18 |

### 4.11.2 Sign-off (M2: SRS frozen)

SRS v1.0 becomes the requirements baseline when the team signs it off at the Week 4 check-in. The vote is recorded in the meeting log, together with the vote on change log C7. After sign-off, any change to a requirement, business rule or acceptance criterion needs a change log entry (risk R3).

| Member | Name | Role | Agrees to freeze SRS v1.0 (yes or no) | Date |
| --- | --- | --- | --- | --- |
| 1 | Parth Bagwe | Project lead and data modeller | | |
| 2 | Aruhi Sharma | Requirements analyst and tester (SRS owner) | | |
| 3 | Shravya Sinha | Project lead and data modeller | | |
| 4 | Dheeraj Rao | System designer | | |
| 5 | Ishu Raj | UI designer and developer | | |
| 6 | Samriddhi Shaw | Requirements analyst and tester (reviewer) | | |

## Appendix B: Shop owner persona

The persona is in `docs/requirements/persona.md`.

## Appendix C: Paper prototype and stand-in review

The sketches, method, findings and actions are in `docs/requirements/paper-prototype-review.md`.
