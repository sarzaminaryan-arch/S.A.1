#!/usr/bin/env python3
"""Tests for wait_run.py — the bounded CI waiter (owner rule 1405/09/17).

The waiter must never block a session: it stops after its budget, prints the
step that is still running, and says what to diagnose next. These tests use a
fake runner + fake clock, so nothing touches GitHub.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wait_run as W  # noqa: E402

T0 = dt.datetime(2026, 12, 8, 4, 43, 0, tzinfo=dt.timezone.utc)


def _run(status, conclusion="", steps=None, url="https://example.test/run/1"):
    return {
        "status": status,
        "conclusion": conclusion,
        "url": url,
        "displayTitle": "test",
        "jobs": [{"name": "run", "status": status if status != "completed" else "completed",
                  "steps": steps or []}],
    }


class FakeGh:
    """Returns queued payloads in order (last one repeats)."""

    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.calls = 0

    def __call__(self, *a, **kw):
        payload = self.payloads[min(self.calls, len(self.payloads) - 1)]
        self.calls += 1

        class P:
            returncode = 0
            stdout = json.dumps(payload)
            stderr = ""
        return P()


class Clock:
    def __init__(self, start=T0, step=10):
        self.now = start
        self.step = dt.timedelta(seconds=step)

    def __call__(self):
        self.now = self.now + self.step
        return self.now


def test_running_step_is_reported_and_budget_is_enforced():
    step = {"name": "Run pending jobs", "status": "in_progress", "started_at": "2026-12-08T04:43:57Z"}
    gh = FakeGh([_run("in_progress", steps=[step])])
    err = io.StringIO()
    with redirect_stdout(io.StringIO()), redirect_stderr(err):
        rc = W.wait(1, budget=30, interval=0, runner=gh, sleep=lambda s: None, clock=Clock())
    assert rc == 2, rc
    msg = err.getvalue()
    assert "BUDGET EXHAUSTED" in msg and "Run pending jobs" in msg, msg
    assert "do not wait again" in msg
    # 30s budget with a 10s clock step → a handful of polls, never infinite
    assert gh.calls <= 6, gh.calls


def test_success_exits_zero_quickly():
    gh = FakeGh([_run("in_progress"), _run("completed", "success")])
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        rc = W.wait(1, budget=150, interval=0, runner=gh, sleep=lambda s: None, clock=Clock())
    assert rc == 0
    assert gh.calls == 2


def test_failure_exits_one_and_names_the_step():
    steps = [{"name": "Persian lint", "status": "completed", "conclusion": "failure"}]
    gh = FakeGh([_run("completed", "failure", steps=steps)])
    out = io.StringIO()
    with redirect_stdout(out), redirect_stderr(io.StringIO()):
        rc = W.wait(1, budget=150, interval=0, runner=gh, sleep=lambda s: None, clock=Clock())
    assert rc == 1
    assert "Persian lint" in out.getvalue()


def test_budget_is_clamped_to_ceiling():
    seen = {}

    def fake_wait(run_id, budget=W.DEFAULT_BUDGET, interval=W.DEFAULT_INTERVAL):
        seen["budget"] = budget
        return 0

    real = W.wait
    W.wait = fake_wait
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            rc = W.main(["1", "--budget", "900"])
    finally:
        W.wait = real
    assert rc == 0
    assert seen["budget"] == 180, seen


def test_default_budget_is_three_minutes():
    assert W.DEFAULT_BUDGET == 150
    assert W.DEFAULT_INTERVAL <= 10



def test_missing_step_timestamp_is_unknown_not_zero():
    run = _run("in_progress", steps=[{"name": "Render contract", "status": "in_progress"}])
    _, message = W.summarize(run)
    assert "elapsed unknown" in message and "0s" not in message
    out = io.StringIO()
    W.print_running_steps(run, file=out)
    assert "elapsed unknown" in out.getvalue() and "0s" not in out.getvalue()


def test_both_rest_and_graphql_timestamp_spellings_work():
    real = W._now
    W._now = lambda: T0 + dt.timedelta(seconds=12)
    try:
        for key in ("started_at", "startedAt"):
            assert W.elapsed_label({key: T0.isoformat()}) == "12s"
    finally:
        W._now = real


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as exc:
                failures += 1
                print(f"FAIL {name}: {exc}")
    print("OK: bounded CI waiter" if not failures else f"{failures} failing")
    sys.exit(1 if failures else 0)
