"""Long-running control-plane process for isolated judge dispatch.

This process only coordinates durable jobs and an authenticated HTTPS Runner gateway.
It never compiles or executes student source code locally.
"""

from __future__ import annotations

import logging
import math
import os
import signal
import threading
from collections.abc import Callable
from pathlib import Path

from sqlalchemy.orm import Session

from app.judge_worker import Runner, process_one_judge_job
from app.runner_client import HTTPRunner
from app.test_package_storage import FilesystemTestPackageStorage

LOGGER = logging.getLogger("hanbowei.judge_worker")


def _required_environment(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Required worker setting {name} is missing")
    return value


def _integer_environment(name: str, default: int, *, minimum: int) -> int:
    raw = os.environ.get(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise RuntimeError(f"Worker setting {name} must be an integer") from exc
    if value < minimum:
        raise RuntimeError(f"Worker setting {name} is below its minimum")
    return value


def _float_environment(name: str, default: float, *, minimum: float) -> float:
    raw = os.environ.get(name, str(default))
    try:
        value = float(raw)
    except ValueError as exc:
        raise RuntimeError(f"Worker setting {name} must be a number") from exc
    if not math.isfinite(value) or value < minimum:
        raise RuntimeError(f"Worker setting {name} must be finite and at least {minimum}")
    return value


def run_worker_loop(
    session_factory: Callable[[], Session],
    storage: FilesystemTestPackageStorage,
    runner: Runner,
    *,
    should_stop: Callable[[], bool],
    wait: Callable[[float], object],
    idle_poll_seconds: float = 1.0,
    max_attempts: int = 3,
    retry_delay_seconds: int = 15,
) -> None:
    """Poll the durable queue until a shutdown signal is received."""
    while not should_stop():
        try:
            processed = process_one_judge_job(
                session_factory,
                storage,
                runner,
                max_attempts=max_attempts,
                retry_delay_seconds=retry_delay_seconds,
            )
        except Exception as exc:  # noqa: BLE001 - keep the long-running worker alive.
            # Do not log exception text: it may contain paths, URLs or request details.
            LOGGER.error("Judge worker iteration failed (%s)", type(exc).__name__)
            wait(idle_poll_seconds)
            continue
        if processed:
            LOGGER.info("Judge worker completed one queue cycle")
        else:
            wait(idle_poll_seconds)


def main() -> None:
    database_url = _required_environment("DATABASE_URL")
    if not database_url.startswith(("postgresql://", "postgresql+psycopg://")):
        raise RuntimeError("Judge worker requires a PostgreSQL DATABASE_URL")

    storage_root = Path(_required_environment("TEST_PACKAGE_STORAGE_ROOT"))
    runner_url = _required_environment("RUNNER_BASE_URL")
    runner_secret = _required_environment("RUNNER_SHARED_SECRET")
    idle_poll_seconds = _float_environment(
        "JUDGE_WORKER_IDLE_POLL_SECONDS", 1.0, minimum=0.1
    )
    runner_poll_seconds = _float_environment(
        "RUNNER_POLL_INTERVAL_SECONDS", 1.0, minimum=0.05
    )
    runner_max_wait_seconds = _float_environment(
        "RUNNER_MAX_WAIT_SECONDS", 300.0, minimum=1.0
    )
    max_attempts = _integer_environment("JUDGE_WORKER_MAX_ATTEMPTS", 3, minimum=1)
    retry_delay_seconds = _integer_environment(
        "JUDGE_WORKER_RETRY_DELAY_SECONDS", 15, minimum=0
    )

    from app.db import SessionLocal

    storage = FilesystemTestPackageStorage(storage_root, read_only=True)
    runner = HTTPRunner(
        runner_url,
        runner_secret,
        poll_interval_seconds=runner_poll_seconds,
        max_wait_seconds=runner_max_wait_seconds,
    )
    stop_event = threading.Event()
    signal.signal(signal.SIGTERM, lambda _signum, _frame: stop_event.set())
    signal.signal(signal.SIGINT, lambda _signum, _frame: stop_event.set())
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO").upper())

    LOGGER.info("HanboweiOJ judge worker started")
    try:
        run_worker_loop(
            SessionLocal,
            storage,
            runner,
            should_stop=stop_event.is_set,
            wait=stop_event.wait,
            idle_poll_seconds=idle_poll_seconds,
            max_attempts=max_attempts,
            retry_delay_seconds=retry_delay_seconds,
        )
    finally:
        runner.close()
        LOGGER.info("HanboweiOJ judge worker stopped")


if __name__ == "__main__":
    main()
