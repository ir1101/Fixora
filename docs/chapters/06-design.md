# 6. Design

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Dheeraj Rao (system designer), with Ishu Raj (UI) and Shravya Sinha (database) | Shravya Sinha | 4.1 to 4.4 | Week 7 (M3: design frozen) | Version 1.0, 13 December 2026 (ahead of the baseline): sections 6.1 to 6.4 in Week 6, sections 6.5 to 6.8 in Week 7, from SRS v1.0 and data dictionary version 0.3. M3 sign-off to be recorded by the team (section 6.8) |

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
| Quote | `taxableTotal()`, `cgst()`, `sgst()`, `amountPayable()`, `send()`, `approve()`, `reject()`, `revise()`, `isValidOn()` | BR11 to BR14 |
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

Shravya Sinha, Week 7 (WBS 4.2). The full schema for all three increments is in `docs/design/rsms-schema.sql`: 16 tables, their keys, checks, indexes and triggers. Every table and column name is the data dictionary's (version 0.3), and `tools/check_names.py` checks this (section 6.8).

### 6.5.1 Normalisation

The starting point is the paper slip a small shop writes for each job today (chapter 3, section 3.2), widened to hold everything SRS v1.0 asks the shop to record: the customer, the device, the fault, a list of status notes, the parts and prices quoted, and the bill and payments. Written as one unnormalised relation, with repeating groups in braces:

> JOB_SLIP (job_number, customer_name, customer_phone, customer_email, device_type, brand, model, serial_or_imei, condition_notes, fault_description, promised_date, received_by_name, technician_name, technician_skills, {status, changed_at, changed_by_name, note}, {part_name, hsn_code, supplier_name, supplier_phone, part_price, quantity, reserved}, labour_charge, gst_rate, valid_until, quote_status, invoice_number, issued_at, {line_description, hsn_or_sac, line_quantity, line_price, line_gst_rate}, {amount, payment_mode, paid_at}, warranty_start, warranty_end, warranty_terms)

**First normal form: remove repeating groups.** Each repeating group becomes its own relation, keyed by the job (or the quote or bill) and one more attribute. Every value is made atomic: the customer's name and phone are separate, and the device gets its own key because one customer brings many devices over the years.

| Repeating group | New relation (key) |
| --- | --- |
| Status notes | STATUS_LOG (job_number, changed_at) |
| Parts quoted | QUOTE_LINE (quote_id, part_name) |
| Bill lines | BILL_LINE (invoice_number, line_no) |
| Payments | PAYMENT (invoice_number, paid_at, payment_mode) |
| Parts on a reorder list (from the parts book) | ORDER_LINE (purchase_order_id, part_name) |

**Second normal form: remove partial dependencies.** In a relation with a composite key, no attribute may depend on only part of the key.

| Relation | Partial dependency | Result |
| --- | --- | --- |
| QUOTE_LINE (quote_id, part_name) | hsn_code, supplier_name, supplier_phone and the current price depend on the part alone | Part details move to PART; QuoteItem keeps quantity, the price quoted and is_reserved |
| ORDER_LINE (purchase_order_id, part_name) | Same as above | PurchaseOrderItem keeps only the quantities |
| STATUS_LOG (job_number, changed_at) | None once the job's own details are left on the job | StatusLog |
| BILL_LINE (invoice_number, line_no) | None: each line's text, code and price are facts about the line as printed (see below) | InvoiceItem |

Composite keys are then replaced by single generated keys (`quote_item_id` and so on), with the old composite key kept as a unique constraint where it still applies, for example one line per part on a quote.

**Third normal form: remove transitive dependencies.** No non-key attribute may depend on another non-key attribute.

