from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.request_limits import RequestBodyLimitMiddleware


def make_client():
    app = FastAPI()

    @app.put("/api/v1/problems/{slug}/versions/{version_id}/test-package")
    async def package_upload(request: Request):
        body = await request.body()
        return {"size": len(body)}

    @app.post("/small")
    async def small_request(request: Request):
        body = await request.body()
        return {"size": len(body)}

    app.add_middleware(
        RequestBodyLimitMiddleware,
        max_body_bytes=4,
        path_limits={("PUT", "/api/v1/problems/*/versions/*/test-package"): 8},
    )
    return TestClient(app)


def test_path_specific_limit_allows_bounded_test_package_upload():
    client = make_client()
    response = client.put(
        "/api/v1/problems/sample/versions/00000000-0000-0000-0000-000000000001/test-package",
        content=b"12345678",
    )

    assert response.status_code == 200
    assert response.json()["size"] == 8


def test_path_specific_limit_rejects_oversized_test_package_upload():
    client = make_client()
    response = client.put(
        "/api/v1/problems/sample/versions/00000000-0000-0000-0000-000000000001/test-package",
        content=b"123456789",
    )

    assert response.status_code == 413


def test_default_body_limit_remains_unchanged_for_other_routes():
    client = make_client()
    response = client.post("/small", content=b"12345")

    assert response.status_code == 413


def test_extremely_long_content_length_is_rejected_without_integer_conversion():
    client = make_client()
    response = client.post(
        "/small",
        content=b"",
        headers={"Content-Length": "9" * 5000},
    )

    assert response.status_code == 413


def test_large_upload_limit_does_not_match_unrelated_route_suffix():
    client = make_client()
    response = client.post("/other/test-package", content=b"12345")

    assert response.status_code == 404


def test_large_upload_limit_does_not_match_short_problem_route():
    client = make_client()
    response = client.put("/api/v1/problems/sample/test-package", content=b"12345")

    assert response.status_code == 404
\n