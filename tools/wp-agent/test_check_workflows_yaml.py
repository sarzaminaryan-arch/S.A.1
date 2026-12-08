#!/usr/bin/env python3
"""Tests for check_workflows_yaml.py — the YAML guard that protects the gates.

`[BUG-20261208-02]`: a malformed `build-gates.yml` failed with zero jobs, so the
gate could not report its own breakage. These tests prove the guard catches the
exact shape of that bug (an unquoted `name:` value containing `: `).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_workflows_yaml as C  # noqa: E402

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    print("SKIP: PyYAML not installed")
    sys.exit(0)

GOOD = """name: demo
on: [push]
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - name: 'step with a colon: fine when quoted'
        run: echo hi
"""

BROKEN_UNQUOTED = """name: demo
on: [push]
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - name: step with a colon: this breaks YAML
        run: echo hi
"""

NO_STEPS = """name: demo
on: [push]
jobs:
  run:
    runs-on: ubuntu-latest
"""


def _tmp(text: str) -> Path:
    import tempfile
    f = tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return Path(f.name)


def test_good_workflow_passes():
    assert C.check_file(_tmp(GOOD), yaml) == []


def test_unquoted_colon_is_caught():
    problems = C.check_file(_tmp(BROKEN_UNQUOTED), yaml)
    assert problems and "invalid YAML" in problems[0], problems


def test_job_without_steps_is_caught():
    problems = C.check_file(_tmp(NO_STEPS), yaml)
    assert problems and "no steps" in problems[0], problems


def test_repo_workflows_are_valid():
    files = sorted(list(C.WORKFLOWS.glob("*.yml")) + list(C.WORKFLOWS.glob("*.yaml")))
    assert files, "no workflow files found"
    problems = [p for f in files for p in C.check_file(f, yaml)]
    assert problems == [], problems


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
    print("OK: workflow YAML guard" if not failures else f"{failures} failing")
    sys.exit(1 if failures else 0)
