import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import LessonProgress
from app.main import app
from app.models import User


@pytest.fixture(autouse=True)
def allow_csrf_in_route_tests(monkeypatch):
    monkeypatch.setattr("app.lesson_routes._require_origin_and_csrf", lambda request: None)


def setup_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    student = User(
        username="lessonprogressstudent",
        display_name="课程学生",
        password_hash="test-hash",
        role="student",
    )
    other_student = User(
        username="lessonprogressother",
        display_name="另一位学生",
        password_hash="test-hash",
        role="student",
    )
    db.add_all([student, other_student])
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: student
    return engine, db, student, other_student, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_lesson_progress_is_idempotent_and_can_be_reset():
    engine, db, _student, _other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        empty = client.get("/api/v1/lessons/me/progress")
        assert empty.status_code == 200
        assert empty.json() == []

        first = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert first.status_code == 200
        first_payload = first.json()
        assert first_payload["lesson_id"] == lesson_id
        assert first_payload["completed_at"]

        repeated = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert repeated.status_code == 200
        assert repeated.json() == first_payload
        assert len(db.scalars(select(LessonProgress)).all()) == 1

        listed = client.get("/api/v1/lessons/me/progress")
        assert listed.status_code == 200
        assert listed.json() == [first_payload]

        reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert reset.status_code == 204
        assert client.get("/api/v1/lessons/me/progress").json() == []

        repeated_reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert repeated_reset.status_code == 204
    finally:
        cleanup(engine, db)


def test_lesson_progress_rejects_unknown_lessons_and_is_user_scoped():
    engine, db, student, other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        unknown = client.put("/api/v1/lessons/not-a-real-lesson/progress")
        assert unknown.status_code == 404

        created = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert created.status_code == 200

        app.dependency_overrides[get_authenticated_user] = lambda: other_student
        other_list = client.get("/api/v1/lessons/me/progress")
        assert other_list.status_code == 200
        assert other_list.json() == []

        other_reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert other_reset.status_code == 204

        app.dependency_overrides[get_authenticated_user] = lambda: student
        own_list = client.get("/api/v1/lessons/me/progress")
        assert len(own_list.json()) == 1
        assert own_list.json()[0]["lesson_id"] == lesson_id
    finally:
        cleanup(engine, db)


def test_lesson_progress_mutations_reject_failed_csrf(monkeypatch):
    engine, db, _student, _other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        created = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert created.status_code == 200
        original_record = db.scalars(select(LessonProgress)).one()

        def reject_request(_request):
            raise HTTPException(status_code=403, detail="Request rejected.")

        monkeypatch.setattr("app.lesson_routes._require_origin_and_csrf", reject_request)

        rejected_put = client.put(
            "/api/v1/lessons/beginner.cpp.constants_variables.lesson-01/progress"
        )
        rejected_delete = client.delete(f"/api/v1/lessons/{lesson_id}/progress")

        assert rejected_put.status_code == 403
        assert rejected_delete.status_code == 403
        assert db.scalars(select(LessonProgress)).one().id == original_record.id
    finally:
        cleanup(engine, db)
