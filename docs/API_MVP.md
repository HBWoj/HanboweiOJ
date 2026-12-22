# MVP API Surface

All endpoints are under `/api/v1`. Authentication and role checks use the existing server-side session system. State-changing browser requests must satisfy the existing Origin/CSRF checks.

## Problems

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/problems` | Teacher/Admin | Create a draft problem and version 1 |
| GET | `/problems` | Authenticated | List visible problems; teachers also see their drafts; admins see all; includes latest visible version's `knowledge_point_ids`; teachers/admins also receive version and test-package review states, which are omitted for students |
| GET | `/problems/{slug}` | Authenticated | Read the latest visible version |
| POST | `/problems/{slug}/versions` | Owner Teacher/Admin | Create a new immutable draft revision |

Problem publishing is deliberately unavailable until a restricted test-package verifier and independent review process are implemented.
Problem creation and revisions accept only unique knowledge-point IDs present in the current NOI curriculum catalog; unknown or duplicate IDs are rejected before persistence.

## Classrooms and assignments

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/teacher/classrooms` | Teacher/Admin | Create a classroom |
| GET | `/classrooms` | Authenticated | Admins see all classrooms; teachers see owned classrooms; students see active classrooms they actively belong to |
| POST | `/teacher/classrooms/{id}/students` | Owning Teacher/Admin | Add or reactivate a student membership |
| POST | `/teacher/classrooms/{id}/assignments` | Owning Teacher/Admin | Publish an assignment using a published problem version |
| GET | `/assignments` | Authenticated | List assignments visible to the actor; students see only assignments whose opening time has arrived |
| GET | `/teacher/classrooms/{classroom_id}/assignments/{assignment_id}/progress` | Owning Teacher/Admin | Read student-level progress summaries without source code |

Students see only published assignments whose `available_at` is unset or has arrived, and only while they are active members of an active class. Teachers can preview assignments in their own classes before the opening time. The submission API independently rejects attempts made before the configured opening time or after the deadline. Teachers can read an assignment progress report only for classrooms they own; it lists active students, submission counts, latest verdict, best completed score, pending state and system-error count without exposing source code.

## Contests

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/contests` | Teacher/Admin | Create a draft contest |
| POST | `/contests/{id}/problems` | Contest Owner/Admin | Add a published problem version and scoring configuration |
| POST | `/contests/{id}/schedule` | Contest Owner/Admin | Schedule a draft with at least one problem |
| GET | `/contests` | Authenticated | List public contests, owned contests and private contests the student was invited to |
| POST | `/contests/{id}/register` | Student | Register for a public scheduled contest |
| POST | `/contests/{id}/participants` | Contest Owner/Admin | Invite a student to a private contest |
| POST | `/contests/{id}/classrooms` | Contest Owner/Admin | Invite all active students from an owned classroom |

Bulk invitation is idempotent: withdrawn students may be re-registered, already registered students remain unchanged, and disqualified students are never silently reinstated. The response reports newly invited, already registered and disqualified counts.
| GET | `/contests/{id}/participants` | Contest Owner/Admin | List contest participants |
| GET | `/contests/{id}/problems` | Owner or registered participant | Read contest statements; participants only after start |
| GET | `/contests/{id}/leaderboard` | Owner or registered participant | Read OI, ACM/ICPC or custom standings, including per-problem breakdown |

Scoring supports OI best-score aggregation and partial scores, ACM/ICPC solved-count and penalty ordering, and custom ordered ranking fields. Contest summaries expose the server-assigned `scoring_version` (currently `1`); the leaderboard fails closed with HTTP 409 for unsupported versions rather than silently applying a newer algorithm. Contest statements and participant visibility are access-controlled. Public drafts are visible only to their owners/admins; other teachers see public contests only after scheduling. Standings include only currently registered participants, excluding withdrawn and disqualified accounts. Participant standings respect the configured freeze window; owners/admins can inspect the full scoreboard.

## Learning profile

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/learning/profile` | Student | Read evidence-based learning signals from the student's own completed verdicts |

The profile aggregates accepted and student-visible failed verdicts by the immutable problem-version knowledge-point mapping. It also returns the current published lesson count, the authenticated student's completed lesson count, and a completion rate derived only from that student's own lesson-progress records. Queued/running submissions and system errors are reported separately and are not counted as student mistakes. A review signal requires at least three completed attempts; it is a prompt to review, not a diagnosis of the student's ability. The API analyzes the latest 500 submissions and indicates when that limit is reached. It never exposes source code or hidden test data in this summary.

## Submissions

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/submissions` | Student | Save a C++17 source snapshot and atomically create a pending judge job |
| GET | `/submissions` | Authenticated | List the actor's submissions or teaching-context submissions |
| GET | `/submissions/{id}` | Owner, relevant Teacher or Admin | Read a submission, source snapshot and safe per-test result metadata |

Submission creation returns HTTP 202 with a queued status. The API stores code and an outbox record in one database transaction. It does not compile or execute the code. Until an isolated Runner and worker deployment exist, jobs remain queued.

Per-test detail may include test index, verdict, score, time/memory use and approved public diagnostics. It never includes hidden test inputs, expected outputs or private test-package storage references.

## Security notes

- Student-facing problem APIs expose public statements and samples, never hidden test files or expected outputs.
- Submission APIs do not expose queue internals or hidden judge data.
- Contest statements are unavailable to participants before contest start.
- Teacher access is constrained by classroom ownership or contest ownership.
- Student submissions are rate-limited per account through Redis; Redis failures fail closed rather than silently bypassing the limit.
- A production release requires a separately isolated Runner, private test storage, operational monitoring and security/load testing.


## Request size limits

- The API rejects HTTP request bodies larger than 1 MiB before JSON parsing. The limit is enforced against both declared Content-Length and streamed body bytes; C++ source code also retains its stricter 64 KiB UTF-8 byte limit.

## Teacher classroom learning insights

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/teacher/classrooms/{classroom_id}/learning` | Owning Teacher or Admin | Read per-student, assignment-scoped learning evidence for the classroom |
| GET | `/teacher/classrooms/{classroom_id}/learning/trend?days=30` | Owning Teacher or Admin | Read bounded daily classroom submission trends (7–90 UTC days) |
| GET | `/teacher/classrooms/{classroom_id}/learning/curriculum` | Owning Teacher or Admin | Read published lesson completion by curriculum stage and lesson |
| GET | `/teacher/classrooms/{classroom_id}/learning/curriculum/students/{student_id}` | Owning Teacher or Admin | Inspect published lesson completion markers for one active student in the class |

