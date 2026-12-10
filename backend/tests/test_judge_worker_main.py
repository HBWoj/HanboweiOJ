import pytest

from app.judge_worker_main import run_worker_loop


class StopAfterWait:
    def __init__(self):
        self.stopped = False
        self.waits = []

    def should_stop(self):
        return self.stopped

    def wait(self, seconds):
        self.waits.append(seconds)
        self.stopped = True


def test_worker_loop_waits_when_queue_is_empty_and_stops_cleanly(monkeypatch):
    calls = []
    stop = StopAfterWait()

    def empty_queue(*args, **kwargs):
        calls.append((args, kwargs))
        return False

    monkeypatch.setattr("app.judge_worker_main.process_one_judge_job", empty_queue)
    run_worker_loop(
        lambda: None,
        None,
        None,
        should_stop=stop.should_stop,
        wait=stop.wait,
        idle_poll_seconds=0.25,
    )

    assert len(calls) == 1
    assert stop.waits == [0.25]


def test_worker_database_url_requires_a_dedicated_postgres_role(monkeypatch):
    monkeypatch.setenv(
        "JUDGE_WORKER_DATABASE_URL",
        "postgresql+psycopg://hanbowei_judge_worker:secret@db:5432/hanbowei",
    )
    monkeypatch.setenv("APP_DATABASE_USERNAME", "hanbowei")
    from app.judge_worker_main import _worker_database_url

    assert _worker_database_url().startswith("postgresql+psycopg://")


def test_worker_database_url_rejects_the_api_database_role(monkeypatch):
    monkeypatch.setenv(
        "JUDGE_WORKER_DATABASE_URL",
        "postgresql+psycopg://hanbowei:secret@db:5432/hanbowei",
    )
    monkeypatch.setenv("APP_DATABASE_USERNAME", "hanbowei")
    from app.judge_worker_main import _worker_database_url

    with pytest.raises(RuntimeError, match="separate from the API role"):
        _worker_database_url()


def test_worker_database_url_rejects_sqlite(monkeypatch):
    monkeypatch.setenv("JUDGE_WORKER_DATABASE_URL", "sqlite:///./worker.db")
    from app.judge_worker_main import _worker_database_url

    with pytest.raises(RuntimeError, match="PostgreSQL"):
        _worker_database_url()
