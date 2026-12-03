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

from app.domain_models import JudgeJob, Submission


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
    if max_attempts < 1 or retry_delay_seconds < 0:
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
    if lease_seconds < 1 or max_attempts < 1:
        raise ValueError("lease_seconds and max_attempts must be positive")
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
