# MVP API Surface

All endpoints are under `/api/v1`. Authentication and role checks use the existing server-side session system. State-changing browser requests must satisfy the existing Origin/CSRF checks.

## Problems

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/problems` | Teacher/Admin | Create a draft problem and version 1 |
| GET | `/problems` | Authenticated | List published problems; teachers also see their drafts; admins see all |
| GET | `/problems/{slug}` | Authenticated | Read the latest visible version |
| POST | `/problems/{slug}/versions` | Owner Teacher/Admin | Create a new immutable draft revision |

Problem publishing is deliberately unavailable until a restricted test-package verifier and independent review process are implemented.

## Classrooms and assignments

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/teacher/classrooms` | Teacher/Admin | Create a classroom |
| GET | `/classrooms` | Authenticated | List owned or joined active classrooms |
| POST | `/teacher/classrooms/{id}/students` | Owning Teacher/Admin | Add or reactivate a student membership |
| POST | `/teacher/classrooms/{id}/assignments` | Owning Teacher/Admin | Publish an assignment using a published problem version |
| GET | `/assignments` | Authenticated | List assignments visible to the actor |

Students see assignments only after their availability time and only while they are active members of the class.

## Contests

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/contests` | Teacher/Admin | Create a draft contest |
| POST | `/contests/{id}/problems` | Contest Owner/Admin | Add a published problem version and scoring configuration |
| POST | `/contests/{id}/schedule` | Contest Owner/Admin | Schedule a draft with at least one problem |
| GET | `/contests` | Authenticated | List public contests and owned contests |
| POST | `/contests/{id}/register` | Student | Register for a public scheduled contest |
| GET | `/contests/{id}/problems` | Owner or registered participant | Read contest statements; participants only after start |
| GET | `/contests/{id}/leaderboard` | Owner or registered participant | Read OI, ACM/ICPC or custom standings |

The first scoring implementation supports OI best-score aggregation with optional all-or-nothing scoring, ACM/ICPC solved-count and penalty ordering, and custom ordered ranking fields. A contest's selected problem versions are pinned.

## Submissions

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/submissions` | Student | Save a C++17 source snapshot and atomically create a pending judge job |
| GET | `/submissions` | Authenticated | List the actor's submissions or teaching-context submissions |
| GET | `/submissions/{id}` | Owner, relevant Teacher or Admin | Read a submission and its source snapshot |

Submission creation returns HTTP 202 with a queued status. The API stores code and an outbox record in one database transaction. It does not compile or execute the code. Until an isolated Runner and worker deployment exist, jobs remain queued.

## Security notes

- Student-facing problem APIs expose public statements and samples, never hidden test files or expected outputs.
- Submission APIs do not expose queue internals or hidden judge data.
- Contest statements are unavailable to participants before contest start.
- Teacher access is constrained by classroom ownership or contest ownership.
- A production release requires a separately isolated Runner, private test storage, rate limits, operational monitoring and security/load testing.
