from fastapi.testclient import TestClient

from app.main import app
from app.request_limits import MAX_REQUEST_BODY_BYTES

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"



def test_request_body_limit_rejects_oversized_declared_content_length() -> None:
    response = client.post(
        "/api/v1/auth/login",
        content=b"x" * (MAX_REQUEST_BODY_BYTES + 1),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large."


def test_request_body_limit_rejects_oversized_streamed_body() -> None:
    def chunks():
        yield b'{"username":"student","password":"'
        yield b"x" * MAX_REQUEST_BODY_BYTES
        yield b'"}'

    response = client.post(
        "/api/v1/auth/login",
        content=chunks(),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body too large."
