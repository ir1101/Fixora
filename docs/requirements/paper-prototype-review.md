# Appendix C: Paper prototype and stand-in shop owner review

WBS 2.2, Week 3. Sketches by Ishu Raj; review run by Aruhi Sharma; stand-in shop owner Samriddhi Shaw. Done on 12 December 2026, ahead of the Week 3 baseline. This appendix belongs to the SRS (chapter 4).

## C.1 Purpose

The paper prototype tests the requirements and the use cases on rough screens before the SRS is frozen (M2, Week 4) and long before the design is frozen (M3, Week 7). Paper is cheap to change, so problems found now cost a redrawn sketch instead of rework in the code (Snyder, 2003). The project uses no field work (change log C5), so a team member plays the shop owner, using the persona in Appendix B.

## C.2 What was reviewed

Five key screens, the same five that the design chapter turns into wireframes in Week 7 (chapter 6, section 6.6). Each screen was sketched once, reviewed, then redrawn with the agreed fixes.

| Screen | Use cases | Requirements | Sketch as reviewed | Sketch after review |
| --- | --- | --- | --- | --- |
| New job | UC2, UC3, UC5 | FR2, FR3, FR5 | Figure 4.1 | Figure 4.2 |
| Job board and job page | UC5, UC6, UC7 | FR4, FR5, FR6 | Figure 4.3 | Figure 4.4 |
| Quote | UC8, UC9 | FR7, FR9 | Figure 4.5 | Figure 4.6 |
| Parts stock | UC10, UC11 | FR8, FR10, FR14 | Figure 4.7 | Figure 4.8 |
| Bill | UC12 | FR11, FR12 | Figure 4.9 | Figure 4.10 |

The sketch sources are in `diagrams/04-paper-*.puml`, drawn in PlantUML's hand-drawn style so that nobody mistakes them for finished designs. The images are in `diagrams/png/`.

## C.3 Method

The review combined two inspection methods, both of which need no real users.

1. **Walkthrough in character.** The stand-in, playing Prakash from Appendix B, worked through the six tasks below on the sketches. Ishu Raj played the computer: he moved to the next sketch or wrote in the result when the stand-in pointed at a control. At each step the stand-in answered the four questions of a cognitive walkthrough (Wharton et al., 1994): would the user try to do the right thing, would they see the control for it, would they know that the control does it, and would they see that it worked.
2. **Heuristic review.** The stand-in then checked each sketch against Nielsen's ten usability heuristics (Nielsen and Molich, 1990; Nielsen, 1994a), numbered H1 to H10 below. A step that the sketches did not offer at all is recorded as a task gap.

Aruhi Sharma recorded each problem, and the stand-in rated its severity on Nielsen's scale (Nielsen, 1994b). The team then agreed what to do with each finding.

| Code | Heuristic |
| --- | --- |
| H1 | Visibility of system status |
| H2 | Match between the system and the real world |
| H3 | User control and freedom |
| H4 | Consistency and standards |
| H5 | Error prevention |
| H6 | Recognition rather than recall |
| H7 | Flexibility and efficiency of use |
| H8 | Aesthetic and minimalist design |
| H9 | Help users recognise, diagnose and recover from errors |
| H10 | Help and documentation |
| Task gap | Not a heuristic: the walkthrough could not finish the task |

| Severity | Meaning (Nielsen, 1994b) |
| --- | --- |
| 0 | Not a usability problem |
| 1 | Cosmetic: fix only if time allows |
| 2 | Minor: low priority |
| 3 | Major: important to fix, high priority |
| 4 | Catastrophe: must be fixed before release |

**Tasks**

| Task | Scenario, as Prakash | Use cases | Sketches |
| --- | --- | --- | --- |
| T1 | A busy Saturday. A returning customer brings a Galaxy A54 with a cracked screen. Take it in, promise it for Wednesday and give a receipt | UC2, UC3, UC4, UC5 | 1, 2 |
| T2 | A customer phones: "Is my phone ready?" Find the job while they are still on the line | UC7 | 3 |
| T3 | Ravi has found the fault. Move the job on and prepare a quote with a screen and a back glass that is out of stock; the customer then agrees by phone | UC6, UC8, UC9 | 3, 5 |
| T4 | Close of day. A new box of screens has arrived and the supplier has raised the price. Update the stock and the price, then list what to reorder | UC10, UC11 | 7 |
| T5 | A customer collects an iPhone, pays partly by UPI and partly in cash, and wants a warranty | UC12 | 9 |
| T6 | A job taken in this morning has no technician. Give it to Ravi so that he can start | UC5, UC6 | 3 |

## C.4 Findings

Twenty-six findings: 7 rated major (3), 13 minor (2) and 6 cosmetic (1). None was rated a catastrophe. The Decision column says where each finding is handled:

- **Sketch:** fixed in the redrawn sketch now.
- **SRS:** settled in SRS v1.0 in Week 4; the number refers to section 4.8 of chapter 4.
- **Candidate:** a new or wider requirement, put to the team vote before the SRS is frozen; nothing is added without a change log entry.
- **Week 7:** carried to the wireframes (WBS 4.2) or the data dictionary review.
- **Weeks 8 to 9:** checked in the Increment 1 code, which already exists (change log C3), when it is brought in line with the frozen design (risk R8).

