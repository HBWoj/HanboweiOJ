"""ASGI middleware for rejecting oversized HTTP request bodies before parsing."""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

MAX_REQUEST_BODY_BYTES = 1_048_576
MAX_TEST_PACKAGE_UPLOAD_BYTES = 64 * 1024 * 1024


class _RequestBodyTooLarge(Exception):
    pass


class RequestBodyLimitMiddleware:
    """Enforce a hard byte limit for both declared and streamed request bodies."""

    def __init__(
        self,
        app: ASGIApp,
        max_body_bytes: int = MAX_REQUEST_BODY_BYTES,
        path_limits: dict[tuple[str, str], int] | None = None,
    ) -> None:
        if max_body_bytes < 1:
            raise ValueError("max_body_bytes must be positive")
        if any(limit < 1 for limit in (path_limits or {}).values()):
            raise ValueError("path-specific body limits must be positive")
        self.app = app
        self.max_body_bytes = max_body_bytes
        self.path_limits = path_limits or {}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        effective_limit = self.max_body_bytes
        method = scope.get("method", "GET").upper()
        path = scope.get("path", "")
        path_segments = path.strip("/").split("/") if path.strip("/") else []
        for (limited_method, pattern), limit in self.path_limits.items():
            pattern_segments = pattern.strip("/").split("/") if pattern.strip("/") else []
            matches_pattern = len(path_segments) == len(pattern_segments) and all(
                expected == "*" and bool(actual) or expected == actual
                for actual, expected in zip(path_segments, pattern_segments, strict=True)
            )
            if method == limited_method.upper() and matches_pattern:
                effective_limit = limit
                break

        content_lengths = [
            value for name, value in scope.get("headers", []) if name.lower() == b"content-length"
        ]
        if len(content_lengths) > 1:
            await self._reject(send, 400, "Invalid Content-Length header.")
            return
        if content_lengths:
            raw_content_length = content_lengths[0]
            # RFC Content-Length uses one or more ASCII decimal digits only.
            # int() alone would also accept whitespace and a leading plus sign.
            if not raw_content_length or any(byte < 48 or byte > 57 for byte in raw_content_length):
                await self._reject(send, 400, "Invalid Content-Length header.")
                return
            normalized_length = raw_content_length.lstrip(b"0") or b"0"
            if len(normalized_length) > len(str(effective_limit)):
                await self._reject(send, 413, "Request body too large.")
                return
            declared_length = int(normalized_length)
            if declared_length > effective_limit:
                await self._reject(send, 413, "Request body too large.")
                return

        received_bytes = 0
        response_started = False

        async def limited_receive() -> Message:
            nonlocal received_bytes
            message = await receive()
            if message["type"] == "http.request":
                received_bytes += len(message.get("body", b""))
                if received_bytes > effective_limit:
                    raise _RequestBodyTooLarge
            return message

        async def tracked_send(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracked_send)
        except _RequestBodyTooLarge:
            if response_started:
                raise
            await self._reject(send, 413, "Request body too large.")

    @staticmethod
    async def _reject(
        send: Send,
        status_code: int,
        detail: str,
    ) -> None:
        body = ('{"detail":"' + detail + '"}').encode("utf-8")
        await send(
            {
                "type": "http.response.start",
                "status": status_code,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode("ascii")),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
