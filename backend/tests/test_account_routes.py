from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.main import app
from app.models import User
from app.passwords import verify_password


@pytest.fixture
def account_api(monkeypatch):
    engine = create_engine(\n        "sqlite://",\n        connect_args={"check_same_thread": False},\n        poolclass=StaticPool,\n    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    monkeypatch.setattr("app.account_routes._require_origin_and_csrf", lambda request: None)
    app.dependency_overrides[get_db] = lambda: db
    try:
        with TestClient(app) as client:
            yield client, db
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()


def test_teacher_can_create_student_account(account_api):
    client, db = account_api
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="teacher")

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


def test_student_cannot_create_another_student(account_api):
    client, _db = account_api
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="student")

    response = client.post(
        "/api/v1/teacher/students",
        json={
            "username": "student_102",
            "display_name": "Student 102",
            "initial_password": "A strong initial password",
        },
    )

    assert response.status_code == 403


def test_only_admin_can_create_teacher_accounts(account_api):
    client, _db = account_api
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="teacher")

    response = client.post(
        "/api/v1/admin/teachers",
        json={
            "username": "teacher101",
            "display_name": "Teacher 101",
            "initial_password": "A strong initial password",
        },
    )

    assert response.status_code == 403
