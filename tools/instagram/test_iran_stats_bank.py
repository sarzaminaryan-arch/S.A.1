#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نگهبان کیفیت بانک جامع آمارترین‌های ایران (iran_stats_bank.py).

اجرا: python3 tools/instagram/test_iran_stats_bank.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import iran_stats_bank as bank  # noqa: E402


def main():
    errors = []

    if len(bank.PROVINCE_SLUGS) != 31:
        errors.append(f'تعداد استان‌ها باید ۳۱ باشد، الان {len(bank.PROVINCE_SLUGS)} است')

    seen_ids = set()
    for m in bank.METRICS:
        mid = m.get('id', '')
        if not mid:
            errors.append('رکورد بدون شناسه وجود دارد')
        elif mid in seen_ids:
            errors.append(f'شناسهٔ تکراری: {mid}')
        seen_ids.add(mid)

        if m.get('category') not in bank.CATEGORIES:
            errors.append(f'{mid}: دستهٔ ناشناخته {m.get("category")}')
        for req in ('title', 'scope', 'unit', 'year', 'source', 'post_idea'):
            if not str(m.get(req, '')).strip():
                errors.append(f'{mid}: فیلد {req} خالی است')
        if not (m.get('top') or m.get('bottom')):
            errors.append(f'{mid}: هیچ دادهٔ رتبه‌بندی ندارد')

        for side in ('top', 'bottom'):
            for item in m.get(side, []):
                prov = item.get('province')
                if prov not in bank.PROVINCE_SLUGS:
                    errors.append(f'{mid}: استان نامعتبر {prov!r}')
                if not str(item.get('place', '')).strip() or not str(item.get('value', '')).strip():
                    errors.append(f'{mid}: ردیف ناقص در {side}')

    # بررسی پوشش کامل ۳۱ استان
    pmap = bank.by_province()
    missing_provs = [p for p, rows in pmap.items() if not rows]
    if missing_provs:
        errors.append(f'استان‌های بدون شاخص: {missing_provs}')

    # بررسی هم‌گام بودن فایل مارک‌داون تولیدشده
    md_path = os.path.join(HERE, 'IRAN-STATS-PROVINCES-CITIES.md')
    if not os.path.exists(md_path):
        errors.append('فایل IRAN-STATS-PROVINCES-CITIES.md وجود ندارد')
    else:
        with open(md_path, encoding='utf-8') as fh:
            actual = fh.read()
        expected = bank.render_markdown()
        if actual != expected:
            errors.append('IRAN-STATS-PROVINCES-CITIES.md با iran_stats_bank.py هم‌گام نیست')

    if errors:
        print(f'FAIL — {len(errors)} خطا:')
        for e in errors:
            print('  -', e)
        return 1

    st = bank.stats()
    print(
        f"OK — {st['metrics']} شاخص در {st['categories']} دسته · "
        f"{st['provinces_covered']}/{st['provinces_total']} استان · "
        f"{st['cities_covered']} شهر پوشش داده شدند."
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
