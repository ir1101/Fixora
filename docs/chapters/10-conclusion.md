# 10. Conclusion, future scope and references

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Parth Bagwe (project lead) | (to agree) | 8.1, 8.2 | Week 12 | Draft, 13 December 2026: the objectives table and the lessons the project records show. The team adds its own lessons and agrees the final wording in Week 12 |

## 10.1 Conclusion

The project set out to replace a repair shop's paper slips with one system that tracks every device from intake to delivery (chapter 1). It specified the whole system (FR1 to FR15, NFR1 to NFR8), designed all of it, and built and tested the first of its three increments.

| Objective | Status at the end |
| --- | --- |
| 1. Unique job number and receipt at intake | Built and tested in Increment 1: job numbers RS-YYYY-NNNN, returning customers found by phone, a printed receipt with every BR10 item (FR2, FR3; test cases TC12 to TC27) |
| 2. Defined stages visible to all staff | Built and tested in Increment 1: nine statuses and only the 12 allowed moves, a history that cannot be changed, a job board with late marks, search by number, phone, status or technician, and log in with three roles (FR1, FR4 to FR6; TC01 to TC11, TC28 to TC51) |
| 3. Quotes from current prices with approval | Designed for Increment 2: business rules BR11 to BR14, the quote wireframe (Figure 6.9) and the Quote and QuoteItem tables |
| 4. Parts stock, reservation and reorders | Designed for Increment 2: the parts wireframe (Figure 6.10) and the Part, Supplier and purchase order tables |
| 5. Bills, warranty records and owner reports | Designed for Increments 2 and 3: a rule 46 tax invoice (Figure 6.11), warranty periods (BR20) and the report service |

The two Must objectives are met; the other three are ready to build from a frozen design. The scope constraint was managed as the plan intended, by cutting scope rather than moving the deadline: only Increment 1 was built, and Increment 2 was not started even when time allowed, so that the M4 review could come first. Increment 1 passes all 344 automated tests and 61 black-box test cases; three acceptance criteria need the M4 demonstration (chapter 8, section 8.9).

## 10.2 Lessons learned

Draft from the project records, for the team to add to at the Week 12 meeting.

- **Choose the life cycle model from the constraints.** The team moved to RAD for speed (change log C1) and back to Incremental three days later (C6). RAD rests on users reviewing prototypes every week, and with no real shop owner (C5) that could not happen as the model intends. The switch and the switch back cost rework across every chapter of the plan.
- **Early code helps if it is checked against the design.** Starting Increment 1 in Week 1 (C3) gave a working build to learn from, but by Week 7 it had drifted from the design in seven places (findings D1 to D4 and D10 to D12, risk R8), which took the first part of Week 8 to fix. Building the returning-customer lookup also showed a design fault, condition notes kept on the device (D13).
- **One data dictionary and a script keep the models in step.** Every name came from the data dictionary, and `tools/check_names.py` compared five models with it; once written, the check found differences in seconds that a reading would miss (risk R2).
- **Tests find faults that reviews miss.** A test of the schema's own checks found that the date checks let a non-date through (defect DEF-1), after the design review had passed them.
- **Acceptance criteria written with the SRS make testing quicker.** Because each requirement had acceptance criteria from Week 4, every test case could be traced to one, and a later check showed which two criteria had no test case yet.
- **Estimates need local data.** Basic COCOMO gave 4.5 person-months for Increment 1 alone, more than the whole team's time; the function point count combined with the code already written gave a size estimate for the full system within 2% of the first cut (chapter 7).
- **Published research and a stand-in user give a traceable basis, not proof.** Every requirement traces to a published source or the persona, but whether a real shop would work this way is still untested (risk R5).

## 10.3 Future scope

- Build Increment 2: quotes and approval, parts stock, part reservation, reorder list, billing with GST.
- Build Increment 3: warranty, status alerts, price-change flags on open quotes, owner reports.
- Candidate changes left for later when the SRS was frozen (change log C7): a tracking link the customer opens without logging in, barcode or QR labels on devices, and photos with a condition checklist at intake.
- Items out of scope for this project: online payments, more than one branch, GST filing and accounting, links to supplier systems and a native mobile app.

