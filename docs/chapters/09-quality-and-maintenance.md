# 9. Quality, maintenance and configuration management

| Owner | Reviewer | WBS | Due | Status |
| --- | --- | --- | --- | --- |
| Samriddhi Shaw (quality), Dheeraj Rao (maintenance), Parth Bagwe (configuration management), Aruhi Sharma (user manual) | Parth Bagwe | 7.1 to 7.4 | Week 11 | Starter |

## 9.1 Quality metrics (WBS 7.1)

| Metric | Measure | Value |
| --- | --- | --- |
| Size | Lines of code in the prototype | |
| Size | Function points (section 5.8) | |
| Defects | Defects found in testing | |
| Defect density | Defects per KLOC | |
| Effort | Hours logged against the 432 planned | |
| Schedule | Milestones met on time (of 5) | |

## 9.2 Maintenance plan (WBS 7.2)

| Maintenance type | Example for RSMS |
| --- | --- |
| Corrective | Fix a defect found after release |
| Adaptive | Update for a change in GST rates or browser versions |
| Perfective | Add Increment 3 features, such as owner reports |
| Preventive | Refactor code and keep the coding standard up to date |

To do: describe the change process (request, impact analysis, approval, change, test, release).

## 9.3 Configuration management (WBS 7.3)

Practice already agreed in the plan:

- One shared Git repository with version history (risk R4).
- Every commit message starts with its WBS ID.
- Only the integrator edits the master document; others hand over chapter files weekly.
- Exported file names carry team number, project, version and date, for example Team07_RSMS_v0.3_2027-01-15.
- Diagram sources in `diagrams/`, exports in `diagrams/png/`.
- Agreed scope changes in `docs/change-log.md`.

To do: list the configuration items and the baselines at each milestone (M1 to M5).

| Baseline | Milestone | Configuration items |
| --- | --- | --- |
| Plan | M1 | Project plan |
| Requirements | M2 | SRS, traceability matrix |
| Design | M3 | Analysis and design chapters, diagrams, data dictionary |
| Prototype | M4 | Prototype code, tests |
| Final | M5 | Final document |

## 9.4 User manual (WBS 7.4)

Aruhi Sharma. User manual with screenshots of the three prototype flows. To write in Week 11.
