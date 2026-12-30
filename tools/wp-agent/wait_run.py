#!/usr/bin/env python3
"""Bounded wait for one GitHub Actions run — never block a session on CI.

Why this file exists (owner order, 1405/09/17 — 2026-12-08):
«هر وقت بیشتر از سه دقیقه منتظر run موندی، مشکل رو پیدا و برطرف کن.»
`gh run watch` streams and, in a non-TTY session, can sit without printing
anything while the run is already finished — the session then burns minutes on
a run that took 87 seconds. This tool replaces every `gh run watch`:

    python3 tools/wp-agent/wait_run.py 47988696385            # budget 150s
    python3 tools/wp-agent/wait_run.py 47988696385 --budget 90

Exit codes:
    0  run finished successfully
    1  run finished with failure/cancelled (the failing step is printed)
    2  budget exhausted and the run is still going  → this is the "problem"
       the owner means: do not wait again; read the diagnostics printed here
       (running step + elapsed time + deep link), fix the cause, and continue.

The tool only reads: `gh run view <id> --json status,conclusion,jobs`
(GraphQL — stable, per LEARN-20261202-01; REST occasionally answers 404).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import time

DEFAULT_BUDGET = 150  # seconds — three minutes is the owner's hard ceiling
DEFAULT_INTERVAL = 8


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def parse_ts(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def gh_run(run_id: int, runner=subprocess.run) -> dict:
    """One read of the run. `runner` is injectable so tests never touch the network."""
    proc = runner(
        ["gh", "run", "view", str(run_id), "--json", "status,conclusion,jobs,url,displayTitle"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"gh run view failed for {run_id}: {(proc.stderr or '').strip()}")
    return json.loads(proc.stdout)



def elapsed_label(step: dict) -> str:
    """Some gh versions omit step timestamps; unknown must never look like 0s."""
    started = parse_ts(step.get("started_at") or step.get("startedAt"))
    return f"{max(0, int((_now() - started).total_seconds()))}s" if started else "elapsed unknown"


def summarize(run: dict) -> tuple[str, str]:
    """(state, one-line human summary). state ∈ running|success|failed."""
    status = (run.get("status") or "").lower()
    conclusion = (run.get("conclusion") or "").lower()
    if status == "completed":
        return ("success" if conclusion == "success" else "failed"), f"completed: {conclusion or 'unknown'}"
    parts = []
    for job in run.get("jobs") or []:
        for step in job.get("steps") or []:
            if (step.get("status") or "").lower() == "in_progress":
                parts.append(f"step «{step.get('name')}» {elapsed_label(step)}")
    return "running", (f"status={status}" + (f" · {' · '.join(parts)}" if parts else ""))


def wait(run_id: int, budget: int = DEFAULT_BUDGET, interval: int = DEFAULT_INTERVAL,
         runner=subprocess.run, sleep=time.sleep, clock=_now) -> int:
    deadline = clock() + dt.timedelta(seconds=budget)
    last = None
    while True:
        run = gh_run(run_id, runner=runner)
        state, line = summarize(run)
        if line != last:
            print(f"[{clock().strftime('%H:%M:%S')}] {line}", flush=True)
            last = line
        if state in ("success", "failed"):
            if state == "failed":
                print_failing_steps(run)
                print(f"deep link: {run.get('url', '')}")
            return 0 if state == "success" else 1
        if clock() >= deadline:
            print(f"\nBUDGET EXHAUSTED after {budget}s — do not wait again on this run.", file=sys.stderr)
            print(f"  last state: {line}", file=sys.stderr)
            print_running_steps(run, file=sys.stderr)
            print(f"  deep link: {run.get('url', '')}", file=sys.stderr)
            print("  next: read the step above; if it is the build-gate step, run "
                  "`gh run list --workflow=build-gates.yml --branch main --limit 3`; "
                  "if it is a workflow step, fetch annotations with "
                  "`gh api repos/<owner>/<repo>/check-runs/<job-id>/annotations`.", file=sys.stderr)
            return 2
        sleep(interval)


def print_running_steps(run: dict, file=sys.stdout) -> None:
    for job in run.get("jobs") or []:
        print(f"  job «{job.get('name')}» ({job.get('status')})", file=file)
        for step in job.get("steps") or []:
            if (step.get("status") or "").lower() == "in_progress":
                print(f"    ⏳ step «{step.get('name')}» — {elapsed_label(step)}", file=file)


def print_failing_steps(run: dict) -> None:
    for job in run.get("jobs") or []:
        for step in job.get("steps") or []:
            if (step.get("conclusion") or "").lower() in ("failure", "cancelled", "timed_out"):
                print(f"  ✗ {job.get('name')} / {step.get('name')} → {step.get('conclusion')}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Bounded wait for one Actions run (default budget 150s).")
    ap.add_argument("run_id", type=int)
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET, help="seconds before giving up (default 150)")
    ap.add_argument("--interval", type=int, default=DEFAULT_INTERVAL, help="poll interval (default 8)")
    a = ap.parse_args(argv)
    if a.budget > DEFAULT_BUDGET:
        print(f"note: budget {a.budget}s exceeds the owner's 180s ceiling; clamping.", file=sys.stderr)
        a.budget = min(a.budget, 180)
    return wait(a.run_id, budget=a.budget, interval=a.interval)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
