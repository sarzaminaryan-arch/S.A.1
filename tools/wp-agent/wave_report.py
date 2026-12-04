#!/usr/bin/env python3
"""گزارش یک موج شهرستان — تیک مقالات تحویل‌شده + شمار انجام‌شده/مانده (موج‌های ۲۰عددی).

«وقتی خود ایجنت فایل زیپ را تحویل داد، توی گزارش تیک مقالات را بزن، و هر بار تعداد
انجام‌شده‌ها با مانده‌ها را گزارش بده.»

ورودی‌ها:
  tools/wp-agent/data/county-waves.json              — فهرست موج‌ها (county_waves.py)
  tools/wp-agent/outbox/zips/<wave>/<slug>.zip        — ZIP آمادهٔ ورود هر شهرستان (make_county_zip.py)
خروجی:
  tools/wp-agent/outbox/zips/<wave>/REPORT.md         — گزارش فارسی موج (✅/⬜، واژه، منابع، نتیجهٔ فیلتر، لینک دانلود)
  tools/wp-agent/outbox/zips/<wave>/manifest.json     — فهرست ماشینی دارایی‌های موج
  stdout                                              — خلاصه + لینک‌های دانلود Release

Usage:
    python3 tools/wp-agent/wave_report.py --wave w20 [--allow-partial]
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WAVES_JSON = ROOT / 'tools/wp-agent/data/county-waves.json'
ZIPS_ROOT = ROOT / 'tools/wp-agent/outbox/zips'
REPO = 'sarzaminaryan-arch/S.A.1'


def fa(n) -> str:
    return str(n).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def release_tag(wave: str) -> str:
    return f'county-wave-{wave}'


def zip_url(wave: str, slug: str) -> str:
    return f'https://github.com/{REPO}/releases/download/{release_tag(wave)}/{slug}.zip'


def load_waves() -> dict:
    return json.loads(WAVES_JSON.read_text(encoding='utf-8'))


def zip_info(path: Path) -> dict:
    info = {'passed': None, 'fail_count': None, 'words': None, 'sections': None, 'sources': None, 'name': None}
    try:
        with zipfile.ZipFile(path) as z:
            art = json.loads(z.read('article.json').decode('utf-8'))
            f = art.get('filter') or {}
            info.update({
                'passed': bool(f.get('passed')),
                'fail_count': f.get('fail_count'),
                'words': f.get('words'),
                'sections': f.get('sections'),
                'sources': len(art.get('sources') or []),
                'name': art.get('name'),
            })
    except (KeyError, ValueError, zipfile.BadZipFile) as e:  # noqa: BLE001
        info['error'] = str(e)
    return info


def build(wave: str, allow_partial: bool) -> tuple[Path, list[str], bool]:
    data = load_waves()
    w = next((x for x in data['waves'] if x['id'] == wave), None)
    if w is None:
        known = ', '.join(x['id'] for x in data['waves'])
        raise SystemExit(f'موج «{wave}» نیست؛ موج‌ها: {known}')
    out_dir = ZIPS_ROOT / wave
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in w['counties']:
        zp = out_dir / f"{c['slug']}.zip"
        info = zip_info(zp) if zp.exists() else None
        ok = bool(info and info.get('passed'))
        rows.append({**c, 'zip': zp.exists(), 'ok': ok, 'info': info or {}, 'url': zip_url(wave, c['slug'])})
    got = [r for r in rows if r['ok']]
    delivered_all = {p.stem for p in ZIPS_ROOT.glob('*/*.zip')}
    delivered_all |= {c['slug'] for x in data['waves'] for c in x['counties'] if c.get('delivered')}
    delivered_all |= {r['slug'] for r in got}
    done_total = sum(1 for x in data['waves'] for c in x['counties'] if c['slug'] in delivered_all)
    total = data['total']
    ranks = [c['rank'] for c in w['counties']]

    L = []
    L.append(f"# گزارش موج {fa(int(wave[1:]))} (`{wave}`) — {fa(len(rows))} شهرستان (رتبه‌های جمعیت {fa(min(ranks))}–{fa(max(ranks))}) · {date.today().isoformat()}")
    L.append('')
    L.append(f"**تحویل این موج: {fa(len(got))} از {fa(len(rows))}** · **کل: انجام‌شده {fa(done_total)} از {fa(total)} · مانده {fa(total - done_total)}**")
    L.append('')
    L.append('هر ZIP = یک شهرستان (`article.json` + `content.html` + `filter-report.md`)؛ ورود از پیشخوان «سرزمین آریان → ورود مقالات شهرستان (ZIP)» '
             '(انتشار/پیش‌نویس، تکی/گروهی؛ بازنویسی روی همان اسلاگ).')
    L.append('')
    L.append('| ✅ | رتبه | شهرستان | اسلاگ | استان | واژه | منابع | فیلتر | دانلود |')
    L.append('|---|---:|---|---|---|---:|---:|---|---|')
    for r in rows:
        i = r['info']
        words = fa(i['words']) if i.get('words') else '—'
        src = fa(i['sources']) if i.get('sources') is not None else '—'
        status = 'PASS' if r['ok'] else ('FAIL ' + fa(i.get('fail_count') or 0) if r['zip'] else '—')
        link = f"[{r['slug']}.zip]({r['url']})" if r['zip'] else '—'
        reg = r.get('registry_slug') or r['slug']
        slug_cell = f"`{r['slug']}`" if reg == r['slug'] else f"`{r['slug']}` (رجیستری: `{reg}`)"
        L.append(f"| {'✅' if r['ok'] else '⬜'} | {fa(r['rank'])} | {r['name']} | {slug_cell} | {r['province']} | {words} | {src} | {status} | {link} |")
    L.append('')
    L.append(f"**موج بعدی:** `{data['waves'][data['waves'].index(w) + 1]['id'] if data['waves'].index(w) + 1 < len(data['waves']) else '—'}` · "
             'صف کامل: `docs/live-site/county-rewrite-waves.md`.')
    report = out_dir / 'REPORT.md'
    report.write_text('\n'.join(L) + '\n', encoding='utf-8')
    (out_dir / 'manifest.json').write_text(json.dumps({
        'schema': 'sa-county-wave/1.0', 'wave': wave, 'release_tag': release_tag(wave), 'generated': date.today().isoformat(),
        'delivered': len(got), 'wave_size': len(rows), 'done_total': done_total, 'remaining_total': total - done_total,
        'assets': [{'slug': r['slug'], 'name': r['name'], 'file': f"{r['slug']}.zip", 'passed': r['ok'], 'url': r['url']} for r in rows],
    }, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    lines = [f"موج {wave}: تحویل {len(got)}/{len(rows)} · کل: {done_total}/{total} انجام‌شده، {total - done_total} مانده"]
    lines += [r['url'] for r in rows if r['zip']]
    complete = len(got) == len(rows)
    return report, lines, complete


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--wave', required=True, help='شناسهٔ موج، مثلاً w01')
    ap.add_argument('--allow-partial', action='store_true', help='اگر موج کامل نیست هم گزارش بساز (برای انتشار جزئی)')
    a = ap.parse_args(argv)
    report, lines, complete = build(a.wave, a.allow_partial)
    print(f'گزارش: {report.relative_to(ROOT)}')
    print('\n'.join(lines))
    if not complete and not a.allow_partial:
        print('::error::موج کامل نیست (همهٔ ZIPها باید PASS باشند)؛ با --allow-partial برای انتشار جزئی.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