## References

Boehm, B.W. (1981) *Software engineering economics*. Englewood Cliffs, NJ: Prentice-Hall.

Business Standard (2025) 'GST overhaul: will your smartphones get cheaper? Here's what you must know', *Business Standard*, 4 September. Available at: https://www.business-standard.com/economy/news/gst-overhaul-smartphone-prices-unchanged-18-per-cent-tax-125090400788_1.html (Accessed: 13 December 2026).

Central Goods and Services Tax Act 2017 (No. 12 of 2017). New Delhi: Ministry of Law and Justice.

ClearTax (n.d.) *Maintenance services GST rates and SAC code 9987*. Available at: https://cleartax.in/s/maintenance-services-gst-rates-sac-code-9987 (Accessed: 13 December 2026).

Cockburn, A. (2001) *Writing effective use cases*. Boston, MA: Addison-Wesley.

Cohn, M. (2004) *User stories applied: for agile software development*. Boston, MA: Addison-Wesley.

Cooper, A., Reimann, R., Cronin, D. and Noessel, C. (2014) *About face: the essentials of interaction design*. 4th edn. Indianapolis, IN: Wiley.

Counterpoint Research (2025) *Survey: 4 in 10 India smartphone consumers require repeat visits for repairs*. Available at: https://counterpointresearch.com/en/insights/survey-4-in-10-india-smartphone-consumers-require-repeat-visits%20for-repairs (Accessed: 10 December 2026).

Fast2SMS (2026) *Bulk SMS pricing*. Available at: https://www.fast2sms.com/pricing (Accessed: 10 December 2026).

Government of India (2017) *Central Goods and Services Tax Rules, 2017*. New Delhi: Ministry of Finance.

Government of India (2023) *The Digital Personal Data Protection Act, 2023* (No. 22 of 2023). New Delhi: Ministry of Law and Justice.

IEEE (1998) *IEEE recommended practice for software requirements specifications* (IEEE Std 830-1998). New York: IEEE.

IEEE (2008) *IEEE standard for software and system test documentation* (IEEE Std 829-2008). New York: IEEE.

IFPUG (International Function Point Users Group) (2010) *Function point counting practices manual*. Release 4.3.1. Princeton Junction, NJ: International Function Point Users Group.

IIBA (International Institute of Business Analysis) (2015) *A guide to the business analysis body of knowledge (BABOK guide)*. 3rd edn. Toronto: International Institute of Business Analysis.

IndiaMART (2026) *Hoin H58 thermal receipt printer, 58 mm, USB*. Available at: https://m.indiamart.com/optimajaipur/thermal-receipt-printer.html (Accessed: 10 December 2026).

ISO/IEC/IEEE (2018) *ISO/IEC/IEEE 29148:2018 Systems and software engineering: life cycle processes: requirements engineering*. Geneva: International Organization for Standardization.

McCabe, T.J. (1976) 'A complexity measure', *IEEE Transactions on Software Engineering*, SE-2(4), pp. 308-320.

MeitY (Ministry of Electronics and Information Technology) (2025) *Digital Personal Data Protection Rules, 2025*. New Delhi: Government of India. Available at: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf (Accessed: 10 December 2026).

Message Central (2026) *A2P SMS pricing in India*. Available at: https://www.messagecentral.com/blog/a2p-sms-pricing-india (Accessed: 10 December 2026).

The News Minute (2026) 'Why Hyderabad's IT, household repair shops have become bad at fixing your devices: study', *The News Minute*, 22 March. Available at: https://www.thenewsminute.com/telangana/why-hyderabads-it-household-repair-shops-have-become-bad-at-fixing-your-devices-study (Accessed: 10 December 2026).

Myers, G.J., Sandler, C. and Badgett, T. (2011) *The art of software testing*. 3rd edn. Hoboken, NJ: John Wiley & Sons.

