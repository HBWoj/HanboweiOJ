import hashlib
import hmac

import httpx
import pytest

from app.runner_client import HTTPRunner
from app.runner_gateway_auth import (
    RedisNonceStore,
    RunnerAuthenticationError,
    RunnerReplayStoreUnavailable,
    verify_runner_request,
)

SECRET = "runner-shared-secret-that-is-at-least-32-bytes"
IDENTITY = "judge-worker-prod"
NOW = 1_800_000_000
METHOD = "POST"
PATH = "/v1/jobs/claim?queue=cpp17"
BODY = b'{"submission_id":"abc","source_code":"int main() {}"}'


class MemoryNonceStore:
    def __init__(self):
        self.claimed = {}
        self.calls = []

    def claim(self, key, *, ttl_seconds):
        self.calls.append((key, ttl_seconds))
        if key in self.claimed:
            return False
        self.claimed[key] = True
        return True


class RedisStub:
    def __init__(self, result="OK", error=None):
        self.result = result
        self.error = error
        self.calls = []

    def set(self, key, value, *, nx, ex):
        self.calls.append((key, value, nx, ex))
        if self.error:
            raise self.error
        return self.result


def signed_headers(
    *,
    method=METHOD,
    path=PATH,
    body=BODY,
    timestamp=str(NOW),
    nonce="0123456789abcdef0123456789abcdef",
    secret=SECRET,
    key_id="default",
):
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
    signature = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return {
        "X-Runner-Key-Id": key_id,
        "X-Runner-Timestamp": timestamp,
        "X-Runner-Nonce": nonce,
        "X-Runner-Signature": signature,
    }


def verify(headers, store, **overrides):
    options = {
        "method": METHOD,
        "path": PATH,
        "body": BODY,
        "headers": headers,
        "shared_secret": SECRET,
        "identity": IDENTITY,
        "nonce_store": store,
        "now": NOW,
        "key_id": "default",
    }
    options.update(overrides)
    return verify_runner_request(**options)


def test_valid_request_is_authenticated_and_nonce_is_atomically_claimed():
    store = MemoryNonceStore()

    verify(signed_headers(), store)

    assert store.calls == [(f"{IDENTITY}:default:0123456789abcdef0123456789abcdef", 61)]


def test_same_nonce_cannot_be_used_twice_for_same_runner_identity():
    store = MemoryNonceStore()
    headers = signed_headers()

    verify(headers, store)
    with pytest.raises(RunnerAuthenticationError, match="already been used"):
        verify(headers, store)


def test_key_identifier_is_bound_to_signature_and_nonce_namespace():
    store = MemoryNonceStore()
    headers = signed_headers(key_id="worker-2026-12")

    verify(headers, store, key_id="worker-2026-12")

    assert store.calls == [
        (f"{IDENTITY}:worker-2026-12:0123456789abcdef0123456789abcdef", 61)
    ]
    with pytest.raises(RunnerAuthenticationError, match="key identifier"):
        verify(headers, MemoryNonceStore(), key_id="revoked-key")


def test_key_identifier_tampering_invalidates_signature():
    headers = signed_headers(key_id="worker-current")
    with pytest.raises(RunnerAuthenticationError, match="key identifier"):
        verify(headers, MemoryNonceStore())


def test_invalid_key_identifier_is_rejected():
    with pytest.raises(ValueError, match="key identifier"):
        verify(signed_headers(), MemoryNonceStore(), key_id="invalid key")


def test_same_nonce_can_be_used_by_a_different_runner_identity():
    store = MemoryNonceStore()
    headers = signed_headers()

    verify(headers, store)
    verify(headers, store, identity="judge-worker-staging")

    assert len(store.calls) == 2


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", PATH, BODY),
        (METHOD, "/v1/jobs/other", BODY),
        (METHOD, PATH, b'{"tampered":true}'),
    ],
)
def test_signature_binds_method_path_and_exact_body(method, path, body):
    store = MemoryNonceStore()

    with pytest.raises(RunnerAuthenticationError, match="signature is invalid"):
        verify(signed_headers(), store, method=method, path=path, body=body)

    assert store.calls == []


@pytest.mark.parametrize("timestamp", [str(NOW - 31), str(NOW + 31), "1e9", "+1800000000", ""])
def test_stale_future_or_malformed_timestamp_is_rejected(timestamp):
    store = MemoryNonceStore()

    with pytest.raises(RunnerAuthenticationError, match="timestamp"):
        verify(signed_headers(timestamp=timestamp), store)

    assert store.calls == []


@pytest.mark.parametrize(
    ("nonce", "signature"),
    [
        ("not-a-nonce", "0" * 64),
        ("0" * 32, "not-a-signature"),
        ("0" * 31, "0" * 64),
    ],
)
def test_malformed_nonce_or_signature_is_rejected(nonce, signature):
    store = MemoryNonceStore()
    headers = signed_headers()
    headers["X-Runner-Nonce"] = nonce
    headers["X-Runner-Signature"] = signature

    with pytest.raises(RunnerAuthenticationError):
        verify(headers, store)

    assert store.calls == []


