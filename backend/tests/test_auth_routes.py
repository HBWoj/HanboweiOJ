from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth_routes import _redis_client
from app.db import get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("CSRF_SECRET", "test-csrf-secret-with-at-least-32-bytes")
    monkeypatch.setenv("RATE_LIMIT_SECRET", "test-rate-limit-secret-with-32-bytes-min")
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:3000")
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "false")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/15")

    class FakeDatabase:
        def commit(self):
            return None

        def rollback(self):
            return None

    def fake_db():
        yield FakeDatabase()

    def fake_redis():
        yield object()

    app.dependency_overrides[get_db] = fake_db
    app.dependency_overrides[_redis_client] = fake_redis
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_csrf_endpoint_sets_readable_signed_cookie(client):
    response = client.get("/api/v1/auth/csrf")

    assert response.status_code == 200
    token = response.json()["csrf_token"]
    assert response.cookies.get("hbw_csrf") == token
    assert "httponly" not in response.headers["set-cookie"].lower()


def test_login_rejects_untrusted_origin_before_authentication(client, monkeypatch):
    monkeypatch.setattr(
        "app.auth_routes.login_user",
        lambda *args, **kwargs: pytest.fail("Login must not run for an untrusted origin."),
    )
    csrf_token = client.get("/api/v1/auth/csrf").json()["csrf_token"]

    response = client.post(
        "/api/v1/auth/login",
        json={"username": "student01", "password": "correct password"},
        headers={"Origin": "https://attacker.example", "X-CSRF-Token": csrf_token},
    )

    assert response.status_code == 403


def test_login_sets_http_only_session_cookie_after_success(client, monkeypatch):
    user = SimpleNamespace(
        id=uuid4(),
        username="student01",
        display_name="Test Student",
        role="student",
    )
    monkeypatch.setattr(
        "app.auth_routes.login_user",
        lambda *args, **kwargs: SimpleNamespace(
            authenticated=True,
            rate_limited=False,
            user=user,
            session_token="opaque-session-token",
        ),
    )
    csrf_token = client.get("/api/v1/auth/csrf").json()["csrf_token"]

    response = client.post(
        "/api/v1/auth/login",
        json={"username": "student01", "password": "correct password"},
        headers={"Origin": "http://localhost:3000", "X-CSRF-Token": csrf_token},
    )

    assert response.status_code == 200
    assert response.json()["username"] == "student01"
    cookie_header = response.headers["set-cookie"].lower()
    assert "hbw_session=opaque-session-token" in cookie_header
    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header


def test_current_user_requires_a_valid_session(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_password_change_rehashes_password_and_requires_reauthentication(client, monkeypatch):
    user = SimpleNamespace(
        id=uuid4(),
        password_hash="old-hash",
    )
    monkeypatch.setattr("app.auth_routes._current_user", lambda request, db: user)
    monkeypatch.setattr(
        "app.auth_routes.verify_password", lambda password, stored: password == "old password"
    )
    monkeypatch.setattr("app.auth_routes.hash_password", lambda password: "new-argon2id-hash")
    revoked = []
    monkeypatch.setattr(
        "app.auth_routes.revoke_all_sessions",
        lambda db, user_id: revoked.append(user_id) or 2,
    )
    csrf_token = client.get("/api/v1/auth/csrf").json()["csrf_token"]

    response = client.post(
        "/api/v1/auth/password",
        json={
            "current_password": "old password",
            "new_password": "a new secure password",
        },
        headers={"Origin": "http://localhost:3000", "X-CSRF-Token": csrf_token},
    )

    assert response.status_code == 200
    assert user.password_hash == "new-argon2id-hash"
    assert revoked == [user.id]
    assert response.json()["reauthentication_required"] is True
    session_cookie_headers = response.headers.get_list("set-cookie")
    assert any(
        "hbw_session=" in header and "max-age=0" in header.lower()
        for header in session_cookie_headers
    )


def test_password_change_with_wrong_current_password_does_not_revoke_sessions(
    client, monkeypatch
):
    user = SimpleNamespace(id=uuid4(), password_hash="existing-hash")
    monkeypatch.setattr("app.auth_routes._current_user", lambda request, db: user)
    monkeypatch.setattr("app.auth_routes.verify_password", lambda password, stored: False)
    revoked = []
    monkeypatch.setattr(
        "app.auth_routes.revoke_all_sessions",
        lambda db, user_id: revoked.append(user_id) or 1,
    )
    csrf_token = client.get("/api/v1/auth/csrf").json()["csrf_token"]

    response = client.post(
        "/api/v1/auth/password",
        json={
            "current_password": "incorrect current password",
            "new_password": "a new secure password",
        },
        headers={"Origin": "http://localhost:3000", "X-CSRF-Token": csrf_token},
    )

    assert response.status_code == 401
    assert user.password_hash == "existing-hash"
    assert revoked == []
    assert not any(
        "hbw_session=" in header and "max-age=0" in header.lower()
        for header in response.headers.get_list("set-cookie")
    )
