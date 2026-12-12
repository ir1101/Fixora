# 3. Feasibility study

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Aruhi Sharma (requirements analyst), with Samriddhi Shaw | (to agree) | 2.1 | Week 2 | Draft for review: desk study and secondary research done |

This chapter decides whether RSMS is worth building and whether it can be built within the project's limits. It assesses five kinds of feasibility: technical, economic, operational, schedule and legal (Sommerville, 2016; Pressman and Maxim, 2020).

The project uses no field work: the team does not visit repair shops or work with a real shop owner (change log C4, C5). The evidence therefore comes from a desk study, the working prototype and secondary research: published studies of repair in India and a comparison of three existing repair shop software products. The research notes are in Appendix A. Where no source settles a question, the finding is marked as an assumption.

## 3.1 Method

| Step | What is done | Output |
| --- | --- | --- |
| Desk study | Review the project plan and estimates, current prices for hardware and bulk SMS, and the law on personal data | Technical, economic, schedule and legal assessments |
| Prototype check | Run the Increment 1 prototype and its automated tests | Technical evidence |
| Secondary research | Read published studies of repair in India and the feature and price pages of three repair shop products (RepairDesk, RepairShopr and PhoneMistri) | Research notes (Appendix A) |
| Analysis | Compare the products with FR1 to FR15, rate each type of feasibility and list candidate changes to the requirements | This chapter; input to the SRS |

The research notes are in `docs/feasibility/secondary-research.md`.

Every assessment uses the same rating scale.

| Rating | Meaning |
| --- | --- |
| Feasible | Can be done within the project's limits with no special condition |
| Feasible with conditions | Can be done if the named conditions are met |
| Not feasible | Cannot be done within the limits, so the scope must change |

Each finding also shows its evidence: Desk study (documents and published prices), Prototype (shown by the working build), Published source (a study or product page in Appendix A) or Assumption (no source settles it).

## 3.2 The current system

The project brief describes how small repair shops work today, and the published sources support it. Most repair shops in India are small, informal set-ups (Toxics Link, 2026; The News Minute, 2026). A typical independent shop keeps updates on a WhatsApp number and callbacks in a notebook, and updates customers mostly when they call (RepairDesk, 2026c; 2026d). The steps below are drawn from the brief; no shop was observed.

1. The customer brings a device to the counter.
2. A staff member writes the customer's details, the device and the fault on a paper slip.
3. The device waits on a shelf or in a drawer with its slip.
4. A technician finds the fault and the shop tells the customer the price by phone or WhatsApp.
5. Parts are ordered from suppliers by phone when a job needs them.
6. Customers phone or visit to ask whether the device is ready.
7. The customer pays on collection.

The problems are grouped below with the PIECES framework (Whitten and Bentley, 2007).

| PIECES category | Problem | RSMS response | Evidence |
| --- | --- | --- | --- |
| Performance | Customers phone repeatedly for updates, which interrupts work | Statuses visible to all staff (FR4), search by phone number (FR6), status alerts (FR13) | Published source (F5) |
| Information | Nobody can see at a glance where a device is or what stage its repair has reached | Job card with a unique job number and status history (FR3, FR4) | Assumption (project brief) |
| Economics | Spare parts are costly and prices are not standard, so quotes go stale and money is tied up in slow-moving parts | Quotes from current prices (FR7), price-change flags (FR14), slow-moving stock report (FR15) | Published source (F2) |
| Control | Devices get misplaced, and there is no record of who changed what | Receipt at intake (FR3); every status change logged with who and when (FR4, NFR5) | Assumption (project brief) |
| Efficiency | Updates, callbacks and job notes live in separate tools, and technicians wait for parts nobody ordered | One system for jobs, parts and messages; reorder list grouped by supplier (FR9, FR10) | Published source (F6) |
| Service | Customers make repeat visits, find repair costly and get no warranty | Promised date on the receipt (FR3), quotes approved before work (FR7), warranty records (FR12) | Published sources (F3, F4) |

## 3.3 Technical feasibility

Question: can RSMS be built and run with the technology and skills available?

| Question | Finding | Evidence |
| --- | --- | --- |
| Is suitable technology available? | Yes. RSMS is a three-layer web application (browser client, application server, database) built with Python, Flask and SQLite, all free | Desk study |
| Does the team have the skills? | Yes. The team already knows Python, which keeps risk R6 low (change log C2) | Desk study |
| Can the core be built? | Yes. The three Increment 1 flows (create a job card, update its status, search jobs) already run, and all 146 automated tests passed on 11 December 2026 | Prototype |
| Can staff use it on a phone? | Yes. It is a web application, so a phone on the shop Wi-Fi opens it in a browser and no native app is needed (NFR6) | Prototype |
| Can SQLite hold the data? | Yes. NFR1 sets 10,000 stored jobs. One shop with up to 5 staff makes very little traffic, and SQLite's own guidance says it suits most low to medium traffic websites (SQLite, n.d.) | Desk study |
| Is this kind of system proven? | Yes. Existing products already offer job tickets, statuses, parts stock and alerts for repair shops, including an Indian product built for phone repair shops (PhoneMistri, 2026) | Published source |
| Would a shop have the hardware? | A shop would need a PC or laptop to act as the server, a printer for receipts, Wi-Fi and staff phones. No shop was visited, so this is not confirmed | Assumption |
| Is internet access needed? | Not for the core, which runs on the shop network. Real SMS or email alerts would need it, but they are simulated in the prototype (FR13) | Desk study |

