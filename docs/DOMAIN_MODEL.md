# OJ Domain Model and Data Boundaries

## Scope

The current domain foundation covers problem authoring and versions, restricted test-package metadata, classrooms, memberships, assignments, submissions, per-test result metadata, contests, participants, contest problem snapshots and judge jobs.

The implementation does not claim that a production Runner, private object-storage adapter, or production worker deployment is ready. The API never compiles or executes student code.

## Problem lifecycle

1. A teacher or administrator creates a stable `Problem` identity.
2. The initial `ProblemVersion` is created as a draft. New revisions receive a new version number; published versions are treated as immutable.
3. Public samples and statement data are stored on the version.
4. A `TestPackage` stores only a restricted storage key, SHA-256 digest and manifest metadata. Hidden input files, expected outputs and reference solutions are not stored in ordinary problem rows or returned from student-facing problem APIs.
5. Publishing is intentionally blocked until storage integrity verification and independent problem review are implemented.

## Classroom and assignment lifecycle

- A classroom has one owning teacher; administrators may manage classrooms.
- Student membership is explicit, unique per classroom/student pair, and can be reactivated after removal.
- Assignments reference a pinned published problem version and enforce availability/deadline windows.
- Students can submit an assignment only while they are active members of the owning classroom.
- Teacher access is scoped to owned classrooms; administrators have platform-level access.

## Submission lifecycle

A submission stores the exact source snapshot, language identifier, problem-version reference and final judge summary. The legal worker transitions are:

`queued -> compiling -> judging -> terminal result`

- Terminal submissions cannot be reopened. A retry is a new submission.
- Submission creation writes the source snapshot and a pending `JudgeJob` in one transaction.
- Workers claim jobs with row-level `SKIP LOCKED` and a fresh lease token.
- Heartbeats, bounded retries and expired-lease recovery are supported.
- Final result, per-test metadata and completed job state are written atomically only by the current lease holder.
- Student-facing detail returns status, score, resource use and approved public messages only. It never returns hidden input, expected output, test package paths or runner internals.

## Contest lifecycle and scoring

- Teachers/admins create draft contests, select pinned published problem versions and schedule a contest with at least one problem.
- Public contests allow student registration before start. Private contests use explicit participant invitations.
- Contest owners can invite individual students or all active members of a classroom they own; duplicate invitations are idempotent and cross-teacher classroom access is denied.
- Bulk invitations may re-register withdrawn participants but never silently reinstate disqualified participants; the result reports excluded disqualifications.
- Contest statements are available to owners during setup and to registered participants only after the contest begins.
- Submissions are accepted only from registered participants, for selected problems, inside the contest time window.
- Contest standings are calculated from finalized submissions; the current implementation calculates standings on read rather than relying on an asynchronous materialized leaderboard.
- OI mode retains each participant's best score per problem, caps it at the configured maximum and sums scores. Partial scoring and all-or-nothing problems are supported.
- ACM/ICPC mode ranks by solved count descending, then penalty ascending. A solved problem contributes accepted elapsed time plus the configured penalty for each unsuccessful eligible attempt before acceptance. Compile and system errors do not add wrong-attempt penalty.
- Custom mode supports a validated ordered list of `total_score`, `solved_count` and `penalty_seconds`.
- Equal configured ranking values share a competition rank (1, 1, 3).
- Contest freeze hides submissions made during the freeze window from participant standings; owners/admins can inspect the full scoreboard. Final standings are unfreezed after the contest ends.
- The scoreboard includes total score, solved count, total penalty and per-problem score/attempt details.

Scoring functions are deterministic calculations over finalized judge outcomes. They do not execute student programs.

## Security boundaries

- The API process must never compile or execute student source code.
- Runner/worker processes must be isolated separately, non-root, resource-limited and default-deny network access. Container isolation alone is not considered a sufficient production security boundary.
- Hidden tests and expected outputs must be accessible only to the restricted judge execution identity.
- A database row or client-provided status field must never be treated as proof that a test package has been verified.
- Role authorization and ownership checks belong in service/API layers; foreign keys and database constraints provide additional integrity, not a replacement for authorization.
- Public judge messages must be deliberately curated; never copy student-controlled output or hidden test data into a public diagnostic.

## Current implementation boundary

Implemented:
- SQLAlchemy domain models and Alembic migrations.
- Draft problem creation, versioning and role-aware problem reads; publishing remains gated.
- Teacher-owned classroom creation, student membership and assignment APIs.
- Contest creation, problem selection, scheduling, public registration, private invitations, problem visibility, freeze policy, OI/ACM/custom standings and an immutable scoring-algorithm version snapshot.
- Per-problem contest score breakdowns; unsupported scoring versions fail closed instead of being silently recalculated with newer semantics.
- C++17 submission creation, ownership-aware history and same-transaction judge outbox creation.
- Atomic submission status transitions and lease-token-based queue claim/retry/recovery/result persistence.
- Safe per-test result metadata returned from authorized submission detail.
- Automated tests for domain constraints, authorization, scoring, queue lease fencing and contest visibility.

Still required before real code execution:
- Private test-package storage adapter, cryptographic file verification and independent review/publishing workflow.
- Isolated Runner and worker process deployment, sandbox enforcement, resource monitoring and end-to-end queue-to-result execution.
- Security, concurrency, load and operational recovery testing.
