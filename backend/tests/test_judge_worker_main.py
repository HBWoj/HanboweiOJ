import hashlib
import io
import json
import zipfile

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.domain_models import JudgeJob, Problem, ProblemVersion, Submission, TestPackage
from app.judge_worker import LeaseLostError
from app.judge_worker_main import _worker_database_url, run_worker_loop
from app.models import User


class StopAfterWait:
    def __init__(self):
        self.stopped = False
        self.waits = []

    def should_stop(self):
        return self.stopped

    def wait(self, seconds):
        self.waits.append(seconds)
        self.stopped = True


def test_worker_loop_waits_when_queue_is_empty_and_stops_cleanly(monkeypatch):
    calls = []
    stop = StopAfterWait()

    def empty_queue(*args, **kwargs):
        calls.append((args, kwargs))
        return False

    monkeypatch.setattr("app.judge_worker_main.process_one_judge_job", empty_queue)
    run_worker_loop(
        lambda: None,
        None,
        None,
        should_stop=stop.should_stop,
        wait=stop.wait,
        idle_poll_seconds=0.25,
    )

    assert len(calls) == 1
    assert stop.waits == [0.25]


class MemoryStorage:
    def __init__(self, payload):
        self.payload = payload

    def get(self, storage_key, *, expected_sha256):
        assert hashlib.sha256(self.payload).hexdigest() == expected_sha256
        return self.payload


class StopSignal:
    def __init__(self):
        self.stopped = False

    def should_stop(self):
        return self.stopped

    def wait(self, seconds):
        self.stopped = True


class ShutdownRunner:
    def __init__(self, stop_signal):
        self.stop_signal = stop_signal

    def judge(self, task, *, heartbeat):
        self.stop_signal.stopped = True
        assert not heartbeat("judging")
        raise LeaseLostError("shutdown requested")


def test_worker_shutdown_cancels_runner_and_releases_current_lease():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = Session(engine)
    teacher = User(
        username="shutdownteacher",
        display_name="Shutdown Teacher",
        password_hash="test-hash",
        role="teacher",
    )
    student = User(
        username="shutdownstudent",
        display_name="Shutdown Student",
        password_hash="test-hash",
        role="student",
    )
    session.add_all([teacher, student])
    session.flush()
    problem = Problem(
        slug="shutdown-sample",
        title="Shutdown Sample",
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
    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version.id),
        "tests": [{"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest).encode())
        archive.writestr("tests/1.in", b"1 2\n")
        archive.writestr("tests/1.out", b"3\n")
    package_bytes = output.getvalue()
    checksum = hashlib.sha256(package_bytes).hexdigest()
    session.add(
        TestPackage(
            problem_version_id=version.id,
            storage_key=f"sha256/{checksum[:2]}/{checksum}.zip",
            sha256=checksum,
            manifest={"schema_version": 1, "test_count": 1, "total_score": 100},
            status="verified",
            review_status="approved",
        )
    )
    submission = Submission(
        user_id=student.id,
        problem_version_id=version.id,
        language="cpp17",
        source_code="int main() {}",
        status="queued",
    )
    session.add(submission)
    session.flush()
    job = JudgeJob(submission_id=submission.id, status="pending", attempts=0)
    session.add(job)
    session.commit()
    stop_signal = StopSignal()

    try:
        run_worker_loop(
            lambda: Session(engine),
            MemoryStorage(package_bytes),
            ShutdownRunner(stop_signal),
            should_stop=stop_signal.should_stop,
            wait=stop_signal.wait,
        )
        saved_job = session.get(JudgeJob, job.id)
        saved_submission = session.get(Submission, submission.id)
        assert saved_job.status == "pending"
        assert saved_job.claim_token is None
        assert saved_job.attempts == 1
        assert saved_submission.status == "compiling"
    finally:
        session.close()
        engine.dispose()


def test_worker_database_url_requires_a_dedicated_postgres_role(monkeypatch):
    monkeypatch.setenv(
        "JUDGE_WORKER_DATABASE_URL",
        "postgresql+psycopg://hanbowei_judge_worker:secret@db:5432/hanbowei",
    )
    monkeypatch.setenv("APP_DATABASE_USERNAME", "hanbowei")
    assert _worker_database_url().startswith("postgresql+psycopg://")


def test_worker_database_url_rejects_the_api_database_role(monkeypatch):
    monkeypatch.setenv(
        "JUDGE_WORKER_DATABASE_URL",
        "postgresql+psycopg://hanbowei:secret@db:5432/hanbowei",
    )
    monkeypatch.setenv("APP_DATABASE_USERNAME", "hanbowei")
    with pytest.raises(RuntimeError, match="separate from the API role"):
        _worker_database_url()


def test_worker_database_url_rejects_sqlite(monkeypatch):
    monkeypatch.setenv("JUDGE_WORKER_DATABASE_URL", "sqlite:///./worker.db")
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        _worker_database_url()


def test_worker_database_url_rejects_an_unrestricted_database_role(monkeypatch):
    monkeypatch.setenv(
        "JUDGE_WORKER_DATABASE_URL",
        "postgresql+psycopg://postgres:secret@db:5432/hanbowei",
    )
    monkeypatch.setenv("APP_DATABASE_USERNAME", "hanbowei")
    with pytest.raises(RuntimeError, match="dedicated hanbowei_judge_worker role"):
        _worker_database_url()