| Relation | Transitive dependency | Result |
| --- | --- | --- |
| JOB_SLIP | job → device → customer → customer name, phone, email | Customer and Device tables. The condition notes stay with the job: they describe the device at one intake, not the device for ever (finding D13) |
| JOB_SLIP | job → technician → technician name, skills | Staff table; JobCard keeps `assigned_technician_id` and `received_by` |
| PART | part → supplier → supplier name, phone | Supplier table |
| JOB_SLIP | job → status history → current status | Kept: `JobCard.status` is a fact about the job that the status rules check on every change, and the log records how it got there |
| QUOTE and BILL | totals, GST amounts and balance depend on the lines | Not stored; worked out by `taxableTotal()`, `cgst()` and the other methods in Figure 6.2 (BR13) |
| PART | free stock depends on stock and reserved quantities | Not stored (`freeStock()`) |

**Copies that are not dependencies.** Three groups of columns look like repeats of other tables but are not, because they record what was true on a date and must not change when the source changes:

| Column | Why it is kept on the row |
| --- | --- |
| `QuoteItem.unit_price`, `Quote.gst_rate` | The price the customer was quoted. BR21 compares it with the part's new price |
| `InvoiceItem.description`, `hsn_or_sac`, `unit_price`, `gst_rate` | The bill as printed. An issued bill never changes (BR16) |
| `Invoice.recipient_name`, `recipient_address`, `recipient_gstin` | The details printed on the bill, kept for 72 months even after the customer's own record is erased (BR18) |

Each of these depends on its own row's key (the line or the bill), not on the part or the customer, so the tables stay in third normal form. In every table the only determinants are candidate keys (for example `job_id` and `job_number`, or `invoice_id`, `invoice_number` and `job_id`), so the tables are also in Boyce-Codd normal form.

### 6.5.2 Tables

| Table | Primary key | Foreign keys | Other keys and main checks | Increment |
| --- | --- | --- | --- | --- |
| Staff | staff_id | | username unique; role in the three roles | 1 |
| Customer | customer_id | | phone unique, 10 digits from 6 to 9 (BR1); a phone unless erased, and no personal data once erased (BR18) | 1 |
| Device | device_id | customer_id | device_type in Phone, Laptop, Tablet | 1 |
| JobCard | job_id | device_id, received_by, assigned_technician_id, original_job_id | job_number unique, form RS-YYYY-NNNN (BR5); status in the nine statuses; closed_at set exactly when Closed | 1 |
| StatusLog | status_log_id | job_id, changed_by | statuses in the nine; note up to 300 characters (BR7); never updated or deleted | 1 |
| Supplier | supplier_id | | | 2 |
| Part | part_id | supplier_id | hsn_code 4 to 8 digits (BR15); 0 ≤ reserved_quantity ≤ stock_quantity (BR11) | 2 |
| Quote | quote_id | job_id, prepared_by | one quote per job that is not Replaced; sent_at set once sent; decided_at set exactly when Approved or Rejected | 2 |
| QuoteItem | quote_item_id | quote_id, part_id | (quote_id, part_id) unique; quantity at least 1 | 2 |
| PurchaseOrder | purchase_order_id | supplier_id, created_by | order_status in Draft, Sent, Received | 2 |
| PurchaseOrderItem | purchase_order_item_id | purchase_order_id, part_id | (purchase_order_id, part_id) unique | 2 |
| Invoice | invoice_id | job_id, issued_by | invoice_number unique, up to 16 characters (BR15); one bill per job; never updated or deleted (BR16) | 2 |
| InvoiceItem | invoice_item_id | invoice_id, part_id | a Part line names a part, other lines do not; never updated or deleted | 2 |
| Payment | payment_id | invoice_id, received_by | amount above 0; mode Cash, UPI or Card; never updated or deleted | 2 |
| Warranty | warranty_id | job_id | one per job; end date after start date | 3 |
| StatusAlert | status_alert_id | status_log_id | one per status change; channel SMS, WhatsApp or Email; message up to 160 characters (BR19) | 3 |

### 6.5.3 Physical design decisions

