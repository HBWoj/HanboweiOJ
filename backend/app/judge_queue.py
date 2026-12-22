"""Transactional database-backed judge queue primitives.

A worker must commit a claim before dispatching work. The claim token is a lease
identity: a worker whose lease expired cannot complete a job after it was re-claimed.
This module does not execute source code or implement a Runner.
"""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.domain_models import ContestProblem, JudgeJob, Submission, SubmissionTestResult


@dataclass(frozen=True, slots=True)
class ClaimedJudgeJob:
    job_id: uuid.UUID
    submission_id: uuid.UUID
    claim_token: uuid.UUID
    attempts: int


def _now(value: datetime | None = None) -> datetime:
    result = value or datetime.now(UTC)
    return result.replace(tzinfo=UTC) if result.tzinfo is None else result


def claim_next_judge_job(
    session: Session,
    now: datetime | None = None,
) -> ClaimedJudgeJob | None:
    """Claim the oldest due pending job using row-level skip-locked semantics."""
    current_time = _now(now)
    job = session.scalar(
        select(JudgeJob)
        .where(
            JudgeJob.status == "pending",
            JudgeJob.available_at <= current_time,
        )
        .order_by(JudgeJob.created_at, JudgeJob.id)
        .with_for_update(skip_locked=True)
        .limit(1)
    )
    if job is None:
        return None

    token = uuid.uuid4()
    job.status = "claimed"
    job.locked_at = current_time
    job.claim_token = token
    job.attempts += 1
    job.last_error = None
    session.flush()
    return ClaimedJudgeJob(
        job_id=job.id,
        submission_id=job.submission_id,
        claim_token=token,
        attempts=job.attempts,
    )


def complete_judge_job(
    session: Session,
    job_id: uuid.UUID,
    claim_token: uuid.UUID,
    now: datetime | None = None,
) -> bool:
    """Complete a job only for the worker holding its current lease token."""
    result = session.execute(
        update(JudgeJob)
        .where(
            JudgeJob.id == job_id,
            JudgeJob.status == "claimed",
            JudgeJob.claim_token == claim_token,
        )
        .values(
            status="completed",
            completed_at=_now(now),
            locked_at=None,
            claim_token=None,
            updated_at=func.now(),
        )
        .execution_options(synchronize_session=False)
    )
    return result.rowcount == 1


def fail_judge_job(
    session: Session,
    job_id: uuid.UUID,
    claim_token: uuid.UUID,
    *,
    error: str,
    max_attempts: int = 3,
    retry_delay_seconds: int = 15,
    now: datetime | None = None,
) -> bool:
    """Release a claimed job for retry, or mark it failed after the retry limit."""
    if (
        type(max_attempts) is not int
        or max_attempts < 1
        or type(retry_delay_seconds) is not int
        or retry_delay_seconds < 0
    ):
        raise ValueError("invalid retry policy")
    current_time = _now(now)
    job = session.scalar(
        select(JudgeJob)
        .where(
            JudgeJob.id == job_id,
            JudgeJob.status == "claimed",
            JudgeJob.claim_token == claim_token,
        )
        .with_for_update()
    )
    if job is None:
        return False

    job.last_error = error[:500]
    job.locked_at = None
    job.claim_token = None
    if job.attempts >= max_attempts:
        job.status = "failed"
        session.execute(
            update(Submission)
            .where(
                Submission.id == job.submission_id,
                Submission.status.in_(("queued", "compiling", "judging")),
            )
            .values(status="system_error", judged_at=func.now())
        )
    else:
        job.status = "pending"
        job.available_at = current_time + timedelta(seconds=retry_delay_seconds)
    session.flush()
    return True


def requeue_expired_judge_jobs(
    session: Session,
    *,
    lease_seconds: int = 120,
    max_attempts: int = 3,
    now: datetime | None = None,
) -> int:
    """Recover expired worker leases; exhausted jobs become terminal system errors."""
    if (
        type(lease_seconds) is not int
        or lease_seconds < 1
        or type(max_attempts) is not int
        or max_attempts < 1
    ):
        raise ValueError("lease_seconds and max_attempts must be positive integers")
    current_time = _now(now)
    cutoff = current_time - timedelta(seconds=lease_seconds)
    expired: Sequence[JudgeJob] = session.scalars(
        select(JudgeJob)
        .where(
            JudgeJob.status == "claimed",
            JudgeJob.locked_at.is_not(None),
            JudgeJob.locked_at <= cutoff,
        )
        .with_for_update(skip_locked=True)
    ).all()

    for job in expired:
        job.locked_at = None
        job.claim_token = None
        if job.attempts >= max_attempts:
            job.status = "failed"
            job.last_error = "Worker lease expired; retry limit reached."
            session.execute(
                update(Submission)
                .where(
                    Submission.id == job.submission_id,
                    Submission.status.in_(("queued", "compiling", "judging")),
                )
                .values(status="system_error", judged_at=func.now())
            )
        else:
            job.status = "pending"
            job.available_at = current_time
            job.last_error = "Worker lease expired; job requeued."
    session.flush()
    return len(expired)


def renew_judge_job_lease(
    session: Session,
    job_id: uuid.UUID,
    claim_token: uuid.UUID,
    now: datetime | None = None,
) -> bool:
    """Extend a running worker lease only when its claim token is still current."""
    result = session.execute(
        update(JudgeJob)
        .where(
            JudgeJob.id == job_id,
            JudgeJob.status == "claimed",
            JudgeJob.claim_token == claim_token,
        )
        .values(locked_at=_now(now), updated_at=func.now())
        .execution_options(synchronize_session=False)
    )
    return result.rowcount == 1


