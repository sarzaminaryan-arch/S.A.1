#!/usr/bin/env python3
"""Tests for the parallel page renders in `render_contract_fixture.render_all`.

`[BUG-20261208-03]`: the contract fixture rendered ~480 WordPress pages one
`php render.php` subprocess at a time (~2m42s), which pushed the whole
Build gates check past the owner's three-minute waiting rule. The fan-out keeps
*every* page and every assertion; these tests prove the helper is a drop-in for
the sequential loop (same order, same bytes, same failures) and actually runs in
parallel.
"""
from __future__ import annotations

import os
import stat
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_contract_fixture as R  # noqa: E402

PAGES = [(100 + n, 'city', f'slug-{n}', f'Title {n}', {}) for n in range(8)]


def _fake_php(tmp: Path, sleep: float = 0.0) -> Path:
    """An executable that fakes `php render.php <id> <kind> <slug>`."""
    path = tmp / 'fake-php'
    path.write_text(
        "#!/bin/sh\n"
        + (f"sleep {sleep}\n" if sleep else "")
        + 'printf "ID=%s KIND=%s SLUG=%s" "$2" "$3" "$4"\n',
        encoding='utf-8',
    )
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    return path


def test_parallel_results_match_sequential():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        php = _fake_php(tmp)
        sequential = R.render_all(str(php), tmp, PAGES, jobs=1)
        parallel = R.render_all(str(php), tmp, PAGES, jobs=8)
    assert [p for p, _ in sequential] == PAGES
    assert [p for p, _ in parallel] == PAGES
    assert sequential == parallel, 'parallel renders must return identical bytes in the same order'


def test_parallel_is_faster_than_sequential():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        php = _fake_php(tmp, sleep=0.4)
        start = time.monotonic()
        R.render_all(str(php), tmp, PAGES, jobs=8)
        elapsed = time.monotonic() - start
    assert elapsed < 2.0, f'8 renders at 0.4s each took {elapsed:.1f}s with jobs=8 (expected ≈0.5s)'


def test_failed_render_propagates():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        php = tmp / 'failing-php'
        php.write_text('#!/bin/sh\nexit 3\n', encoding='utf-8')
        php.chmod(php.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
        try:
            R.render_all(str(php), tmp, PAGES, jobs=4)
        except Exception as exc:  # noqa: BLE001 — any non-zero exit must surface
            assert '3' in str(exc) or exc.__class__.__name__ == 'CalledProcessError'
        else:
            raise AssertionError('a failing php render must not be swallowed')


def test_jobs_default_is_bounded():
    assert 1 < R.DEFAULT_JOBS <= 16, R.DEFAULT_JOBS
    assert os.environ.get('SA_RENDER_JOBS') is None or os.environ['SA_RENDER_JOBS'].isdigit()


if __name__ == '__main__':
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print(f'PASS {name}')
            except AssertionError as exc:
                failures += 1
                print(f'FAIL {name}: {exc}')
    print('OK: parallel contract renders' if not failures else f'{failures} failing')
    raise SystemExit(1 if failures else 0)
