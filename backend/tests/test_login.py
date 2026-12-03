import os
import uuid
from datetime import timedelta

import pytest
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db import Base
from app.login import login_user
from app.models import User, UserSession
from app.passwords import hash_password

SECRET = "test-only-login-service-secret-with-at-least-32-bytes"


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def redis_client() -> Redis:
    client = Redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379/15"),
        decode_responses=True,
    )
    try:
        client.ping()
    except RedisError:
        pytest.skip("A Redis test service is required for login service tests.")
    yield client
    client.close()


def add_user(db: Session, username: str, password: str = "Correct test password!") -> User:
    user = User(
        username=username,
        display_name="Test Student",
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    return user


def login(
    db: Session,
    redis_client: Redis,
    *,
    username: str,
    password: str,
    client_ip: str,
    per_username_limit: int = 5,
    per_ip_limit: int = 5,
):
    return login_user(
        db,
        redis_client,
        username=username,
        password=password,
        client_ip=client_ip,
        rate_limit_secret=SECRET,
        per_username_limit=per_username_limit,
        per_ip_limit=per_ip_limit,
        rate_limit_window_seconds=60,
        session_lifetime=timedelta(hours=1),
    )


def test_login_service_authenticates_and_creates_server_side_session(
    db_session: Session,
    redis_client: Redis,
) -> None:
    username = f"student-{uuid.uuid4().hex[:12]}"
    user = add_user(db_session, username)
    client_ip = f"198.51.100.{1 + int(uuid.uuid4().hex[:2], 16) % 200}"

    result = login(
        db_session,
        redis_client,
        username=username,
        password="Correct test password!",
        client_ip=client_ip,
    )

    assert result.authenticated is True
    assert result.user is not None
    assert result.user.id == user.id
    assert result.session_token is not None
    record = db_session.scalar(
        select(UserSession).where(UserSession.user_id == user.id)
    )
    assert record is not None
    assert record.token_hash != result.session_token
    assert len(record.token_hash) == 64


def test_login_service_uses_same_failure_shape_for_bad_credentials(
    db_session: Session,
    redis_client: Redis,
) -> None:
    username = f"student-{uuid.uuid4().hex[:12]}"
    add_user(db_session, username)
    client_ip = f"203.0.113.{1 + int(uuid.uuid4().hex[:2], 16) % 200}"

    result = login(
        db_session,
        redis_client,
        username=username,
        password="Wrong password!",
        client_ip=client_ip,
    )

    assert result.authenticated is False
    assert result.user is None
    assert result.session_token is None
    assert result.retry_after_seconds == 0
    assert db_session.scalar(select(UserSession)) is None


def test_login_service_stops_before_password_check_when_rate_limited(
    db_session: Session,
    redis_client: Redis,
) -> None:
    username = f"student-{uuid.uuid4().hex[:12]}"
    add_user(db_session, username)
    client_ip = f"192.0.2.{1 + int(uuid.uuid4().hex[:2], 16) % 200}"

    first = login(
        db_session,
        redis_client,
        username=username,
        password="Wrong password!",
        client_ip=client_ip,
        per_username_limit=1,
    )
    second = login(
        db_session,
        redis_client,
        username=username,
        password="Correct test password!",
        client_ip=client_ip,
        per_username_limit=1,
    )

    assert first.authenticated is False
    assert second.authenticated is False
    assert second.rate_limited is True
    assert second.retry_after_seconds > 0
    assert second.session_token is None
    assert db_session.scalar(select(UserSession)) is None