| Decision | Reason |
| --- | --- |
| Money is stored as whole paise in an INTEGER column (₹4,200.00 is 420000) and turned into a Python `Decimal` in rupees by the data access layer | SQLite has no exact decimal type, and a floating-point number cannot hold every paisa exactly, so GST totals could drift by a paisa (BR13) |
| GST rates are stored as hundredths of a per cent (18.00% is 1800) | The same reason |
| Dates are ISO 8601 text, checked with SQLite's own `date()` and `datetime()` functions | Dates sort correctly as text, and a bad date is refused by the database itself |
| Every connection turns foreign keys on (`PRAGMA foreign_keys = ON`); no foreign key cascades | Records are never deleted (NFR5). A customer is erased by clearing fields, which leaves every job, device and bill in place (BR18) |
| Triggers refuse any change to StatusLog, Invoice, InvoiceItem and Payment | The status history and issued bills are records (BR7, BR16; Central Goods and Services Tax Act 2017, section 36). The rule holds even if a later piece of code forgets it |
| Check constraints repeat the main validation rules | The services check every form first and give a clear message; the database refuses anything that gets past them (defence in depth) |
| Indexes on job status with promised date, technician, device, customer, and each foreign key used in a join | Job search must answer within 2 seconds with 10,000 jobs (NFR1); the board sorts by promised date (BR8) |
| A partial unique index allows one live quote per job | A revised quote replaces the old one, which becomes Replaced (data dictionary version 0.3) |

The schema loads without errors in SQLite and every check above was tried with a row that breaks it. The prototype's own `schema.sql` must hold exactly the Increment 1 tables of this file; the Week 7 review found that it does not yet (section 6.8, D1).

## 6.6 User interface

Ishu Raj, Week 7 (WBS 4.2). The wireframes start from the redrawn sketches of the Week 3 paper prototype (chapter 4, Appendix C, Figures 4.2, 4.4, 4.6, 4.8 and 4.10) and add the SRS v1.0 decisions. The receipt is new (finding P6).

| Figure | Screen | File | Review findings and rules shown |
| --- | --- | --- | --- |
| 6.7 | New job | `diagrams/06-wireframe-new-job.puml` | P1 returning customer and earlier devices; P2 quick dates; P3 required fields; P4 and BR9 unlock code notice; P5 condition prompts; BR4 date limit; BR6 technician |
| 6.8 | Job board and job page | `diagrams/06-wireframe-job-board.puml` | P7 sort, Late and Due today; P8 job page named by job, customer and device; P9 technician on the job page; P10 phone on the board; P11 technician filter (change log C7); BR7 note rule |
| 6.9 | Quote | `diagrams/06-wireframe-quote.puml` | P12 CGST, SGST and amount payable (BR13); P13 decision only after sending; P14 how the customer answered (BR14); P15 valid-until filled in (BR12); P16 "0, to order"; BR21 price change; revised quote |
| 6.10 | Parts stock | `diagrams/06-wireframe-parts-stock.puml` | P17 LOW mark and filter; P18 Free column; P19 quotes flagged by a price change (BR21); P20 Receive stock; HSN code (BR15) |
| 6.11 | Bill (tax invoice) | `diagrams/06-wireframe-bill.puml` | P21 rule 46 fields (BR15); P22 confirmation step (BR16); P23 warranty list with end date (BR20); P24 several payments |
| 6.12 | Job receipt (printed) | `diagrams/06-wireframe-receipt.puml` | P6 and BR10: shop details, promised date, diagnosis charge (BR17), privacy notice (BR18) |

![Figure 6.7: Wireframe: new job](../../diagrams/png/06-wireframe-new-job.png)

Figure 6.7: Wireframe: new job. After Find, a returning customer's name is filled in and their earlier devices can be picked (P1, BR1).

![Figure 6.8: Wireframe: job board and job page](../../diagrams/png/06-wireframe-job-board.png)

Figure 6.8: Wireframe: job board and job page. The board is sorted by promised date with late jobs marked; the job page offers only the statuses the state diagram allows next (Figure 6.6).

![Figure 6.9: Wireframe: quote](../../diagrams/png/06-wireframe-quote.png)

