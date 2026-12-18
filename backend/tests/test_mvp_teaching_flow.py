import hashlib
import io
import json
import zipfile
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth_routes import _redis_client
from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    JudgeJob,
    Problem,
    ProblemVersion,
    Submission,
    TestPackage,
    TestPackageReview,
)
from app.main import app
from app.models import User


class FakeRedis:
    def __init__(self):
        self.counts = {}

    def eval(self, _script, _numkeys, key, _limit, window_ms):
        count = self.counts.get(key, 0) + 1
        self.counts[key] = count
        return [count, window_ms]


def _test_package_archive(version_id: UUID) -> bytes:
    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version_id),
        "tests": [{"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest).encode())
        archive.writestr("tests/1.in", b"1 2\\n")
        archive.writestr("tests/1.out", b"3\\n")
    return output.getvalue()


def test_teacher_to_student_assignment_submission_pilot_flow(tmp_path, monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setattr("app.submission_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setenv("TEST_PACKAGE_STORAGE_ROOT", str(tmp_path / "private-test-packages"))
    monkeypatch.setenv("ALLOW_PROBLEM_PUBLICATION", "true")
    monkeypatch.setenv("RATE_LIMIT_SECRET", "pilot-flow-rate-limit-secret-value-32-bytes")

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)

    teacher = User(
        username="pilotteacher",
        display_name="试点教师",
        password_hash="test-hash",
        role="teacher",
    )
    reviewer = User(
        username="pilotreviewer",
        display_name="独立审核教师",
        password_hash="test-hash",
        role="teacher",
    )
    admin = User(
        username="pilotadmin",
        display_name="管理员",
        password_hash="test-hash",
        role="admin",
    )
    student = User(
        username="pilotstudent",
        display_name="试点学生",
        password_hash="test-hash",
        role="student",
    )
    db.add_all([teacher, reviewer, admin, student])
    db.commit()

    current_actor = [teacher]
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: current_actor[0]
    app.dependency_overrides[_redis_client] = lambda: FakeRedis()
    client = TestClient(app)

    try:
        created = client.post(
            "/api/v1/problems",
            json={
                "slug": "pilot-two-sum",
                "title": "两数相加",
                "statement_md": "输入两个整数，输出它们的和。",
                "input_format": "两个整数。",
                "output_format": "一个整数。",
                "constraints_text": "整数范围内。",
                "samples": [{"input": "1 2", "output": "3"}],
                "time_limit_ms": 1000,
                "memory_limit_mb": 128,
                "knowledge_point_ids": [],
                "tags": ["基础"],
                "source_license": "original",
            },
        )
        assert created.status_code == 201
        problem = db.scalar(select(Problem).where(Problem.slug == "pilot-two-sum"))
        version = db.scalar(select(ProblemVersion).where(ProblemVersion.problem_id == problem.id))
        assert version.status == "draft"

        archive = _test_package_archive(version.id)
        uploaded = client.put(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/test-package",
            content=archive,
            headers={
                "Content-Type": "application/zip",
                "X-Content-SHA256": hashlib.sha256(archive).hexdigest(),
            },
        )
        assert uploaded.status_code == 201
        package = db.scalar(select(TestPackage).where(TestPackage.problem_version_id == version.id))
        assert package is not None
        assert package.review_status == "pending"

        current_actor[0] = reviewer
        reviewed = client.post(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/test-package/reviews",
            json={"decision": "approved", "notes": "独立核验样例和数据包。"},
        )
        assert reviewed.status_code == 201
        review = db.scalar(
            select(TestPackageReview).where(TestPackageReview.test_package_id == package.id)
        )
        assert review is not None
        assert review.reviewer_id == reviewer.id

        current_actor[0] = teacher
        submitted_for_review = client.post(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/submit-review"
        )
        assert submitted_for_review.status_code == 200
        assert submitted_for_review.json()["version_status"] == "review"

        current_actor[0] = admin
        published = client.post(
            f"/api/v1/problems/{problem.slug}/versions/{version.id}/publish"
        )
        assert published.status_code == 200
        assert published.json()["version_status"] == "published"

        current_actor[0] = teacher
        classroom_response = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "试点班"},
        )
        assert classroom_response.status_code == 201
        classroom_id = UUID(classroom_response.json()["id"])
        membership = client.post(
            f"/api/v1/teacher/classrooms/{classroom_id}/students",
            json={"student_id": str(student.id)},
        )
        assert membership.status_code == 200
        assert membership.json()["status"] == "active"

        now = datetime.now(UTC)
        assignment_response = client.post(
            f"/api/v1/teacher/classrooms/{classroom_id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "两数相加练习",
                "instructions": "先独立完成，再检查边界情况。",
                "available_at": (now - timedelta(minutes=1)).isoformat(),
                "due_at": (now + timedelta(hours=1)).isoformat(),
            },
        )
        assert assignment_response.status_code == 201
        assignment_id = UUID(assignment_response.json()["id"])
        assert assignment_response.json()["problem_slug"] == problem.slug

        current_actor[0] = student
        visible_assignments = client.get("/api/v1/assignments")
        assert visible_assignments.status_code == 200
        assert [item["id"] for item in visible_assignments.json()] == [str(assignment_id)]

        receipt = client.post(
            "/api/v1/submissions",
            json={
                "problem_version_id": str(version.id),
                "assignment_id": str(assignment_id),
                "source_code": "#include <iostream>\\nint main(){int a,b;std::cin>>a>>b;std::cout<<a+b;} ",
                "language": "cpp17",
            },
        )
        assert receipt.status_code == 202
        submission_id = UUID(receipt.json()["id"])
        submission = db.get(Submission, submission_id)
        job = db.scalar(select(JudgeJob).where(JudgeJob.submission_id == submission_id))
        assert submission is not None and submission.status == "queued"
        assert job is not None and job.status == "pending"

        own_detail = client.get(f"/api/v1/submissions/{submission_id}")
        assert own_detail.status_code == 200
        assert "std::cin" in own_detail.json()["source_code"]

        current_actor[0] = teacher
        progress = client.get(
            f"/api/v1/teacher/classrooms/{classroom_id}/assignments/{assignment_id}/progress"
        )
        assert progress.status_code == 200
        assert len(progress.json()) == 1
        assert progress.json()[0]["student_id"] == str(student.id)
        assert progress.json()[0]["submission_count"] == 1
        assert progress.json()[0]["pending"] is True
        assert "source_code" not in progress.json()[0]
        assert "source_code" not in progress.text

        assert db.scalar(select(Assignment).where(Assignment.id == assignment_id)) is not None
        # This pilot flow deliberately stops at the durable queue. No C++ code is executed.
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()
