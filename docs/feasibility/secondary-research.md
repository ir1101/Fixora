# Secondary research notes

WBS 2.1, Week 2. These notes replace the shop interviews and observation (change log C4) and form Appendix A of the feasibility study (chapter 3). Every finding comes from a published source listed below. Nothing here comes from a repair shop the team visited.

## A.1 Why secondary research

The team decided not to visit repair shops (change log C4). The evidence for the feasibility study and the requirements therefore comes from published material: existing repair shop software, studies of repair in India and published prices. Document analysis and market analysis are recognised ways to find requirements when users cannot be reached (IIBA, 2015). Their weakness is that they show what products offer and what studies report, not what one particular shop needs. The limitations at the end of these notes say what this means for the project.

## A.2 Research questions

| ID | Question | Used for |
| --- | --- | --- |
| RQ1 | How do small repair shops work today, and what goes wrong? | Current system; operational feasibility |
| RQ2 | What do customers of phone repair in India complain about? | Expected benefits; requirement priorities |
| RQ3 | Which features do existing repair shop products offer, and do FR1 to FR15 match them? | Requirements; build or buy |
| RQ4 | What do these products cost? | Economic feasibility |

## A.3 Sources

All web sources were accessed on 10 December 2026.

| ID | Source | Type | Reliability |
| --- | --- | --- | --- |
| S1 | Toxics Link (2026): press release on its study of repair in Delhi, Hyderabad, Kolkata, Nagpur and Ranchi | Independent study (non-profit) | Independent; covers IT and household appliance repair, not only phones |
| S2 | The News Minute (2026): report on the same study | News report of S1 | Secondary report of S1 |
| S3 | Counterpoint Research (2025): survey of customers leaving the service centres of seven phone brands in 28 Indian cities, August and September 2025 | Market research survey | Brand service centres, not small shops; commissioned by Xiaomi India |
| S4 | RepairDesk (2026b): repair ticket management feature page | Vendor page, international product | Marketing claims, not tested |
| S5 | RepairDesk (2026c, 2026d): two blog articles on repair shop problems | Vendor blog | Marketing; general claims without data, except a stated review of over 200 customer calls |
| S6 | RepairShopr (2026): features page | Vendor page, international product | Marketing claims, not tested |
| S7 | PhoneMistri (2026): home and pricing pages | Vendor pages, Indian product | Marketing claims, not tested |
| S8 | RepairDesk (2026a): pricing page | Vendor price list | Prices as published |

## A.4 Findings on current practice (RQ1 and RQ2)

| No. | Finding | Source | What it means for RSMS |
| --- | --- | --- | --- |
| F1 | Most repair shops are small, informal set-ups without advanced diagnostic tools, and most technicians learn on the job rather than through formal training | S1, S2 | Keep screens simple and quick to learn (NFR2); serve one small shop (scope) |
| F2 | Shops struggle to get genuine spare parts, which are expensive, and prices are not standard across the market | S1, S2 | Parts stock and supplier lists (FR8, FR10); quotes from current part prices (FR7); flags when a price changes (FR14) |
| F3 | Customers trust unauthorised repairers less, partly because repairs often carry no warranty | S1 | Warranty records (FR12) could help a small shop win trust |
| F4 | About 4 in 10 customers of brand service centres needed more than one visit to get a repair done, and 43% felt the cost was somewhat or very high | S3 | Promised dates and visible statuses (FR3, FR4); clear quotes approved before work starts (FR7) |
| F5 | Most shops update customers by hand, often only when the customer calls first. The vendor suggests manual updates can cope at about 10 to 15 jobs a day but not at 50 or more | S5 | Status alerts (FR13) and search by phone number (FR6) save staff time; the 10 to 15 jobs figure is a vendor's claim, not a measurement |
| F6 | A typical independent shop runs several separate tools, such as a WhatsApp number for updates and a notebook for callbacks; the vendor names missed calls, disconnected systems and software costs as the main problems | S5 | Supports the problem statement: one system in place of slips, WhatsApp and memory |

## A.5 Product features compared with the requirements (RQ3)

Three products were compared: two international products (RepairDesk and RepairShopr) and one Indian product (PhoneMistri). "Not stated" means the page reviewed did not mention the feature; the product may still have it.

