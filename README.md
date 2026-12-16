# Fixora: Repair Shop Management System (RSMS)

Team software engineering course project: 6 members, 12 weeks.

RSMS replaces paper job slips in a small phone and laptop repair shop with one web system that tracks every device from intake to delivery. It covers job cards, status tracking, technician assignment, quotes, spare-parts stock, supplier reorder lists, bills with GST, warranty and owner reports. It serves one shop with up to 5 staff and works in a phone browser.

The marks go to documentation, design and analysis. The code is a small prototype of three flows only: create a job card, update its status and search jobs.

## Key facts

| Item | Decision |
| --- | --- |
| Life cycle model | Incremental: requirements, then analysis and design of the whole system, then three increments, core first |
| Increment 1 (core) | Code started early, in Week 1; finished against the frozen design in Weeks 8 and 9; reviewed by a stand-in shop owner (a team member) at the Week 9 demo |
| Increment 2 (quotes, parts, billing) | Designed in full; built only if the team is ahead |
| Increment 3 (warranty, alerts, price-change flags, reports) | Designed and documented only |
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
  feasibility/             Week 2: secondary research notes and the feasibility report (Word)
  requirements/            Weeks 3 and 4: shop owner persona, paper prototype review, and the Word files for Week 3 and for SRS v1.0
  design/                  Week 7: database schema for all 16 tables (rsms-schema.sql) and the analysis and design Word file
  testing/                 Weeks 8 to 10: the estimation and testing Word file and the output of the last full test run
  user-manual/             Week 11: the user manual with screenshots, and the quality, maintenance and user manual Word file
diagrams/
  *.puml                   one PlantUML file per diagram
  png/                     exported images for the final document
prototype/                 Increment 1 code and its README
tools/                     build_feasibility_docs.py, build_requirements_docs.py, build_srs_docs.py, build_design_docs.py, build_test_docs.py and build_quality_docs.py rebuild the Week 2, 3, 4, 7, 10 and 11 Word files; export_diagrams.py exports the diagram images; check_names.py checks that names match across the design; check_consistency.py checks citations, figures, section references, identifiers and the writing rules across the documents
README.md
```

## Team

Parth Bagwe and Shravya Sinha share the project lead and data modeller roles, and Aruhi Sharma and Samriddhi Shaw share the requirements analyst and tester roles. Within each pair, the member number shows who leads which chapters; the other backs them up.

| Member | Name | Registration no. | Role | Owns |
| --- | --- | --- | --- | --- |
| 1 | Parth Bagwe | 24BDS0284 | Project lead and data modeller | Introduction, project plan, estimation and risk, conclusion, final merge. |
| 2 | Aruhi Sharma | 24BCT0193 | Requirements analyst and tester | Feasibility study, SRS, traceability matrix, user manual. |
| 3 | Shravya Sinha | 24BCE2077 | Project lead and data modeller | DFDs, ER diagram, data dictionary, database schema. |
| 4 | Dheeraj Rao | 24BCE0972 | System designer | Architecture, class, sequence and state diagrams, maintenance plan. |
| 5 | Ishu Raj | 24BDS0255 | UI designer and developer | Wireframes, component and deployment diagrams, prototype. |
| 6 | Samriddhi Shaw | 24BCE0472 | Requirements analyst and tester | Test plan, test cases, test report, quality metrics. |

## How we work

- Read `docs/project-plan.md` before planning work or writing a chapter.
- Write your chapter in `docs/chapters/`. Only the integrator edits the master document.
- Use names exactly as `docs/data-dictionary.md` defines them.
- Keep requirement IDs (FR1 to FR15, NFR1 to NFR8) and WBS IDs (1.1 to 8.3) stable.
- Start every commit message with its WBS ID, for example `2.3: draft functional requirements`. Put the WBS ID in pull request titles too, so merge commits carry it.
- Log agreed scope changes in `docs/change-log.md` and weekly check-ins in `docs/meeting-log.md`.
- Writing style: British English, no em dashes, no contractions, Harvard referencing.
- Keep the repository organised and ensure all documentation and diagrams remain up to date.

## Rendering the diagrams

Each `.puml` file in `diagrams/` renders with PlantUML. Preview it with the VS Code PlantUML extension while editing, then export the images from the repository root:

```
python tools/export_diagrams.py
```

The script needs Java and `tools/plantuml.jar` (not committed; the download link and checksum are at the top of the script). Pass diagram names to export only those, for example `python tools/export_diagrams.py 06-class-diagram`. The styled WBS image `diagrams/png/02-wbs.png` matches the Phase One document, so the script leaves it alone unless given `--include-wbs`.

Commit the exported PNG files to `diagrams/png/` in the same commit as the `.puml` change...