### 3.3.1 What a shop needs

| Item | Need | Estimated cost (₹) | Note |
| --- | --- | --- | --- |
| Server | Any PC or laptop that runs Python 3.10 or later and stays on during shop hours | 0 if the shop has one | A lab PC or a member's laptop for the prototype |
| Receipt printer | A 58 mm thermal receipt printer, or an A4 printer the shop already has | About 1,700 to 3,500 one-off, only if needed | Online listings, December 2026 (IndiaMART, 2026; Ubuy India, 2026) |
| Network | A Wi-Fi router so that staff phones reach the server | 0 if the shop has one | |
| Staff devices | Phones or a PC with a current browser | 0 | Staff's own phones |
| Backup | A USB drive or cloud folder for the daily backup (NFR3) | Small | The database is one file, so it is easy to copy |
| Software | Python, Flask, SQLite and a browser | 0 | Free and open source |

### 3.3.2 Technical risks

| Risk | Response |
| --- | --- |
| The shop PC fails or is switched off | Daily backup (NFR3); the database file copies easily to a USB drive |
| R6: the stack is new to some members | Python, Flask and SQLite are already known; the prototype stays at three flows |
| Power cuts | SQLite writes each change as a single transaction, so a cut loses at most the change in progress |
| Bulk SMS needs registration on a telecom operator's DLT platform | Alerts stay simulated in the prototype (FR13); a real deployment would register first (Fast2SMS, 2026) |

**Rating: Feasible.** Condition for real use in a shop: check that it has a PC, a printer and Wi-Fi.

## 3.4 Economic feasibility

Question: are the benefits worth the cost, both for the project and for a shop?

### 3.4.1 Development cost

| Item | Value |
| --- | --- |
| Commercial cost of the full system | ₹10,74,150 (about ₹10.7 lakh), see chapter 7 |
| Cash cost of the student project | ₹0 |
| Team effort | 432 hours (2.84 person-months), worth ₹1.76 lakh at the same rate |

### 3.4.2 Running cost for a shop

If a shop used RSMS, its cash costs would be small.

| Item | Cost | Basis |
| --- | --- | --- |
| Hardware | ₹0 to about ₹3,500 one-off | A receipt printer only if the shop has none |
| Hosting | ₹0 | Runs on the shop's own PC |
| SMS alerts (Increment 3) | About ₹0.10 to ₹0.30 per SMS, plus 18% GST | Published DLT bulk SMS rates (Fast2SMS, 2026; Message Central, 2026) |
| Support and maintenance | Not costed | Would need a support arrangement; see chapter 9 |

Worked example, with assumed figures: at 10 new jobs a day, 26 working days a month and 3 alerts per job, a shop sends about 780 SMS a month. That costs about ₹78 to ₹234 a month before GST.

### 3.4.3 Build or buy

Repair shop software already exists, so a shop could use a package instead of having one built.

| Option | Cost to one shop | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Keep paper (current system) | Paper slips only | No change and no training | The problems in the PIECES table remain |
| Indian package, for example PhoneMistri | Free plan for a single-counter shop (1 technician, 50 devices a month); paid plans on request (PhoneMistri, 2026) | Built for Indian phone repair shops; GST invoices and WhatsApp updates | The free plan is small; data held by the vendor; no flags on quotes when part prices change |
| International package, for example RepairDesk | US$79 to US$99 per store per month for the entry plan (RepairDesk, 2026a) | Mature, with many features | Costly for a small shop; priced in US dollars; GST not stated |
| Custom RSMS at commercial rates | About ₹10.7 lakh to build | Fits the shop's own way of working | Far more than one small shop could pay |
| RSMS as a student project | ₹0 cash | Fits the shop; shows the full life cycle | Only three flows are built; no long-term support |

On cost alone, a custom build at commercial rates does not pay for one shop, because a small shop can start on a free Indian package. A custom system makes economic sense only if its cost is spread over many shops or, as in this project, it is built at no cash cost. This supports the plan's decision to build a prototype and design the rest on paper.

