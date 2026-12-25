import asyncio

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
from starlette.requests import Request as StarletteRequest

from app.runner_gateway_auth import RunnerAuthenticationError, RunnerReplayStoreUnavailable
from app.runner_gateway_http import authenticate_runner_http_request
from app.runner_keyring import RunnerKeyring

SECRET = "runner-shared-secret-that-is-at-least-32-bytes"
IDENTITY = "judge-worker-test"
NOW = 1_800_000_000


class MemoryNonceStore:
    def __init__(self):
        self.claimed = set()
        self.calls = []

    def claim(self, key, *, ttl_seconds):
        self.calls.append((key, ttl_seconds))
        if key in self.claimed:
            return False
        self.claimed.add(key)
        return True


def sign(
    method: str, path: str, body: bytes, nonce: str, key_id: str = "default"
) -> dict[str, str]:
    import hashlib
    import hmac

    signed = b".".join(
        (
            method.upper().encode("ascii"),
            path.encode("ascii"),
            key_id.encode("ascii"),
            str(NOW).encode("ascii"),
            nonce.encode("ascii"),
            body,
        )
    )
    signature = hmac.new(SECRET.encode(), signed, hashlib.sha256).hexdigest()
    return {
        "X-Runner-Key-Id": key_id,
        "X-Runner-Timestamp": str(NOW),
        "X-Runner-Nonce": nonce,
        "X-Runner-Signature": signature,
    }


def make_client(
    store: MemoryNonceStore,
    *,
    max_body_bytes: int = 1024,
    key_id: str = "default",
    keyring: RunnerKeyring | None = None,
):
    app = FastAPI()

    @app.post("/v1/jobs")
    async def create_job(request: Request):
        try:
            await authenticate_runner_http_request(
                request,
                shared_secret=None if keyring is not None else SECRET,
                keyring=keyring,
                identity=IDENTITY,
                nonce_store=store,
                key_id=key_id,
                now=NOW,
                max_body_bytes=max_body_bytes,
            )
        except RunnerReplayStoreUnavailable as exc:
            raise HTTPException(
                status_code=503, detail="Runner replay protection unavailable"
            ) from exc
        except RunnerAuthenticationError as exc:
            raise HTTPException(status_code=401, detail=str(exc)) from exc
        return {
            "identity": request.state.runner_identity,
            "payload": await request.json(),
        }

    return TestClient(app)


def make_asgi_request(body: bytes, headers: list[tuple[bytes, bytes]]):
    messages = [
        {
            "type": "http.request",
            "body": body,
            "more_body": False,
        }
    ]

    async def receive():
        return messages.pop(0)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/v1/jobs",
        "raw_path": b"/v1/jobs",
        "query_string": b"",
        "root_path": "",
        "headers": headers,
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }
    return StarletteRequest(scope, receive)


def test_asgi_adapter_verifies_raw_target_body_and_caches_body_for_endpoint():
    store = MemoryNonceStore()
    client = make_client(store)
    body = b'{"job_id":"abc"}'
    path = "/v1/jobs?queue=cpp17"
    headers = sign("POST", path, body, "0123456789abcdef0123456789abcdef")

    response = client.post(path, content=body, headers=headers)

    assert response.status_code == 200
    assert response.json() == {"identity": IDENTITY, "payload": {"job_id": "abc"}}
    assert store.calls == [(f"{IDENTITY}:default:0123456789abcdef0123456789abcdef", 61)]


def test_asgi_adapter_accepts_an_explicit_rotated_key_identifier():
    store = MemoryNonceStore()
    client = make_client(store, key_id="worker-rotation-2")
    body = b'{"job_id":"abc"}'
    headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "0123456789abcdef0123456789abcdef",
        key_id="worker-rotation-2",
    )

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 200
    assert store.calls == [(f"{IDENTITY}:worker-rotation-2:0123456789abcdef0123456789abcdef", 61)]


def test_asgi_adapter_authenticates_with_keyring_and_preserves_raw_body():
    store = MemoryNonceStore()
    keyring = RunnerKeyring({"worker-current": SECRET})
    client = make_client(store, keyring=keyring)
    body = b'{"job_id":"keyring"}'
    nonce = "abababababababababababababababab"
    headers = sign("POST", "/v1/jobs", body, nonce, key_id="worker-current")

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 200
    assert response.json() == {"identity": IDENTITY, "payload": {"job_id": "keyring"}}
    assert store.calls == [(f"{IDENTITY}:worker-current:{nonce}", 61)]


def test_asgi_adapter_rejects_revoked_key_before_replay_claim():
    store = MemoryNonceStore()
    client = make_client(store, keyring=RunnerKeyring({"worker-current": SECRET}))
    body = b'{"job_id":"revoked"}'
    headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "cdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcd",
        key_id="worker-revoked",
    )

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 401
    assert "unknown or inactive" in response.json()["detail"]
    assert store.calls == []


