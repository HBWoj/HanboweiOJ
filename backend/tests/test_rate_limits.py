import os
import uuid

import pytest
from redis import Redis
from redis.exceptions import RedisError

from app.rate_limits import consume_login_rate_limit, consume_submission_rate_limit

SECRET = "test-only-rate-limit-secret-with-at-least-32-bytes"


@pytest.fixture
def redis_client() -> Redis:
    client = Redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379/15"),
        decode_responses=True,
    )
    try:
        client.ping()
    except RedisError:
        pytest.skip("A Redis test service is required for rate-limit integration tests.")
    yield client
    client.close()


def test_login_rate_limit_allows_attempts_within_both_limits(
    redis_client: Redis,
) -> None:
    username = f"student-{uuid.uuid4().hex[:12]}"
    ip_address = "192.0.2.10"

    first = consume_login_rate_limit(
        redis_client,
        secret=SECRET,
        username=username,
        client_ip=ip_address,
        per_username_limit=3,
        per_ip_limit=5,
        window_seconds=60,
    )
    second = consume_login_rate_limit(
        redis_client,
        secret=SECRET,
        username=username,
        client_ip=ip_address,
        per_username_limit=3,
        per_ip_limit=5,
        window_seconds=60,
    )

    assert first.allowed is True
    assert first.username_attempts == 1
    assert first.ip_attempts == 1
    assert second.allowed is True
    assert second.username_attempts == 2


def test_login_rate_limit_blocks_when_username_limit_is_exceeded(
    redis_client: Redis,
) -> None:
    username = f"student-{uuid.uuid4().hex[:12]}"
    kwargs = {
        "secret": SECRET,
        "username": username,
        "client_ip": "192.0.2.11",
        "per_username_limit": 2,
        "per_ip_limit": 10,
        "window_seconds": 60,
    }

    consume_login_rate_limit(redis_client, **kwargs)
    consume_login_rate_limit(redis_client, **kwargs)
    blocked = consume_login_rate_limit(redis_client, **kwargs)

    assert blocked.allowed is False
    assert blocked.username_attempts == 3
    assert blocked.retry_after_seconds > 0


def test_login_rate_limit_blocks_when_ip_limit_is_exceeded(
    redis_client: Redis,
) -> None:
    kwargs = {
        "secret": SECRET,
        "client_ip": "192.0.2.12",
        "per_username_limit": 10,
        "per_ip_limit": 1,
        "window_seconds": 60,
    }

    consume_login_rate_limit(
        redis_client,
        username=f"student-{uuid.uuid4().hex[:12]}",
        **kwargs,
    )
    blocked = consume_login_rate_limit(
        redis_client,
        username=f"student-{uuid.uuid4().hex[:12]}",
        **kwargs,
    )

    assert blocked.allowed is False
    assert blocked.ip_attempts == 2
    assert blocked.retry_after_seconds > 0


def test_login_rate_limit_keys_do_not_store_raw_identifiers(
    redis_client: Redis,
) -> None:
    username = f"private-{uuid.uuid4().hex[:12]}"
    ip_address = "192.0.2.13"

    consume_login_rate_limit(
        redis_client,
        secret=SECRET,
        username=username,
        client_ip=ip_address,
        per_username_limit=3,
        per_ip_limit=3,
        window_seconds=60,
    )

    keys = redis_client.keys("hanboweioj:login:*")
    assert all(username not in key for key in keys)
    assert all(ip_address not in key for key in keys)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"per_username_limit": 0},
        {"per_ip_limit": 0},
        {"window_seconds": 0},
    ],
)
def test_login_rate_limit_rejects_non_positive_configuration(
    redis_client: Redis,
    kwargs: dict[str, int],
) -> None:
    options = {
        "secret": SECRET,
        "username": "student001",
        "client_ip": "192.0.2.14",
        "per_username_limit": 5,
        "per_ip_limit": 5,
        "window_seconds": 60,
    }
    options.update(kwargs)

    with pytest.raises(ValueError):
        consume_login_rate_limit(redis_client, **options)


def test_login_rate_limit_rejects_invalid_username_or_ip(
    redis_client: Redis,
) -> None:
    with pytest.raises(ValueError):
        consume_login_rate_limit(
            redis_client,
            secret=SECRET,
            username="bad username",
            client_ip="192.0.2.15",
            per_username_limit=5,
            per_ip_limit=5,
            window_seconds=60,
        )

    with pytest.raises(ValueError, match="valid IP"):
        consume_login_rate_limit(
            redis_client,
            secret=SECRET,
            username="student001",
            client_ip="not-an-ip",
            per_username_limit=5,
            per_ip_limit=5,
            window_seconds=60,
        )


def test_login_rate_limit_requires_a_strong_secret(redis_client: Redis) -> None:
    with pytest.raises(ValueError, match="at least 32 bytes"):
        consume_login_rate_limit(
            redis_client,
            secret="short",
            username="student001",
            client_ip="192.0.2.16",
            per_username_limit=5,
            per_ip_limit=5,
            window_seconds=60,
        )


def test_submission_rate_limit_allows_attempts_within_limit_then_blocks(
    redis_client: Redis,
) -> None:
    user_id = f"student-{uuid.uuid4().hex}"
    kwargs = {
        "secret": SECRET,
        "user_id": user_id,
        "per_user_limit": 2,
        "window_seconds": 60,
    }

    first = consume_submission_rate_limit(redis_client, **kwargs)
    second = consume_submission_rate_limit(redis_client, **kwargs)
    blocked = consume_submission_rate_limit(redis_client, **kwargs)

    assert first.allowed is True
    assert first.attempts == 1
    assert second.allowed is True
    assert second.attempts == 2
    assert blocked.allowed is False
    assert blocked.attempts == 3
    assert blocked.retry_after_seconds > 0


def test_submission_rate_limit_keys_do_not_store_raw_user_id(
    redis_client: Redis,
) -> None:
    user_id = f"private-student-{uuid.uuid4().hex}"
    consume_submission_rate_limit(
        redis_client,
        secret=SECRET,
        user_id=user_id,
        per_user_limit=3,
        window_seconds=60,
    )

    keys = redis_client.keys("hanboweioj:submission:*")
    assert all(user_id not in key for key in keys)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"per_user_limit": 0},
        {"window_seconds": 0},
    ],
)
def test_submission_rate_limit_rejects_non_positive_configuration(
    redis_client: Redis,
    kwargs: dict[str, int],
) -> None:
    options = {
        "secret": SECRET,
        "user_id": f"student-{uuid.uuid4().hex}",
        "per_user_limit": 5,
        "window_seconds": 60,
    }
    options.update(kwargs)

    with pytest.raises(ValueError):
        consume_submission_rate_limit(redis_client, **options)


def test_submission_rate_limit_requires_a_strong_secret(redis_client: Redis) -> None:
    with pytest.raises(ValueError, match="at least 32 bytes"):
        consume_submission_rate_limit(
            redis_client,
            secret="short",
            user_id="student001",
            per_user_limit=5,
            window_seconds=60,
        )
