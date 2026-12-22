"""Orchestration boundary between the durable judge queue and an isolated Runner.

This module never executes submitted source code. Production deployments must inject a
Runner implementation backed by a separately isolated execution service. No unsafe
local subprocess fallback is provided.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal, Protocol
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain_models import ProblemVersion, Submission, TestPackage
from app.judge_queue import (
    ClaimedJudgeJob,
    JudgeResult,
    apply_judge_result,
    claim_next_judge_job,
    fail_judge_job,
    renew_judge_job_lease,
    requeue_expired_judge_jobs,
)
from app.test_package_service import (
    TestPackageStorage,
    VerifiedTestPackage,
    load_verified_test_package,
)

WorkerStage = Literal["compiling", "judging"]


@dataclass(frozen=True, slots=True)
class JudgeTask:
    job_id: UUID
    submission_id: UUID
    claim_token: UUID
    source_code: str
    language: str
    time_limit_ms: int
    memory_limit_mb: int
    test_package: VerifiedTestPackage


def _validate_result_for_task(task: JudgeTask, result: JudgeResult) -> None:
    """Fence authenticated Runner output against the immutable test manifest."""
    if result.status in {"compile_error", "system_error"}:
        if result.score != 0 or result.test_results:
            raise ValueError("pre-execution failures cannot award scores or include test results")
        return

    expected_scores = {test.index: test.score for test in task.test_package.manifest.tests}
    actual_indexes = {item.test_index for item in result.test_results}
    if actual_indexes != set(expected_scores):
        raise ValueError("Runner result must contain exactly one result for every test case")
    if any(item.status in {"compile_error", "system_error"} for item in result.test_results):
        raise ValueError("compile and system errors must be reported as submission-level verdicts")
    if any(item.score > expected_scores[item.test_index] for item in result.test_results):
        raise ValueError("Runner awarded more than the configured score for a test case")
    if result.score != sum(item.score for item in result.test_results):
        raise ValueError("aggregate score does not equal the sum of per-test scores")
    if result.status == "accepted":
        if any(item.status != "accepted" for item in result.test_results):
            raise ValueError("accepted result contains a non-accepted test case")
        if result.score != sum(expected_scores.values()):
            raise ValueError("accepted result does not award the full configured score")
    elif all(item.status == "accepted" for item in result.test_results):
        raise ValueError("non-accepted result cannot contain only accepted test cases")


class Runner(Protocol):
    """Trusted adapter to a separately isolated C++ execution service."""

    def judge(
        self,
        task: JudgeTask,
        *,
        heartbeat: Callable[[WorkerStage | None], bool],
    ) -> JudgeResult:
        """Compile and judge the task; call heartbeat during long-running work."""
        ...


class LeaseLostError(RuntimeError):
    """Raised when the current worker no longer owns its job lease."""


class RunnerExecutionError(RuntimeError):
    """Raised when the isolated Runner cannot safely complete a task."""


def _load_task(
    session: Session,
    claim: ClaimedJudgeJob,
    storage: TestPackageStorage,
) -> JudgeTask:
    submission = session.get(Submission, claim.submission_id)
    if submission is None:
        raise ValueError("submission does not exist")
    version = session.get(ProblemVersion, submission.problem_version_id)
    if version is None:
        raise ValueError("problem version does not exist")
    package = session.scalar(
        select(TestPackage).where(TestPackage.problem_version_id == version.id)
    )
    if package is None or package.status != "verified" or package.review_status != "approved":
        raise ValueError("problem version has no approved verified test package")

    verified_package = load_verified_test_package(
        storage,
        storage_key=package.storage_key,
        expected_sha256=package.sha256,
        expected_problem_version_id=version.id,
    )
    return JudgeTask(
        job_id=claim.job_id,
        submission_id=submission.id,
        claim_token=claim.claim_token,
        source_code=submission.source_code,
        language=submission.language,
        time_limit_ms=version.time_limit_ms,
        memory_limit_mb=version.memory_limit_mb,
        test_package=verified_package,
    )


def process_one_judge_job(
    session_factory: Callable[[], Session],
    storage: TestPackageStorage,
    runner: Runner,
    *,
    max_attempts: int = 3,
    retry_delay_seconds: int = 15,
) -> bool:
    """Claim and process one job; return False only when the queue is empty.

    The claim is committed before any package I/O or Runner call. Every heartbeat
    opens its own database session, renews the claim token, and optionally advances
    the visible submission stage. A stale worker cannot persist a result.
    """
    with session_factory() as session:
        requeue_expired_judge_jobs(session, max_attempts=max_attempts)
        claim = claim_next_judge_job(session)
        session.commit()
        if claim is None:
            return False

    try:
        with session_factory() as session:
            task = _load_task(session, claim, storage)
    except Exception:  # noqa: BLE001 - release the lease on any adapter/storage failure.
        with session_factory() as session:
            fail_judge_job(
                session,
                claim.job_id,
                claim.claim_token,
                error="Test package or submission validation failed.",
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
            )
            session.commit()
        return True

    def heartbeat(stage: WorkerStage | None = None) -> bool:
        with session_factory() as session:
            renewed = renew_judge_job_lease(
                session,
                claim.job_id,
                claim.claim_token,
            )
            if not renewed:
                session.rollback()
                return False
            if stage is not None:
                submission = session.get(Submission, claim.submission_id)
                if submission is None or submission.status not in {
                    "queued",
                    "compiling",
                    "judging",
                }:
                    session.rollback()
                    return False
                submission.status = stage
            session.commit()
            return True

    try:
        if not heartbeat("compiling"):
            raise LeaseLostError("judge job lease is no longer current")
        result = runner.judge(task, heartbeat=heartbeat)
        if not isinstance(result, JudgeResult):
            raise TypeError("Runner returned an invalid result type")
        _validate_result_for_task(task, result)
        with session_factory() as session:
            apply_judge_result(
                session,
                claim.job_id,
                claim.claim_token,
                result,
            )
            session.commit()
    except LeaseLostError:
        # Release only if this token is still current. A newer lease holder is untouched.
        with session_factory() as session:
            fail_judge_job(
                session,
                claim.job_id,
                claim.claim_token,
                error="Worker lease was lost or shutdown was requested.",
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
            )
            session.commit()
        return True
    except Exception:  # noqa: BLE001 - release or recover the lease after any Runner failure.
        # Do not leak compiler output, paths, tokens, or exception text to the queue.
        # Unexpected adapter errors must still release the lease for retry/recovery.
        with session_factory() as session:
            fail_judge_job(
                session,
                claim.job_id,
                claim.claim_token,
                error="Isolated Runner failed to complete the judge task.",
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
            )
            session.commit()
    return True
