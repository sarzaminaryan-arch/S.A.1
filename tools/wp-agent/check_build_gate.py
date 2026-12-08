#!/usr/bin/env python3
"""Require a completed successful main push Build gates run for the commit.

قاعده (سخت، بدون استثنای مبهم): انتشار فقط وقتی مجاز است که `Build gates` روی
همان SHA با رویداد `push` و شاخهٔ `main` سبز شده باشد.

**یک استثنای محدود و ممیزی‌پذیر (۱۴۰۵/۰۹/۱۷، `[BUG-20261208-04]`):** کمیت خودکار
`wp-agent` نتیجهٔ هر انتشار را با `GITHUB_TOKEN` روی `main` می‌فرستد و گیت‌هاب برای
کمیت‌های ساخته‌شده با همین توکن گردش‌کار `push` اجرا نمی‌کند. پس بعد از هر انتشار،
`HEAD` هیچ run سبزی ندارد و انتشار بعدی همیشه با «Build gate waiting» می‌بست
(دقیقاً همین اتفاق برای دستهٔ پ موج ۲۵ افتاد).

راه‌حل: اگر برای `HEAD` هیچ run‌ای نیست، نزدیک‌ترین **جد** (ancestor) که گیت سبز دارد
پذیرفته می‌شود، به یک شرط قابل بررسی: همهٔ فایل‌های تغییرکرده از آن جد تا `HEAD`
فقط از خروجی خودِ انتشار دهنده باشند (`tools/wp-agent/results/`، `tools/wp-agent/state/`،
`backup/agent/`). اگر حتی یک فایل محتوا/کد/قالب/حافظه در این فاصله تغییر کرده باشد،
دروازه مثل قبل بسته می‌ماند. فهرست فایل‌ها از `gh api compare` گرفته می‌شود، نه از
گیت محلی (checkout در CI ممکن است کم‌عمق باشد).
"""
import json
import os
import subprocess
import sys
from urllib.parse import urlencode

# فقط خروجی‌های خود انتشار دهنده؛ هر مسیر دیگری در فاصلهٔ جد→HEAD دروازه را می‌بندد.
ANCESTOR_ALLOWED_PREFIXES = (
    'tools/wp-agent/results/',
    'tools/wp-agent/state/',
    'backup/agent/',
)

MAX_ANCESTOR_CANDIDATES = 5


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


def has_run(data, sha) -> bool:
    """آیا برای همین SHA اصلاً run‌ای (در هر وضعیت) ثبت شده است؟"""
    runs = data.get('workflow_runs')
    if not isinstance(runs, list):
        raise ValueError('missing workflow_runs')
    return any(r.get('head_sha') == sha and r.get('event') == 'push'
               and r.get('head_branch') == 'main' for r in runs)


def green_candidates(data) -> list[str]:
    """SHAهای سبزِ اخیر روی main، تازه‌ترین اول (بدون تکرار)."""
    runs = data.get('workflow_runs')
    if not isinstance(runs, list):
        raise ValueError('missing workflow_runs')
    greens = [r for r in runs
              if r.get('event') == 'push' and r.get('head_branch') == 'main'
              and r.get('status') == 'completed' and r.get('conclusion') == 'success']
    greens.sort(key=lambda r: (r.get('created_at', ''), r.get('id', 0)), reverse=True)
    seen, out = set(), []
    for r in greens:
        sha = r.get('head_sha')
        if sha and sha not in seen:
            seen.add(sha)
            out.append(sha)
        if len(out) >= MAX_ANCESTOR_CANDIDATES:
            break
    return out


def publisher_only_compare(compare) -> bool:
    """آیا فاصلهٔ جد→HEAD فقط خروجی انتشار دهنده است؟

    compare: پاسخ `gh api repos/{repo}/compare/{base}...{head}`.
    """
    if not isinstance(compare, dict):
        return False
    status = compare.get('status')
    if status not in ('ahead', 'identical'):
        return False
    files = compare.get('files')
    if files is None:                     # مقایسهٔ بدون فهرست فایل = قابل اثبات نیست
        return False
    if isinstance(files, list) and not files and status == 'identical':
        return True
    if not isinstance(files, list):
        return False
    for item in files:
        name = (item or {}).get('filename') if isinstance(item, dict) else None
        if not name or not name.startswith(ANCESTOR_ALLOWED_PREFIXES):
            return False
    return True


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


def fetch_compare(repo: str, base: str, head: str) -> dict:
    endpoint = f"repos/{repo}/compare/{base}...{head}"
    proc = subprocess.run(['gh', 'api', endpoint], text=True, capture_output=True)
    if proc.returncode:
        raise OSError('gh api compare failed')
    return json.loads(proc.stdout)


def resolve(sha: str, repo: str, runs: dict, compare=fetch_compare, log=print) -> str:
    """'success' | 'waiting' | 'failure' — با استثنای «جد سبز + فقط خروجی انتشار»."""
    state = gate_state(runs, sha)
    if state == 'success':
        log(f'Build gates passed for {sha}')
        return 'success'
    # run موجود ولی ناتمام یا ناموفق ⇒ هرگز با جدِ سبز جبران نمی‌شود.
    if state == 'failure' or has_run(runs, sha):
        return state
    for ancestor in green_candidates(runs):
        try:
            gap = compare(repo, ancestor, sha)
        except (OSError, ValueError):
            continue
        if publisher_only_compare(gap):
            log(f'Build gates passed for ancestor {ancestor}; {ancestor[:7]}..{sha[:7]} '
                f'touches only publisher output (results/state/backup) — allowed')
            return 'success'
    return 'waiting'


def main():
    sha, repo = os.environ['GATE_SHA'], os.environ['GATE_REPOSITORY']
    try:
        runs = fetch_runs(repo)
        state = resolve(sha, repo, runs)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f'Cannot verify build gate: {exc}', file=sys.stderr)
        return 1
    if state != 'success':
        print(f'Build gate {state}; production is blocked for {sha}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
