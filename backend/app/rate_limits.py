"""Atomic Redis-backed rate-limit primitives for authentication and submissions.

Login callers apply username and client-IP limits before password verification.
Submission callers apply per-account limits before accepting source snapshots.
Redis errors propagate so callers can fail closed rather than bypassing limits.
"""

import hashlib
import hmac
import ipaddress
from dataclasses import dataclass

from redis import Redis

from app.username import normalize_username

_LOGIN_LIMIT_SCRIPT = """
local username_count = redis.call("INCR", KEYS[1])
if username_count == 1 then
    redis.call("PEXPIRE", KEYS[1], ARGV[3])
end
local username_ttl = redis.call("PTTL", KEYS[1])
if username_ttl < 0 then
    redis.call("PEXPIRE", KEYS[1], ARGV[3])
    username_ttl = tonumber(ARGV[3])
end

local ip_count = redis.call("INCR", KEYS[2])
if ip_count == 1 then
    redis.call("PEXPIRE", KEYS[2], ARGV[3])
end
local ip_ttl = redis.call("PTTL", KEYS[2])
if ip_ttl < 0 then
    redis.call("PEXPIRE", KEYS[2], ARGV[3])
    ip_ttl = tonumber(ARGV[3])
end

return {username_count, ip_count, username_ttl, ip_ttl}
"""


@dataclass(frozen=True)
class LoginRateLimitDecision:
    """Result of consuming one username and one client-IP attempt."""

    allowed: bool
    username_attempts: int
    ip_attempts: int
    retry_after_seconds: int


def _secret_bytes(secret: str | bytes) -> bytes:
    """Validate the HMAC key used to pseudonymize login identifiers."""
    if isinstance(secret, str):
        value = secret.encode("utf-8")
    elif isinstance(secret, bytes):
        value = secret
    else:
        raise TypeError("Rate-limit secret must be a string or bytes.")

    if len(value) < 32:
        raise ValueError("Rate-limit secret must contain at least 32 bytes.")
    return value


def _opaque_key(secret: bytes, scope: str, value: str) -> str:
    """Build a Redis key that does not expose usernames or IP addresses."""
    digest = hmac.new(
        secret,
        f"{scope}:{value}".encode(),
        hashlib.sha256,
    ).hexdigest()
    return f"hanboweioj:login:{scope}:{digest}"


def consume_login_rate_limit(
    redis_client: Redis,
    *,
    secret: str | bytes,
    username: str,
    client_ip: str,
    per_username_limit: int,
    per_ip_limit: int,
    window_seconds: int,
) -> LoginRateLimitDecision:
    """Atomically consume username and IP counters in one fixed time window.

    Each attempt increments both counters. The request is allowed only while
    both counters are within their configured limits. Redis failures propagate
    to the caller; authentication code must not silently bypass the limiter.
    """
    if (
        isinstance(per_username_limit, bool)
        or not isinstance(per_username_limit, int)
        or per_username_limit < 1
    ):
        raise ValueError("per_username_limit must be a positive integer.")
    if isinstance(per_ip_limit, bool) or not isinstance(per_ip_limit, int) or per_ip_limit < 1:
        raise ValueError("per_ip_limit must be a positive integer.")
    if isinstance(window_seconds, bool) or not isinstance(window_seconds, int):
        raise TypeError("window_seconds must be an integer.")

    if window_seconds < 1:
        raise ValueError("window_seconds must be a positive integer.")

    canonical_username = normalize_username(username)
    if not isinstance(client_ip, str):
        raise TypeError("client_ip must be a string.")
    try:
        canonical_ip = str(ipaddress.ip_address(client_ip))
    except ValueError as exc:
        raise ValueError("client_ip must be a valid IP address.") from exc

    key_secret = _secret_bytes(secret)
    username_key = _opaque_key(key_secret, "username", canonical_username)
    ip_key = _opaque_key(key_secret, "ip", canonical_ip)
    window_ms = window_seconds * 1000

    # Do not catch Redis errors here: the HTTP integration must fail closed
    # rather than silently allowing authentication when the limiter is down.
    result = redis_client.eval(
        _LOGIN_LIMIT_SCRIPT,
        2,
        username_key,
        ip_key,
        per_username_limit,
        per_ip_limit,
        window_ms,
    )

    if not isinstance(result, (list, tuple)) or len(result) != 4:
        raise RuntimeError("Redis returned an invalid login rate-limit result.")

    username_attempts, ip_attempts, username_ttl_ms, ip_ttl_ms = (int(value) for value in result)
    allowed = username_attempts <= per_username_limit and ip_attempts <= per_ip_limit
    retry_after_seconds = 0
    if not allowed:
        exceeded_ttls = []
        if username_attempts > per_username_limit:
            exceeded_ttls.append(int(username_ttl_ms))
        if ip_attempts > per_ip_limit:
            exceeded_ttls.append(int(ip_ttl_ms))
        retry_after_seconds = max(1, (max(exceeded_ttls) + 999) // 1000)

    return LoginRateLimitDecision(
        allowed=allowed,
        username_attempts=username_attempts,
        ip_attempts=ip_attempts,
        retry_after_seconds=retry_after_seconds,
    )


_SUBMISSION_LIMIT_SCRIPT = """
local count = redis.call("INCR", KEYS[1])
if count == 1 then
    redis.call("PEXPIRE", KEYS[1], ARGV[2])
end
local ttl = redis.call("PTTL", KEYS[1])
if ttl < 0 then
    redis.call("PEXPIRE", KEYS[1], ARGV[2])
    ttl = tonumber(ARGV[2])
end
return {count, ttl}
"""


@dataclass(frozen=True)
class SubmissionRateLimitDecision:
    """Per-account submission limit decision."""

    allowed: bool
    attempts: int
    retry_after_seconds: int


def consume_submission_rate_limit(
    redis_client: Redis,
    *,
    secret: str | bytes,
    user_id: str,
    per_user_limit: int,
    window_seconds: int,
) -> SubmissionRateLimitDecision:
    """Atomically limit source submissions per account in a fixed time window."""
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("user_id must be a non-empty string.")
    if (
        isinstance(per_user_limit, bool)
        or not isinstance(per_user_limit, int)
        or per_user_limit < 1
    ):
        raise ValueError("per_user_limit must be a positive integer.")
    if isinstance(window_seconds, bool) or not isinstance(window_seconds, int):
        raise TypeError("window_seconds must be an integer.")
    if window_seconds < 1:
        raise ValueError("window_seconds must be a positive integer.")

    key_secret = _secret_bytes(secret)
    digest = hmac.new(
        key_secret,
        f"submission:{user_id}".encode(),
        hashlib.sha256,
    ).hexdigest()
    key = f"hanboweioj:submission:{digest}"
    window_ms = window_seconds * 1000
    result = redis_client.eval(
        _SUBMISSION_LIMIT_SCRIPT,
        1,
        key,
        per_user_limit,
        window_ms,
    )
    if not isinstance(result, (list, tuple)) or len(result) != 2:
        raise RuntimeError("Redis returned an invalid submission rate-limit result.")
    attempts, ttl_ms = (int(value) for value in result)
    allowed = attempts <= per_user_limit
    retry_after_seconds = 0 if allowed else max(1, (ttl_ms + 999) // 1000)
    return SubmissionRateLimitDecision(
        allowed=allowed,
        attempts=attempts,
        retry_after_seconds=retry_after_seconds,
    )
