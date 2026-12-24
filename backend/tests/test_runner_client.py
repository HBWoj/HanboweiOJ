import gzip
import hashlib
import hmac
import json
from uuid import uuid4

import httpx
import pytest

from app.judge_worker import JudgeTask, LeaseLostError, RunnerExecutionError
from app.runner_client import HTTPRunner
from app.test_package_manifest import TestCaseFile as ManifestTestCaseFile
from app.test_package_manifest import TestPackageManifest as VerifiedManifest
from app.test_package_service import VerifiedTestPackage


def make_task():
    version_id = uuid4()
    archive = b"opaque-test-package-bytes"
    manifest = VerifiedManifest(
        schema_version=1,
        problem_version_id=version_id,
        tests=(
            ManifestTestCaseFile(
                index=1,
                input_path="tests/1.in",
                answer_path="tests/1.out",
                score=100,
            ),
        ),
    )
    package = VerifiedTestPackage(
        storage_key="sha256/aa/" + "a" * 64 + ".zip",
        sha256="a" * 64,
        manifest=manifest,
        archive_bytes=archive,
    )
    return JudgeTask(
        job_id=uuid4(),
        submission_id=uuid4(),
        claim_token=uuid4(),
        source_code="int main() {}",
        language="cpp17",
        time_limit_ms=1000,
        memory_limit_mb=128,
        test_package=package,
    )


def test_http_runner_authenticates_requests_and_polls_for_result():
    task = make_task()
    requests = []
    states = iter(
        [
            {"status": "compiling"},
            {"status": "judging"},
            {
                "status": "completed",
                "result": {
                    "status": "accepted",
                    "score": 100,
                    "time_used_ms": 10,
                    "memory_used_kb": 1024,
                    "test_results": [
                        {
                            "test_index": 1,
                            "status": "accepted",
                            "score": 100,
                            "time_used_ms": 10,
                            "memory_used_kb": 1024,
                        }
                    ],
                },
            },
        ]
    )
    execution_id = uuid4()

    def handler(request):
        requests.append(request)
        if request.method == "POST":
            payload = json.loads(request.content)
            assert payload["source_code"] == task.source_code
            assert payload["claim_token"] == str(task.claim_token)
            assert payload["package_sha256"] == task.test_package.sha256
            return httpx.Response(202, json={"execution_id": str(execution_id)})
        return httpx.Response(200, json=next(states))

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(handler),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        poll_interval_seconds=0.001,
        client=client,
    )
    stages = []
    try:
        result = runner.judge(task, heartbeat=lambda stage: stages.append(stage) or True)
    finally:
        client.close()

    assert result.status == "accepted"
    assert result.score == 100
    assert stages == ["compiling", "judging"]
    assert len(requests) == 4
    nonces = [request.headers["X-Runner-Nonce"] for request in requests]
    assert len(set(nonces)) == len(nonces)
    for request in requests:
        timestamp = request.headers["X-Runner-Timestamp"]
        nonce = request.headers["X-Runner-Nonce"]
        key_id = request.headers["X-Runner-Key-Id"]
        assert key_id == "default"
        assert timestamp.isascii() and timestamp.isdecimal()
        assert len(nonce) == 32 and all(char in "0123456789abcdef" for char in nonce)
        body = request.content if request.method == "POST" else b""
        signed = b".".join(
            (
                request.method.encode(),
                request.url.path.encode(),
                key_id.encode(),
                timestamp.encode(),
                nonce.encode(),
                body,
            )
        )
        expected = hmac.new(
            b"runner-shared-secret-that-is-at-least-32-bytes",
            signed,
            hashlib.sha256,
        ).hexdigest()
        assert hmac.compare_digest(request.headers["X-Runner-Signature"], expected)


def test_http_runner_cancels_when_worker_lease_is_lost():
    execution_id = uuid4()

    def handler(request):
        if request.method == "POST":
            return httpx.Response(202, json={"execution_id": str(execution_id)})
        if request.method == "GET":
            return httpx.Response(200, json={"status": "judging"})
        if request.method == "DELETE":
            return httpx.Response(204)
        raise AssertionError("unexpected request")

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(handler),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    try:
        with pytest.raises(LeaseLostError):
            runner.judge(make_task(), heartbeat=lambda _stage: False)
    finally:
        client.close()


def test_http_runner_rejects_insecure_or_malformed_configuration():
    with pytest.raises(ValueError, match="HTTPS"):
        HTTPRunner("http://runner.example.test", "runner-shared-secret-that-is-at-least-32-bytes")
    with pytest.raises(ValueError, match="32"):
        HTTPRunner("https://runner.example.test", "short")


def test_http_runner_rejects_malformed_result_fields():
    with pytest.raises(RunnerExecutionError):
        HTTPRunner._parse_result({"status": "accepted", "score": 100, "secret": "not-allowed"})
    with pytest.raises(RunnerExecutionError):
        HTTPRunner._parse_result(
            {
                "status": "accepted",
                "score": 100,
                "test_results": [
                    {
                        "test_index": 1,
                        "status": "accepted",
                        "hidden_input": "x",
                    }
                ],
            }
        )