The packages already cover eleven of the fifteen functional requirements (Appendix A). None of the three reviewed flags open quotes when a part price changes (FR14), which answers a problem the sources report: costly parts and prices that are not standard. That, with GST bills and data kept in the shop, is where RSMS could do better than a package.

### 3.4.4 Expected benefits

| Benefit | Type | Evidence |
| --- | --- | --- |
| Fewer calls and visits asking for updates | Tangible | Shops update customers mostly when they call (RepairDesk, 2026c); 4 in 10 brand service customers needed repeat visits (Counterpoint Research, 2025) |
| Fewer misplaced devices | Tangible | Assumption (project brief) |
| Fewer stale quotes | Tangible | Spare parts are costly and prices are not standard (Toxics Link, 2026) |
| Less money tied up in slow-moving parts | Tangible | Assumption (project brief) |
| Faster intake | Tangible | Assumption; the NFR2 target is under 3 minutes |
| More trust from customers | Intangible | Repairs often carry no warranty, which lowers trust in independent repairers (Toxics Link, 2026) |
| The owner sees the business at a glance | Intangible | Reports are offered by two of the three products reviewed |

No source gives figures for a single small shop, such as update calls a day, so the benefits cannot be put into rupees. A shop that adopted RSMS could measure them with two simple calculations:

- Staff hours saved a month = update calls a day × minutes per call × working days a month ÷ 60
- Payback period in months = one-off cost ÷ value of the benefits a month

**Rating: Feasible for the project**, which spends no cash. **Feasible with conditions for a shop**: running costs are low, but the benefits are not measured, and RSMS must offer something that a free or low-cost package does not.

## 3.5 Operational feasibility

Question: would shop staff use RSMS, and does it fit the way a shop works?

| Factor | What RSMS needs | Evidence | Finding |
| --- | --- | --- | --- |
| Staff skills | Staff can use a short web form after 15 minutes of training (NFR2) | Most technicians learn on the job, without formal training (The News Minute, 2026) | Screens must stay simple; the prototype's new job page is one form |
| Job stages | Statuses that match how a shop thinks about a job (FR4) | RepairDesk's status alerts include completed, ready for pickup and pending parts (RepairDesk, 2026b) | Matches RSMS's Testing, Ready for pickup and Awaiting parts |
| Customer updates | A quick way to answer "is my phone ready?" (FR6, FR13) | Indian products send updates on WhatsApp (PhoneMistri, 2026) | Search by phone number fits; WhatsApp is a candidate channel for FR13 |
| Parts and suppliers | Parts stock and reorder lists by supplier (FR8, FR10) | Products offer inventory, low-stock alerts and supplier management | Fits common practice |
| Billing | Bills with GST and the payment mode (FR11) | The Indian product prints GST invoices with HSN and SAC codes | Fits; field list to set in the SRS |
| Equipment at the counter | A PC or phone at the counter during intake | None | Assumption |
| Daily backup | Someone runs the backup every day (NFR3) | None | Assumption; the backup must be one simple step |
| User reviews of prototypes | A check of the Week 3 paper prototype and a review of Increment 1 at the M4 demo in Week 9 (risk R5) | The project uses no field work, so no real shop owner takes part (change log C5) | A team member acts as the shop owner, with a persona drawn from this research |
| Attitude to change | Staff see a gain, not extra work | Vendors report that shops juggle several separate tools (RepairDesk, 2026d) | One system in place of several is a gain; not tested with real staff |

Known from the prototype:

- Staff pick their name from a "working as" list, so nobody types a password at a busy counter (change log C3).
- Search accepts part of a phone number, so staff can find a job while the customer is still speaking.
- Only valid next statuses are offered, so staff cannot skip a stage by mistake.

**Rating: Feasible with conditions**, with low confidence. The design follows what existing products and studies show, but no shop staff have tried it. The conditions are simple screens, a one-step daily backup and reviews by a stand-in user of the Week 3 paper prototype and of Increment 1.

## 3.6 Schedule feasibility

| Item | Value |
| --- | --- |
| Effort for the full system | 15.75 person-months (Basic COCOMO, chapter 7) |
| Effort available | 2.84 person-months (18%) |
| Increment 1 alone | 6.3 person-months, still more than twice the capacity |
| Prototype progress | The three core flows were built in Week 1 (change log C3), ahead of the planned Week 8 start |
| Decision | Design all three increments; build only the three Increment 1 flows; build Increment 2 only if the team is ahead |

Each increment ends with a working build, so if work runs late the later increments are cut, never the deadline. Week 11 is kept light as a buffer. Secondary research took the place of the shop visits within Week 2, so the schedule is unchanged.

**Rating: Not feasible for the full system in 12 weeks. Feasible for the reduced scope** already in the plan.

## 3.7 Legal feasibility

