# Shop visit interview guide and observation checklist

WBS 2.1, Week 2 (14 to 20 December 2026). Used at two local phone and laptop repair shops, called Shop A and Shop B in every document. The answers feed the feasibility study (chapter 3) and the SRS (chapter 4). Record them in `interview-notes.md`.

## How to use this guide

- Each visit has three parts: an owner interview (about 30 minutes), a staff interview (about 15 minutes) and 30 to 60 minutes of observation at the counter.
- Ask the questions marked Core first. Use the others if time allows.
- The Informs column shows what each answer is for. T technical, E economic, O operational, S schedule and L legal feasibility; FR and NFR are requirement IDs from the plan.
- Ask open questions and let people talk. Ask for real examples ("the last time this happened") rather than opinions.
- Note facts and opinions separately. Write down numbers whenever people give them.
- Do not suggest answers, and do not describe RSMS until the end, so that the answers are not shaped by our design.

## Before the visit

| Done | Task |
| --- | --- |
| [ ] | Phone the shop and book a quiet time; explain that the visit takes about 45 to 60 minutes |
| [ ] | Print this guide, which includes the status card, and the notes sheets for both shops |
| [ ] | Take a pen, a notepad and a watch or phone for timing intakes |
| [ ] | If two people go, agree who asks the questions and who takes notes |
| [ ] | Optional: bring a laptop with the prototype running for the five-minute demo at the end |

## Consent script

Read this before any question, and note the answer in the notes sheet.

> We are students working on a software engineering course project. We are designing a system to help small repair shops keep track of repairs, and we would like to learn how your shop works. We would like to ask you some questions and then watch the counter for a while. It takes about 45 minutes. We will only take written notes. We will not use your name or the shop's name in our report; we will call it Shop A or Shop B. We will not write down any customer details. You can skip any question or stop at any time. Is that all right with you?

If the person agrees to audio recording, note that too. If they do not agree to the visit, thank them and leave.

## Part 1: Owner interview (about 30 minutes)

37 questions, 15 of them Core.

### About the shop

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O1 | Yes | How many people work here, and what does each person do? | Who takes in devices? Who repairs? Who handles money? | O; FR1, FR5 |
| O2 | Yes | About how many devices come in on a normal day? On a busy day? | How many jobs are open at one time? | T (NFR1); E (SMS cost) |
| O3 |  | What share of the work is phones, laptops, tablets or other devices? | Which brands are most common? | FR2 |
| O4 |  | What hours and days is the shop open? |  | E (working days); NFR3 |

### Intake

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O5 | Yes | Walk me through what happens when a customer brings in a device. | Who does each step? How long does it take? | O; FR2, FR3 |
| O6 | Yes | What do you write down at intake? May I see a blank slip? | Name, phone, device, IMEI or serial, fault, condition, price estimate, date | FR2, FR3; data dictionary |
| O7 |  | How does the customer prove the device is theirs when they collect it? | Slip copy, token number, phone number? | FR3 |
| O8 |  | Do you give the customer a promised date? How often is it met? |  | FR3, FR15 |
| O9 | Yes | Do you ask for the phone's passcode or pattern? How is it recorded and kept? | Written on the slip? Destroyed after the repair? | L; NFR8 |
| O10 |  | How do you record the device's condition: scratches, cracks or missing parts? | Photos? Notes? | FR2 |

### Tracking and updates

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O11 | Yes | How do you know where a device is and what stage its repair has reached? | Shelf labels, a register, memory, WhatsApp? | O; FR4 |
| O12 | Yes | What stages does a repair go through here? | Ask first, then show the status card and ask which names they would use | FR4 |
| O13 | Yes | How do customers find out that their device is ready? About how many calls or visits a day are only to ask? | Minutes per call? | FR13; E (benefit) |
| O14 |  | How often does a device get misplaced or mixed up? What happens then? |  | E (benefit); FR3 |
| O15 |  | How do you decide which technician gets a job? | Skill, workload, whoever is free? | FR5 |

### Diagnosis and quotes

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O16 | Yes | How do you tell the customer the price, and how do they agree to it? | Phone, WhatsApp, in person? Written down? | FR7 |
| O17 |  | Have you had to change a price because a part cost went up? How often? |  | FR14; E (benefit) |
| O18 |  | What happens when the customer says no to the price? Do you charge for diagnosis? |  | FR7; job statuses |
| O19 |  | What happens when a device cannot be repaired? |  | Job statuses (Returned unrepaired) |

### Parts and suppliers

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O20 |  | Do you keep spare parts in stock? Which ones? | Screens, batteries, charging ports? | FR8 |
| O21 | Yes | How do you know when to reorder a part? How do you order, and from how many suppliers? | Phone, WhatsApp, visit the market? | FR10 |
| O22 |  | Have jobs waited because a part was not ordered in time? How often? |  | FR9; E (benefit) |
| O23 |  | Do you have parts that have sat unused for a long time? | Roughly what value? | FR15; E (benefit) |

### Billing, payment and warranty

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O24 | Yes | How do you make a bill? Is the shop GST registered? | Handwritten, billing app, none? | FR11; L |
| O25 |  | How do customers pay? | Cash, UPI, card? | FR11 (payment mode) |
| O26 |  | Do you give a warranty on repairs? How long? How do you check it when a device comes back? |  | FR12 |

### Reports and money

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O27 |  | What would you like to know about the business each week? | Jobs done, money earned, slow jobs? | FR15 |
| O28 |  | How do you see how much work each technician does? |  | FR15 |

