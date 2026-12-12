# 5. Analysis models

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Shravya Sinha (data modeller), with Aruhi Sharma for 5.4 and 5.5 | Dheeraj Rao | 3.1, 3.2, 3.3 | Weeks 5 to 6 | Starter |

Every name in this chapter comes from `docs/data-dictionary.md`.

## 5.1 Context diagram (DFD level 0)

Figure 5.1: `diagrams/05-context-diagram.puml`.

RSMS is one process. The external entities are customer, front desk, technician, owner, parts supplier and notification service. Staff accounts and login (FR1) sit outside the six level 1 processes, so the context diagram shows no staff flow; every other flow balances with level 1.

## 5.2 DFD level 1

Figure 5.2: `diagrams/05-dfd-level-1.puml`.

| No. | Process |
| --- | --- |
| 1 | Register job |
| 2 | Diagnose and quote |
| 3 | Manage parts |
| 4 | Repair and test |
| 5 | Bill and deliver |
| 6 | Report |

| Data store | Holds |
| --- | --- |
| D1 Customers | Customer, Device |
| D2 Jobs | JobCard, StatusLog, Quote, QuoteItem, Warranty |
| D3 Parts | Part, PurchaseOrder |
| D4 Suppliers | Supplier |
| D5 Invoices | Invoice, Payment |

## 5.3 DFD level 2: diagnose and quote

Figure 5.3: `diagrams/05-dfd-level-2-diagnose-and-quote.puml`.

Its flows balance with process 2.0 in level 1: JobCard in from D2, diagnosis, quote items and the quote decision in, and assigned jobs, part availability, the quote and the status alert out.

To do: describe each sub-process.

## 5.4 Use case diagram

Figure 5.4: `diagrams/05-use-case.puml`. Six actors and 15 use cases, with include and extend links. Create job card includes register customer and device and print receipt. The owner specialises both front desk and technician, because in a small shop the owner covers the counter and the bench (chapter 4, section 4.2.2). Each use case is described in chapter 4, section 4.5.

## 5.5 Activity diagram

Figure 5.5: `diagrams/05-activity-repair-job.puml`. Swimlanes for front desk, technician, owner and customer.

## 5.6 ER diagram

Figure 5.6: `diagrams/05-er-diagram.puml`.

Entities: Customer, Device, JobCard, Staff, Quote, QuoteItem, Part, Supplier, PurchaseOrder, Invoice, Payment, Warranty, StatusLog. Relationships and cardinalities are listed in the data dictionary.

## 5.7 Data dictionary

The full data dictionary is in `docs/data-dictionary.md`. Copy it into this section when merging into the template.

## 5.8 Function point count

Shravya Sinha with Parth Bagwe (WBS 1.2, Week 8). The result feeds chapter 7.

| Function type | Count | Complexity | Weight | Total |
| --- | --- | --- | --- | --- |
| External inputs | | | | |
| External outputs | | | | |
| External inquiries | | | | |
| Internal logical files | | | | |
| External interface files | | | | |
