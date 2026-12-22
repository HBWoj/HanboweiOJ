from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth_routes import _redis_client
from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    Contest,
    ContestParticipant,
    ContestProblem,
    JudgeJob,
    Problem,
    ProblemVersion,
    Submission,
    SubmissionTestResult,
)
from app.main import app
from app.models import User


class FakeRedis:
    def __init__(self):
        self.counts = {}
        self.fail = False

    def eval(self, _script, _numkeys, key, _limit, window_ms):
        if self.fail:
            raise RedisError("Redis unavailable")
        count = self.counts.get(key, 0) + 1
        self.counts[key] = count
        return [count, window_ms]


@pytest.fixture(autouse=True)
def submission_rate_limit_secret(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_SECRET", "test-rate-limit-secret-value-32-bytes")


def setup_client(username="submitstudent"):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    actor = User(
        username=username,
        display_name=username,
        password_hash="test-hash",
        role="student",
    )
    db.add(actor)
    db.commit()
    redis_client = FakeRedis()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: actor
    app.dependency_overrides[_redis_client] = lambda: redis_client
    return engine, db, actor, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def create_problem(db: Session, teacher: User | None = None, *, status="published"):
    problem = Problem(
        slug="submit-problem",
        title="提交测试题",
        owner_id=teacher.id if teacher else None,
        status=status,
    )
    db.add(problem)
    db.flush()
    version = ProblemVersion(
        problem_id=problem.id,
        version=1,
        statement_md="输出输入的整数。",
        input_format="一个整数。",
        output_format="一个整数。",
        constraints_text="整数范围。",
        status=status,
    )
    db.add(version)
    db.commit()
    return problem, version


def test_student_submission_creates_source_snapshot_and_durable_judge_job(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client()
    try:
        _problem, version = create_problem(db)
        response = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "source_code": "#include <iostream>\nint main(){std::cout << 1;}",
                "language": "cpp17",
            },
        )
        assert response.status_code == 202
        submission_id = UUID(response.json()["id"])

        submission = db.get(Submission, submission_id)
        assert submission is not None
        submission.public_message = "编译失败：请检查公开诊断信息。"
        db.commit()
        assert submission.user_id == student.id
        assert submission.status == "queued"
        assert "std::cout" in submission.source_code

        job = db.query(JudgeJob).one()
        assert job.submission_id == submission.id
        assert job.status == "pending"

        db.add_all(
            [
                SubmissionTestResult(
                    submission_id=submission.id,
                    test_index=1,
                    status="accepted",
                    score=50,
                    time_used_ms=4,
                    memory_used_kb=1024,
                    public_message="通过",
                ),
                SubmissionTestResult(
                    submission_id=submission.id,
                    test_index=2,
                    status="wrong_answer",
                    score=0,
                    time_used_ms=6,
                    memory_used_kb=2048,
                    public_message="答案不正确",
                ),
            ]
        )
        db.commit()

        detail = client.get(f"/api/v1/submissions/{submission_id}")
        assert detail.status_code == 200
        assert detail.json()["source_code"] == submission.source_code
        assert detail.json()["public_message"] == "编译失败：请检查公开诊断信息。"
        assert [item["status"] for item in detail.json()["test_results"]] == [
            "accepted",
            "wrong_answer",
        ]
        assert detail.json()["test_results"][0]["score"] == 50
        assert "input" not in detail.json()["test_results"][0]
        assert "expected_output" not in detail.json()["test_results"][0]
    finally:
        cleanup(engine, db)


def test_submission_rejects_source_code_over_utf8_byte_limit(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _student, client = setup_client("oversizedutf8student")
    try:
        _problem, version = create_problem(db)
        response = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "source_code": "😀" * 16_385,
            },
        )
        assert response.status_code == 422
        assert db.query(Submission).count() == 0
    finally:
        cleanup(engine, db)


