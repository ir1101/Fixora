# 5. Analysis models

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Shravya Sinha (data modeller), with Aruhi Sharma for 5.4 and 5.5 | Dheeraj Rao | 3.1, 3.2, 3.3 | Weeks 5 to 6 | Sections 5.1 to 5.3, 5.6 and 5.7 done in Week 5 and sections 5.4 and 5.5 in Week 6 (13 December 2026, ahead of the baseline), in line with SRS v1.0. The function point count (5.8) follows in Week 8 |

The analysis models describe what RSMS does with its data, before the design (chapter 6) decides how. They cover the whole system, all three increments, because the Incremental model designs everything before Increment 1 is finished. Every name in this chapter comes from `docs/data-dictionary.md` (version 0.2), and every process traces to the use cases and business rules in chapter 4.

The DFDs use the Yourdon and DeMarco symbols as PlantUML draws them: a rectangle is an external entity, an ellipse is a numbered process and a cylinder is a data store. Flows are named by the data they carry, using entity names where a whole record moves (Whitten and Bentley, 2007).

## 5.1 Context diagram (DFD level 0)

![Figure 5.1: Context diagram](../../diagrams/png/05-context-diagram.png)

Figure 5.1: Context diagram (`diagrams/05-context-diagram.puml`).

RSMS is one process. It has six external entities: the customer, front desk, technician, owner, parts supplier and notification service. Staff log in before they use RSMS, but login controls who may use each process rather than carrying repair data, so it is not drawn; the shop's settings (data dictionary, Configuration settings) are left out for the same reason.

| External entity | Data in | Data out | Requirements |
| --- | --- | --- | --- |
| Customer | Device details, fault, quote decision, payment | Receipt, quote, bill | FR2, FR3, FR7, FR11 |
| Front desk | Customer and device details, job details, technician assignment, payment details | Receipt, job list, bill | FR2 to FR6, FR11 |
| Technician | Diagnosis, quote items, status updates, test results | Assigned jobs, part availability | FR4, FR7, FR9 |
| Owner | Parts, prices, reorder levels, suppliers | Owner reports, reorder list | FR8, FR10, FR14, FR15 |
| Parts supplier | Delivery details | Reorder list | FR10 |
| Notification service | Alert result | Status alert | FR13 |

The customer rarely types anything: the front desk enters what the customer says. The diagram still shows the customer's data flowing in, because the customer is where it comes from.

## 5.2 DFD level 1

![Figure 5.2: DFD level 1](../../diagrams/png/05-dfd-level-1.png)

Figure 5.2: DFD level 1 (`diagrams/05-dfd-level-1.puml`). To keep the lines short, an external entity is drawn next to each process that uses it, so the customer, front desk, technician, notification service and owner appear more than once. Each data store appears once.

| No. | Process | What it does | Use cases | Rules |
| --- | --- | --- | --- | --- |
| 1.0 | Register job | Finds or registers the customer and device, checks a warranty return against the original job, creates the job card with its first status log entry, assigns a technician if one is chosen, and prints the receipt | UC2 to UC5, UC13 | BR1, BR2, BR4 to BR6, BR9, BR10 |
| 2.0 | Diagnose and quote | Records the diagnosis, prices the parts, prepares and sends the quote, reserves and releases parts, records the customer's decision and sends the alerts for Quote sent, Awaiting parts and Returned unrepaired | UC6, UC8, UC9, UC14 | BR6, BR7, BR11 to BR14, BR19 |
| 3.0 | Manage parts | Keeps parts, prices, reorder levels and suppliers; records deliveries and reserves them for waiting jobs; produces reorder lists by supplier; flags sent quotes when a price changes | UC10, UC11 | BR3, BR11, BR21 |
| 4.0 | Repair and test | Moves the job through In repair and Testing, takes used parts out of stock, and sends the Ready for pickup alert | UC6, UC14 | BR7, BR11, BR19 |
| 5.0 | Bill and deliver | Issues the tax invoice from the approved quote or for the diagnosis charge, records payments and the warranty, and closes the job | UC12, UC6 | BR13, BR15 to BR17, BR20 |
| 6.0 | Report | Works out turnaround time, revenue, technician workload and slow-moving stock for a date range | UC15 | BR3, BR22 |

| Data store | Holds | Written by | Read by |
| --- | --- | --- | --- |
| D1 Customers | Customer, Device | 1.0 | 1.0 |
| D2 Jobs | JobCard, StatusLog, Quote, QuoteItem, Warranty, StatusAlert | 1.0, 2.0, 3.0, 4.0, 5.0 | 1.0 to 6.0 |
| D3 Parts | Part, PurchaseOrder, PurchaseOrderItem | 2.0, 3.0, 4.0 | 2.0, 3.0, 6.0 |
| D4 Suppliers | Supplier | 3.0 | 3.0 |
| D5 Invoices | Invoice, InvoiceItem, Payment | 5.0 | 6.0 |

