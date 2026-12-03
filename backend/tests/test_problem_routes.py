from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import Problem, ProblemVersion
from app.main import app
from app.models import User


def create_actor(db: Session, username: str, role: str) -> User:
    actor = User(
        username=username,
        display_name=username,
        password_hash="test-hash",
        role=role,
    )
    db.add(actor)
    db.commit()
    return actor


def setup_client(actor_role: str, username: str):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    actor = create_actor(db, username, actor_role)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: actor
    return engine, db, actor, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def payload(slug="two-sum"):
    return {
        "slug": slug,
        "title": "两数之和",
        "statement_md": "输入两个整数，输出它们的和。",
        "input_format": "一行两个整数。",
        "output_format": "输出一个整数。",
        "constraints_text": "两个整数的绝对值不超过1000。",
        "samples": [{"input": "1 2", "output": "3"}],
        "time_limit_ms": 1000,
        "memory_limit_mb": 128,
        "knowledge_point_ids": ["beginner.basic-io"],
        "tags": ["入门", "输入输出"],
        "difficulty": "入门",
    }


def test_teacher_can_create_a_draft_problem(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "problemteacher")
    try:
        response = client.post("/api/v1/problems", json=payload())
        assert response.status_code == 201
        assert response.json()["slug"] == "two-sum"
        assert response.json()["status"] == "draft"
        saved = db.scalar(select(Problem).where(Problem.slug == "two-sum"))
        assert saved is not None
        version = db.scalar(
            select(ProblemVersion).where(ProblemVersion.problem_id == saved.id)
        )
        assert version is not None
        assert version.status == "draft"
        assert saved.owner_id == teacher.id
    finally:
        cleanup(engine, db)


def test_student_cannot_create_or_read_unpublished_problem(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("student", "problemstudent")
    try:
        response = client.post("/api/v1/problems", json=payload())
        assert response.status_code == 403

        problem = Problem(slug="private-draft", title="私有草稿", owner_id=student.id)
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="Draft statement",
                input_format="Input",
                output_format="Output",
                constraints_text="Constraints",
            )
        )
        db.commit()

        assert client.get("/api/v1/problems/private-draft").status_code == 404
        assert client.get("/api/v1/problems").json() == []
    finally:
        cleanup(engine, db)


def test_students_only_receive_published_problem_versions():
    engine, db, teacher, client = setup_client("teacher", "publishedteacher")
    try:
        problem = Problem(slug="published-one", title="已发布题目", owner_id=teacher.id, status="published")
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="Published statement",
                input_format="Input",
                output_format="Output",
                constraints_text="Constraints",
                samples=[{"input": "2 3", "output": "5"}],
                status="published",
            )
        )
        db.commit()

        # Switch the authenticated actor to a student after seeding the published data.
        student = create_actor(db, "publishedstudent", "student")
        app.dependency_overrides[get_authenticated_user] = lambda: student

        listing = client.get("/api/v1/problems")
        assert listing.status_code == 200
        assert [item["slug"] for item in listing.json()] == ["published-one"]

        detail = client.get("/api/v1/problems/published-one")
        assert detail.status_code == 200
        assert detail.json()["samples"][0]["output"] == "5"
    finally:
        cleanup(engine, db)


def test_duplicate_problem_slug_returns_conflict(monkeypatch):
    monkeypatch.setattr("app.problem_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "duplicateproblemteacher")
    try:
        first = client.post("/api/v1/problems", json=payload())
        second = client.post("/api/v1/problems", json=payload())
        assert first.status_code == 201
        assert second.status_code == 409
    finally:
        cleanup(engine, db)
