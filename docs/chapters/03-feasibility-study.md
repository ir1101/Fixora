# 3. Feasibility study

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Aruhi Sharma (requirements analyst), with Samriddhi Shaw | (to agree) | 2.1 | Week 2 | Draft: desk study done; shop visit findings to add |

This chapter decides whether RSMS is worth building and whether it can be built within the project's limits. It assesses five kinds of feasibility: technical, economic, operational, schedule and legal (Sommerville, 2016; Pressman and Maxim, 2020).

The desk study is complete. The interviews and observation at two repair shops take place in Week 2 (14 to 20 December 2026). Their results complete the operational assessment and confirm or change the other ratings. Until then, every finding that depends on the shops is marked Pending.

## 3.1 Method

| Step | What is done | Output |
| --- | --- | --- |
| Desk study | Review the project plan and estimates, current prices for hardware, bulk SMS and existing repair shop software, and the law on personal data | Technical, economic, schedule and legal assessments |
| Prototype check | Run the Timebox 1 prototype and its automated tests | Technical evidence |
| Interviews | Interview the owner (about 30 minutes) and one staff member (about 15 minutes) at each of two local repair shops | Interview notes (Appendix A) |
| Observation | Watch 30 to 60 minutes of normal work at each shop's counter, including at least two device intakes if possible | Observation records (Appendix A) |
| Analysis | Compare the two shops, rate each type of feasibility and list changes to the requirements | This chapter; input to the SRS |

The instruments are in `docs/feasibility/`:

- `interview-guide.md`: the visit checklist, consent script, owner and staff questions, and the observation checklist
- `interview-notes.md`: the template for the notes from each visit, which becomes Appendix A

Every assessment uses the same rating scale.

| Rating | Meaning |
| --- | --- |
| Feasible | Can be done within the project's limits with no special condition |
| Feasible with conditions | Can be done if the named conditions are met |
| Not feasible | Cannot be done within the limits, so the scope must change |

Each finding also shows its evidence: Desk study (documents and published prices), Prototype (shown by the working build) or Shop visit (confirmed at the shops). Pending means the finding waits for the visits.

## 3.2 The current system

The project brief describes how small repair shops work today. The steps below are an assumption drawn from that brief, and the visits must confirm or correct them.

1. The customer brings a device to the counter.
2. A staff member writes the customer's details, the device and the fault on a paper slip.
3. The device waits on a shelf or in a drawer with its slip.
4. A technician finds the fault and the shop tells the customer the price by phone or WhatsApp.
5. Parts are ordered from suppliers by phone when a job needs them.
6. Customers phone or visit to ask whether the device is ready.
7. The customer pays on collection.

The problems in the brief are grouped below with the PIECES framework (Whitten and Bentley, 2007).

| PIECES category | Problem described in the brief | RSMS response | Evidence |
| --- | --- | --- | --- |
| Performance | Customers phone repeatedly for updates, which interrupts work | Statuses visible to all staff (FR4), search by phone number (FR6), simulated alerts (FR13) | Pending |
| Information | Nobody can see at a glance where a device is or what stage its repair has reached | Job card with a unique job number and status history (FR3, FR4) | Pending |
| Economics | Quotes go stale when supplier prices rise, and money is tied up in slow-moving parts | Quotes from current prices (FR7), price-change flags (FR14), slow-moving stock report (FR15) | Pending |
| Control | Devices get misplaced, and there is no record of who changed what | Receipt at intake (FR3); every status change logged with who and when (FR4, NFR5) | Pending |
| Efficiency | Technicians wait for parts that nobody ordered | Part reservation and a reorder list grouped by supplier (FR9, FR10) | Pending |
| Service | Customers have no clear promised date and must chase the shop for news | Promised date on the receipt (FR3); status alerts (FR13) | Pending |

## 3.3 Technical feasibility

Question: can RSMS be built and run with the technology and skills available?

