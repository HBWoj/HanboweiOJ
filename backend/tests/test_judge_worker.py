import hashlib
import io
import json
import zipfile
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.domain_models import (
    JudgeJob,
    Problem,
    ProblemVersion,
    Submission,
)
from app.domain_models import TestPackage as ProblemTestPackage
from app.judge_queue import JudgeResult, JudgeTestCaseResult
from app.judge_worker import process_one_judge_job
from app.models import User


class MemoryStorage:
    def __init__(self, payload: bytes):
        self.payload = payload

    def get(self, storage_key: str, *, expected_sha256: str) -> bytes:
        assert hashlib.sha256(self.payload).hexdigest() == expected_sha256
        return self.payload


class SuccessfulRunner:
    def __init__(self):
        self.stages = []

    def judge(self, task, *, heartbeat):
        assert task.language == "cpp17"
        assert "int main" in task.source_code
        assert task.time_limit_ms == 1000
        assert task.memory_limit_mb == 128
        assert len(task.test_package.manifest.tests) == 1
        assert heartbeat("judging")
        self.stages.append("judging")
        return JudgeResult(
            status="accepted",
            score=100,
            time_used_ms=12,
            memory_used_kb=2048,
            test_results=(
                JudgeTestCaseResult(
                    test_index=1,
                    status="accepted",
                    score=100,
                    time_used_ms=12,
                    memory_used_kb=2048,
                ),
            ),
        )


