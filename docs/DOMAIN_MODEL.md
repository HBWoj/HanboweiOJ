# OJ Domain Model and Data Boundaries

## Scope

The first domain-model increment introduces database foundations for problem authoring,
versioned statements, restricted test-package metadata, classes, assignments, submissions,
per-test results, contests, contest participants and score snapshots.

It does not claim that a judge runner, object-storage adapter, class/contest management API,
or asynchronous queue worker is implemented. Those are separate deliverables.

## Problem lifecycle

1. A teacher or administrator creates a stable `Problem` identity.
2. The initial `ProblemVersion` is created as a draft. New content revisions receive a
   new version number; a published version must remain immutable.
3. Public samples and statement data are stored on the version.
4. A `TestPackage` stores only a restricted storage key, SHA-256 digest and manifest
   metadata. Hidden input files, expected outputs and reference solutions are not stored
   in ordinary problem rows or returned from the student-facing problem API.
5. Publishing is intentionally blocked until storage integrity verification and independent
   problem review are implemented.

## Submission lifecycle

A submission stores the exact source snapshot, language identifier, problem-version
reference and final judge summary. The legal worker transitions are:

`queued -> compiling -> judging -> terminal result`

- `queued` may move to `compiling` or `system_error`.
- `compiling` may move to `judging`, `compile_error` or `system_error`.
- `judging` may move to one terminal verdict.
- Terminal submissions cannot be reopened. A retry is a new submission.

The transition helper uses a conditional database update on both submission ID and
expected status. This compare-and-set operation prevents two workers from both claiming
the same queued row. The caller owns the transaction.

## Contest scoring

- OI mode: for each participant and problem, retain the best score, cap it at the
  configured maximum, and sum problem scores. Partial scores are supported.
- ACM/ICPC mode: sort by solved count descending, then penalty ascending. A solved
  problem contributes its accepted elapsed time plus the configured penalty for each
  unsuccessful attempt before the accepted attempt. Attempts after acceptance do not add
  penalty.
- Custom mode: a validated ordered list of ranking fields can prioritize
  `total_score`, `solved_count` (descending), and `penalty_seconds` (ascending).
- Equal configured ranking values share a competition rank (1, 1, 3).
- Contest scoring functions are pure calculations over finalized judge outcomes. They do
  not run student programs or mutate persistent standings.

## Security boundaries

- The API process must never compile or execute student source code.
- Runner/worker processes must be isolated separately, non-root, resource-limited and
  default-deny network access. Container isolation alone is not considered a sufficient
  production security boundary.
- Hidden tests and expected outputs must be accessible only to the restricted judge
  execution identity.
- Student endpoints expose public samples and permitted result summaries only.
- A database row or a client-provided status field must never be treated as proof that a
  test package has been verified.
- Role authorization and ownership checks belong in service/API layers; foreign keys and
  database constraints provide additional integrity, not a replacement for authorization.

## Current implementation boundary

Implemented in this increment:
- SQLAlchemy domain models and Alembic migrations.
- Draft problem creation and role-aware problem visibility endpoints.
- Teacher-owned classroom creation, student membership and assignment APIs.
- Contest creation, problem selection, scheduling, public registration and live/final leaderboard APIs.
- C++17 submission creation, ownership-aware history reads and same-transaction judge outbox creation.
- Atomic submission status transitions and lease-token-based judge queue claim/retry/recovery primitives.
- Pure OI, ACM/ICPC and configurable ranking calculations with unit tests.

Still required before real contests or code execution can be enabled:
- Test-package storage adapter, hash verification and independent review workflow.
- Isolated Runner and worker process deployment, sandbox enforcement, resource monitoring and end-to-end queue-to-result execution.
- Isolated runner and worker with kill/retry/resource enforcement.
- Contest lifecycle, participant registration, contest problem snapshots, freeze policy,
  scoreboard persistence and contest APIs.
- Class membership and assignment APIs.
- End-to-end security, concurrency and load testing.