def test_student_cannot_submit_unpublished_problem_or_blank_source(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _student, client = setup_client("draftsubmitstudent")
    try:
        _problem, version = create_problem(db, status="draft")
        hidden = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "source_code": "int main() {}",
            },
        )
        assert hidden.status_code == 404

        published_problem = Problem(slug="blank-source", title="Blank", status="published")
        db.add(published_problem)
        db.flush()
        published_version = ProblemVersion(
            problem_id=published_problem.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add(published_version)
        db.commit()

        blank = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(published_version.id),
                "source_code": "   ",
            },
        )
        assert blank.status_code == 422
    finally:
        cleanup(engine, db)


def test_assignment_submission_requires_active_class_membership(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("assignmentsubmitstudent")
    try:
        teacher = User(
            username="assignmentowner",
            display_name="Assignment Owner",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher)
        db.flush()
        _problem, version = create_problem(db, teacher)
        classroom = Classroom(teacher_id=teacher.id, name="Submit Class")
        db.add(classroom)
        db.flush()
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="练习作业",
            status="published",
        )
        db.add(assignment)
        db.commit()

        denied = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "assignment_id": str(assignment.id),
                "source_code": "int main() {}",
            },
        )
        assert denied.status_code == 404

        membership = ClassroomMembership(
            classroom_id=classroom.id,
            student_id=student.id,
            status="active",
        )
        db.add(membership)
        db.commit()
        payload = {
            "problem_version_id": str(version.id),
            "assignment_id": str(assignment.id),
            "source_code": "int main() {}",
        }
        allowed = client.post("/api/v1/submissions", json=payload)
        assert allowed.status_code == 202

        membership.status = "left"
        db.commit()
        left_member = client.post("/api/v1/submissions", json=payload)
        assert left_member.status_code == 404

        membership.status = "active"
        classroom.status = "archived"
        db.commit()
        archived_class = client.post("/api/v1/submissions", json=payload)
        assert archived_class.status_code == 404
    finally:
        cleanup(engine, db)


def test_assignment_submission_enforces_available_and_due_windows(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    fixed_now = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)
    monkeypatch.setattr("app.submission_routes._now", lambda: fixed_now)
    engine, db, student, client = setup_client("assignmentwindowstudent")
    try:
        teacher = User(
            username="assignmentwindowteacher",
            display_name="Assignment Window Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher)
        db.flush()
        _problem, version = create_problem(db, teacher)
        classroom = Classroom(teacher_id=teacher.id, name="Window Class")
        db.add(classroom)
        db.flush()
        db.add(
            ClassroomMembership(
                classroom_id=classroom.id,
                student_id=student.id,
                status="active",
            )
        )
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="限时作业",
            status="published",
            available_at=fixed_now + timedelta(hours=1),
            due_at=fixed_now + timedelta(hours=2),
        )
        db.add(assignment)
        db.commit()

        payload = {
            "problem_version_id": str(version.id),
            "assignment_id": str(assignment.id),
            "source_code": "int main() {}",
        }
        early = client.post("/api/v1/submissions", json=payload)
        assert early.status_code == 409
        assert early.json()["detail"] == "Assignment is not available yet."

        assignment.available_at = fixed_now - timedelta(hours=2)
        assignment.due_at = fixed_now - timedelta(seconds=1)
        db.commit()
        late = client.post("/api/v1/submissions", json=payload)
        assert late.status_code == 409
        assert late.json()["detail"] == "Assignment deadline has passed."

        # Opening exactly now is inclusive; keep due_at strictly later to
        # satisfy the assignment's database invariant.
        assignment.available_at = fixed_now
        assignment.due_at = fixed_now + timedelta(hours=1)
        db.commit()
        on_open = client.post("/api/v1/submissions", json=payload)
        assert on_open.status_code == 202

        # The due boundary is inclusive as well. A separate window keeps
        # due_at > available_at while testing equality with the received time.
        assignment.available_at = fixed_now - timedelta(hours=1)
        assignment.due_at = fixed_now
        db.commit()
        on_deadline = client.post("/api/v1/submissions", json=payload)
        assert on_deadline.status_code == 202

        saved_submissions = db.query(Submission).order_by(Submission.created_at).all()
        assert len(saved_submissions) == 2
        for saved in saved_submissions:
            saved_created_at = (
                saved.created_at.replace(tzinfo=UTC)
                if saved.created_at.tzinfo is None
                else saved.created_at
            )
            assert saved_created_at == fixed_now
    finally:
        cleanup(engine, db)