Figure 6.9: Wireframe: quote. GST is worked out per line and split into CGST and SGST (BR13), so the amount the customer approves is the amount billed.

![Figure 6.10: Wireframe: parts stock](../../diagrams/png/06-wireframe-parts-stock.png)

Figure 6.10: Wireframe: parts stock, shown to the owner. Only the owner changes prices (BR3).

![Figure 6.11: Wireframe: bill](../../diagrams/png/06-wireframe-bill.png)

Figure 6.11: Wireframe: bill. The bill is a tax invoice under rule 46 (BR15) and is issued only after a confirmation step (BR16).

![Figure 6.12: Wireframe: job receipt](../../diagrams/png/06-wireframe-receipt.png)

Figure 6.12: Wireframe: job receipt, printed in one narrow column for the 58 mm receipt printer (section 4.4.1). The printed bill uses the same layout, one item to a line with its code and tax underneath.

**Rules for every page**

- Required fields carry an asterisk, and errors are shown beside the field they belong to.
- Only the actions the user's role may take (BR3) and the statuses allowed next are shown.
- Pages fit a 360-pixel phone screen without sideways scrolling (NFR6); wide tables scroll inside their own box.
- Print views hide the menus.
- Words are the shop's own: job, quote, parts, bill (section 4.4.1).

**Review findings handled elsewhere.** P25 (the owner works the counter and the bench) is settled by BR3: the owner may use every use case, so the wireframes need no second login. P26 (status calls interrupt the bench) is met by simulated WhatsApp and SMS alerts (change log C7, Increment 3). Intake photos (P5) and a customer tracking link (P26) are Will not have this time (chapter 4, section 4.8.2).

## 6.7 Component and deployment diagrams

![Figure 6.13: Component diagram](../../diagrams/png/06-component-diagram.png)

Figure 6.13: Component diagram (`diagrams/06-component-diagram.puml`). Grey components belong to Increments 2 and 3.

Each component is one Python module of the `rsms` package, in the layer section 6.1 gives it. A route module calls only services, a service calls only data access and other services, and only the data access modules run SQL (NFR7). The `cli` module holds the commands run from the shop PC: create the database, load demonstration data and make a backup (NFR3).

![Figure 6.14: Deployment diagram](../../diagrams/png/06-deployment-diagram.png)

Figure 6.14: Deployment diagram (`diagrams/06-deployment-diagram.puml`).

RSMS runs on one PC in the shop, which can be the counter PC itself. Staff phones reach it over the shop's own Wi-Fi; nothing is reachable from the internet, and no customer data leaves the shop (NFR8). The database and the settings file sit in the application's `instance` folder, and the one-step backup copies both to a dated file on a USB drive (NFR3).

Flask's built-in server is meant for development only and "is not designed to be particularly efficient, stable, or secure" (Pallets, n.d.). The lab demonstration uses it, but a shop installation would run the same application under Waitress, a WSGI server written in Python that the Flask documentation uses as its example because it runs on both Windows and Linux (Pallets, n.d.). Waitress needs no change to the code.

## 6.8 Design review (M3)

WBS 4.4, Week 7. Reviewer: Dheeraj Rao (system designer), with Shravya Sinha for the database. Done on 13 December 2026, ahead of the baseline. The review checks that the models agree with each other and with SRS v1.0 before the design is frozen at M3 (risk R2).

**How names were checked.** `python tools/check_names.py` reads the data dictionary and compares it with the design schema, the ER diagram, the class diagram (keys aside, since associations show them) and every flow to or from a data store in the DFDs. Result: all 16 entities and 112 attributes match in all four models. Since Week 8 it also checks that the prototype's tables are the design's, word for word. To make sure the script catches mistakes, it was run once against a copy of the dictionary with one attribute misspelt and one entity left out of a data store; it reported both.

