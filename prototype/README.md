# Core prototype (Timebox 1)

Owner: Member 5 (UI designer and developer), with Member 3 for the database. WBS 5.1 to 5.3. RAD schedule: weekly iterations reviewed with the shop owner in Weeks 5 to 7 (user design), finished in Weeks 8 to 9 (construction Timebox 1, M4 demo in Week 9).

## Scope

Three flows only:

| Flow | Requirements |
| --- | --- |
| Create a job card | FR2, FR3 |
| Update its status | FR4 |
| Search jobs | FR6 |

Everything else stays in the design documents.

## Technology

Python, Flask and SQLite, the stack the team already knows (risk R6, change log C2).

## Structure

Layered, matching the architecture in chapter 6 and NFR7:

| Layer | Responsibility |
| --- | --- |
| Routes | Receive requests from the browser and return pages |
| Services | Business rules, such as the allowed status transitions |
| Data access | Read and write the database tables named in `docs/data-dictionary.md` |

## Coding standard

| Area | Rule |
| --- | --- |
| Style | Follow PEP 8; 4-space indents; lines up to 100 characters |
| Names | Tables, columns and model fields use the exact names in `docs/data-dictionary.md`; functions and variables in snake_case; classes in PascalCase |
| Layers | Routes call services only; services call data access only; only data access runs SQL |
| SQL | Parameterised queries only, never string formatting |
| Status changes | Go through one service function that checks the allowed transitions and writes a `StatusLog` row (FR4, NFR5) |
| Passwords | Stored only as hashes (NFR4) |
| Comments | A short docstring on every public function; British English |
| Tests | One test module per flow, run with `pytest`; every new rule gets a test |
| Commits | Start with the WBS ID, for example `5.2: add job search` |

## Tests

Automated tests for the three flows. Their results feed `docs/chapters/08-testing.md`.
