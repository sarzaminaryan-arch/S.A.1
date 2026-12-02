#!/usr/bin/env python3
"""Require a completed successful main push Build gates run for the exact commit."""
import json
import os
import subprocess
import sys
from urllib.parse import urlencode


def gate_state(data, sha):
    runs = data.get('workflow_runs')
    if not isinstance(runs, list):
        raise ValueError('missing workflow_runs')
    relevant = [r for r in runs if r.get('head_sha') == sha and r.get('event') == 'push'
                and r.get('head_branch') == 'main']
    if not relevant:
        return 'waiting'
    latest = max(relevant, key=lambda r: (r.get('created_at', ''), r.get('id', 0)))
    if latest.get('status') != 'completed':
        return 'waiting'
    return 'success' if latest.get('conclusion') == 'success' else 'failure'


PAGES = 5  # 500 recent runs — far more than any window in which a gate run can age out


def fetch_runs(repo: str) -> dict:
    """Recent build-gate runs, newest first, fetched a page at a time.

    چرا فیلتر سرور استفاده نمی‌شود (۲۰۲۶-۱۲-۰۲): فیلترهای `head_sha`/`event`/`branch`
    این نقطهٔ پایانی، نتیجهٔ کهنه یا خالی برمی‌گرداندند؛ برای کامیت سبزِ `main` صفر
    ردیف دادند در حالی که خودِ همان run از مسیر workflow قابل خواندن بود. این باعث
    می‌شد دروازه همیشه «waiting» بماند و انتشار بی‌دلیل قفل شود. اکنون همهٔ runهای
    اخیر گرفته و پالایش دقیق (همان sha، push، شاخهٔ main) در `gate_state` انجام می‌شود؛
    شرط سخت‌گیرانه هیچ تغییری نکرده، فقط راه دیدنِ شاهدِ موجود باز شده است.
    """
    runs: list = []
    for page in range(1, PAGES + 1):
        endpoint = f"repos/{repo}/actions/workflows/build-gates.yml/runs?" + urlencode(
            {'per_page': 100, 'page': page})
        proc = subprocess.run(['gh', 'api', endpoint], text=True, capture_output=True)
        if proc.returncode:
            raise OSError('gh api failed')
        chunk = json.loads(proc.stdout).get('workflow_runs')
        if not isinstance(chunk, list):
            raise ValueError('missing workflow_runs')
        runs.extend(chunk)
        if len(chunk) < 100:
            break
    return {'workflow_runs': runs}


def main():
    sha, repo = os.environ['GATE_SHA'], os.environ['GATE_REPOSITORY']
    try:
        state = gate_state(fetch_runs(repo), sha)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'Cannot verify build gate: {exc}', file=sys.stderr)
        return 1
    if state != 'success':
        print(f'Build gate {state}; production is blocked for {sha}', file=sys.stderr)
        return 1
    print(f'Build gates passed for {sha}')
    return 0



if __name__ == '__main__':
    sys.exit(main())
