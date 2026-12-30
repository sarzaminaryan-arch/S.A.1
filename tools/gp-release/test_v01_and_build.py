#!/usr/bin/env python3
"""بررسی یکپارچگی بستهٔ `sa-gp-child` و آزمون رگرسیون `V01` / `V02`.

کارهایی که انجام می‌دهد (بدون ایجاد فایل دائمی در مخزن):
  1. نبود فراخوانی‌های نمایش خطای PHP (`display_errors`، `ini_set`، `error_reporting`،
     `debug_backtrace`، `getTrace`) در کد قالب فرزند و `tools/gp-release/files/`.
  2. نبود فایل تصویری خصوصیِ ممیزی (`Screenshot_2026-12-13*` / `S80*`) درون `docs/`.
  3. ساخت بستهٔ `sa-gp-child` در پوشهٔ موقت و تطبیق کامل فهرست هش با
     `tools/gp-release/baselines/<VERSION>.json`.
  4. بررسی ایستای `sa_tgbot_sanitize` و `sa_tgbot_webhook` در فایل ساخته‌شدهٔ
     `sa-gp-child/inc/telegram-bot.php` (عدم وجود بازگشت `V01`).
  5. در صورت وجود `php` (یا با پرچم `--require-php`)، اجرای آزمون واقعی PHP
     `tools/gp-release/test-v01-telegram-bot.php`.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import build as gp_build  # noqa: E402
import delta as gp_delta  # noqa: E402

FORBIDDEN_PHP_ERROR_RE = re.compile(
    r'\b(?:ini_set|error_reporting|debug_backtrace|debug_print_backtrace)\s*\('
    r'|->\s*getTrace(?:AsString)?\s*\('
    r'|display_errors',
    re.IGNORECASE,
)
PRIVATE_SHOT_RE = re.compile(r'(?:^|[/_-])(?:Screenshot_2026-12-13|S80\.(?:png|jpe?g|webp|gif))', re.IGNORECASE)


def check_v02_no_error_display_in_theme() -> None:
    hits: list[str] = []
    scan_roots = (
        ROOT / 'wp-content/themes/sarzaminaryan-child',
        HERE / 'files',
    )
    for base in scan_roots:
        for path in sorted(base.rglob('*.php')):
            rel = path.relative_to(ROOT).as_posix()
            if '/tests/' in f'/{rel}':
                continue
            text = path.read_text(encoding='utf-8', errors='replace')
            for lineno, line in enumerate(text.splitlines(), 1):
                if FORBIDDEN_PHP_ERROR_RE.search(line):
                    hits.append(f'{rel}:{lineno}: {line.strip()[:120]}')
    if hits:
        raise SystemExit('V02 regression — forbidden PHP error display/trace call:\n  ' + '\n  '.join(hits))
    print('✓ V02 static check: no display_errors/ini_set/error_reporting/backtrace calls in theme or gp-release/files')


def check_v02_no_private_audit_screenshots() -> None:
    hits: list[str] = []
    docs_dir = ROOT / 'docs'
    for path in sorted(docs_dir.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if PRIVATE_SHOT_RE.search(rel):
            hits.append(rel)
    if hits:
        raise SystemExit('V02 privacy regression — private audit screenshot found in docs/:\n  ' + '\n  '.join(hits))
    print('✓ V02 privacy check: no private audit screenshots (S80 / Screenshot_2026-12-13*) committed under docs/')


def check_v01_static(tg_source: str) -> None:
    m = re.search(r'function\s+sa_tgbot_sanitize\s*\([^)]*\)\s*\{(.*?)\n\}', tg_source, re.DOTALL)
    if not m:
        raise SystemExit('V01 check: sa_tgbot_sanitize() not found in built telegram-bot.php')
    body = m.group(1)
    for forbidden in ('sa_tgbot_secret(', 'update_option(', 'add_option('):
        if forbidden in body:
            raise SystemExit(f'V01 regression: {forbidden} found inside built sa_tgbot_sanitize()')
    if "'' === $stored" not in tg_source or 'hash_equals( $stored, $secret )' not in tg_source:
        raise SystemExit('V01 check: sa_tgbot_webhook() must guard against empty $stored before hash_equals()')
    print('✓ V01 static check: built sa_tgbot_sanitize() has no option writes or sa_tgbot_secret() recursion')


def check_gp_bridge_rankings_filing() -> None:
    """v2.55.28: the GP bridge removes sa_maybe_upgrade on purpose, so the
    retro-filing pass must be re-hooked there (live-site owner report: 30
    published RNK articles never filed under «۱۰۰ رنکینگ»)."""
    bridge = (HERE / 'files' / 'inc' / 'gp-bridge.php').read_text(encoding='utf-8')
    for needle in (
        "remove_action( 'init', 'sa_maybe_upgrade', 100 );",
        "add_action( 'init', 'sa_gp_file_existing_rankings_25528', 100 );",
        'sa_100rankings_filed_25528',
        'sa_topics_file_existing_rankings()',
    ):
        if needle not in bridge:
            raise SystemExit(f'GP bridge rankings filing check: missing {needle!r} in gp-bridge.php')
    article_zip = (HERE / 'files' / 'inc' / 'article-zip.php').read_text(encoding='utf-8')
    if "'100-rankings' === sa_topic_planned_for( $slug )" not in article_zip:
        raise SystemExit('GP bridge rankings filing check: article-zip must let the planned 100-rankings topic win over a stale package category_slug')
    print('✓ GP bridge check: retro-filing runs on GP (sa_gp_file_existing_rankings_25528) and article-zip prefers the planned 100-rankings topic')


def check_presence_endpoint_get_204() -> None:
    """Phase-2 (v2.55.42): the POST-only presence endpoint logged a Coverage 404
    when crawlers fetched it with GET. It must answer GET with 204, keep POST
    tab validation, and mark sa-public REST responses noindex."""
    src = (HERE / 'files' / 'inc' / 'visit-guide.php').read_text(encoding='utf-8')
    for needle, why in (
        ("'methods' => array( 'POST', 'GET' )", 'presence route must accept GET'),
        ("'GET' === $request->get_method()", 'GET probe must branch before POST handling'),
        ('new WP_REST_Response( null, 204 )', 'GET probe must answer 204, not rest_no_route 404'),
        ("preg_match( '/^[a-f0-9]{24}$/', $tab )", 'POST tab validation must stay manual after GET was added'),
        ("'X-Robots-Tag: noindex, nofollow'", 'sa-public REST responses must carry X-Robots-Tag'),
    ):
        if needle not in src:
            raise SystemExit(f'presence endpoint check (v2.55.42): {why} — missing {needle!r} in visit-guide.php')
    print('✓ presence endpoint check: GET answers 204, POST tab validation kept, X-Robots-Tag set')


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--require-php', action='store_true', help='Fail if php CLI is unavailable.')
    args = parser.parse_args()

    check_v02_no_error_display_in_theme()
    check_v02_no_private_audit_screenshots()
    check_gp_bridge_rankings_filing()
    check_presence_endpoint_get_204()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        archive = tmp_path / f'sa-gp-child-{gp_build.VERSION}.zip'
        gp_build.build(archive)

        baseline = HERE / 'baselines' / f'{gp_build.VERSION}.json'
        if not baseline.is_file():
            raise SystemExit(f'Missing baseline file: {baseline}')
        expected = json.loads(baseline.read_text(encoding='utf-8'))
        actual = gp_delta.inventory(archive)
        if expected != actual:
            raise SystemExit(f'sa-gp-child {gp_build.VERSION} build differs from {baseline.name}')
        file_count = len(actual.get('files', actual))
        print(f'✓ gp-release build matches baseline {baseline.name} ({file_count} files)')

        tg_out = tmp_path / 'telegram-bot.php'
        with zipfile.ZipFile(archive, 'r') as zf:
            tg_bytes = zf.read('sa-gp-child/inc/telegram-bot.php')
        tg_out.write_bytes(tg_bytes)
        check_v01_static(tg_bytes.decode('utf-8'))

        php_bin = shutil.which('php')
        if not php_bin:
            if args.require_php:
                raise SystemExit('php CLI is required (--require-php) but not found in PATH')
            print('! php CLI not installed locally; skipped runtime PHP assertions (runs in CI with --require-php)')
            return 0

        res = subprocess.run([php_bin, '-l', str(tg_out)], capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(res.stderr or res.stdout)
        subprocess.run([php_bin, str(HERE / 'test-v01-telegram-bot.php'), str(tg_out)], check=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
