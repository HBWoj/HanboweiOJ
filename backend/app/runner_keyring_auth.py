"""Adapter that resolves a provisioned key before HMAC verification.

The caller must supply a trusted Runner identity and the exact raw request bytes/target.
The key ID is selected from the authenticated-header set but is never trusted as a
credential by itself. This module does not expose an HTTP endpoint or execute code.
"""

from __future__ import annotations

from collections.abc import Mapping

from app.runner_gateway_auth import (
    MAX_RUNNER_REQUEST_BYTES,
    NonceStore,
    RunnerAuthenticationError,
    verify_runner_request,
)
from app.runner_keyring import RunnerKeyring


def verify_runner_request_with_keyring(
    *,
    method: str,
    path: str,
    body: bytes,
    headers: Mapping[str, str],
    keyring: RunnerKeyring,
    identity: str,
    nonce_store: NonceStore,
    now: float | None = None,
    allowed_clock_skew_seconds: int = 30,
    max_body_bytes: int = MAX_RUNNER_REQUEST_BYTES,
) -> None:
    """Resolve X-Runner-Key-Id and delegate to the canonical HMAC verifier.

    `identity` must come from a trusted transport/deployment boundary, never from
    a request header or body. Duplicate key-ID headers are rejected case-insensitively.
    """
    if not isinstance(keyring, RunnerKeyring):
        raise ValueError("Runner keyring is required")
    if not isinstance(headers, Mapping):
        raise RunnerAuthenticationError("Runner authentication headers are invalid")

    supplied_key_id: str | None = None
    for name, value in headers.items():
        if not isinstance(name, str):
            raise RunnerAuthenticationError("Runner authentication headers are invalid")
        if name.lower() == "x-runner-key-id":
            if supplied_key_id is not None:
                raise RunnerAuthenticationError(
                    "Runner authentication headers contain duplicates"
                )
            if not isinstance(value, str):
                raise RunnerAuthenticationError("Runner authentication headers are invalid")
            supplied_key_id = value

    if supplied_key_id is None:
        raise RunnerAuthenticationError("Runner authentication headers are missing")

    secret = keyring.resolve(supplied_key_id)
    verify_runner_request(
        method=method,
        path=path,
        body=body,
        headers=headers,
        shared_secret=secret.decode("utf-8"),
        identity=identity,
        nonce_store=nonce_store,
        key_id=supplied_key_id,
        now=now,
        allowed_clock_skew_seconds=allowed_clock_skew_seconds,
        max_body_bytes=max_body_bytes,
    )
