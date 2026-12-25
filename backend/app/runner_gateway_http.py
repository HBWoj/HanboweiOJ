"""ASGI request extraction adapter for the reusable Runner HMAC verifier.

This module does not expose a Runner endpoint or execute code. A future gateway
can use it to authenticate the exact request target and raw body before parsing
or dispatching a job.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from starlette.concurrency import run_in_threadpool

from app.runner_gateway_auth import (
    MAX_RUNNER_REQUEST_BYTES,
    NonceStore,
    RunnerAuthenticationError,
    verify_runner_request,
)
from app.runner_keyring import RunnerKeyring
from app.runner_keyring_auth import verify_runner_request_with_keyring
from app.runner_tls_identity import (
    RunnerTLSIdentityMap,
    resolve_runner_identity_from_asgi_scope,
)

if TYPE_CHECKING:
    from starlette.requests import Request


_REQUIRED_HEADERS = {
    b"x-runner-key-id": "X-Runner-Key-Id",
    b"x-runner-timestamp": "X-Runner-Timestamp",
    b"x-runner-nonce": "X-Runner-Nonce",
    b"x-runner-signature": "X-Runner-Signature",
}


def _request_target(request: Request) -> str:
    raw_path = request.scope.get("raw_path")
    query_string = request.scope.get("query_string", b"")
    if not isinstance(raw_path, bytes) or not raw_path.startswith(b"/"):
        raise RunnerAuthenticationError("request target is invalid")
    if not isinstance(query_string, bytes):
        raise RunnerAuthenticationError("request target is invalid")
    try:
        path = raw_path.decode("ascii")
        query = query_string.decode("ascii")
    except UnicodeDecodeError as exc:
        raise RunnerAuthenticationError("request target is invalid") from exc
    return f"{path}?{query}" if query else path


def _authentication_headers(request: Request) -> dict[str, str]:
    raw_headers = request.scope.get("headers")
    if not isinstance(raw_headers, (list, tuple)):
        raise RunnerAuthenticationError("authentication headers are invalid")

    selected: dict[bytes, str] = {}
    for item in raw_headers:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise RunnerAuthenticationError("authentication headers are invalid")
        name, value = item
        if not isinstance(name, bytes) or not isinstance(value, bytes):
            raise RunnerAuthenticationError("authentication headers are invalid")
        normalized_name = name.lower()
        if normalized_name not in _REQUIRED_HEADERS:
            continue
        if normalized_name in selected:
            raise RunnerAuthenticationError("duplicate authentication headers")
        try:
            selected[normalized_name] = value.decode("ascii")
        except UnicodeDecodeError as exc:
            raise RunnerAuthenticationError("authentication headers are invalid") from exc

    return {_REQUIRED_HEADERS[name]: value for name, value in selected.items()}


def _validate_declared_content_length(request: Request, max_body_bytes: int) -> None:
    """Reject ambiguous or oversized Content-Length before consuming the body.

    The streaming limit below remains authoritative because clients can omit or
    misstate Content-Length. The reverse proxy must still enforce its own
    pre-buffer request-body limit.
    """
    raw_headers = request.scope.get("headers")
    if not isinstance(raw_headers, (list, tuple)):
        raise RunnerAuthenticationError("request headers are invalid")

    content_lengths: list[bytes] = []
    for item in raw_headers:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise RunnerAuthenticationError("request headers are invalid")
        name, value = item
        if not isinstance(name, bytes) or not isinstance(value, bytes):
            raise RunnerAuthenticationError("request headers are invalid")
        if name.lower() == b"content-length":
            content_lengths.append(value)

    if not content_lengths:
        return
    if len(content_lengths) != 1:
        raise RunnerAuthenticationError("duplicate Content-Length headers")

    raw_length = content_lengths[0]
    if (
        not raw_length
        or len(raw_length) > 20
        or not raw_length.isdigit()
        or not raw_length.isascii()
    ):
        raise RunnerAuthenticationError("Content-Length header is invalid")

    if int(raw_length) > max_body_bytes:
        raise RunnerAuthenticationError("request body is too large")


async def authenticate_runner_http_request(
    request: Request,
    *,
    shared_secret: str | None = None,
    identity: str,
    nonce_store: NonceStore,
    key_id: str = "default",
    keyring: RunnerKeyring | None = None,
    now: int | None = None,
    allowed_clock_skew_seconds: int = 30,
    max_body_bytes: int = MAX_RUNNER_REQUEST_BYTES,
) -> None:
    """Verify one ASGI request before its body is parsed or its job is dispatched.

    Supply exactly one of a shared secret (legacy single-key mode) or a keyring
    (rotation-capable mode). The caller must derive identity from an authenticated
    transport/network boundary, never from request data. On success, the exact raw
    body is cached so the endpoint can subsequently call request.json().
    """
    if (shared_secret is None) == (keyring is None):
        raise ValueError("Provide exactly one Runner shared secret or keyring")
    if keyring is not None and not isinstance(keyring, RunnerKeyring):
        raise TypeError("Runner keyring is required")
    if (
        isinstance(max_body_bytes, bool)
        or not isinstance(max_body_bytes, int)
        or max_body_bytes < 1
        or max_body_bytes > MAX_RUNNER_REQUEST_BYTES
    ):
        raise ValueError("Runner HTTP body-size limit is invalid")

    headers = _authentication_headers(request)
    path = _request_target(request)
    _validate_declared_content_length(request, max_body_bytes)

    chunks: list[bytes] = []
    total_bytes = 0
    async for chunk in request.stream():
        total_bytes += len(chunk)
        if total_bytes > max_body_bytes:
            raise RunnerAuthenticationError("request body is too large")
        chunks.append(chunk)
    body = b"".join(chunks)

    if keyring is not None:
        await run_in_threadpool(
            verify_runner_request_with_keyring,
            method=request.method,
            path=path,
            body=body,
            headers=headers,
            keyring=keyring,
            identity=identity,
            nonce_store=nonce_store,
            now=now,
            allowed_clock_skew_seconds=allowed_clock_skew_seconds,
            max_body_bytes=max_body_bytes,
        )
    else:
        await run_in_threadpool(
            verify_runner_request,
            method=request.method,
            path=path,
            body=body,
            headers=headers,
            shared_secret=shared_secret,
            identity=identity,
            nonce_store=nonce_store,
            key_id=key_id,
            now=now,
            allowed_clock_skew_seconds=allowed_clock_skew_seconds,
            max_body_bytes=max_body_bytes,
        )
    request._body = body
    request.state.runner_identity = identity



async def authenticate_runner_tls_http_request(
    request: Request,
    *,
    identity_map: RunnerTLSIdentityMap,
    nonce_store: NonceStore,
    shared_secret: str | None = None,
    key_id: str = "default",
    keyring: RunnerKeyring | None = None,
    now: int | None = None,
    allowed_clock_skew_seconds: int = 30,
    max_body_bytes: int = MAX_RUNNER_REQUEST_BYTES,
) -> None:
    """Derive identity from the ASGI TLS peer certificate, then verify the request.

    This wrapper prevents a gateway caller from accidentally passing a
    request-derived identity to the HMAC adapter. The TLS server must already
    have validated the peer certificate chain during the handshake.
    """
    identity = resolve_runner_identity_from_asgi_scope(request.scope, identity_map)
    await authenticate_runner_http_request(
        request,
        shared_secret=shared_secret,
        identity=identity,
        nonce_store=nonce_store,
        key_id=key_id,
        keyring=keyring,
        now=now,
        allowed_clock_skew_seconds=allowed_clock_skew_seconds,
        max_body_bytes=max_body_bytes,
    )
