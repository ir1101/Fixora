# 3. Feasibility study

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Member 2 (requirements analyst), with Member 6 | (to agree) | 2.1 | Week 2 | Starter |

## 3.1 Method

- Interview two local repair shops and watch how they take in devices.
- Assess the four feasibility types below.
- Record interview notes in an appendix.

## 3.2 Technical feasibility

Known so far:

- The system is a three-layer web application: browser client, application server and database.
- Free tools cover the work: PlantUML or draw.io, GitHub, VS Code, MySQL Community Edition or SQLite.
- The web system runs in a phone browser, so no native app is needed.
- Risk R6: the prototype stack may be new to the team. Response: use a stack the team already knows.

To do: confirm the team's language and the shop's hardware (PC, printer for receipts, internet connection).

## 3.3 Economic feasibility

| Item | Value |
| --- | --- |
| Commercial cost of the full system | ₹10,74,150 (about ₹10.7 lakh), see chapter 7 |
| Cash cost of the student project | ₹0 apart from two shop visits |
| Team effort | 432 hours, worth ₹1.76 lakh at the same rate |

To do: list the benefits the shop expects, for example fewer lost devices, fewer update calls, fewer stale quotes and less money tied up in slow-moving stock.

## 3.4 Operational feasibility

To do after the interviews:

- Will front desk staff use the system at intake? (NFR2 target: a job card in under 3 minutes after 15 minutes of training.)
- How do the shops track jobs and parts today?
- Who will run the daily backup (NFR3)?

## 3.5 Schedule feasibility

| Item | Value |
| --- | --- |
| Effort needed for the full system | 15.75 person-months |
| Effort available | 2.84 person-months (18%) |
| Decision | Design all three increments; build only the three Increment 1 flows |

The full system is not feasible in 12 weeks. The reduced scope is.

## 3.6 Legal feasibility

The system stores customer names and phone numbers, so it must follow the Digital Personal Data Protection Act 2023 (NFR8).

## 3.7 Interview findings

| Question | Shop A | Shop B |
| --- | --- | --- |
| How are jobs recorded today? | | |
| How do customers get updates? | | |
| How are parts ordered? | | |
| How are quotes approved? | | |
| What goes wrong most often? | | |

## 3.8 Conclusion

To write after the interviews.
