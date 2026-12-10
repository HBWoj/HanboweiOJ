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