Nielsen, J. (1994a) *10 usability heuristics for user interface design*. Nielsen Norman Group, 24 April. Available at: https://www.nngroup.com/articles/ten-usability-heuristics/ (Accessed: 12 December 2026).

Nielsen, J. (1994b) *Severity ratings for usability problems*. Nielsen Norman Group, 1 November. Available at: https://www.nngroup.com/papers/heuristic/severityrating.html (Accessed: 12 December 2026).

Nielsen, J. and Molich, R. (1990) 'Heuristic evaluation of user interfaces', in *Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '90)*. New York: ACM, pp. 249-256.

Pallets (n.d.) *Deploy to production*. Flask tutorial. Available at: https://flask.palletsprojects.com/tutorial/deploy/ (Accessed: 13 December 2026).

PayScale (2026) *Average early-career software engineer salary in India*. Available at: https://www.payscale.com/research/IN/Job=Software_Engineer/Salary/3d540d01/Early-Career (Accessed: 8 December 2026).

PhoneMistri (2026) *PhoneMistri: run your phone repair shop from one app*. Available at: https://phonemistri.com (Accessed: 10 December 2026).

Pressman, R.S. and Maxim, B.R. (2020) *Software engineering: a practitioner's approach*. 9th edn. New York: McGraw-Hill Education.

RepairDesk (2026a) *Pricing*. Available at: https://repairdesk.co/pricing (Accessed: 10 December 2026).

RepairDesk (2026b) *Repair ticket management software*. Available at: https://repairdesk.co/feature/repair-ticket-management (Accessed: 10 December 2026).

RepairDesk (2026c) *Why customers need real-time repair status updates*. RepairDesk blog, 12 June. Available at: https://blog.repairdesk.co/2026/06/12/why-customers-need-real-time-repair-status-updates/ (Accessed: 10 December 2026).

RepairDesk (2026d) *The 3 biggest problems repair shop owners face in 2026*. RepairDesk blog, 14 May. Available at: https://blog.repairdesk.co/2026/05/14/the-3-biggest-problems-repair-shop-owners-face-in-2026/ (Accessed: 10 December 2026).

RepairShopr (2026) *RepairShopr features*. Available at: https://www.repairshopr.com/features (Accessed: 10 December 2026).

Snyder, C. (2003) *Paper prototyping: the fast and easy way to design and refine user interfaces*. San Francisco, CA: Morgan Kaufmann.

Sommerville, I. (2016) *Software engineering*. 10th edn. Harlow: Pearson.

SQLite (n.d.) *Appropriate uses for SQLite*. Available at: https://www.sqlite.org/whentouse.html (Accessed: 10 December 2026).

Toxics Link (2026) *Why is India not repairing?* [Press release], 19 March. New Delhi: Toxics Link. Available at: https://toxicslink.org/wp-content/uploads/2026/03/Press%20Release%20Electronic%20Repair.pdf (Accessed: 10 December 2026).

Ubuy India (2026) *Sunydog PT280 58 mm thermal receipt printer, USB and Bluetooth*. Available at: https://www.ubuy.co.in/product/JV8HFCT30-receipt-printer-portable-58mm-receipt-thermal-printer-2-inches-mini-mobile-pocket-printers-with-1-thermal-paper-roll-usb-wireless-bt-connection (Accessed: 10 December 2026).

Wharton, C., Rieman, J., Lewis, C. and Polson, P. (1994) 'The cognitive walkthrough method: a practitioner's guide', in Nielsen, J. and Mack, R.L. (eds) *Usability inspection methods*. New York: Wiley, pp. 105-140.

Whitten, J.L. and Bentley, L.D. (2007) *Systems analysis and design methods*. 7th edn. New York: McGraw-Hill/Irwin.

Zoho (2025) *GST rate change 2025*. Zoho Books Academy. Available at: https://www.zoho.com/books/academy/in/taxes-and-compliance/gst-rate-change-2025.html (Accessed: 13 December 2026).
