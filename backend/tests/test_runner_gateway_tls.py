import asyncio
import hashlib
import ssl

import pytest
from starlette.requests import Request

from app.runner_gateway_auth import RunnerAuthenticationError
from app.runner_gateway_http import authenticate_runner_tls_http_request
from app.runner_tls_identity import RunnerTLSIdentityMap

SECRET = "runner-shared-secret-that-is-at-least-32-bytes"
NOW = 1_800_000_000
CERTIFICATE = """-----BEGIN CERTIFICATE-----
AQIDBA==
-----END CERTIFICATE-----"""
FINGERPRINT = hashlib.sha256(ssl.PEM_cert_to_DER_cert(CERTIFICATE)).hexdigest()
IDENTITY = "spiffe://hanbowei.example/runner/controller/prod"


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


def signed_headers(body: bytes, nonce: str) -> list[tuple[bytes, bytes]]:
    import hmac

    import hashlib

    path = b"/v1/jobs"
    timestamp = str(NOW).encode()
    signed = b".".join(
        (b"POST", path, b"default", timestamp, nonce.encode(), body)
    )
    signature = hmac.new(SECRET.encode(), signed, hashlib.sha256).hexdigest()
    return [
        (b"x-runner-key-id", b"default"),
        (b"x-runner-timestamp", timestamp),
        (b"x-runner-nonce", nonce.encode()),
        (b"x-runner-signature", signature.encode()),
        (b"x-runner-identity", b"forged-by-request"),
    ]


def make_request(body: bytes, headers: list[tuple[bytes, bytes]], *, tls=True):
    messages = [{"type": "http.request", "body": body, "more_body": False}]

    async def receive():
        return messages.pop(0)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "https" if tls else "http",
        "path": "/v1/jobs",
        "raw_path": b"/v1/jobs",
        "query_string": b"",
        "root_path": "",
        "headers": headers,
        "client": ("127.0.0.1", 12345),
        "server": ("gateway", 443 if tls else 80),
        "state": {},
    }
    if tls:
        scope["extensions"] = {"tls": {"client_cert_chain": [CERTIFICATE]}}
    return Request(scope, receive)


def test_gateway_derives_identity_from_tls_certificate_before_hmac_auth():
    store = MemoryNonceStore()
    request = make_request(
        b'{"job_id":"tls"}',
        signed_headers(b'{"job_id":"tls"}', "0123456789abcdef0123456789abcdef"),
    )
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})

    asyncio.run(
        authenticate_runner_tls_http_request(
            request,
            identity_map=identity_map,
            shared_secret=SECRET,
            nonce_store=store,
            now=NOW,
        )
    )

    assert request.state.runner_identity == IDENTITY
    assert store.calls == [
        (f"{IDENTITY}:default:0123456789abcdef0123456789abcdef", 61)
    ]


def test_gateway_rejects_request_without_tls_peer_before_body_or_nonce_claim():
    store = MemoryNonceStore()
    request = make_request(
        b'{"job_id":"no-tls"}',
        signed_headers(b'{"job_id":"no-tls"}', "11111111111111111111111111111111"),
        tls=False,
    )
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})

    with pytest.raises(RunnerAuthenticationError, match="identity is unavailable"):
        asyncio.run(
            authenticate_runner_tls_http_request(
                request,
                identity_map=identity_map,
                shared_secret=SECRET,
                nonce_store=store,
                now=NOW,
            )
        )

    assert store.calls == []