| No. | Screen | Task | Problem found | Heuristic | Severity | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | New job | T1 | After Find, the sketch does not say whether the phone number belongs to a returning customer, so the stand-in typed the name again and could not pick the customer's earlier device | H1 | 2 | Sketch: show "Returning customer" and a list of earlier devices. Weeks 8 to 9: the code reuses the customer silently |
| P2 | New job | T1 | The promised date is typed as dd/mm/yyyy, which is slow at the counter and easy to get wrong | H5, H7 | 2 | Sketch: quick choices (Today, Tomorrow, +3 days) beside the date |
| P3 | New job | T1 | Nothing shows which fields are required, so the stand-in only found out when saving | H5 | 1 | Sketch: mark required fields with an asterisk |
| P4 | New job | T1 | There is no answer for the phone's unlock code, which a technician needs to test the phone. Staff would write it in the condition notes, where it stays in plain text | H2 | 3 | SRS S4 (chapter 3, section 3.7 left this open). Sketch: a note that the code is never written on the job card until the SRS decides |
| P5 | New job | T1 | Condition notes are free text only, so a later argument about scratches comes down to memory (persona frustration) | H6 | 2 | Candidate: photos and a condition checklist at intake (chapter 3, section 3.8) |
| P6 | New job | T1 | The printed receipt is not sketched. The persona needs the promised date and the shop's phone number on it, and chapter 3 calls for a short privacy notice | H1 | 2 | SRS S12; Week 7: wireframe the receipt |
| P7 | Job board | T2, T6 | Jobs past their promised date look the same as the rest, and late jobs are the persona's main worry | H1 | 3 | Sketch: sort by promised date, mark late jobs and add Late and Due today buttons. Weeks 8 to 9 |
| P8 | Job board | T3, T6 | The update panel sits below the list and does not name the job it changes, so the stand-in was not sure which job she was updating | H1, H5 | 3 | Sketch: tapping a row opens a job page headed with the job number, customer and device, with the status history underneath |
| P9 | Job board | T6 | A job cannot move from Received to Diagnosing without a technician, but the update panel has no technician choice, so task T6 stalled | H5 | 3 | Sketch: technician list on the job page, required before Diagnosing. SRS S2: reword the state table trigger |
| P10 | Job board | T2 | The customer's phone number is not on the board, so calling a customer back means opening each job | H6 | 1 | Sketch: phone number under the customer's name |
| P11 | Job board | T3 | A technician cannot list only his own jobs; Ravi would scroll the whole board on his phone | H7 | 2 | Candidate: a technician filter, which widens FR6 |
| P12 | Quote | T3 | The quote shows the total before GST, so the customer later pays 18% more than the figure they agreed to, which feeds the cost complaints in F4 | H2 | 3 | Sketch: show GST and the amount the customer pays. SRS S7. Week 7: data dictionary for Quote |
| P13 | Quote | T3 | Preparing the quote and recording the customer's decision share one block, so the decision could be ticked before the quote is even sent | H5 | 2 | Sketch: the decision buttons appear only after sending, for the front desk |
| P14 | Quote | T3 | Nothing records how or when the customer agreed, which matters if they later dispute the price | H1 | 2 | Sketch: "How they answered" is kept as the note on the status change. SRS S10 |
| P15 | Quote | T3 | The valid-until date must be typed for every quote | H7 | 1 | Sketch: filled in seven days ahead and can be changed. SRS S7 |
| P16 | Quote | T3 | A part with no free stock looks like any other line, so the technician cannot see that the job will wait for parts | H1 | 2 | Sketch: "0, to order" on the line and a note that the job goes to Awaiting parts on approval |
| P17 | Parts stock | T4 | Parts at or below their reorder level are not marked; the owner must compare two columns for every row | H1, H6 | 2 | Sketch: a LOW mark, low parts listed first and a Low stock only filter |
| P18 | Parts stock | T4 | The quote screen shows free stock, but the parts screen shows only in stock and reserved | H4 | 1 | Sketch: add a Free column with its definition |
| P19 | Parts stock | T4 | Changing a price gives no sign that sent quotes will be flagged (FR14) | H1 | 2 | Sketch: the price panel says how many sent quotes will be flagged |
| P20 | Parts stock | T4 | There is no way to record a delivery from a supplier, so task T4 could not be finished | Task gap | 2 | Sketch: Receive stock button. UC10 and UC11 now include this step |
| P21 | Bill | T5 | The bill is not a valid tax invoice: it lacks the shop's name, address and GSTIN, the HSN or SAC code of each line, and the split into central and state tax (Government of India, 2017, rule 46) | H2 | 3 | Sketch: tax invoice header, code column and CGST and SGST columns. SRS S6. Week 7: data dictionary for Invoice |
| P22 | Bill | T5 | One button records the payment and prints the bill. Invoice numbers run in sequence, so a bill issued by mistake cannot simply be deleted | H3, H5 | 2 | Sketch: Check and issue bill opens a confirmation step |
| P23 | Bill | T5 | The warranty is typed as free text ("90 days"), so records will not match and the end date is not shown | H5 | 1 | Sketch: a list of periods with the end date. SRS S11 |
| P24 | Bill | T5 | Only one payment mode can be entered, but the customer paid with UPI and cash | H2 | 1 | Sketch: Add payment (the data dictionary already allows several payments per invoice) |
| P25 | All screens | T1, T3 | Prakash works the counter and the bench, but the sketches and the use case diagram give the owner only owner tasks, so he would need a second login to take in a device or prepare a quote | H7 | 3 | SRS S3. The use case list and diagram now show the owner taking part in every front desk and technician use case |
| P26 | All screens | T2 | Search answers the "is my phone ready?" call quickly, but the call still interrupts the stand-in at the bench | H7 | 2 | Candidate: WhatsApp alerts and a tracking link for the customer (chapter 3, section 3.8); the review adds support for both |