| ID | Requirement | RepairDesk (S4) | RepairShopr (S6) | PhoneMistri (S7) | Verdict |
| --- | --- | --- | --- | --- | --- |
| FR1 | Staff log in with a role | Not stated | Technician-level user permissions | Not stated | Partly confirmed |
| FR2 | Register customer and device | Pre-repair checklist with device photos | Not stated | Job record with IMEI | Confirmed |
| FR3 | Job card, promised date and receipt | Repair tickets | Tickets | Job card printed at intake | Confirmed; promised date not stated |
| FR4 | Statuses, with who changed them and when | Status-based tickets | Tickets with time tracking | Status on each job record | Confirmed |
| FR5 | Assign a technician | Assign and reassign tickets | Filter tickets by assigned technician | Technician assignment | Confirmed |
| FR6 | Search jobs | Search by name, type, status or date; barcode scan | Not stated | Scan a barcode to open a device's history | Confirmed |
| FR7 | Quote and approval | Not stated | Estimates the customer approves or declines by email | Approval messages on WhatsApp | Confirmed |
| FR8 | Parts stock with reorder level | Not stated on the page reviewed | Inventory | Inventory with low-stock alerts | Confirmed |
| FR9 | Reserve and release parts | Not stated | Parts orders linked to tickets | Parts deducted when used | Partly confirmed |
| FR10 | Reorder list by supplier | Not stated | Not stated | Supplier management | Partly confirmed |
| FR11 | Bill with GST and payment mode | Not stated | Estimates converted to invoices | GST invoices with HSN and SAC codes | Confirmed; GST only in the Indian product |
| FR12 | Warranty and returns | Warranty on repair services | Warranty on items, with serial numbers on invoices | Warranty registered at delivery | Confirmed |
| FR13 | Status alerts | Automatic SMS or email, for example when a job is ready for pickup or waiting for parts | Email and SMS | WhatsApp status updates | Confirmed; the Indian product uses WhatsApp |
| FR14 | Flag open quotes when a part price changes | Not stated | Not stated | Not stated | Not seen |
| FR15 | Owner reports | Advanced reporting on paid plans (S8) | Not stated | Reports | Confirmed |

Verdict rule: Confirmed when two or more products offer the feature, Partly confirmed when one does, Not seen when none does.

The statuses also match. RepairDesk's examples of status alerts (job completed, ready for pickup, pending parts) correspond to RSMS's Testing, Ready for pickup and Awaiting parts.

## A.6 Features seen that are not in FR1 to FR15

These are candidates only. None is added to the requirements without a team vote recorded in the change log before the SRS is frozen (M2, Week 4).

| Feature | Seen in | Comment |
| --- | --- | --- |
| WhatsApp as the channel for status alerts | PhoneMistri | FR13 says SMS or email; adding WhatsApp would change its wording |
| A tracking link the customer opens without logging in | PhoneMistri | Could cut update calls further (F5); RepairShopr offers a customer portal for the same purpose |
| Barcode or QR labels on devices | RepairDesk, PhoneMistri | Could help stop devices being misplaced |
| Photos and a checklist of the device's condition at intake | RepairDesk | Extends the condition notes in FR2 |
| Customer signature on the shop's terms | RepairDesk | Protects the shop in disputes |
| Point of sale for accessories, technician payroll, more than one store | PhoneMistri, RepairDesk | Out of scope for RSMS |

## A.7 Prices (RQ4)

| Product | Price found | Source |
| --- | --- | --- |
| PhoneMistri | A free plan for a single-counter shop, limited to 1 technician, 50 devices a month and 1 PC; paid plans priced on request | S7 |
| RepairDesk | US$79 to US$99 per store per month for the entry plan | S8 |
| RepairShopr | Not checked; directory listings disagree | |

## A.8 What this means for the requirements

- Eleven of the fifteen functional requirements are offered by two or more products, which supports them.
- FR1, FR9 and FR10 are each seen in one product. They stay, because they follow from the shop's own work (roles, parts held for a job, reordering).
- FR14 (flags on open quotes when a part price changes) appears in none of the products reviewed. It answers F2, so it remains a Could requirement and a possible reason to prefer RSMS over a package.
- The non-functional targets, such as a job card in under 3 minutes (NFR2), were set by the team. No source confirms or contradicts them.

## A.9 Limitations

- No shop was visited and no shop owner or staff member was asked, so the findings show what products offer and what studies report, not what one shop needs.
- Vendor pages describe what products claim to do. The features were not tested.
- The Counterpoint survey covers brand service centres, not small shops, and was commissioned by a phone maker.
- The Toxics Link study covers IT and household appliance repair in general, and these notes rely on its press release and a news report rather than the full report.
- No source gives figures for one small shop, such as jobs a day or update calls, so the economic benefits cannot be put into numbers.
