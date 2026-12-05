from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    Problem,
    ProblemVersion,
)
from app.main import app
from app.models import User


def setup_client(role: str, username: str):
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
        role=role,
    )
    db.add(actor)
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: actor
    return engine, db, actor, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_teacher_can_create_class_and_add_student(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "classteacher")
    try:
        student = User(
            username="classstudent",
            display_name="Class Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()

        created = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "C++ 入门班"},
        )
        assert created.status_code == 201
        classroom_id = created.json()["id"]

        added = client.post(
            f"/api/v1/teacher/classrooms/{classroom_id}/students",
            json={"student_id": str(student.id)},
        )
        assert added.status_code == 200
        assert added.json()["status"] == "active"

        membership = db.query(ClassroomMembership).one()
        assert (
            membership.classroom_id == classroom_id or str(membership.classroom_id) == classroom_id
        )
        assert membership.student_id == student.id
        assert teacher.id == db.get(Classroom, UUID(classroom_id)).teacher_id
    finally:
        cleanup(engine, db)


def test_student_cannot_create_class_or_manage_members(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _student, client = setup_client("student", "ordinarystudent")
    try:
        response = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "Unauthorized"},
        )
        assert response.status_code == 403

        versions = client.get("/api/v1/assignable-problem-versions")
        assert versions.status_code == 200
        assert versions.json() == []
    finally:
        cleanup(engine, db)


def test_teacher_cannot_add_non_student_to_class(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "teacherrolecheck")
    try:
        other_teacher = User(
            username="otherteacher",
            display_name="Other Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        created = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "Role Check"},
        )
        response = client.post(
            f"/api/v1/teacher/classrooms/{created.json()['id']}/students",
            json={"student_id": str(other_teacher.id)},
        )
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_teacher_cannot_manage_another_teachers_class(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "owningteacher")
    try:
        other_teacher = User(
            username="classowner",
            display_name="Class Owner",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.flush()
        classroom = Classroom(teacher_id=other_teacher.id, name="Other Teacher Class")
        db.add(classroom)
        db.commit()

        response = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/students",
            json={"student_id": str(teacher.id)},
        )
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_assignment_requires_published_problem_and_student_membership(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "assignmentteacher")
    try:
        student = User(
            username="assignmentstudent",
            display_name="Assignment Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        classroom = Classroom(teacher_id=teacher.id, name="Assignment Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        problem = Problem(
            slug="assignment-problem", title="作业题", owner_id=teacher.id, status="published"
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add(version)
        db.commit()

        now = datetime.now(UTC)
        response = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "第一份作业",
                "instructions": "独立完成",
                "available_at": now.isoformat(),
                "due_at": (now + timedelta(days=3)).isoformat(),
            },
        )
        assert response.status_code == 201
        assert response.json()["status"] == "published"
        assert response.json()["instructions"] == "独立完成"
        assert db.query(Assignment).count() == 1

        future = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "即将开放的作业",
                "available_at": (now + timedelta(days=1)).isoformat(),
                "due_at": (now + timedelta(days=2)).isoformat(),
            },
        )
        assert future.status_code == 201
        assert db.query(Assignment).count() == 2

        app.dependency_overrides[get_authenticated_user] = lambda: student
        listing = client.get("/api/v1/assignments")
        assert listing.status_code == 200
        assert len(listing.json()) == 2
        listed_titles = {item["title"] for item in listing.json()}
        assert listed_titles == {"第一份作业", "即将开放的作业"}
    finally:
        cleanup(engine, db)


def test_assignment_rejects_naive_or_reversed_dates(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "dateteacher")
    try:
        classroom = Classroom(teacher_id=teacher.id, name="Date Class")
        problem = Problem(slug="date-problem", title="日期题", status="published")
        db.add_all([classroom, problem])
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add(version)
        db.commit()

        naive = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "无时区",
                "available_at": "2026-12-03T10:00:00",
            },
        )
        assert naive.status_code == 422

        now = datetime.now(UTC)
        reversed_window = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "时间倒置",
                "available_at": (now + timedelta(days=2)).isoformat(),
                "due_at": now.isoformat(),
            },
        )
        assert reversed_window.status_code == 422
    finally:
        cleanup(engine, db)


def test_assignable_problem_versions_only_exposes_published_versions():
    engine, db, teacher, client = setup_client("teacher", "assignableteacher")
    try:
        published = Problem(
            slug="ready-problem",
            title="已发布题目",
            owner_id=teacher.id,
            status="published",
        )
        draft_problem = Problem(
            slug="draft-problem",
            title="草稿题目",
            owner_id=teacher.id,
            status="draft",
        )
        db.add_all([published, draft_problem])
        db.flush()
        published_version = ProblemVersion(
            problem_id=published.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        draft_revision = ProblemVersion(
            problem_id=published.id,
            version=2,
            statement_md="新草稿",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="draft",
        )
        hidden_version = ProblemVersion(
            problem_id=draft_problem.id,
            version=1,
            statement_md="未发布",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add_all([published_version, draft_revision, hidden_version])
        db.commit()

        response = client.get("/api/v1/assignable-problem-versions")
        assert response.status_code == 200
        assert response.json() == [
            {
                "id": str(published_version.id),
                "slug": "ready-problem",
                "title": "已发布题目",
                "version": 1,
            }
        ]
    finally:
        cleanup(engine, db)
