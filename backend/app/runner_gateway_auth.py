"""Server-side HMAC authentication primitives for a separately deployed Runner gateway.

This module verifies requests only. It does not expose an HTTP endpoint and does not
execute submitted code. A production gateway must wire it to the raw request target,
raw body bytes, a dedicated identity and a durable Redis replay store.
"""

from __future__ import annotations

import hashlib
import hmac
import math
import re
import time
from collections.abc import Mapping
from typing import Protocol

import redis

_TIMESTAMP_PATTERN = re.compile(r"^[0-9]{1,12}$")
_NONCE_PATTERN = re.compile(r"^[0-9a-f]{32}$")
_SIGNATURE_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_IDENTITY_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_KEY_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

# Test archives are capped at 64 MiB and base64 expands them by roughly one third.
# Leave bounded room for JSON metadata and source code in the authenticated envelope.
MAX_RUNNER_REQUEST_BYTES = 90 * 1024 * 1024


class RunnerAuthenticationError(ValueError):
    """The Runner request is malformed, unauthenticated, stale or replayed."""


class RunnerReplayStoreUnavailable(RuntimeError):
    """The replay store cannot guarantee one-time nonce consumption."""


class NonceStore(Protocol):
    def claim(self, key: str, *, ttl_seconds: int) -> bool:
        """Atomically claim a nonce key once for the supplied retention period."""


class RedisNonceStore:
    """Atomic nonce claims backed by Redis SET NX EX."""

    def __init__(self, client: redis.Redis, *, namespace: str = "hanbowei:runner:nonce"):
        if not isinstance(namespace, str) or not namespace or len(namespace) > 128:
            raise ValueError("Runner nonce namespace is invalid")
        self.client = client
        self.namespace = namespace

    def claim(self, key: str, *, ttl_seconds: int) -> bool:
        result = self.client.set(
            f"{self.namespace}:{key}",
            "1",
            nx=True,
            ex=ttl_seconds,
        )
        return result is not None and result is not False


def verify_runner_request(
    *,
    method: str,
    path: str,
    body: bytes,
    headers: Mapping[str, str],
    shared_secret: str,
    identity: str,
    nonce_store: NonceStore,
    key_id: str = "default",
    now: float | None = None,
    allowed_clock_skew_seconds: int = 30,
    max_body_bytes: int = MAX_RUNNER_REQUEST_BYTES,
) -> None:
    """Verify the exact canonical request format emitted by the Runner client.

    The path must be the exact origin-form request target (path plus query string,
    if present), without URL normalization. The body must be the exact raw bytes
    received on the wire. The gateway must reject duplicate authentication headers
    before converting them to a mapping.
    """
    if not isinstance(shared_secret, str) or len(shared_secret.encode("utf-8")) < 32:
        raise ValueError("Runner shared secret must contain at least 32 UTF-8 bytes")
    if not isinstance(identity, str) or not _IDENTITY_PATTERN.fullmatch(identity):
        raise ValueError("Runner identity is invalid")
    if not isinstance(key_id, str) or not _KEY_ID_PATTERN.fullmatch(key_id):
        raise ValueError("Runner key identifier is invalid")
    if (
        isinstance(allowed_clock_skew_seconds, bool)
        or not isinstance(allowed_clock_skew_seconds, int)
        or not 1 <= allowed_clock_skew_seconds <= 300
    ):
        raise ValueError("Runner clock-skew allowance is invalid")
    if (
        isinstance(max_body_bytes, bool)
        or not isinstance(max_body_bytes, int)
        or not 0 <= max_body_bytes <= MAX_RUNNER_REQUEST_BYTES
    ):
        raise ValueError("Runner body-size limit is invalid")
    if not isinstance(body, bytes) or len(body) > max_body_bytes:
        raise RunnerAuthenticationError("Runner request body is invalid or too large")
    if not isinstance(method, str) or not method or not method.isascii() or not method.isalpha():
        raise RunnerAuthenticationError("Runner request method is invalid")
    if (
        not isinstance(path, str)
        or not path.startswith("/")
        or path.startswith("//")
        or "#" in path
        or "\\" in path
        or any(ord(char) < 33 or ord(char) > 126 for char in path)
    ):
        raise RunnerAuthenticationError("Runner request target is invalid")

    if not isinstance(headers, Mapping):
        raise RunnerAuthenticationError("Runner authentication headers are invalid")
    normalized_headers: dict[str, str] = {}
    for key, value in headers.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise RunnerAuthenticationError("Runner authentication headers are invalid")
        normalized_key = key.lower()
        if normalized_key in normalized_headers:
            raise RunnerAuthenticationError("Runner authentication headers contain duplicates")
        normalized_headers[normalized_key] = value

    supplied_key_id = normalized_headers.get("x-runner-key-id")
    timestamp = normalized_headers.get("x-runner-timestamp")
    nonce = normalized_headers.get("x-runner-nonce")
    signature = normalized_headers.get("x-runner-signature")
    if not all(
        isinstance(value, str)
        for value in (supplied_key_id, timestamp, nonce, signature)
    ):
        raise RunnerAuthenticationError("Runner authentication headers are missing")
    if supplied_key_id != key_id:
        raise RunnerAuthenticationError("Runner key identifier is unknown or inactive")
    if not _TIMESTAMP_PATTERN.fullmatch(timestamp):
        raise RunnerAuthenticationError("Runner timestamp is invalid")
    if not _NONCE_PATTERN.fullmatch(nonce):
        raise RunnerAuthenticationError("Runner nonce is invalid")
    if not _SIGNATURE_PATTERN.fullmatch(signature):
        raise RunnerAuthenticationError("Runner signature is invalid")

    timestamp_value = int(timestamp)
    current_time = time.time() if now is None else now
    if (
        isinstance(current_time, bool)
        or not isinstance(current_time, (int, float))
        or not math.isfinite(current_time)
        or abs(current_time - timestamp_value) > allowed_clock_skew_seconds
    ):
        raise RunnerAuthenticationError("Runner request timestamp is outside the allowed window")

    signed = b".".join(
        (
            method.upper().encode("ascii"),
            path.encode("utf-8"),
            key_id.encode("ascii"),
            timestamp.encode("ascii"),
            nonce.encode("ascii"),
            body,
        )
    )
    expected_signature = hmac.new(
        shared_secret.encode("utf-8"),
        signed,
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, signature):
        raise RunnerAuthenticationError("Runner request signature is invalid")

    # Retain claims for the full period in which this timestamp can still be accepted.
    try:
        claimed = nonce_store.claim(
            f"{identity}:{key_id}:{nonce}",
            ttl_seconds=(2 * allowed_clock_skew_seconds) + 1,
        )
    except Exception as exc:
        raise RunnerReplayStoreUnavailable(
            "Runner replay protection is temporarily unavailable"
        ) from exc
    if not claimed:
        raise RunnerAuthenticationError("Runner request nonce has already been used")
