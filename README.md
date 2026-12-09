# Repair Shop Management System (RSMS)

Team software engineering course project: 6 members, 12 weeks.

RSMS replaces paper job slips in a small phone and laptop repair shop with one web system that tracks every device from intake to delivery. It covers job cards, status tracking, technician assignment, quotes, spare-parts stock, supplier reorder lists, bills with GST, warranty and owner reports. It serves one shop with up to 5 staff and works in a phone browser.

The marks go to documentation, design and analysis. The code is a small prototype of three flows only: create a job card, update its status and search jobs.

## Key facts

| Item | Decision |
| --- | --- |
| Life cycle model | RAD: requirements planning, user design, construction, cutover |
| Timebox 1 (core) | Prototype iterations in Weeks 5 to 7, reviewed weekly with the shop owner; finished in Weeks 8 to 9 |
| Timebox 2 (quotes, parts, billing) | Designed in full; built only if the team is ahead |
| Timebox 3 (warranty, alerts, price-change flags, reports) | Designed and documented only |
| Prototype stack | Python, Flask and SQLite |
| Size | About 6.0 KLOC |
| Effort (Basic COCOMO, organic) | 15.75 person-months over 7.13 months, about 2.2 people |
| Commercial budget | About ₹10.7 lakh |
| Team capacity | 432 hours = 2.84 person-months, 18% of the full effort |

## Milestones

| ID | Milestone | Due |
| --- | --- | --- |
| M1 | Plan agreed | End of Week 1 |
| M2 | SRS frozen | Week 4 |
| M3 | Design frozen | Week 7 |
| M4 | Prototype demo | Week 9 |
| M5 | Final upload | Week 12 |

## Repository layout

```
docs/
  project-plan.md          full plan, source of truth
  chapters/                one Markdown file per chapter of the final document
  data-dictionary.md       every entity and attribute name, used everywhere
  change-log.md            agreed scope changes
  meeting-log.md           weekly lab check-ins
diagrams/
  *.puml                   one PlantUML file per diagram
  png/                     exported images for the final document
prototype/                 Timebox 1 code and its README
README.md
```

## Team

| Member | Name | Role | Owns |
| --- | --- | --- | --- |
| 1 | (to add) | Project lead and integrator | Introduction, project plan, estimation and risk, conclusion, final merge |
| 2 | (to add) | Requirements analyst | Feasibility study, SRS, traceability matrix, user manual |
| 3 | (to add) | Analysis and data modeller | DFDs, ER diagram, data dictionary, database schema |
| 4 | (to add) | System designer | Architecture, class, sequence and state diagrams, maintenance plan |
| 5 | (to add) | UI designer and developer | Wireframes, component and deployment diagrams, prototype |
| 6 | (to add) | Tester and quality lead | Test plan, test cases, test report, quality metrics |

## How we work

- Read `docs/project-plan.md` before planning work or writing a chapter.
- Write your chapter in `docs/chapters/`. Only the integrator edits the master document.
- Use names exactly as `docs/data-dictionary.md` defines them.
- Keep requirement IDs (FR1 to FR15, NFR1 to NFR8) and WBS IDs (1.1 to 8.3) stable.
- Start every commit message with its WBS ID, for example `2.3: draft functional requirements`.
- Log agreed scope changes in `docs/change-log.md` and weekly check-ins in `docs/meeting-log.md`.
- Writing style: British English, no em dashes, no contractions, Harvard referencing.

## Rendering the diagrams

Each `.puml` file in `diagrams/` renders with PlantUML, for example with the VS Code PlantUML extension or:

```
java -jar plantuml.jar -tpng -o png diagrams/*.puml
```

Commit the exported PNG files to `diagrams/png/`.