| Question | Finding | Evidence |
| --- | --- | --- |
| Is suitable technology available? | Yes. RSMS is a three-layer web application (browser client, application server, database) built with Python, Flask and SQLite, all free | Desk study |
| Does the team have the skills? | Yes. The team already knows Python, which keeps risk R6 low (change log C2) | Desk study |
| Can the core be built? | Yes. The three Timebox 1 flows (create a job card, update its status, search jobs) already run, and all 140 automated tests passed on 10 December 2026 | Prototype |
| Can staff use it on a phone? | Yes. It is a web application, so a phone on the shop Wi-Fi opens it in a browser and no native app is needed (NFR6) | Prototype |
| Can SQLite hold the data? | Yes. NFR1 sets 10,000 stored jobs. One shop with up to 5 staff makes very little traffic, and SQLite's own guidance says it suits most low to medium traffic websites (SQLite, n.d.) | Desk study |
| Does the shop have the hardware? | To check at the shops: a PC or laptop to act as the server, a printer for receipts, Wi-Fi and staff phones | Pending |
| Is internet access needed? | Not for the core, which runs on the shop network. Real SMS or email alerts would need it, but they are simulated in the prototype (FR13) | Desk study |

### 3.3.1 What a shop needs

| Item | Need | Estimated cost (₹) | Note |
| --- | --- | --- | --- |
| Server | Any PC or laptop that runs Python 3.10 or later and stays on during shop hours | 0 if the shop has one | A lab PC or a member's laptop for the prototype |
| Receipt printer | A 58 mm thermal receipt printer, or an A4 printer the shop already has | About 1,700 to 3,500 one-off, only if needed | Online listings, December 2026 (IndiaMART, 2026; Ubuy India, 2026) |
| Network | A Wi-Fi router so that staff phones reach the server | 0 if the shop has one | |
| Staff devices | Phones or a PC with a current browser | 0 | Staff's own phones, to confirm at the shops |
| Backup | A USB drive or cloud folder for the daily backup (NFR3) | Small | The database is one file, so it is easy to copy |
| Software | Python, Flask, SQLite and a browser | 0 | Free and open source |

### 3.3.2 Technical risks

| Risk | Response |
| --- | --- |
| The shop PC fails or is switched off | Daily backup (NFR3); the database file copies easily to a USB drive |
| R6: the stack is new to some members | Python, Flask and SQLite are already known; the prototype stays at three flows |
| Power cuts | SQLite writes each change as a single transaction, so a cut loses at most the change in progress; check at the shops whether a UPS or inverter is in use |
| Bulk SMS needs registration on a telecom operator's DLT platform | Alerts stay simulated in the prototype (FR13); a real deployment would register first (Fast2SMS, 2026) |

**Rating: Feasible.** Condition for real use in a shop: confirm its PC, printer and Wi-Fi at the visits.

## 3.4 Economic feasibility

Question: are the benefits worth the cost, both for the project and for a shop?

### 3.4.1 Development cost

| Item | Value |
| --- | --- |
| Commercial cost of the full system | ₹10,74,150 (about ₹10.7 lakh), see chapter 7 |
| Cash cost of the student project | ₹0, apart from travel for the two shop visits |
| Team effort | 432 hours (2.84 person-months), worth ₹1.76 lakh at the same rate |

### 3.4.2 Running cost for a shop

If a shop used RSMS, its cash costs would be small.

| Item | Cost | Basis |
| --- | --- | --- |
| Hardware | ₹0 to about ₹3,500 one-off | A receipt printer only if the shop has none |
| Hosting | ₹0 | Runs on the shop's own PC |
| SMS alerts (Timebox 3) | About ₹0.10 to ₹0.30 per SMS, plus 18% GST | Published DLT bulk SMS rates (Fast2SMS, 2026; Message Central, 2026) |
| Support and maintenance | Not costed | Would need a support arrangement; see chapter 9 |

Worked example, with assumed figures to replace after the visits: at 10 new jobs a day, 26 working days a month and 3 alerts per job, a shop sends about 780 SMS a month. That costs about ₹78 to ₹234 a month before GST.

### 3.4.3 Build or buy

Low-cost repair shop software already exists, so a shop could buy a package instead of having one built.

| Option | Cost to one shop | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Keep paper (current system) | Paper slips only | No change and no training | The problems in the PIECES table remain |
| Low-cost Indian package, for example Weefix | ₹2,499 a year (Weefix, 2026) | Cheap; job sheets, technician assignment and parts | Fixed features; data held by the vendor; fit to the shop unknown |
| International package, for example RepairDesk | US$79 to US$99 per store per month for the entry plan (RepairDesk, 2026) | Mature, with many features | Costly for a small shop; priced in US dollars |
| Custom RSMS at commercial rates | About ₹10.7 lakh to build | Fits the shop's own way of working | Far more than one small shop could pay |
| RSMS as a student project | ₹0 cash | Fits the shop; shows the full life cycle | Only three flows are built; no long-term support |

