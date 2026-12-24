from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    LessonHourAccount,
    LessonHourLedger,
    LessonHourPackage,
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


def test_admin_grants_package_and_duplicate_request_is_idempotent(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "houradmin")
    try:
        student = User(
            username="hourstudent",
            display_name="Hour Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        payload = {
            "title": "C++ 基础课时包",
            "units": 12,
            "source_type": "purchase_record",
            "note": "线下登记",
            "idempotency_key": "order-lesson-hours-001",
        }

        first = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages", json=payload
        )
        assert first.status_code == 201
        assert first.json()["balance_units"] == 12
        assert first.json()["replayed"] is False

        replay = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages", json=payload
        )
        assert replay.status_code == 201
        assert replay.json()["balance_units"] == 12
        assert replay.json()["replayed"] is True
        assert db.scalar(select(LessonHourAccount)).balance_units == 12
        assert len(list(db.scalars(select(LessonHourPackage)))) == 1
        assert len(list(db.scalars(select(LessonHourLedger)))) == 1
    finally:
        cleanup(engine, db)


def test_teacher_can_read_only_students_in_owned_class(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "hourteacher")
    try:
        student = User(
            username="hourmember",
            display_name="Hour Member",
            password_hash="test-hash",
            role="student",
        )
        outsider = User(
            username="houroutsider",
            display_name="Hour Outsider",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([student, outsider])
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Hour Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        db.commit()

        allowed = client.get(f"/api/v1/students/{student.id}/lesson-hours")
        denied = client.get(f"/api/v1/students/{outsider.id}/lesson-hours")
        assert allowed.status_code == 200
        assert allowed.json()["balance_units"] == 0
        assert denied.status_code == 404
    finally:
        cleanup(engine, db)


def test_student_can_read_own_balance_but_cannot_grant_hours(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("student", "hourself")
    try:
        own = client.get(f"/api/v1/students/{student.id}/lesson-hours")
        assert own.status_code == 200
        assert own.json()["balance_units"] == 0

        grant = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages",
            json={
                "title": "Not allowed",
                "units": 4,
                "idempotency_key": "student-cannot-grant",
            },
        )
        assert grant.status_code == 403
    finally:
        cleanup(engine, db)