def test_contest_submission_requires_registered_participant_and_selected_problem(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("contestsubmitstudent")
    try:
        _problem, version = create_problem(db)
        now = datetime(2026, 12, 18, 12, 0, tzinfo=UTC)
        monkeypatch.setattr("app.submission_routes._now", lambda: now)
        contest = Contest(
            created_by=student.id,
            title="比赛提交",
            mode="oi",
            status="running",
            starts_at=now - timedelta(minutes=10),
            ends_at=now + timedelta(hours=1),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=True,
        )
        db.add(contest)
        db.flush()
        db.add(
            ContestProblem(
                contest_id=contest.id,
                problem_version_id=version.id,
                display_order=1,
                label="A",
                max_score=100,
                partial_score_enabled=True,
            )
        )
        participant = ContestParticipant(
            contest_id=contest.id,
            user_id=student.id,
            status="withdrawn",
        )
        db.add(participant)
        db.commit()

        payload = {
            "problem_version_id": str(version.id),
            "contest_id": str(contest.id),
            "source_code": "int main() {}",
        }
        withdrawn = client.post("/api/v1/submissions", json=payload)
        assert withdrawn.status_code == 404
        assert db.query(Submission).count() == 0

        participant.status = "registered"
        db.commit()
        response = client.post("/api/v1/submissions", json=payload)
        assert response.status_code == 202
        saved = db.query(Submission).one()
        assert saved.contest_id == contest.id
        saved_created_at = (
            saved.created_at.replace(tzinfo=UTC)
            if saved.created_at.tzinfo is None
            else saved.created_at
        )
        assert saved_created_at == now

        # The end boundary is exclusive: a request received exactly at ends_at
        # must be rejected and must not create a second submission.
        monkeypatch.setattr("app.submission_routes._now", lambda: now + timedelta(hours=1))
        ended = client.post("/api/v1/submissions", json=payload)
        assert ended.status_code == 409
        assert ended.json()["detail"] == "Contest is not accepting submissions."
        assert db.query(Submission).count() == 1
    finally:
        cleanup(engine, db)


def test_submission_rate_limit_rejects_excess_requests(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setenv("SUBMISSION_USER_LIMIT", "1")
    monkeypatch.setenv("SUBMISSION_RATE_WINDOW_SECONDS", "60")
    engine, db, _student, client = setup_client("ratelimitedstudent")
    try:
        _problem, version = create_problem(db)
        payload = {
            "problem_version_id": str(version.id),
            "source_code": "int main() { return 0; }",
        }
        first = client.post("/api/v1/submissions", json=payload)
        assert first.status_code == 202

        second = client.post("/api/v1/submissions", json=payload)
        assert second.status_code == 429
        assert second.headers["retry-after"] == "60"
        assert db.query(Submission).count() == 1
    finally:
        cleanup(engine, db)


def test_submission_rate_limit_fails_closed_when_redis_is_unavailable(monkeypatch):
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _student, client = setup_client("redisdownstudent")
    try:
        _problem, version = create_problem(db)
        redis_client = app.dependency_overrides[_redis_client]()
        redis_client.fail = True
        response = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "source_code": "int main() { return 0; }",
            },
        )
        assert response.status_code == 503
        assert db.query(Submission).count() == 0
    finally:
        cleanup(engine, db)