Staff records are not a data store in the DFDs. Every process records who acted (for example `StatusLog.changed_by`), but the staff list itself is only read by the login, which controls access rather than transforming repair data. Erasing old customer records (BR18) is a housekeeping task run by the owner, also outside the six processes; it changes D1 Customers only.

**Balancing with the context diagram.** Every flow between RSMS and an external entity in Figure 5.1 appears in Figure 5.2 between that entity and one or more processes, and no other external flow appears.

| Context flow | Level 1 process |
| --- | --- |
| Customer: device details, fault / receipt | 1.0 |
| Customer: quote decision / quote | 2.0 |
| Customer: payment / bill | 5.0 |
| Front desk: customer and device details, job details, technician assignment / receipt, job list | 1.0 |
| Front desk: payment details / bill | 5.0 |
| Technician: diagnosis, quote items / assigned jobs, part availability | 2.0 |
| Technician: status updates, test results | 4.0 |
| Owner: parts, prices, reorder levels, suppliers / reorder list | 3.0 |
| Owner: owner reports | 6.0 |
| Parts supplier: delivery details / reorder list | 3.0 |
| Notification service: alert result / status alert | 2.0, 4.0 |

## 5.3 DFD level 2: diagnose and quote

![Figure 5.3: DFD level 2 for 2.0 Diagnose and quote](../../diagrams/png/05-dfd-level-2-diagnose-and-quote.png)

Figure 5.3: DFD level 2 for process 2.0 (`diagrams/05-dfd-level-2-diagnose-and-quote.puml`). The technician and the D2 Jobs store are drawn next to each sub-process that uses them.

Process 2.0 is broken down because it holds most of the business rules of Increment 2: prices, GST, reservations and the customer's decision.

| No. | Sub-process | What it does | Rules |
| --- | --- | --- | --- |
| 2.1 | Record diagnosis | Lists the technician's assigned jobs; when the technician starts work, moves the job from Received to Diagnosing (only with an assigned technician), or to Returned unrepaired if the device cannot be repaired | BR6, BR7 |
| 2.2 | Price parts | Looks up each part the technician needs and shows its current price and free stock (stock less reserved) | BR11 |
| 2.3 | Prepare and send quote | Builds the quote from the priced parts and the labour charge, works out CGST, SGST and the amount to pay, sets the valid-until date, and on sending moves the job to Quote sent | BR12, BR13 |
| 2.4 | Reserve and release parts | Reserves each sent line that has enough free stock and marks the rest "to order"; releases the reservations of a rejected or replaced quote | BR11 |
| 2.5 | Record quote decision | Records Approved or Rejected with the time and how the customer answered, and moves the job to In repair, Awaiting parts or Returned unrepaired | BR12, BR14 |
| 2.6 | Send status alert | For a move to Quote sent, Awaiting parts or Returned unrepaired, passes the alert to the notification service and records whether it was sent | BR19 |

**Balancing with process 2.0.** The level 2 diagram has the same external flows as process 2.0 in level 1.

| Level 1 flow of 2.0 | Level 2 sub-processes |
| --- | --- |
| In from D2: JobCard, Quote | 2.1 (JobCard), 2.5 (Quote) |
| In from the technician: diagnosis, parts needed, quote items | 2.1 (diagnosis), 2.2 (parts needed), 2.3 (quote items, labour charge) |
| Out to the technician: assigned jobs, part availability | 2.1, 2.2 |
| In from D3: part price, free stock | 2.2 |
| Out to D3: reservation, release | 2.4 |
| Out to D2: Quote, QuoteItem, StatusLog, StatusAlert | 2.1 and 2.5 (StatusLog), 2.3 (Quote, QuoteItem, StatusLog), 2.4 (QuoteItem.is_reserved), 2.5 (Quote decision), 2.6 (StatusAlert) |
| Customer: quote out, quote decision in | 2.3, 2.5 |
| Notification service: status alert out, alert result in | 2.6 |

## 5.4 Use case diagram

![Figure 5.4: Use case diagram](../../diagrams/png/05-use-case.png)

Figure 5.4: Use case diagram (`diagrams/05-use-case.puml`).

