#!/usr/bin/env python3
"""Guard: every GitHub Actions workflow file must be valid YAML with usable jobs.

Why this file exists (2026-12-08, `[BUG-20261208-02]`):
a single unquoted `- name: … : …` line inside `build-gates.yml` made GitHub
reject the whole workflow — the run had **zero jobs** and failed in seconds
(same failure mode as `[LEARN-20261127-02]`). Because the broken file *was*
`build-gates.yml`, nobody inside Build gates could catch it: a broken gate cannot
run its own guard. So this check lives in the independent
`.github/workflows/protect.yml` (which runs on every PR) and is also safe to run
anywhere locally:

    python3 tools/wp-agent/check_workflows_yaml.py

Exit 1 lists every file and the exact parser error. The check needs PyYAML
(`pip install pyyaml`); when it is missing the tool fails loudly instead of
silently passing.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"


def load_yaml(path: pathlib.Path, yaml):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def check_file(path: pathlib.Path, yaml) -> list[str]:
    problems: list[str] = []
    try:
        data = load_yaml(path, yaml)
    except Exception as exc:  # noqa: BLE001 — any parser error is a failure
        first = str(exc).splitlines()[0]
        return [f"{path.name}: invalid YAML — {first}"]

    if not isinstance(data, dict):
        return [f"{path.name}: top level is not a mapping"]

    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        return [f"{path.name}: no `jobs:` mapping"]

    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            problems.append(f"{path.name}: job `{job_id}` is not a mapping")
            continue
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps:
            problems.append(f"{path.name}: job `{job_id}` has no steps")
            continue
        for i, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                problems.append(f"{path.name}: job `{job_id}` step {i} is not a mapping")
                continue
            if "run" not in step and "uses" not in step:
                problems.append(f"{path.name}: job `{job_id}` step {i} has neither `run` nor `uses`")
    return problems


def main() -> int:
    try:
        import yaml  # noqa: PLC0415 — optional dependency, fail loudly if absent
    except ModuleNotFoundError:
        print("check_workflows_yaml: PyYAML is required (pip install pyyaml)", file=sys.stderr)
        return 1

    files = sorted(list(WORKFLOWS.glob("*.yml")) + list(WORKFLOWS.glob("*.yaml")))
    if not files:
        print(f"check_workflows_yaml: no workflow files under {WORKFLOWS}", file=sys.stderr)
        return 1

    problems: list[str] = []
    for path in files:
        problems.extend(check_file(path, yaml))

    if problems:
        print(f"✗ {len(problems)} problem(s) in {len(files)} workflow file(s):", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1

    print(f"✓ {len(files)} workflow file(s) parse and carry jobs/steps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