| Area | What applies | RSMS response | Rating |
| --- | --- | --- | --- |
| Personal data | The Digital Personal Data Protection Act 2023 (Government of India, 2023). Its Rules were notified on 13 November 2025, and most duties of a data fiduciary, such as notice, security safeguards, breach reporting and retention, apply 18 months later, from about May 2027 (MeitY, 2025) | Store only the name, phone number and an optional email (NFR8); print a short privacy notice on the receipt; role-based access and hashed passwords (NFR4); a retention period for old customer records, to set in the SRS | Feasible with conditions |
| Device passcodes and contents | Customers' devices hold personal data, and a shop may need the unlock code to test a phone | None of the sources says how shops handle passcodes. The prototype stores none; the SRS decides | Feasible with conditions |
| Bills with GST | A GST tax invoice must show set details, such as the supplier's GSTIN, a serial invoice number and the tax charged (Government of India, 2017, rule 46) | Check the invoice fields against rule 46 in the SRS (FR11); GST filing stays out of scope | Feasible with conditions |
| Software licences | Python (PSF licence), Flask (BSD licence) and SQLite (public domain) allow free use, including commercial use | No licence cost or conflict | Feasible |
| Bulk SMS | Senders must register on a telecom operator's DLT platform | Alerts are simulated in the prototype (FR13) | Feasible |

**Rating: Feasible with conditions:** minimum personal data, a privacy notice, a retention period and correct GST invoice fields.

## 3.8 Findings from secondary research

The full notes are in Appendix A. In short:

| Requirement group | Verdict | Comment |
| --- | --- | --- |
| FR2 to FR8, FR11 to FR13, FR15 | Confirmed: offered by two or more of the three products | Keep as written |
| FR1, FR9, FR10 | Partly confirmed: offered by one product | Keep; they follow from the shop's own work |
| FR14 | Not seen in any product | Keep as a Could requirement; a possible reason to prefer RSMS |
| NFR1 to NFR8 | No source confirms or contradicts the targets | Targets set by the team; test them in the Increment 1 review |

Candidate changes for the team to vote on before the SRS is frozen (M2, Week 4). None is added yet; an agreed change goes in the change log.

| Candidate | Seen in | Effect if agreed |
| --- | --- | --- |
| WhatsApp as a channel for status alerts | PhoneMistri | Changes the wording of FR13 |
| A tracking link the customer opens without logging in | PhoneMistri; a customer portal in RepairShopr | New requirement; could cut update calls |
| Barcode or QR labels on devices | RepairDesk, PhoneMistri | New requirement; could stop devices being misplaced |
| Photos and a condition checklist at intake | RepairDesk | Extends FR2 |

## 3.9 Summary of ratings

| Feasibility type | Rating | Main condition | Evidence |
| --- | --- | --- | --- |
| Technical | Feasible | A PC, a printer and Wi-Fi in the shop | Desk study, prototype and published sources; shop hardware assumed |
| Economic | Feasible for the project; feasible with conditions for a shop | RSMS must offer something a free or low-cost package does not | Desk study and published prices; benefits not measured |
| Operational | Feasible with conditions, low confidence | Simple screens, a one-step backup and a stand-in user's review of Increment 1 | Published sources and prototype; no shop staff consulted |
| Schedule | Feasible for the reduced scope only | The prototype stays at three flows; Increment 2 only if ahead | Desk study and prototype |
| Legal | Feasible with conditions | Minimum personal data, privacy notice, retention period, GST invoice fields | Desk study |

## 3.10 Limitations

- No shop was visited and no shop owner or staff member was asked. The findings show what products offer and what studies report, not what one shop needs.
- Vendor pages describe what products claim. The features were not tested.
- The Counterpoint survey covers brand service centres, not small shops, and a phone maker commissioned it.
- The Toxics Link findings come from its press release and a news report, not the full report.
- No source gives figures for one small shop, so the economic benefits are not measured.

## 3.11 Conclusion

- RSMS is technically feasible. The working prototype already shows the core flows, and existing products show that this kind of system works for repair shops.
- As a student project it spends no cash. A custom build at commercial rates would not pay for one shop, because free and low-cost packages exist, so RSMS must earn its place through fit: GST bills, price-change flags on quotes and data kept in the shop.
- It is feasible in 12 weeks only at the reduced scope already in the plan.
- It is legally feasible if it keeps personal data to a minimum and prints correct GST bills.
- It is operationally feasible with conditions, but with low confidence, because no shop staff were consulted. The stand-in shop owner's review of Increment 1 at the M4 demo in Week 9 is the next test.

Recommendation: proceed to the use cases and paper prototype (Week 3) and the SRS (Week 4). Keep FR1 to FR15 as they are, and put the four candidate changes to a team vote before the SRS is frozen.

## Appendix A: Secondary research notes

The notes are in `docs/feasibility/secondary-research.md`: research questions, sources, findings, the product comparison and limitations.
