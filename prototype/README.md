# Increment 1 prototype

Owner: Member 5 (UI designer and developer), with Member 3 for the database. WBS 5.1 to 5.3. Build weeks: 8 to 9 (M4 demo in Week 9).

## Scope

Three flows only:

| Flow | Requirements |
| --- | --- |
| Create a job card | FR2, FR3 |
| Update its status | FR4 |
| Search jobs | FR6 |

Everything else stays in the design documents.

## Technology

Not chosen yet. The team will confirm the language it already knows (risk R6). With no preference, the default is Python, Flask and SQLite.

## Structure

Layered, matching the architecture in chapter 6 and NFR7:

| Layer | Responsibility |
| --- | --- |
| Routes | Receive requests from the browser and return pages |
| Services | Business rules, such as the allowed status transitions |
| Data access | Read and write the database tables named in `docs/data-dictionary.md` |

## Coding standard

To be written in Week 8 (WBS 5.1) once the language is chosen.

## Tests

Automated tests for the three flows. Their results feed `docs/chapters/08-testing.md`.