_FINAL_STATUSES = frozenset(
    {
        "accepted",
        "wrong_answer",
        "time_limit_exceeded",
        "memory_limit_exceeded",
        "runtime_error",
        "compile_error",
        "system_error",
    }
)


@dataclass(frozen=True, slots=True)
class JudgeTestCaseResult:
    """Safe per-test metadata; never contains hidden input or expected output."""

    test_index: int
    status: str
    score: int = 0
    time_used_ms: int | None = None
    memory_used_kb: int | None = None
    public_message: str | None = None

    def __post_init__(self) -> None:
        if type(self.test_index) is not int or self.test_index < 1:
            raise ValueError("test index must be a positive integer")
        if not isinstance(self.status, str) or self.status not in _FINAL_STATUSES:
            raise ValueError("invalid terminal test status")
        if type(self.score) is not int or self.score < 0:
            raise ValueError("test score must be a nonnegative integer")
        if self.time_used_ms is not None and (
            type(self.time_used_ms) is not int or self.time_used_ms < 0
        ):
            raise ValueError("test time must be a nonnegative integer")
        if self.memory_used_kb is not None and (
            type(self.memory_used_kb) is not int or self.memory_used_kb < 0
        ):
            raise ValueError("test memory must be a nonnegative integer")
        if self.public_message is not None and (
            not isinstance(self.public_message, str) or len(self.public_message) > 2000
        ):
            raise ValueError("test public message must be a string of at most 2000 characters")


@dataclass(frozen=True, slots=True)
class JudgeResult:
    """Validated terminal result produced by a separately isolated Runner."""

    status: str
    score: int
    time_used_ms: int | None = None
    memory_used_kb: int | None = None
    public_message: str | None = None
    test_results: tuple[JudgeTestCaseResult, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.status, str) or self.status not in _FINAL_STATUSES:
            raise ValueError("judge result must use a terminal status")
        if type(self.score) is not int or self.score < 0:
            raise ValueError("judge score must be a nonnegative integer")
        if self.time_used_ms is not None and (
            type(self.time_used_ms) is not int or self.time_used_ms < 0
        ):
            raise ValueError("judge time must be a nonnegative integer")
        if self.memory_used_kb is not None and (
            type(self.memory_used_kb) is not int or self.memory_used_kb < 0
        ):
            raise ValueError("judge memory must be a nonnegative integer")
        if not isinstance(self.test_results, tuple) or any(
            not isinstance(item, JudgeTestCaseResult) for item in self.test_results
        ):
            raise ValueError("test results must be a tuple of validated test results")
        indexes = [item.test_index for item in self.test_results]
        if len(indexes) != len(set(indexes)):
            raise ValueError("test result indexes must be unique")
        if self.status == "accepted" and any(
            item.status != "accepted" for item in self.test_results
        ):
            raise ValueError("an accepted result cannot contain a failed test case")
        if self.status == "system_error" and (self.score != 0 or self.test_results):
            raise ValueError("system errors cannot award scores or contain test results")
        if self.status == "compile_error" and self.test_results:
            raise ValueError("compile errors cannot contain executed test results")
        if self.public_message is not None and (
            not isinstance(self.public_message, str) or len(self.public_message) > 2000
        ):
            raise ValueError("public judge message must be a string of at most 2000 characters")


def apply_judge_result(
    session: Session,
    job_id: uuid.UUID,
    claim_token: uuid.UUID,
    result: JudgeResult,
    now: datetime | None = None,
) -> bool:
    """Atomically persist a terminal result only for the current worker lease.

    The caller must commit the transaction after this function returns. A stale
    worker cannot overwrite a newer worker's result because the lease token is
    checked while the job row is locked.
    """
    current_time = _now(now)
    job = session.scalar(
        select(JudgeJob)
        .where(
            JudgeJob.id == job_id,
            JudgeJob.status == "claimed",
            JudgeJob.claim_token == claim_token,
        )
        .with_for_update()
    )
    if job is None:
        return False

    submission = session.scalar(
        select(Submission).where(Submission.id == job.submission_id).with_for_update()
    )
    if submission is None:
        job.status = "failed"
        job.last_error = "Submission no longer exists."
        job.locked_at = None
        job.claim_token = None
        session.flush()
        return False

    if submission.status not in {"queued", "compiling", "judging"}:
        # Do not overwrite an outcome written by another trusted process.
        job.status = "completed"
        job.completed_at = current_time
        job.locked_at = None
        job.claim_token = None
        session.flush()
        return False

    max_score = 100
    if submission.contest_id is not None:
        contest_max_score = session.scalar(
            select(ContestProblem.max_score).where(
                ContestProblem.contest_id == submission.contest_id,
                ContestProblem.problem_version_id == submission.problem_version_id,
            )
        )
        if contest_max_score is None:
            raise ValueError("contest submission has no matching contest problem")
        max_score = contest_max_score
    if result.score > max_score or any(item.score > max_score for item in result.test_results):
        raise ValueError("judge result score exceeds the configured maximum")

    submission.status = result.status
    submission.score = result.score
    submission.time_used_ms = result.time_used_ms
    submission.memory_used_kb = result.memory_used_kb
    submission.public_message = (
        result.public_message[:2000] if result.public_message is not None else None
    )
    submission.judged_at = current_time

    for item in result.test_results:
        session.add(
            SubmissionTestResult(
                submission_id=submission.id,
                test_index=item.test_index,
                status=item.status,
                score=item.score,
                time_used_ms=item.time_used_ms,
                memory_used_kb=item.memory_used_kb,
                public_message=(
                    item.public_message[:2000] if item.public_message is not None else None
                ),
            )
        )

    job.status = "completed"
    job.completed_at = current_time
    job.locked_at = None
    job.claim_token = None
    job.last_error = None
    session.flush()
    return True
