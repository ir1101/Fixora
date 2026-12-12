# 4. Software requirements specification

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Aruhi Sharma (requirements analyst), with Ishu Raj for the paper prototype | Samriddhi Shaw (testability) | 2.2, 2.3, 2.4 | Week 3 (use cases and paper prototype), Week 4 (M2: SRS frozen) | Week 3 work done on 12 December 2026: use cases, user stories, persona, paper prototype and stand-in review. SRS v1.0 due in Week 4 |

Structure: IEEE 830 (IEEE, 1998), unless the circulated template sets another. Requirement IDs are fixed; never renumber them. The Week 2 secondary research (chapter 3, Appendix A) confirmed FR1 to FR15; the Week 3 use cases and paper prototype review (sections 4.5 to 4.8) raised the issues to settle before the SRS is frozen. Log any change in `docs/change-log.md` once the SRS is frozen.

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

Role access, draft for SRS v1.0 (issue S3). The owner covers the counter and the bench in a small shop, so the owner role includes every front desk and technician use case (finding P25 in Appendix C).

| Role | Use cases it may carry out |
| --- | --- |
| Front desk | UC1 to UC7, UC9, UC12, UC13 |
| Technician | UC1, UC6, UC7, UC8 |
| Owner | All of the above, plus UC10, UC11 and UC15 |

UC14 has no human actor: the system starts it after a status change.

### 4.2.3 User characteristics

Small repair shops are informal, and most technicians learn on the job without formal training (chapter 3, Appendix A, finding F1). Users therefore need short screens in plain words, usable after 15 minutes of training (NFR2). Shops already update customers on WhatsApp (F6), and technicians work at the bench away from the counter PC, so every screen must also work in a phone browser (NFR6).

No real shop owner takes part (change log C5). A persona stands in for one: Prakash Naidu, a fictional owner of a four-person shop who works both the counter and the bench, built from the Week 2 research. He is described in Appendix B (`docs/requirements/persona.md`) and is used in the paper prototype review (section 4.7) and in the Increment 1 review at the M4 demo.

### 4.2.4 Constraints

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

Targets set by the team. No published source confirms or contradicts them (chapter 3, section 3.8), so they are checked on Increment 1.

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

The owner can also carry out every front desk and technician use case, because in a shop of up to five people the owner covers the counter and the bench (finding P25 in Appendix C; issue S3). The role table in section 4.2.2 shows who may use what.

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
4. The front desk enters the device type, brand, model, serial or IMEI number and condition notes.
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

1. The system lays out the receipt: the shop's name and phone number, the job number, the date received, the customer's name and phone number, the device, the fault, the condition notes, the promised date and a short privacy notice (chapter 3, section 3.7).
2. The front desk prints it.
3. The customer keeps the receipt.

Alternative flows:

- 2a. The printer is not working: the front desk writes the job number on the device label, and reprints the receipt later from the job page.
- 2b. The customer has lost the receipt: the front desk finds the job (UC7) and reprints it from the job page.

The full list of receipt contents is issue S12 for SRS v1.0.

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

1. The staff member types a job number or all or part of a phone number, chooses a status, or both.
2. The system lists the matching open jobs with job number, customer and phone number, device, status, technician and promised date, the latest promised date last.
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

Devices returned unrepaired are closed through UC6. Whether they are charged for and billed is issue S9.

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
| Precondition | A job has moved to a status the customer is told about (issue S8). Extends UC6 |
| Postcondition | The alert is recorded as sent or failed |

Main flow:

1. The system writes the message: the job number, the new status and the shop's phone number.
2. The system passes it to the notification service by SMS or email. In the prototype this is simulated by writing it to the alert log.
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

## 4.8 Issues to settle in SRS v1.0

Writing the use cases and reviewing the paper prototype raised these questions. Each is settled in SRS v1.0 in Week 4, before the SRS is frozen (M2). None changes a requirement yet. A proposal that changes a requirement's wording goes to the team vote with the candidate changes in chapter 3, section 3.8.

