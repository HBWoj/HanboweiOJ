import asyncio

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.request_limits import MAX_REQUEST_BODY_BYTES, RequestBodyLimitMiddleware

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_request_body_limit_rejects_oversized_declared_content_length() -> None:
    response = client.post(
        "/api/v1/auth/login",
        content=b"x" * (MAX_REQUEST_BODY_BYTES + 1),
        headers={
            "content-type": "application/json",
            "origin": "http://localhost:3000",
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large."
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_request_body_limit_rejects_oversized_streamed_body() -> None:
    sent = []
    messages = [
        {"type": "http.request", "body": b"123456", "more_body": True},
        {"type": "http.request", "body": b"78901", "more_body": True},
    ]

    async def app(scope, receive, send):
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if not message.get("more_body", False):
                break

    async def receive():
        return messages.pop(0)

    async def send(message):
        sent.append(message)

    middleware = RequestBodyLimitMiddleware(app, max_body_bytes=10)
    asyncio.run(middleware({"type": "http", "headers": []}, receive, send))

    assert sent[0]["status"] == 413
    assert b"Request body too large." in sent[1]["body"]


@pytest.mark.parametrize("content_length", [b"", b"+10", b" 10", b"10 ", b"1, 1"])
def test_request_body_limit_rejects_non_digit_content_length(content_length: bytes) -> None:
    sent = []
    app_called = False

    async def app(scope, receive, send):
        nonlocal app_called
        app_called = True

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    middleware = RequestBodyLimitMiddleware(app, max_body_bytes=10)
    asyncio.run(
        middleware(
            {"type": "http", "headers": [(b"content-length", content_length)]},
            receive,
            send,
        )
    )

    assert not app_called
    assert sent[0]["status"] == 400
    assert b"Invalid Content-Length header." in sent[1]["body"]


def test_request_body_limit_accepts_zero_content_length() -> None:
    sent = []
    app_called = False

    async def app(scope, receive, send):
        nonlocal app_called
        app_called = True
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    middleware = RequestBodyLimitMiddleware(app, max_body_bytes=10)
    asyncio.run(
        middleware(
            {"type": "http", "headers": [(b"content-length", b"0")]},
            receive,
            send,
        )
    )

    assert app_called
    assert sent[0]["status"] == 204


def test_request_body_limit_rejects_duplicate_content_length_headers() -> None:
    sent = []
    app_called = False

    async def app(scope, receive, send):
        nonlocal app_called
        app_called = True

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    middleware = RequestBodyLimitMiddleware(app, max_body_bytes=10)
    asyncio.run(
        middleware(
            {
                "type": "http",
                "headers": [
                    (b"content-length", b"1"),
                    (b"content-length", b"1"),
                ],
            },
            receive,
            send,
        )
    )

    assert not app_called
    assert sent[0]["status"] == 400