On cost alone, a custom build at commercial rates does not pay for one shop. ₹10.7 lakh would pay for the low-cost package for more than 400 years. A custom system makes economic sense only if its cost is spread over many shops or, as in this project, it is built at no cash cost. This supports the plan's decision to build a prototype and design the rest on paper.

The comparison also shows what RSMS must do better than a package to be worth using: fit the way the shop works. Candidate strengths are GST bills, flags on open quotes when a part price rises, parts reserved per job and data kept in the shop. The visits should check which of these the shops value.

### 3.4.4 Expected benefits

| Benefit | Type | How to measure | Shop figures |
| --- | --- | --- | --- |
| Fewer calls asking for updates | Tangible | Update calls a day × minutes per call | Pending |
| Fewer misplaced devices | Tangible | Devices misplaced or mixed up a month | Pending |
| Fewer stale quotes | Tangible | Quotes a month changed after a price rise | Pending |
| Less money tied up in slow-moving parts | Tangible | Value of parts unused for 90 days or more | Pending |
| Faster intake | Tangible | Minutes per intake on paper, against the NFR2 target of under 3 minutes | Pending |
| More trust from customers | Intangible | Owner's view of receipts and promised dates | Pending |
| The owner sees the business at a glance | Intangible | Owner's view of the weekly reports (FR15) | Pending |

The visits collect the figures for two simple calculations:

- Staff hours saved a month = update calls a day × minutes per call × working days a month ÷ 60
- Payback period in months = one-off cost ÷ value of the benefits a month

**Rating: Feasible for the project**, which spends no cash. **Feasible with conditions for a shop**: running costs are low, but the benefits must be confirmed at the shops, and RSMS must offer something that a low-cost package does not.

## 3.5 Operational feasibility

Question: will shop staff use RSMS, and does it fit the way the shop works?

| Factor | What RSMS needs | What to check at the shops | Shop A | Shop B |
| --- | --- | --- | --- | --- |
| Intake at the counter | Front desk creates a job card in under 3 minutes after 15 minutes of training (NFR2) | Time taken by today's paper intake | | |
| Staff skills and language | Staff can use a short web form in English | Comfort with phones and forms; preferred language on screen | | |
| Equipment at the counter | A PC or phone at the counter during intake | Where intake happens and what equipment is there | | |
| Job stages | Statuses that match how the shop thinks about a job (FR4) | The stages a job goes through, and who knows its status | | |
| Parts and suppliers | Reorder lists grouped by supplier (FR10) | How parts are ordered, and from how many suppliers | | |
| Billing | Bills with GST and the payment mode (FR11) | Whether the shop is GST registered; payment modes used | | |
| Daily backup | Someone runs the backup every day (NFR3) | Who closes the shop, and whether they can copy a file to a USB drive | | |
| Owner's time | 30 minutes a week from Week 5 for prototype reviews (risk R5) | Whether the owner agrees, and which day suits | | |
| Attitude to change | Staff see a gain, not extra work | Past use of software or apps in the shop; worries | | |

Known so far, from the prototype:

- Staff pick their name from a "working as" list, so nobody types a password at a busy counter (change log C3).
- Search accepts part of a phone number, so staff can find a job while the customer is still speaking.
- Only valid next statuses are offered, so staff cannot skip a stage by mistake.

**Rating: Pending.** Provisionally feasible with conditions, if the visits show that staff will use a screen at intake and the owner can give 30 minutes a week.

## 3.6 Schedule feasibility

| Item | Value |
| --- | --- |
| Effort for the full system | 15.75 person-months (Basic COCOMO, chapter 7) |
| Effort available | 2.84 person-months (18%) |
| Timebox 1 alone | 6.3 person-months, still more than twice the capacity |
| Prototype progress | The three core flows were built in Week 1 (change log C3), ahead of the planned Week 5 start |
| Decision | Design all three timeboxes; build only the three Timebox 1 flows; build Timebox 2 only if the team is ahead |

Fixed timeboxes protect the dates: if work runs late, scope is cut, never the deadline. Week 11 is kept light as a buffer. The main schedule risk is the shop owner missing the weekly reviews from Week 5 (risk R5), so the visits should book those slots.

**Rating: Not feasible for the full system in 12 weeks. Feasible for the reduced scope** already in the plan.

## 3.7 Legal feasibility