### Technology and running the system

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O29 | Yes | What equipment does the shop have? | PC or laptop, printer, Wi-Fi, internet, staff phones | T |
| O30 |  | Do you get power cuts? Do you use a UPS or an inverter? |  | T; NFR3 |
| O31 | Yes | Have you used any software or app for the shop before? Why did you keep it or stop? | Which one? What did it cost? | O; E (build or buy) |
| O32 |  | If a system like this helped, would you pay for it? Roughly how much a month at most? |  | E |
| O33 |  | Who could back up the data at the end of each day? |  | O; NFR3 |
| O34 |  | Are you comfortable keeping customer names and phone numbers on a computer? | How long should they be kept? | L; NFR8 |

### Working with the team

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| O35 | Yes | Could you give us 30 minutes a week from 4 January 2027 to try our screens and tell us what is wrong? Which day and time suit you? |  | S; risk R5 |
| O36 | Yes | Of everything we discussed, which one problem would you most like solved? |  | MoSCoW priorities |
| O37 |  | Is there anything we did not ask that we should know? |  | All |

### Status card

Show this card only after the owner has answered O12 in their own words. Ask which names they would use, and whether any stage is missing or never happens.

1. Received
2. Diagnosing
3. Quote sent
4. Awaiting parts
5. In repair
6. Testing
7. Ready for pickup
8. Returned unrepaired
9. Closed

## Part 2: Staff interview (about 15 minutes)

Interview one front desk or technician staff member, away from the owner if possible. Ask only the questions that fit the person's role.

| No. | Core | Question | Prompts | Informs |
| --- | --- | --- | --- | --- |
| S1 | Yes | What is your role here, and how long have you done it? |  | Context |
| S2 | Yes | What takes the most time in a normal day? |  | O; E |
| S3 | Yes | (Front desk) How long does it take to take in one device? What slows it down? |  | NFR2; FR2, FR3 |
| S4 |  | What do you do when a customer phones for an update? | How do you find the job? | FR6, FR13 |
| S5 |  | (Technician) How do you know which job to work on next? |  | FR4, FR5 |
| S6 |  | (Technician) How do you find out whether a part is in stock? |  | FR8, FR9 |
| S7 | Yes | Do you use a phone at work? Would you be happy to update a job on your phone? | Android or iPhone? | O; NFR6 |
| S8 | Yes | Would you rather use English or another language on screen? | Which language? | O; NFR2 |
| S9 |  | Which mistakes happen most often, and why? |  | Requirements |
| S10 | Yes | If you could change one thing about how jobs are tracked, what would it be? |  | MoSCoW priorities |

## Part 3: Observation checklist (30 to 60 minutes)

Stand or sit where you can see the counter without getting in the way. Do not write down or photograph any customer's details.

### The setting

| Seen | What to note |
| --- | --- |
| [ ] | Where intake happens, and what is on the counter (PC, phone, printer, register, slips) |
| [ ] | Where devices wait for repair and for collection, and how they are labelled |
| [ ] | Where slips, bills and parts are kept |
| [ ] | Where technicians work, and how they get jobs from the front desk |

### Each intake you watch

Record each intake in the timing table of the notes sheet.

| Seen | What to note |
| --- | --- |
| [ ] | Start and end time, to the minute |
| [ ] | The steps in order, and who does each one |
| [ ] | What is written down (the kind of information only, not the details) |
| [ ] | Whether the device gets a job number, tag or label |
| [ ] | Whether the customer gets a copy, a receipt or a token |
| [ ] | Whether a promised date or price estimate is given |
| [ ] | Whether the passcode is asked for, and how it is recorded |
| [ ] | Interruptions during the intake, such as phone calls |

### During the whole observation

| Seen | What to count or note |
| --- | --- |
| [ ] | Phone calls or visits only to ask about a repair (keep a tally) |
| [ ] | Devices collected, and how long it takes to find each one |
| [ ] | Talk about parts: checking stock, calling suppliers |
| [ ] | Technicians asking the front desk about a job, or the other way round |
| [ ] | Use of WhatsApp or other apps for shop work |
| [ ] | Anything that goes wrong, and how it is fixed |

### Equipment

Tick what you see, and confirm with the owner (question O29).

| Seen | Item | What to note |
| --- | --- | --- |
| [ ] | PC or laptop | Operating system and rough age; is it on all day? |
| [ ] | Web browser | Chrome, Edge or other; recent version? |
| [ ] | Printer | Thermal receipt, A4 or none |
| [ ] | Wi-Fi | Router in the shop; can staff phones join it? |
| [ ] | Internet connection | Broadband, phone hotspot or none |
| [ ] | UPS or inverter | Present or not |
| [ ] | Staff phones | Android or iPhone; used at work? |
| [ ] | Existing software or apps | Billing app, WhatsApp Business, spreadsheet, other |

### Documents

| Done | Item |
| --- | --- |
| [ ] | Photo of a blank job slip, with permission |
| [ ] | Photo of a blank bill or invoice, with permission |
| [ ] | Never photograph a slip, bill, screen or device that shows a customer's details |

## Optional: five-minute prototype demo

Only at the end, and only if the owner has time. Show the job board and the new job page. Note first reactions, any words they would change (status names especially) and anything that confuses them. This is early feedback for the user design phase; it does not replace the weekly reviews from Week 5.

## After the visit

| Done | Task |
| --- | --- |
| [ ] | Complete the notes in `interview-notes.md` within 24 hours, while memory is fresh |
| [ ] | Mark any answer you are unsure of, and leave a blank where a question was not asked |
| [ ] | Thank the shop by message, and confirm the weekly review slot if one was agreed |
| [ ] | Update the findings, ratings and conclusion in chapter 3 |
| [ ] | Raise any new requirement in the change log for a team vote before the SRS freeze (Week 4) |