def test_asgi_adapter_rejects_replayed_nonce():
    store = MemoryNonceStore()
    client = make_client(store)
    body = b'{"job_id":"abc"}'
    headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "abcdef0123456789abcdef0123456789",
    )

    first = client.post("/v1/jobs", content=body, headers=headers)
    second = client.post("/v1/jobs", content=body, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 401
    assert "already been used" in second.json()["detail"]


def test_asgi_adapter_rejects_body_tampering_before_nonce_claim():
    store = MemoryNonceStore()
    client = make_client(store)
    signed_body = b'{"job_id":"expected"}'
    headers = sign(
        "POST",
        "/v1/jobs",
        signed_body,
        "11111111111111111111111111111111",
    )

    response = client.post("/v1/jobs", content=b'{"job_id":"changed"}', headers=headers)

    assert response.status_code == 401
    assert "signature is invalid" in response.json()["detail"]
    assert store.calls == []


def test_asgi_adapter_rejects_duplicate_authentication_headers():
    store = MemoryNonceStore()
    client = make_client(store)
    body = b'{"job_id":"abc"}'
    signed_headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "22222222222222222222222222222222",
    )
    headers = [
        *signed_headers.items(),
        ("x-runner-nonce", "33333333333333333333333333333333"),
    ]

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 401
    assert "duplicate authentication headers" in response.json()["detail"]
    assert store.calls == []


def test_asgi_adapter_rejects_duplicate_content_length_headers():
    store = MemoryNonceStore()
    client = make_client(store)
    body = b"{}"
    headers = [
        *sign(
            "POST",
            "/v1/jobs",
            body,
            "33333333333333333333333333333333",
        ).items(),
        ("Content-Length", str(len(body))),
        ("content-length", str(len(body))),
    ]

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 401
    assert "duplicate Content-Length" in response.json()["detail"]
    assert store.calls == []


def test_asgi_adapter_rejects_invalid_content_length_header():
    store = MemoryNonceStore()
    client = make_client(store)
    body = b"{}"
    headers = [
        *sign(
            "POST",
            "/v1/jobs",
            body,
            "44444444444444444444444444444444",
        ).items(),
        ("Content-Length", "+2"),
    ]

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 401
    assert "Content-Length header is invalid" in response.json()["detail"]
    assert store.calls == []


def test_asgi_adapter_enforces_declared_body_limit_before_replay_claim():
    store = MemoryNonceStore()
    client = make_client(store, max_body_bytes=8)
    body = b"123456789"
    headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "55555555555555555555555555555555",
    )

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 401
    assert "body is too large" in response.json()["detail"]
    assert store.calls == []


class UnavailableNonceStore:
    def claim(self, _key, *, ttl_seconds):
        raise ConnectionError("redis unavailable")


def test_asgi_adapter_fails_closed_when_replay_store_is_unavailable():
    client = make_client(UnavailableNonceStore())
    body = b'{"job_id":"abc"}'
    headers = sign(
        "POST",
        "/v1/jobs",
        body,
        "66666666666666666666666666666666",
    )

    response = client.post("/v1/jobs", content=body, headers=headers)

    assert response.status_code == 503
    assert response.json()["detail"] == "Runner replay protection unavailable"


def test_asgi_adapter_streaming_limit_applies_when_content_length_is_absent():
    store = MemoryNonceStore()
    body = b"123456789"
    headers = [
        (key.lower().encode("ascii"), value.encode("ascii"))
        for key, value in sign(
            "POST",
            "/v1/jobs",
            body,
            "77777777777777777777777777777777",
        ).items()
    ]
    request = make_asgi_request(body, headers)

    try:
        asyncio.run(
            authenticate_runner_http_request(
                request,
                shared_secret=SECRET,
                identity=IDENTITY,
                nonce_store=store,
                now=NOW,
                max_body_bytes=8,
            )
        )
    except RunnerAuthenticationError as exc:
        assert "body is too large" in str(exc)
    else:
        raise AssertionError("oversized streamed body was accepted")

    assert store.calls == []


def test_asgi_adapter_streaming_limit_rejects_understated_content_length():
    store = MemoryNonceStore()
    body = b"123456789"
    headers = [
        (key.lower().encode("ascii"), value.encode("ascii"))
        for key, value in sign(
            "POST",
            "/v1/jobs",
            body,
            "88888888888888888888888888888888",
        ).items()
    ]
    headers.append((b"content-length", b"1"))
    request = make_asgi_request(body, headers)

    try:
        asyncio.run(
            authenticate_runner_http_request(
                request,
                shared_secret=SECRET,
                identity=IDENTITY,
                nonce_store=store,
                now=NOW,
                max_body_bytes=8,
            )
        )
    except RunnerAuthenticationError as exc:
        assert "body is too large" in str(exc)
    else:
        raise AssertionError("understated Content-Length bypassed the body limit")

    assert store.calls == []


def test_asgi_adapter_accepts_chunked_streaming_body_without_content_length():
    store = MemoryNonceStore()
    body = b'{"job_id":"chunked"}'
    nonce = "99999999999999999999999999999999"
    headers = [
        (key.lower().encode("ascii"), value.encode("ascii"))
        for key, value in sign("POST", "/v1/jobs", body, nonce).items()
    ]
    request = make_asgi_request(body, headers)

    asyncio.run(
        authenticate_runner_http_request(
            request,
            shared_secret=SECRET,
            identity=IDENTITY,
            nonce_store=store,
            now=NOW,
            max_body_bytes=128,
        )
    )

    assert request.state.runner_identity == IDENTITY
    assert asyncio.run(request.json()) == {"job_id": "chunked"}
    assert store.calls == [(f"{IDENTITY}:default:{nonce}", 61)]
