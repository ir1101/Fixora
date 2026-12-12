# 1. Introduction

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead) | Ishu Raj | 1.1 | Week 1 draft, Week 12 final | Starter |

## 1.1 Background

Small phone and laptop repair shops track jobs on paper slips, WhatsApp messages and memory.

## 1.2 Problem statement

Devices get misplaced, customers phone repeatedly for updates and technicians wait for parts nobody ordered. Quotes also go stale when supplier prices rise, as they did during the chip shortage.

The Repair Shop Management System (RSMS), product name Fixora, replaces paper job slips with one web system that tracks every device from intake to delivery.

## 1.3 Objectives

1. Give every device a unique job number and a receipt at intake.
2. Track each job through defined stages that every staff member can see.
3. Build quotes from current part prices and record the customer's approval before work starts.
4. Keep spare-parts stock, reserve parts for each job and list reorders when stock runs low.
5. Produce bills, warranty records and weekly owner reports on turnaround time, revenue and slow-moving stock.

## 1.4 Scope

| In scope | Out of scope |
| --- | --- |
| One shop with up to 5 staff | More than one branch |
| Customers and devices | Online payments |
| Job cards and status tracking | GST filing and accounting |
| Quotes | Links to supplier systems |
| Parts stock and supplier reorder lists | A native mobile app (the web system works in a phone browser) |
| Billing with GST | |
| Warranty | |
| Simulated SMS, WhatsApp or email alerts (change log C7) | |
| Owner reports | |

## 1.5 Users and external parties

| Actor | Role in the system |
| --- | --- |
| Customer | Drops off the device, approves or rejects the quote, collects and pays |
| Front desk | Creates job cards, prints receipts, updates customers, takes payment |
| Technician | Diagnoses faults, lists parts needed, repairs, tests and updates job status |
| Owner (admin) | Manages users, prices and suppliers, and views reports |
| Parts supplier (external) | Receives reorder lists outside the system and delivers parts |
| Notification service (external) | Sends status messages; simulated in the prototype |

## 1.6 Structure of this document

| Chapter | Content |
| --- | --- |
| 2 | Project plan: life cycle model, size, budget, duration, schedule and roles |
| 3 | Feasibility study |
| 4 | Software requirements specification |
| 5 | Analysis models: DFDs, ER diagram and data dictionary |
| 6 | Design: architecture, UML diagrams, database and user interface |
| 7 | Estimation and risk management |
| 8 | Testing: plan, test cases and results |
| 9 | Quality, maintenance and configuration management |
| 10 | Conclusion, future scope and references |

## To do

- [ ] Add findings from the Week 2 secondary research (chapter 3, Appendix A) to the background.
- [ ] Final check against the template headings in Week 12.