def test_http_runner_rejects_base_url_paths_and_non_finite_deadlines():
    secret = "runner-shared-secret-that-is-at-least-32-bytes"
    with pytest.raises(ValueError, match="HTTPS"):
        HTTPRunner("https://runner.example.test/prefix", secret)
    with pytest.raises(ValueError, match="finite"):
        HTTPRunner("https://runner.example.test", secret, max_wait_seconds=float("inf"))
    with pytest.raises(ValueError, match="finite"):
        HTTPRunner("https://runner.example.test", secret, poll_interval_seconds=float("nan"))


def test_http_runner_rejects_extra_fields_in_active_job_state():
    execution_id = uuid4()

    def handler(request):
        if request.method == "POST":
            return httpx.Response(202, json={"execution_id": str(execution_id)})
        return httpx.Response(200, json={"status": "judging", "private_debug": "not allowed"})

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(handler),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    try:
        with pytest.raises(RunnerExecutionError, match="state response"):
            runner.judge(make_task(), heartbeat=lambda _stage: True)
    finally:
        client.close()


def test_http_runner_caps_decompressed_response_size():
    def handler(_request):
        return httpx.Response(
            200,
            headers={"content-encoding": "gzip"},
            content=gzip.compress(b"x" * (1024 * 1024 + 1)),
        )

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(handler),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    try:
        with pytest.raises(RunnerExecutionError, match="exceeds the size limit"):
            runner._request("GET", "/v1/jobs/example")
    finally:
        client.close()


def test_http_runner_rejects_duplicate_keys_and_non_finite_response_json():
    duplicate = httpx.Response(
        200,
        content=b'{"status":"queued","status":"completed"}',
    )
    non_finite = httpx.Response(
        200,
        content=b'{"status":"completed","score":NaN}',
    )
    with pytest.raises(RunnerExecutionError, match="invalid JSON"):
        HTTPRunner._json_object(duplicate)
    with pytest.raises(RunnerExecutionError, match="invalid JSON"):
        HTTPRunner._json_object(non_finite)


def test_http_runner_rejects_invalid_content_length_and_boolean_deadlines():
    secret = "runner-shared-secret-that-is-at-least-32-bytes"
    with pytest.raises(ValueError, match="finite"):
        HTTPRunner("https://runner.example.test", secret, poll_interval_seconds=True)
    with pytest.raises(ValueError, match="finite"):
        HTTPRunner("https://runner.example.test", secret, max_wait_seconds=True)

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(
            lambda _request: httpx.Response(200, headers={"content-length": "-1"}, content=b"{}")
        ),
    )
    runner = HTTPRunner("https://runner.example.test", secret, client=client)
    try:
        with pytest.raises(RunnerExecutionError, match="invalid content length"):
            runner._request("GET", "/v1/jobs/example")
    finally:
        client.close()


@pytest.mark.parametrize(
    "result",
    [
        {"status": "accepted", "score": True},
        {"status": "accepted", "score": 100, "time_used_ms": True},
        {"status": "accepted", "score": 100, "memory_used_kb": False},
        {
            "status": "accepted",
            "score": 100,
            "test_results": [{"test_index": True, "status": "accepted", "score": 100}],
        },
        {
            "status": "accepted",
            "score": 100,
            "test_results": [{"test_index": 1, "status": "accepted", "score": True}],
        },
    ],
)
def test_http_runner_rejects_boolean_numeric_result_fields(result):
    with pytest.raises(RunnerExecutionError):
        HTTPRunner._parse_result(result)


def test_http_runner_rejects_oversized_request_before_network_io(monkeypatch):
    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(
            lambda _request: pytest.fail("oversized request must not reach the network")
        ),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    monkeypatch.setattr(HTTPRunner, "MAX_REQUEST_BYTES", 4)
    try:
        with pytest.raises(RunnerExecutionError, match="request exceeds the size limit"):
            runner._request("POST", "/v1/jobs", b"12345")
    finally:
        client.close()


def test_http_runner_never_follows_redirects_even_with_custom_client():
    requests = []

    def handler(request):
        requests.append(request.url)
        return httpx.Response(
            307,
            headers={"Location": "https://attacker.example.test/collect"},
            json={},
        )

    client = httpx.Client(
        base_url="https://runner.example.test",
        transport=httpx.MockTransport(handler),
        follow_redirects=True,
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    try:
        with pytest.raises(RunnerExecutionError):
            runner.judge(make_task(), heartbeat=lambda _stage: True)
        assert requests == [httpx.URL("https://runner.example.test/v1/jobs")]
    finally:
        client.close()


def test_http_runner_uses_validated_origin_with_custom_client():
    requests = []

    def handler(request):
        requests.append(request.url)
        return httpx.Response(200, json={})

    client = httpx.Client(
        base_url="https://attacker.example.test",
        transport=httpx.MockTransport(handler),
    )
    runner = HTTPRunner(
        "https://runner.example.test",
        "runner-shared-secret-that-is-at-least-32-bytes",
        client=client,
    )
    try:
        with pytest.raises(RunnerExecutionError, match="acceptance response"):
            runner.judge(make_task(), heartbeat=lambda _stage: True)
        assert requests == [httpx.URL("https://runner.example.test/v1/jobs")]
    finally:
        client.close()