The response includes each current active student's total, analyzed, pending and system-error submission counts; total published lessons, completed lessons and lesson-completion rate; per-knowledge-point attempt/verdict aggregates; and recent failed submissions. Lesson-completion metrics are scoped to the current active class members and their own progress records. Only active memberships with active student accounts are included. The analysis window is the latest 500 student-visible terminal verdicts per student; queued/running jobs and system errors are counted separately and do not consume the window. Knowledge-point signals require at least three valid attempts and must not be interpreted as a definitive ability assessment.

Each knowledge-point entry includes up to five latest `evidence_submission_ids`, ordered by submission time descending with a stable ID tie-breaker. Teacher pages link these IDs to submission detail so the teacher can inspect the underlying records. Evidence is restricted to the same classroom assignment scope and current active students. The summary query does not select or expose student source code, hidden test inputs or expected outputs. Access to another teacher's classroom is denied.


The daily trend endpoint returns one row for every UTC calendar day in the requested 7–90 day window, including zero-activity days. It separates completed verdicts, accepted/failed verdicts, pending jobs and system errors, and counts distinct active students per day. Results are restricted to assignments in the classroom and currently active student memberships/accounts; no source code is selected.


## Curriculum lessons and progress

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/lessons?stage=beginner` | Authenticated | List published lessons for a curriculum stage |
| GET | `/lessons/{lesson_id}` | Authenticated | Read one published lesson |
| GET | `/lessons/me/progress` | Authenticated | List only the current user's completed lessons |
| PUT | `/lessons/{lesson_id}/progress` | Authenticated | Idempotently mark an existing lesson as completed |
| DELETE | `/lessons/{lesson_id}/progress` | Authenticated | Reset only the current user's completion marker |

Completion records are scoped by both authenticated user ID and stable lesson ID. The API rejects unknown lesson IDs, repeated completion requests do not create duplicate rows, and deleting a marker is idempotent. Lesson content remains read-only; progress writes do not modify the published curriculum. Browser state-changing requests continue to require the existing Origin/CSRF protections. The student course list displays completed lessons with a review entry point, while the lesson page allows a learner to mark or reset their own completion record.


The classroom curriculum endpoint aggregates completion markers only for currently active class memberships and active student accounts. It returns overall completion, stage-level completion rates, the number of students who completed every lesson in a stage, and per-lesson completion counts/rates. The response contains aggregate counts only, does not expose individual lesson histories or source code, and returns zero-valued summaries for an empty class. Completion markers indicate learner progress tracking, not proof of mastery.


The per-student curriculum detail endpoint is available only while the student has an active membership and active account in the requested classroom. It returns the published lesson list with completion flags and timestamps for that student only. A student who has left the class or whose account is disabled is treated as not found. No submission source code or assessment data is included in this endpoint.


The mistake review summary is calculated only from the authenticated student's own archive. `due_count` includes active review records with a scheduled time at or before the current UTC time; `overdue_count` is the subset scheduled strictly before the current time; `unscheduled_count` includes active review records without a date. Mastered and dismissed records do not enter the due queue. The summary contains counts only and no source code.

## Student mistake review queue

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/learning/mistakes` | Student | List only the authenticated student's archived failed submissions; supports `review_status`, `submission_id`, `limit`, `offset`, and `due_only=true` |
| GET | `/learning/mistakes/summary` | Student | Read aggregate review-state and due/overdue/unscheduled counts |
| PUT | `/learning/mistakes/{submission_id}` | Student | Idempotently add one of the student's completed student-error submissions to the archive |
| PATCH | `/learning/mistakes/{mistake_id}` | Student | Update review status, note, or next review time |
| DELETE | `/learning/mistakes/{mistake_id}` | Student | Remove only the student's own archive record |

When `due_only=true`, the list includes only the authenticated student's `needs_review` or `reviewing` records whose non-null `next_review_at` is at or before the current UTC time. Results are ordered by scheduled review time ascending with a stable ID tie-breaker. The filter composes with `review_status`, pagination, and other supported filters. Future-dated, unscheduled, mastered, dismissed, and other students' records are excluded. The learning profile offers an "仅看已到期" view backed by this server-side filter; pagination retains the same filter.

## Lesson-mapped practice

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/lessons/{lesson_id}/problems` | Authenticated | List only published problem versions explicitly mapped to the lesson's exact NOI knowledge-point ID; returns the latest published version per problem |

The lesson practice endpoint never exposes draft/unpublished problems or problems mapped only to adjacent knowledge points. The lesson detail page links to the existing problem statement page. If no reviewed/published matching problems exist, the page says so instead of inventing external problem IDs or implying that an unverified LuoGu item is curated.