def test_submission_is_hidden_from_other_students():
    engine, db, student, client = setup_client("ownersubmitter")
    try:
        _problem, version = create_problem(db)
        submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            language="cpp17",
            source_code="int main() {}",
            status="queued",
        )
        db.add(submission)
        db.commit()

        other = User(
            username="othersubmitter",
            display_name="Other Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(other)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other

        response = client.get(f"/api/v1/submissions/{submission.id}")
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_submission_list_does_not_load_source_code():
    engine, db, student, client = setup_client("metadataonlystudent")
    try:
        _problem, version = create_problem(db)
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="queued",
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    language="cpp17",
                    source_code="int main() { return 1; }",
                    status="wrong_answer",
                ),
            ]
        )
        db.commit()

        statements = []

        def capture_statement(_connection, _cursor, statement, _parameters, _context, _many):
            if "FROM submissions" in statement:
                statements.append(statement)

        event.listen(engine, "before_cursor_execute", capture_statement)
        response = client.get("/api/v1/submissions")
        event.remove(engine, "before_cursor_execute", capture_statement)

        assert response.status_code == 200
        assert len(response.json()) == 2
        assert len(statements) == 1
        assert "source_code" not in statements[0]
        assert all("source_code" not in item for item in response.json())
    finally:
        cleanup(engine, db)


def test_teacher_can_view_only_submissions_from_owned_assignments_and_contests():
    engine, db, student, client = setup_client("teacherreviewstudent")
    try:
        teacher = User(
            username="reviewowner",
            display_name="Review Owner",
            password_hash="test-hash",
            role="teacher",
        )
        other_teacher = User(
            username="reviewother",
            display_name="Other Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add_all([teacher, other_teacher])
        db.flush()

        _problem, version = create_problem(db, teacher)
        owned_classroom = Classroom(teacher_id=teacher.id, name="Owned review class")
        other_classroom = Classroom(teacher_id=other_teacher.id, name="Other review class")
        db.add_all([owned_classroom, other_classroom])
        db.flush()
        owned_assignment = Assignment(
            classroom_id=owned_classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="Owned assignment",
            status="published",
        )
        other_assignment = Assignment(
            classroom_id=other_classroom.id,
            created_by=other_teacher.id,
            problem_version_id=version.id,
            title="Other assignment",
            status="published",
        )
        db.add_all([owned_assignment, other_assignment])
        db.flush()

        owned_contest = Contest(
            created_by=teacher.id,
            title="Owned review contest",
            mode="oi",
            status="scheduled",
            starts_at=datetime.now(UTC) + timedelta(hours=1),
            ends_at=datetime.now(UTC) + timedelta(hours=2),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=False,
        )
        other_contest = Contest(
            created_by=other_teacher.id,
            title="Other review contest",
            mode="oi",
            status="scheduled",
            starts_at=datetime.now(UTC) + timedelta(hours=1),
            ends_at=datetime.now(UTC) + timedelta(hours=2),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=False,
        )
        db.add_all([owned_contest, other_contest])
        db.flush()

        owned_assignment_submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            assignment_id=owned_assignment.id,
            language="cpp17",
            source_code="int main() { return 0; }",
            status="wrong_answer",
        )
        other_assignment_submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            assignment_id=other_assignment.id,
            language="cpp17",
            source_code="int main() { return 1; }",
            status="wrong_answer",
        )
        owned_contest_submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            contest_id=owned_contest.id,
            language="cpp17",
            source_code="int main() { return 2; }",
            status="wrong_answer",
        )
        other_contest_submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            contest_id=other_contest.id,
            language="cpp17",
            source_code="int main() { return 3; }",
            status="wrong_answer",
        )
        db.add_all(
            [
                owned_assignment_submission,
                other_assignment_submission,
                owned_contest_submission,
                other_contest_submission,
            ]
        )
        db.commit()

        app.dependency_overrides[get_authenticated_user] = lambda: teacher

        own_assignment_response = client.get(
            f"/api/v1/submissions/{owned_assignment_submission.id}"
        )
        own_contest_response = client.get(f"/api/v1/submissions/{owned_contest_submission.id}")
        other_assignment_response = client.get(
            f"/api/v1/submissions/{other_assignment_submission.id}"
        )
        other_contest_response = client.get(f"/api/v1/submissions/{other_contest_submission.id}")

        assert own_assignment_response.status_code == 200
        assert (
            own_assignment_response.json()["source_code"] == owned_assignment_submission.source_code
        )
        assert own_contest_response.status_code == 200
        assert own_contest_response.json()["source_code"] == owned_contest_submission.source_code
        assert other_assignment_response.status_code == 404
        assert other_contest_response.status_code == 404
    finally:
        cleanup(engine, db)
