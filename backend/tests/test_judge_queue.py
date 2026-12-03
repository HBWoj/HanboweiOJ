import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import domain_models  # noqa: F401 - register domain tables
from app.db import Base
from app.domain_models import JudgeJob, Problem, ProblemVersion, Submission
from app.judge_queue import (
    claim_next_judge_job,
    complete_judge_job,
    fail_judge_job,
    renew_judge_job_lease,
    requeue_expired_judge_jobs,
)
from app.models import User


def create_job(session: Session) -> tuple[Submission, JudgeJob]:
    user = User(
        username="queueuser",
        display_name="Queue User",
        password_hash="test-hash",
        role="student",
    )
    session.add(user)
    session.flush()
    problem = Problem(slug="queue-problem", title="Queue Problem", status="published")
    session.add(problem)
    session.flush()
    version = ProblemVersion(
        problem_id=problem.id,
        version=1,
        statement_md="Statement",
        input_format="Input",
        output_format="Output",
        constraints_text="Constraints",
        status="published",
    )
    session.add(version)
    session.flush()
    submission = Submission(
        user_id=user.id,
        problem_version_id=version.id,
        language="cpp17",
        source_code="int main() { return 0; }",
        status="queued",
    )
    session.add(submission)
    session.flush()
    job = JudgeJob(submission_id=submission.id, status="pending", attempts=0)
    session.add(job)
    session.flush()
    return submission, job


def setup_database():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    return engine


def test_job_can_be_claimed_only_once_until_released():
    engine = setup_database()
    with Session(engine) as session:
        _submission, job = create_job(session)
        job_id = job.id
        session.commit()

        claim = claim_next_judge_job(session)
        assert claim is not None
        assert claim.job_id == job_id
        assert claim.attempts == 1
        session.commit()

        assert claim_next_judge_job(session) is None
        saved = session.get(JudgeJob, job_id)
        assert saved is not None
        assert saved.status == "claimed"
        assert saved.claim_token == claim.claim_token
    engine.dispose()


def test_failed_job_can_retry_and_stale_lease_cannot_complete_it():
    engine = setup_database()
    with Session(engine) as session:
        _submission, job = create_job(session)
        job_id = job.id
        session.commit()

        first = claim_next_judge_job(session)
        assert first is not None
        assert fail_judge_job(
            session,
            first.job_id,
            first.claim_token,
            error="temporary runner unavailable",
            max_attempts=2,
            retry_delay_seconds=0,
        )
        session.commit()

        second = claim_next_judge_job(session)
        assert second is not None
        assert second.attempts == 2
        assert not complete_judge_job(session, job_id, first.claim_token)
        assert complete_judge_job(session, job_id, second.claim_token)
        session.commit()

        saved = session.get(JudgeJob, job_id)
        assert saved is not None
        assert saved.status == "completed"
        assert saved.claim_token is None
    engine.dispose()


def test_expired_lease_is_requeued_with_a_new_token():
    engine = setup_database()
    with Session(engine) as session:
        _submission, job = create_job(session)
        job_id = job.id
        session.commit()

        start = datetime.now(UTC)
        first = claim_next_judge_job(session, now=start)
        assert first is not None
        session.commit()

        recovered = requeue_expired_judge_jobs(
            session,
            lease_seconds=30,
            max_attempts=3,
            now=start + timedelta(seconds=31),
        )
        assert recovered == 1
        session.commit()

        second = claim_next_judge_job(session, now=start + timedelta(seconds=32))
        assert second is not None
        assert second.job_id == job_id
        assert second.claim_token != first.claim_token
        assert not complete_judge_job(session, job_id, first.claim_token)
        assert complete_judge_job(session, job_id, second.claim_token)
        session.commit()
    engine.dispose()


def test_retry_limit_marks_job_failed_and_submission_system_error():
    engine = setup_database()
    with Session(engine) as session:
        submission, job = create_job(session)
        submission_id = submission.id
        session.commit()

        claim = claim_next_judge_job(session)
        assert claim is not None
        assert fail_judge_job(
            session,
            claim.job_id,
            claim.claim_token,
            error="runner failed",
            max_attempts=1,
        )
        session.commit()

        saved_job = session.get(JudgeJob, job.id)
        saved_submission = session.get(Submission, submission_id)
        assert saved_job is not None
        assert saved_submission is not None
        assert saved_job.status == "failed"
        assert saved_submission.status == "system_error"
        assert saved_submission.judged_at is not None
    engine.dispose()


def test_invalid_retry_policy_is_rejected():
    engine = setup_database()
    with Session(engine) as session:
        with pytest.raises(ValueError):
            requeue_expired_judge_jobs(session, lease_seconds=0)
        with pytest.raises(ValueError):
            fail_judge_job(
                session,
                job_id=uuid.uuid4(),
                claim_token=__import__("uuid").uuid4(),
                error="x",
                max_attempts=0,
            )
    engine.dispose()


def test_heartbeat_extends_lease_and_rejects_old_claim_tokens():
    engine = setup_database()
    with Session(engine) as session:
        _submission, _job = create_job(session)
        session.commit()

        start = datetime.now(UTC)
        claim = claim_next_judge_job(session, now=start)
        assert claim is not None
        session.commit()

        assert renew_judge_job_lease(
            session,
            claim.job_id,
            claim.claim_token,
            now=start + timedelta(seconds=25),
        )
        session.commit()

        recovered = requeue_expired_judge_jobs(
            session,
            lease_seconds=30,
            max_attempts=3,
            now=start + timedelta(seconds=31),
        )
        assert recovered == 0
        assert not renew_judge_job_lease(
            session,
            claim.job_id,
            uuid.uuid4(),
            now=start + timedelta(seconds=32),
        )
    engine.dispose()
