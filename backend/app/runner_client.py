"""Authenticated HTTP client for a separately isolated Runner service.

This client is a control-plane adapter only. It never executes source code locally.
The remote service must independently enforce the sandbox requirements documented
in ISOLATED_JUDGE_RUNNER_DESIGN.md.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import math
import secrets
import time
from collections.abc import Callable
from urllib.parse import urlsplit
from uuid import UUID

import httpx

from app.judge_queue import JudgeResult, JudgeTestCaseResult
from app.judge_worker import (
    JudgeTask,
    LeaseLostError,
    RunnerExecutionError,
    WorkerStage,
)


class HTTPRunner:
    """Submit jobs to a trusted HTTPS Runner gateway and poll for bounded results."""

    # 64 MiB archives are base64-expanded in the JSON job envelope.
    MAX_REQUEST_BYTES = 90 * 1024 * 1024
    MAX_RESPONSE_BYTES = 1024 * 1024

    def __init__(
        self,
        base_url: str,
        shared_secret: str,
        *,
        poll_interval_seconds: float = 1.0,
        max_wait_seconds: float = 300.0,
        key_id: str = "default",
        client: httpx.Client | None = None,
    ) -> None:
        parsed = urlsplit(base_url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Runner base URL must be an HTTPS origin without credentials or query")
        if not isinstance(shared_secret, str) or len(shared_secret.encode("utf-8")) < 32:
            raise ValueError("Runner shared secret must contain at least 32 UTF-8 bytes")
        if (
            isinstance(poll_interval_seconds, bool)
            or not isinstance(poll_interval_seconds, (int, float))
            or isinstance(max_wait_seconds, bool)
            or not isinstance(max_wait_seconds, (int, float))
            or not math.isfinite(poll_interval_seconds)
            or not math.isfinite(max_wait_seconds)
            or poll_interval_seconds <= 0
            or max_wait_seconds < 1
        ):
            raise ValueError("Runner polling and deadline settings must be finite and positive")

        if (
            not isinstance(key_id, str)
            or not key_id.isascii()
            or not key_id
            or len(key_id) > 64
            or any(not (ch.isalnum() or ch in "._-") for ch in key_id)
        ):
            raise ValueError("Runner key identifier is invalid")

        self.base_url = base_url.rstrip("/")
        self._secret = shared_secret.encode("utf-8")
        self.key_id = key_id
        self.poll_interval_seconds = poll_interval_seconds
        self.max_wait_seconds = max_wait_seconds
        self._owns_client = client is None
        self.client = client or httpx.Client(
            base_url=self.base_url,
            timeout=httpx.Timeout(10.0, connect=5.0),
            follow_redirects=False,
        )

    def close(self) -> None:
        if self._owns_client:
            self.client.close()

    def _headers(self, method: str, path: str, body: bytes = b"") -> dict[str, str]:
        timestamp = str(int(time.time()))
        nonce = secrets.token_hex(16)
        signed = b".".join(
            (
                method.upper().encode("ascii"),
                path.encode("utf-8"),
                self.key_id.encode("ascii"),
                timestamp.encode("ascii"),
                nonce.encode("ascii"),
                body,
            )
        )
        signature = hmac.new(self._secret, signed, hashlib.sha256).hexdigest()
        return {
            "Content-Type": "application/json",
            "X-Runner-Key-Id": self.key_id,
            "X-Runner-Timestamp": timestamp,
            "X-Runner-Nonce": nonce,
            "X-Runner-Signature": signature,
        }

    def _request(self, method: str, path: str, body: bytes = b"") -> httpx.Response:
        if len(body) > self.MAX_REQUEST_BYTES:
            raise RunnerExecutionError("Runner gateway request exceeds the size limit")
        try:
            # Use the validated configured origin explicitly. An injected
            # httpx.Client may have a different base_url; relative requests
            # would otherwise send signed source/package data to that origin.
            with self.client.stream(
                method,
                f"{self.base_url}{path}",
                content=body if body else None,
                headers=self._headers(method, path, body),
                follow_redirects=False,
            ) as response:
                response.raise_for_status()
                content_length = response.headers.get("content-length")
                if content_length is not None:
                    if not content_length.isascii() or not content_length.isdecimal():
                        raise RunnerExecutionError(
                            "Runner gateway returned an invalid content length"
                        )
                    if int(content_length) > self.MAX_RESPONSE_BYTES:
                        raise RunnerExecutionError("Runner gateway response exceeds the size limit")
                chunks: list[bytes] = []
                total_bytes = 0
                for chunk in response.iter_bytes():
                    total_bytes += len(chunk)
                    if total_bytes > self.MAX_RESPONSE_BYTES:
                        raise RunnerExecutionError("Runner gateway response exceeds the size limit")
                    chunks.append(chunk)
                return httpx.Response(
                    status_code=response.status_code,
                    headers=response.headers,
                    content=b"".join(chunks),
                    request=response.request,
                )
        except httpx.HTTPError as exc:
            raise RunnerExecutionError("Runner gateway request failed") from exc

    @staticmethod
    def _json_object(response: httpx.Response) -> dict:
        def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, item in pairs:
                if key in result:
                    raise ValueError("duplicate JSON object key")
                result[key] = item
            return result

        try:
            value = json.loads(
                response.content,
                object_pairs_hook=reject_duplicate_keys,
                parse_constant=lambda _value: (_ for _ in ()).throw(
                    ValueError("non-finite JSON number")
                ),
            )
        except (UnicodeDecodeError, ValueError) as exc:
            raise RunnerExecutionError("Runner gateway returned invalid JSON") from exc
        if not isinstance(value, dict):
            raise RunnerExecutionError("Runner gateway response must be a JSON object")
        return value

    @staticmethod
    def _parse_result(value: object) -> JudgeResult:
        if not isinstance(value, dict):
            raise RunnerExecutionError("Runner result must be a JSON object")
        allowed = {
            "status",
            "score",
            "time_used_ms",
            "memory_used_kb",
            "public_message",
            "test_results",
        }
        if set(value) - allowed or not {"status", "score"} <= set(value):
            raise RunnerExecutionError("Runner result contains missing or unknown fields")

        raw_tests = value.get("test_results", [])
        if not isinstance(raw_tests, list):
            raise RunnerExecutionError("Runner test results must be a list")
        tests: list[JudgeTestCaseResult] = []
        test_allowed = {
            "test_index",
            "status",
            "score",
            "time_used_ms",
            "memory_used_kb",
            "public_message",
        }
        for item in raw_tests:
            if (
                not isinstance(item, dict)
                or set(item) - test_allowed
                or not {"test_index", "status"} <= set(item)
            ):
                raise RunnerExecutionError("Runner test result contains invalid fields")
            try:
                tests.append(JudgeTestCaseResult(**item))
            except (TypeError, ValueError) as exc:
                raise RunnerExecutionError("Runner test result failed validation") from exc

        try:
            return JudgeResult(
                status=value["status"],
                score=value["score"],
                time_used_ms=value.get("time_used_ms"),
                memory_used_kb=value.get("memory_used_kb"),
                public_message=value.get("public_message"),
                test_results=tuple(tests),
            )
        except (TypeError, ValueError) as exc:
            raise RunnerExecutionError("Runner result failed validation") from exc

    def _cancel(self, execution_id: UUID) -> None:
        path = f"/v1/jobs/{execution_id}"
        try:
            self._request("DELETE", path)
        except RunnerExecutionError:
            # The lease is already lost; cancellation is best effort. The Runner
            # must also enforce its own bounded execution deadline.
            pass

    def judge(
        self,
        task: JudgeTask,
        *,
        heartbeat: Callable[[WorkerStage | None], bool],
    ) -> JudgeResult:
        path = "/v1/jobs"
        payload = {
            "job_id": str(task.job_id),
            "submission_id": str(task.submission_id),
            "claim_token": str(task.claim_token),
            "language": task.language,
            "source_code": task.source_code,
            "time_limit_ms": task.time_limit_ms,
            "memory_limit_mb": task.memory_limit_mb,
            "problem_version_id": str(task.test_package.manifest.problem_version_id),
            "package_sha256": task.test_package.sha256,
            "manifest": {
                "schema_version": task.test_package.manifest.schema_version,
                "tests": [
                    {
                        "index": test.index,
                        "input": test.input_path,
                        "answer": test.answer_path,
                        "score": test.score,
                    }
                    for test in task.test_package.manifest.tests
                ],
            },
            "archive_base64": base64.b64encode(task.test_package.archive_bytes).decode("ascii"),
        }
        body = json.dumps(
            payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        response = self._request("POST", path, body)
        accepted = self._json_object(response)
        if set(accepted) != {"execution_id"}:
            raise RunnerExecutionError("Runner acceptance response has an invalid shape")
        try:
            execution_id = UUID(accepted["execution_id"])
        except (TypeError, ValueError, AttributeError) as exc:
            raise RunnerExecutionError("Runner returned an invalid execution identifier") from exc

        deadline = time.monotonic() + self.max_wait_seconds
        poll_path = f"/v1/jobs/{execution_id}"
        while time.monotonic() < deadline:
            response = self._request("GET", poll_path)
            state = self._json_object(response)
            runner_status = state.get("status")
            if runner_status == "completed":
                if set(state) != {"status", "result"}:
                    raise RunnerExecutionError("Runner completion response has an invalid shape")
                return self._parse_result(state["result"])
            if runner_status == "failed":
                if set(state) != {"status"}:
                    raise RunnerExecutionError("Runner failure response has an invalid shape")
                raise RunnerExecutionError("Isolated Runner reported an execution failure")
            if runner_status not in {"queued", "compiling", "judging"}:
                raise RunnerExecutionError("Runner returned an unknown execution state")
            if set(state) != {"status"}:
                raise RunnerExecutionError("Runner state response has an invalid shape")

            stage: WorkerStage | None = (
                runner_status if runner_status in {"compiling", "judging"} else None
            )
            if not heartbeat(stage):
                self._cancel(execution_id)
                raise LeaseLostError("judge job lease was lost while Runner was active")
            time.sleep(self.poll_interval_seconds)

        self._cancel(execution_id)
        raise TimeoutError("Runner gateway exceeded the configured wall-clock deadline")