| No. | Issue | Raised by | Proposal for the team |
| --- | --- | --- | --- |
| S1 | When do reserved parts leave stock? FR9 says when parts are reserved and released, but not when they are used | UC8, UC9, UC12 | Take them out of stock when the job moves from In repair to Testing |
| S2 | The state table gives "Assigned to a technician" as the trigger for Received to Diagnosing, but a technician can be assigned at intake, while the job is still Received (change log C3) | P9, UC5, UC6 | Reword the trigger as "The assigned technician starts diagnosis", and require a technician before Diagnosing |
| S3 | Which roles may use which use cases? | P25 | As in the role table in section 4.2.2: the owner may do everything the front desk and technicians do |
| S4 | Does the system store device unlock codes? (chapter 3, section 3.7) | P4 | No: the customer unlocks the device when the technician asks, or removes the lock before leaving it; nothing is stored (NFR8) |
| S5 | How long are customer records kept after a job closes? (chapter 3, section 3.7) | Chapter 3 | The team sets a period and states it in the privacy notice |
| S6 | Which fields must the bill show? | P21 | Every particular in rule 46 that applies to a sale to a walk-in customer: shop name, address and GSTIN, serial invoice number, date, description, quantity, HSN or SAC code, taxable value, CGST and SGST rates and amounts, and a signature line |
| S7 | What does a quote show, and how long is it valid? | P12, P15 | The total before GST, the GST and the amount the customer pays; valid for seven days unless the technician changes it |
| S8 | Which status changes send an alert (FR13)? | UC14 | Quote sent, Awaiting parts, Ready for pickup and Returned unrepaired |
| S9 | Is a device returned unrepaired charged for, and does it get a bill? | UC6, UC12 | The team decides whether to charge for diagnosis; if it does, UC12 also runs for Returned unrepaired |
| S10 | How is the customer's quote decision recorded? | P14 | As the note on the status change, so that no new data item is needed |
| S11 | Which warranty periods does the shop offer, and what do they cover? | P23 | A short list set by the owner, for example none, 30, 90 or 180 days, with the terms printed on the bill |
| S12 | What does the receipt show? | P6 | As in UC4, step 1 |

Candidate changes for the vote before M2: the four in chapter 3, section 3.8 (WhatsApp alerts, a tracking link for the customer, barcode or QR labels, and photos with a condition checklist at intake), and a technician filter on the job board (P11), which would widen FR6.

## 4.9 Acceptance criteria

Written by Samriddhi Shaw (WBS 6.1), one or more per requirement.

| Requirement | Acceptance criterion |
| --- | --- |
| FR1 | |
| FR2 | |
| FR3 | |
| FR4 | |
| FR5 | |
| FR6 | |

## 4.10 Traceability matrix

WBS 2.4, kept up to date from Week 4 to Week 10. The use case column was filled in Week 3 from section 4.5.

| Requirement | Use case | Design element | Test case |
| --- | --- | --- | --- |
| FR1 | UC1 | | |
| FR2 | UC2 | | |
| FR3 | UC3, UC4 | 06-sequence-create-job-card | |
| FR4 | UC6 | 06-state-job-card | |
| FR5 | UC3, UC5 | | |
| FR6 | UC7 | | |
| FR7 | UC8, UC9 | 06-sequence-prepare-and-approve-quote | |
| FR8 | UC10 | | |
| FR9 | UC8, UC9 | 06-sequence-prepare-and-approve-quote | |
| FR10 | UC11 | | |
| FR11 | UC12 | 06-sequence-bill-and-deliver | |
| FR12 | UC12, UC13 | 06-sequence-bill-and-deliver | |
| FR13 | UC14 | | |
| FR14 | UC9, UC10 | | |
| FR15 | UC15 | | |

## Appendix B: Shop owner persona

The persona is in `docs/requirements/persona.md`.

## Appendix C: Paper prototype and stand-in review

The sketches, method, findings and actions are in `docs/requirements/paper-prototype-review.md`.