def make_test_package(version_id):
    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version_id),
        "tests": [{"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest).encode())
        archive.writestr("tests/1.in", b"1 2\n")
        archive.writestr("tests/1.out", b"3\n")
    return output.getvalue()


def setup_worker_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = Session(engine)
    teacher = User(
        username="workerteacher",
        display_name="Worker Teacher",
        password_hash="test-hash",
        role="teacher",
    )
    student = User(
        username="workerstudent",
        display_name="Worker Student",
        password_hash="test-hash",
        role="student",
    )
    session.add_all([teacher, student])
    session.flush()
    problem = Problem(
        slug="worker-sample",
        title="Worker Sample",
        owner_id=teacher.id,
        status="published",
    )
    session.add(problem)
    session.flush()
    version = ProblemVersion(
        problem_id=problem.id,
        version=1,
        statement_md="题面",
        input_format="输入",
        output_format="输出",
        constraints_text="范围",
        time_limit_ms=1000,
        memory_limit_mb=128,
        status="published",
    )
    session.add(version)
    session.flush()
    archive = make_test_package(version.id)
    checksum = hashlib.sha256(archive).hexdigest()
    package = ProblemTestPackage(
        problem_version_id=version.id,
        storage_key=f"sha256/{checksum[:2]}/{checksum}.zip",
        sha256=checksum,
        manifest={"schema_version": 1, "test_count": 1, "total_score": 100},
        status="verified",
        review_status="approved",
    )
    submission = Submission(
        user_id=student.id,
        problem_version_id=version.id,
        language="cpp17",
        source_code="#include <iostream>\nint main(){std::cout << 3;}",
        status="queued",
    )
    session.add_all([package, submission])
    session.flush()
    job = JudgeJob(submission_id=submission.id, status="pending", attempts=0)
    session.add(job)
    session.commit()
    return engine, session, submission.id, job.id, archive


def test_worker_claims_verifies_runs_and_persists_result():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        runner = SuccessfulRunner()
        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            runner,
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "accepted"
        assert saved_submission.score == 100
        assert saved_job.status == "completed"
        assert saved_job.claim_token is None
        assert runner.stages == ["judging"]
    finally:
        session.close()
        engine.dispose()


def test_worker_returns_false_when_queue_is_empty():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    try:
        assert not process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(b"unused"),
            SuccessfulRunner(),
        )
    finally:
        engine.dispose()


def test_worker_does_not_run_without_an_approved_test_package():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        package = session.scalar(select(ProblemTestPackage))
        package.review_status = "rejected"
        session.commit()
        runner = SuccessfulRunner()

        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            runner,
            max_attempts=1,
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "system_error"
        assert saved_job.status == "failed"
        assert runner.stages == []
    finally:
        session.close()
        engine.dispose()


def test_worker_recovers_expired_lease_before_claiming_next_job():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        job = session.get(JudgeJob, job_id)
        job.status = "claimed"
        job.attempts = 1
        job.locked_at = datetime.now(UTC) - timedelta(minutes=5)
        job.claim_token = uuid4()
        session.commit()

        runner = SuccessfulRunner()
        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            runner,
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "accepted"
        assert saved_job.status == "completed"
        assert saved_job.attempts == 2
    finally:
        session.close()
        engine.dispose()


class UnexpectedFailureRunner:
    def judge(self, task, *, heartbeat):
        assert heartbeat("judging")
        raise KeyError("private runner implementation detail")


def test_unexpected_runner_exception_releases_lease_without_leaking_details():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            UnexpectedFailureRunner(),
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "judging"
        assert saved_job.status == "pending"
        assert saved_job.attempts == 1
        assert saved_job.claim_token is None
        assert saved_job.last_error == "Isolated Runner failed to complete the judge task."
        assert "private runner" not in saved_job.last_error
    finally:
        session.close()
        engine.dispose()


class StaleLeaseRunner:
    def __init__(self, engine, job_id):
        self.engine = engine
        self.job_id = job_id
        self.new_token = uuid4()

    def judge(self, task, *, heartbeat):
        assert heartbeat("judging")
        with Session(self.engine) as session:
            job = session.get(JudgeJob, self.job_id)
            job.claim_token = self.new_token
            job.locked_at = datetime.now(UTC)
            session.commit()
        return JudgeResult(
            status="accepted",
            score=100,
            time_used_ms=1,
            memory_used_kb=1024,
            test_results=(
                JudgeTestCaseResult(
                    test_index=1,
                    status="accepted",
                    score=100,
                    time_used_ms=1,
                    memory_used_kb=1024,
                ),
            ),
        )


def test_stale_worker_cannot_persist_result_after_lease_changes():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        runner = StaleLeaseRunner(engine, job_id)
        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            runner,
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "judging"
        assert saved_submission.score == 0
        assert saved_job.status == "claimed"
        assert saved_job.claim_token == runner.new_token
    finally:
        session.close()
        engine.dispose()


class InconsistentRunner:
    def judge(self, task, *, heartbeat):
        assert heartbeat("judging")
        return JudgeResult(
            status="accepted",
            score=100,
            time_used_ms=1,
            memory_used_kb=1024,
            test_results=(
                JudgeTestCaseResult(
                    test_index=1,
                    status="accepted",
                    score=99,
                    time_used_ms=1,
                    memory_used_kb=1024,
                ),
            ),
        )


def test_worker_rejects_runner_score_inconsistent_with_test_manifest():
    engine, session, submission_id, job_id, archive = setup_worker_database()
    try:
        assert process_one_judge_job(
            lambda: Session(engine),
            MemoryStorage(archive),
            InconsistentRunner(),
        )
        saved_submission = session.get(Submission, submission_id)
        saved_job = session.get(JudgeJob, job_id)
        assert saved_submission.status == "judging"
        assert saved_submission.score == 0
        assert saved_job.status == "pending"
        assert saved_job.claim_token is None
        assert saved_job.last_error == "Isolated Runner failed to complete the judge task."
    finally:
        session.close()
        engine.dispose()


class InfrastructureFailureAsTestVerdictRunner:
    def __init__(self, verdict):
        self.verdict = verdict

    def judge(self, task, *, heartbeat):
        assert heartbeat("judging")
        return JudgeResult(
            status="wrong_answer",
            score=0,
            test_results=(
                JudgeTestCaseResult(
                    test_index=1,
                    status=self.verdict,
                    score=0,
                ),
            ),
        )


def test_worker_rejects_submission_or_infrastructure_failures_as_test_verdicts():
    for verdict in ("compile_error", "system_error"):
        engine, session, submission_id, job_id, archive = setup_worker_database()
        try:
            assert process_one_judge_job(
                lambda engine=engine: Session(engine),
                MemoryStorage(archive),
                InfrastructureFailureAsTestVerdictRunner(verdict),
            )
            saved_submission = session.get(Submission, submission_id)
            saved_job = session.get(JudgeJob, job_id)
            assert saved_submission.status == "judging"
            assert saved_submission.score == 0
            assert saved_job.status == "pending"
            assert saved_job.last_error == "Isolated Runner failed to complete the judge task."
        finally:
            session.close()
            engine.dispose()