Six actors and 15 use cases, with include and extend links. Create job card includes register customer and device and print receipt; record warranty return extends create job card, and send status alert extends update job status. The owner specialises both front desk and technician, because in a small shop the owner covers the counter and the bench (chapter 4, section 4.2.2, BR3). Each use case is described in chapter 4, section 4.5. The decisions in SRS v1.0 changed no use case, so the diagram drawn in Week 3 stands; the technician filter (change log C7) widens UC7 without adding a use case.

## 5.5 Activity diagram

![Figure 5.5: Activity diagram](../../diagrams/png/05-activity-repair-job.png)

Figure 5.5: Activity diagram with swimlanes (`diagrams/05-activity-repair-job.puml`), Aruhi Sharma, WBS 3.3.

The activity diagram follows one repair job from the customer's arrival to collection, across four swimlanes: customer, front desk, technician and owner. It joins the use cases into one flow and shows where the business rules act:

- Intake looks the phone number up first, so a returning customer's earlier devices are offered (BR1, finding P1).
- Diagnosis cannot start until a technician is assigned (BR6).
- Sending the quote reserves parts; a part without free stock sends the job to Awaiting parts once approved, and the owner reorders it (BR11, UC11).
- Repair and test form a loop; parts leave stock when the job enters Testing (BR11), and a failed test needs a note (BR7).
- The bill is a tax invoice filled in from the approved quote, paid in one or more payments (BR15, BR16).
- A device returned unrepaired may be billed for diagnosis, or the charge waived, before it closes (BR17).
- The alerts of BR19 go out at Quote sent, Awaiting parts, Ready for pickup and Returned unrepaired.

## 5.6 ER diagram

![Figure 5.6: ER diagram](../../diagrams/png/05-er-diagram.png)

Figure 5.6: ER diagram (`diagrams/05-er-diagram.puml`), in crow's foot notation.

The model has 16 entities: the 13 in the plan and three added in Week 5 (change log C8). The relationships and their cardinalities are listed in the data dictionary; the main ones are:

- A customer owns one or more devices, and a device has many job cards over time. A job card has one status log entry for its creation and one for every status change.
- A job card can have several quotes, because a revised quote replaces the old one; each quote has one or more part lines (QuoteItem).
- A job card has at most one bill (Invoice), with one or more lines (InvoiceItem) and one or more payments, and at most one warranty.
- A warranty return is a job card that points to its original job card (a recursive relationship).
- A supplier supplies many parts and receives many reorder lists (PurchaseOrder), each with one or more part lines (PurchaseOrderItem).
- Each status change can cause at most one status alert (StatusAlert).
- Staff appear in several roles: who received a job, which technician it is assigned to, who changed its status, who prepared a quote, issued a bill, took a payment or produced a reorder list.

**Entities added in Week 5 (change log C8).**

| Entity | Why it is needed |
| --- | --- |
| InvoiceItem | Rule 46 needs each line's description, HSN or SAC code, quantity and taxable value (BR15). A bill for a diagnosis charge has no quote to take lines from (BR17), and an issued bill must stay as printed even if a part's details change later (BR16) |
| PurchaseOrderItem | One reorder list holds many parts. Without a line entity the parts would be a repeating group inside PurchaseOrder, which breaks first normal form. This settles the question the data dictionary left open in version 0.1 |
| StatusAlert | UC14 records each alert as sent or failed, and a failure is shown on the job page (BR19, AC13.2). The alert keeps no phone number or email, so erasing a customer leaves no copy (BR18) |

**Derived values are not stored.** Version 0.1 stored quote and bill totals and GST amounts. Each followed from other attributes in the same table, which breaks third normal form, and a stored total can disagree with its lines. Version 0.2 removes them; the service layer works them out with one rule (BR13), so the quote and the bill always agree. The normalisation steps are in chapter 6, section 6.5.

## 5.7 Data dictionary

The full data dictionary is in `docs/data-dictionary.md`: naming conventions, all 16 entities with every attribute, type, key and mandatory or optional flag, the relationships, the domain values, the shop's configuration settings and the DFD data stores. Copy it into this section when merging into the template.

Version 0.2 (Week 5) brought it in line with SRS v1.0. The changes and their reasons are listed at the top of the data dictionary. Dheeraj Rao reviews it against the class diagram and the database schema in the Week 7 design review (risk R2).

## 5.8 Function point count

Shravya Sinha with Parth Bagwe (WBS 1.2, Week 8). The result feeds chapter 7.

| Function type | Count | Complexity | Weight | Total |
| --- | --- | --- | --- | --- |
| External inputs | | | | |
| External outputs | | | | |
| External inquiries | | | | |
| Internal logical files | | | | |
| External interface files | | | | |
