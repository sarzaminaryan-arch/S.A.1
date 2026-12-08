#!/usr/bin/env python3
"""فهرست کار ضدتکرار یک موج — کدام پاراگراف با کدام شهرستان‌ها شینگل مشترک دارد.

`wave_overlap.py` فقط «کدام جفت بالای ۴ است» را می‌گوید؛ این ابزار همان سنجه
(شینگل ۸واژه‌ای) را به سطح پاراگراف می‌شکند تا بدانی دقیقاً کدام بند باید بازنویسی
شود و با کدام شهرستان مشترک است.

    python3 tools/wp-agent/replace_src/wave_dup_worklist.py w25
    python3 tools/wp-agent/replace_src/wave_dup_worklist.py w25 --min-shared 3
    python3 tools/wp-agent/replace_src/wave_dup_worklist.py w25 --slug bonab   # فقط یک شهر

هدف همان است: هیچ جفتی بالای ۴ نباشد.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, 'tools/wp-agent')
import selected_template_filter as F  # noqa: E402


def load_city():
    reg = json.load(open('docs/live-site/registry/live-articles.json', encoding='utf-8'))['records']
    return {r['slug']: r for r in reg if r.get('post_type') == 'city'}


def page(slug: str, city: dict):
    i = city[slug]['wp_id']
    return F.page_from_files(
        pathlib.Path(f'tools/wp-agent/outbox/20261117-replace-{slug}/{slug}-{i}.html'),
        pathlib.Path(f'tools/wp-agent/outbox/20261117-replace-{slug}/{slug}-{i}.meta.json'),
    )


def wave_slugs(wave: str) -> list[str]:
    data = json.load(open('tools/wp-agent/data/county-waves.json', encoding='utf-8'))
    w = next(x for x in data['waves'] if x['id'] == wave)
    return [c['slug'] for c in w['counties']]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('wave')
    ap.add_argument('--min-shared', type=int, default=1, help='حداقل شینگل مشترک برای آمدن در فهرست')
    ap.add_argument('--slug', help='فقط همین شهرستان')
    args = ap.parse_args()

    city = load_city()
    slugs = wave_slugs(args.wave)
    if args.slug:
        slugs = [args.slug]

    # شینگل هر پاراگراف، به تفکیک شهرستان: {slug: [(sec, idx, text, shingles)]}
    paras: dict[str, list[tuple[str, int, str, set[str]]]] = {}
    index: dict[str, set[str]] = collections.defaultdict(set)  # shingle → slugs
    for s in slugs:
        rows = []
        for sec, idx, text in page(s, city).paragraphs():
            sh = F.shingles(text)
            rows.append((sec, idx, text, sh))
            for x in sh:
                index[x].add(s)
        paras[s] = rows

    total = 0
    for s in slugs:
        rows = paras[s]
        hits = []
        for sec, idx, text, sh in rows:
            partners = collections.Counter()
            for x in sh:
                for other in index[x]:
                    if other != s:
                        partners[other] += 1
            if not partners:
                continue
            n = sum(partners.values())
            if n >= args.min_shared:
                hits.append((n, sec, idx, text, partners))
        if not hits:
            continue
        print(f'\n=== {s} — {len(hits)} پاراگراف مشترک')
        for n, sec, idx, text, partners in sorted(hits, reverse=True):
            who = ', '.join(f'{p}:{c}' for p, c in partners.most_common(4))
            print(f'  [{n:2d}] {sec}[{idx}] ({who}) — {text[:110]}')
        total += len(hits)

    print(f'\nمجموع پاراگراف‌های نیازمند بازنویسی: {total}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