| No. | Item checked | Result | Action | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| D1 | Prototype schema against the design schema | The five Increment 1 tables differ: older checks, and `Customer.erased_at` is missing | Replace the prototype's `schema.sql` with the Increment 1 part of the design schema; add the name check to the test suite | Shravya Sinha | Done in Week 8 (WBS 5.1); `test_design.py` runs the name check |
| D2 | State diagram against `status_service` | The Received to Diagnosing trigger in the code still reads "Assigned to a technician" (change log C7 changed it) | Change the text in the code and the prototype README | Ishu Raj | Done in Week 8 |
| D3 | BR6 against the prototype | A technician can be chosen only at intake or when moving to Diagnosing; there is no assignment on the job page, and assignment is not refused at Testing or later | Add assignment to the job page (Figure 6.8) with the BR6 checks | Ishu Raj | Done in Week 8 |
| D4 | BR7 against the prototype | The note is never required, and a change made by someone else after the page was opened is not detected | Require the note for the two moves in BR7; send the latest status log number with the form and refuse the change if it has moved on | Ishu Raj | Done in Week 8 |
| D5 | Revised quotes | The data dictionary had no status for a quote that a revised quote replaces, although BR11 releases its reservations | `Quote.quote_status` gains Replaced (data dictionary version 0.3); `Quote.revise()` added to Figure 6.2 | Shravya Sinha | Done |
| D6 | QuoteItem lines | Two lines for the same part would reserve it twice | One line per part on a quote (unique key) | Shravya Sinha | Done |
| D7 | Warranty with no period | A row for "none" would have a zero-length period | No Warranty row when no warranty is given | Shravya Sinha | Done |
| D8 | Money in SQLite | No exact decimal type | Paise in INTEGER columns (section 6.5.3) | Shravya Sinha | Done |
| D9 | Every functional and non-functional requirement has a design element | All 23 have one; the design element column of the traceability matrix (section 4.10) is now filled in | | Aruhi Sharma | Done |
| D10 | Layering (NFR7) in the prototype | No route module imports data access; checked by reading the imports | Add an automatic test (ACN7.1) | Samriddhi Shaw | Done in Week 8 |
| D11 | Login and form tokens (FR1, NFR4) | The prototype has a "working as" name picker and no form tokens (change log C3 shortcut) | Build login with hashed passwords, roles, form tokens and a 12-hour session | Ishu Raj | Done in Week 8 |
| D12 | Receipt against BR10 | The prototype receipt lacks the shop's address and phone number, the diagnosis charge and the full privacy notice | Add a settings module and print every BR10 item (Figure 6.12) | Ishu Raj | Done in Week 8 |
| D13 | Condition notes on a returning customer's device (found in Week 8 while building finding P1, before the M3 sign-off) | `Device.condition_notes` would be overwritten at each intake of the same device, losing the record of earlier damage | Move `condition_notes` to `JobCard` (data dictionary version 0.3, Figures 5.6 and 6.2, schema) | Shravya Sinha | Done |

Findings D1 to D4 and D10 to D12 are gaps in the Increment 1 code, not in the design, so they do not stop the design freeze; they were the first tasks of Week 8 and are fixed, with tests (`prototype/README.md`). Finding D13 was a design fault, found and fixed in Week 8 before the team's M3 sign-off. Week 8 also found one fault in the design schema: a date check written as `promised_date = date(promised_date)` lets a value that is not a date through, because `date()` then returns NULL and a CHECK that gives NULL passes. The checks now read `promised_date IS date(promised_date)`; this is defect DEF-1 in chapter 8.

**M3 sign-off: design frozen.** To be completed by the team at the Week 7 meeting. After sign-off, a change to any model goes through the change log.

| Name | Role | Decision (approve, or approve with changes) | Date | Signature |
| --- | --- | --- | --- | --- |
| Parth Bagwe | Project lead | | | |
| Dheeraj Rao | System designer | | | |
| Shravya Sinha | Analysis and data modeller | | | |
| Ishu Raj | UI designer and developer | | | |
| Aruhi Sharma | Requirements analyst | | | |
| Samriddhi Shaw | Tester | | | |