def test_missing_authentication_headers_are_rejected():
    with pytest.raises(RunnerAuthenticationError, match="headers are missing"):
        verify({}, MemoryNonceStore())


def test_request_body_limit_is_checked_before_replay_store_access():
    store = MemoryNonceStore()

    with pytest.raises(RunnerAuthenticationError, match="too large"):
        verify(signed_headers(), store, body=b"x" * 20, max_body_bytes=10)

    assert store.calls == []


def test_replay_store_failure_fails_closed():
    class UnavailableStore:
        def claim(self, _key, *, ttl_seconds):
            raise ConnectionError("redis unavailable")

    with pytest.raises(RunnerReplayStoreUnavailable, match="replay protection"):
        verify(signed_headers(), UnavailableStore())


def test_redis_nonce_store_uses_atomic_set_nx_with_expiry():
    client = RedisStub()
    store = RedisNonceStore(client, namespace="test:runner:nonce")

    assert store.claim("worker:nonce", ttl_seconds=61)
    assert client.calls == [("test:runner:nonce:worker:nonce", "1", True, 61)]


def test_redis_nonce_store_returns_false_when_nonce_already_exists():
    client = RedisStub(result=None)
    store = RedisNonceStore(client)

    assert not store.claim("worker:nonce", ttl_seconds=61)


def test_invalid_identity_and_clock_skew_settings_are_rejected():
    store = MemoryNonceStore()

    with pytest.raises(ValueError, match="identity"):
        verify(signed_headers(), store, identity="worker with spaces")
    with pytest.raises(ValueError, match="clock-skew"):
        verify(signed_headers(), store, allowed_clock_skew_seconds=True)


def test_http_runner_emits_configured_key_identifier(monkeypatch):
    monkeypatch.setattr("app.runner_client.time.time", lambda: NOW)
    monkeypatch.setattr(
        "app.runner_client.secrets.token_hex",
        lambda _length: "abcdef0123456789abcdef0123456789",
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        SECRET,
        key_id="worker-rotation-2",
    )
    try:
        headers = runner._headers(METHOD, PATH, BODY)
        assert headers["X-Runner-Key-Id"] == "worker-rotation-2"
        verify(headers, MemoryNonceStore(), key_id="worker-rotation-2")
    finally:
        runner.close()


def test_http_runner_rejects_invalid_key_identifier():
    with pytest.raises(ValueError, match="key identifier"):
        HTTPRunner(
            "https://runner.example.test",
            SECRET,
            key_id="worker key with spaces",
        )


def test_verifier_accepts_the_exact_headers_generated_by_http_runner(monkeypatch):
    monkeypatch.setattr("app.runner_client.time.time", lambda: NOW)
    monkeypatch.setattr(
        "app.runner_client.secrets.token_hex",
        lambda _length: "abcdef0123456789abcdef0123456789",
    )
    client = httpx.Client(base_url="https://runner.example.test")
    runner = HTTPRunner(
        "https://runner.example.test",
        SECRET,
        client=client,
    )
    store = MemoryNonceStore()
    try:
        headers = runner._headers(METHOD, PATH, BODY)
        verify(headers, store)
    finally:
        runner.close()


@pytest.mark.parametrize(
    "path",
    [
        "/v1/jobs/has space",
        "/v1/jobs/with\\backslash",
        "/v1/jobs/with\ttab",
        "/v1/jobs/é",
    ],
)
def test_request_target_rejects_ambiguous_or_non_ascii_characters(path):
    store = MemoryNonceStore()

    with pytest.raises(RunnerAuthenticationError, match="request target"):
        verify(signed_headers(path=path), store, path=path)

    assert store.calls == []


def test_duplicate_case_insensitive_authentication_headers_are_rejected():
    headers = signed_headers()
    headers["x-runner-timestamp"] = headers["X-Runner-Timestamp"]

    with pytest.raises(RunnerAuthenticationError, match="duplicates"):
        verify(headers, MemoryNonceStore())


def test_non_string_authentication_header_is_rejected():
    headers = signed_headers()
    headers["X-Runner-Timestamp"] = 123

    with pytest.raises(RunnerAuthenticationError, match="headers are invalid"):
        verify(headers, MemoryNonceStore())


def test_runner_gateway_default_body_limit_accepts_maximum_archive_envelope():
    from app.runner_gateway_auth import MAX_RUNNER_REQUEST_BYTES

    assert MAX_RUNNER_REQUEST_BYTES == 90 * 1024 * 1024
    assert MAX_RUNNER_REQUEST_BYTES > 64 * 1024 * 1024 * 4 / 3


def test_runner_gateway_body_limit_cannot_exceed_the_global_ceiling():
    from app.runner_gateway_auth import MAX_RUNNER_REQUEST_BYTES

    with pytest.raises(ValueError, match="body-size limit"):
        verify_runner_request(
            method=METHOD,
            path=PATH,
            body=BODY,
            headers=signed_headers(),
            shared_secret=SECRET,
            identity=IDENTITY,
            nonce_store=MemoryNonceStore(),
            max_body_bytes=MAX_RUNNER_REQUEST_BYTES + 1,
        )