What worked, and stays as it is:

- The job board offers only the statuses allowed next, so the stand-in could not skip a stage (FR4).
- Search found a job from part of a phone number while the customer was "on the line" (task T2).
- The quote is built from the parts list with current prices, which answers the persona's main worry about stale prices (F2).
- The reorder list grouped by supplier matches how Prakash orders: one call per supplier (FR10).
- The labels use the shop's own words (job, quote, bill, parts) rather than technical terms.

## C.5 Sketches

![Figure 4.1: New job, as reviewed](../../diagrams/png/04-paper-new-job-v1.png)

Figure 4.1: Sketch 1, new job as reviewed (`diagrams/04-paper-new-job-v1.puml`).

![Figure 4.2: New job, after review](../../diagrams/png/04-paper-new-job-v2.png)

Figure 4.2: Sketch 2, new job after review: findings P1 to P4.

![Figure 4.3: Job board, as reviewed](../../diagrams/png/04-paper-job-board-v1.png)

Figure 4.3: Sketch 3, job board as reviewed (`diagrams/04-paper-job-board-v1.puml`).

![Figure 4.4: Job board and job page, after review](../../diagrams/png/04-paper-job-board-v2.png)

Figure 4.4: Sketch 4, job board and job page after review: findings P7 to P10.

![Figure 4.5: Quote, as reviewed](../../diagrams/png/04-paper-quote-v1.png)

Figure 4.5: Sketch 5, quote as reviewed (`diagrams/04-paper-quote-v1.puml`).

![Figure 4.6: Quote, after review](../../diagrams/png/04-paper-quote-v2.png)

Figure 4.6: Sketch 6, quote after review: findings P12 to P16.

![Figure 4.7: Parts stock, as reviewed](../../diagrams/png/04-paper-parts-stock-v1.png)

Figure 4.7: Sketch 7, parts stock as reviewed (`diagrams/04-paper-parts-stock-v1.puml`).

![Figure 4.8: Parts stock, after review](../../diagrams/png/04-paper-parts-stock-v2.png)

Figure 4.8: Sketch 8, parts stock after review: findings P17 to P20.

![Figure 4.9: Bill, as reviewed](../../diagrams/png/04-paper-bill-v1.png)

Figure 4.9: Sketch 9, bill as reviewed (`diagrams/04-paper-bill-v1.puml`).

![Figure 4.10: Bill, after review](../../diagrams/png/04-paper-bill-v2.png)

Figure 4.10: Sketch 10, bill after review: findings P21 to P24.

## C.6 What happens next

| When | Who | Action |
| --- | --- | --- |
| Week 3 check-in | Aruhi Sharma | Present the findings; the team confirms the decisions above |
| Week 4 | Aruhi Sharma | Settle issues S1 to S12 in SRS v1.0 (chapter 4, section 4.8) |
| Week 4, before M2 | All | Vote on the candidate changes, including P5, P11 and P26; agreed ones go in the change log |
| Week 7 | Ishu Raj, Shravya Sinha | Update the five wireframes from the redrawn sketches; add the receipt (P6); check the Quote and Invoice entries in the data dictionary (P12, P21) |
| Weeks 8 to 9 | Ishu Raj | Bring the Increment 1 screens in line, including P1 and P7 |
| Week 9 | Stand-in shop owner | Review Increment 1 at the M4 demo with the same persona and method |

Outcome in Week 4 (13 December 2026): SRS v1.0 settled issues S1 to S12 as business rules (chapter 4, section 4.8.1). Of the candidate changes, the technician filter (P11) and WhatsApp alerts (part of P26) were accepted as change log C7; the tracking link (rest of P26) and photos with a condition checklist (P5) were left for future scope, and the condition notes field now prompts for the usual checks instead (chapter 4, section 4.8.2).

## C.7 Limitations

- The stand-in is a student playing a shop owner, not a shop owner (risk R5). The review is better at finding problems with the screens than at finding needs the team has not thought of.
- One reviewer took part. Nielsen and Molich (1990) found that single evaluators miss many problems, so this review will not have found them all.
- The severity ratings are one person's judgement.
- Paper cannot show speed, so NFR2 (a job card in under 3 minutes) is checked on Increment 1, not here.