| Area | What applies | RSMS response | Rating |
| --- | --- | --- | --- |
| Personal data | The Digital Personal Data Protection Act 2023 (Government of India, 2023). Its Rules were notified on 13 November 2025, and most duties of a data fiduciary, such as notice, security safeguards, breach reporting and retention, apply 18 months later, from about May 2027 (MeitY, 2025) | Store only the name, phone number and an optional email (NFR8); print a short privacy notice on the receipt; role-based access and hashed passwords (NFR4); a retention period for old customer records, to set in the SRS | Feasible with conditions |
| Device passcodes and contents | Customers' devices hold personal data, and a shop may need the unlock code to test a phone | Ask at the shops how passcodes are handled today; the prototype stores none; the SRS decides | Feasible with conditions |
| Bills with GST | A GST tax invoice must show set details, such as the supplier's GSTIN, a serial invoice number and the tax charged (Government of India, 2017, rule 46) | Check the invoice fields against rule 46 in the SRS (FR11); GST filing stays out of scope | Feasible with conditions |
| Software licences | Python (PSF licence), Flask (BSD licence) and SQLite (public domain) allow free use, including commercial use | No licence cost or conflict | Feasible |
| Bulk SMS | Senders must register on a telecom operator's DLT platform | Alerts are simulated in the prototype (FR13) | Feasible |

**Rating: Feasible with conditions:** minimum personal data, a privacy notice, a retention period and correct GST invoice fields.

## 3.8 Summary of ratings

| Feasibility type | Rating | Main condition | Evidence |
| --- | --- | --- | --- |
| Technical | Feasible | Confirm the shop's PC, printer and Wi-Fi | Desk study and prototype; hardware pending |
| Economic | Feasible for the project; feasible with conditions for a shop | Benefits confirmed at the shops; RSMS fits the shop better than a package | Desk study; benefits pending |
| Operational | Pending; provisionally feasible with conditions | Staff use a screen at intake; the owner gives 30 minutes a week | Pending |
| Schedule | Feasible for the reduced scope only | The prototype stays at three flows; Timebox 2 only if ahead | Desk study and prototype |
| Legal | Feasible with conditions | Minimum personal data, privacy notice, retention period, GST invoice fields | Desk study |

## 3.9 Shop visit plan

| Item | Plan |
| --- | --- |
| When | Week 2, 14 to 20 December 2026 |
| Where | Two local phone and laptop repair shops, called Shop A and Shop B in every document |
| Who is interviewed | At each shop, the owner (about 30 minutes) and one front desk or technician staff member (about 15 minutes) |
| Observation | 30 to 60 minutes at the counter, covering at least two device intakes if possible |
| Consent | The consent script is read before starting; written notes only, with no audio recording unless the person agrees |
| Privacy | No customer names, phone numbers or device details are written down or photographed |
| Write-up | Notes completed in `docs/feasibility/interview-notes.md` within 24 hours of each visit |

## 3.10 Interview findings

To complete after the visits, from Appendix A. Fill these cells only from what the shops said or what was observed.

| Topic | Shop A | Shop B | Effect on requirements |
| --- | --- | --- | --- |
| Staff, jobs a day and device mix | | | |
| How jobs are recorded today | | | |
| How customers get updates | | | |
| How quotes are given and approved | | | |
| How parts are ordered, and from whom | | | |
| How bills are made; GST registration; payment modes | | | |
| How warranty returns are handled | | | |
| How device passcodes are handled | | | |
| What goes wrong most often | | | |
| Equipment in the shop | | | |
| Owner's availability for weekly reviews | | | |

Any requirement outside FR1 to FR15 that the visits suggest goes to the change log for a team vote before the SRS is frozen (M2, Week 4).

## 3.11 Conclusion

Provisional, from the desk study:

- RSMS is technically feasible, and the working prototype already shows the core flows.
- As a student project it spends no cash. A custom build at commercial rates would not pay for one shop, because low-cost packages exist, so RSMS must earn its place by fitting the way the shop works.
- It is feasible in 12 weeks only at the reduced scope already in the plan.
- It is legally feasible if it keeps personal data to a minimum and prints correct GST bills.
- Operational feasibility depends on the shop visits.

Recommendation: proceed to the use cases and paper prototype (Week 3) and the SRS (Week 4). After the visits, finalise this conclusion, update the ratings and revise the requirements starter from the findings.

## Appendix A: Interview notes

The completed notes for Shop A and Shop B, from `docs/feasibility/interview-notes.md`, go here after the visits.
