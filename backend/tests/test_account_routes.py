from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.main import app
from app.models import User
from app.passwords import verify_password


def test_teacher_can_create_student_account(monkeypatch):
    monkeypatch.setattr("app.account_routes._require_origin_and_csrf", lambda request: None)
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="teacher")
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/teacher/students",
                json={
                    "username": "Student_101",
                    "display_name": "Student 101",
                    "initial_password": "A strong initial password",
                },
            )

        assert response.status_code == 201
        assert response.json()["username"] == "student_101"
        assert response.json()["role"] == "student"
        assert "password" not in response.json()
        user = db.scalar(select(User).where(User.username == "student_101"))
        assert user is not None
        assert verify_password("A strong initial password", user.password_hash) is True
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()


def test_student_cannot_create_another_student(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="student")
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/teacher/students",
                json={
                    "username": "student_102",
                    "display_name": "Student 102",
                    "initial_password": "A strong initial password",
                },
            )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()


def test_only_admin_can_create_teacher_accounts(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="teacher")
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/admin/teachers",
                json={
                    "username": "teacher101",
                    "display_name": "Teacher 101",
                    "initial_password": "A strong initial password",
                },
            )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()
