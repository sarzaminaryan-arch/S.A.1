#!/usr/bin/env python3
"""نگهبان بانک چهره‌ها.

قواعد:
    - هر چهره باید شهر، استان، سال تولد، ترین و حوزه داشته باشد.
    - چهره‌های خارج از ایران باید born داشته باشند و در یادداشت هشدار بگیرند.
    - شهرهای نامعلوم (—) نباید در جدول «ترین شهرها» حساب شوند.
    - استان باید با نقشهٔ شهر همخوان باشد.

اجرا: python3 tools/instagram/test_people.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import people  # noqa: E402

REQUIRED = ('n', 'f', 'c', 'p', 'y', 't')
CHECKED = 0


def main():
    problems = []
    for p in people.ALL:
        name = p.get('n', '<بی‌نام>')

        for key in REQUIRED:
            if not p.get(key):
                problems.append((name, f'فیلد «{key}» خالی است'))

        # استان باید با نقشهٔ شهر بخواند
        city, prov = p.get('c'), p.get('p')
        if city in people.PROVINCE_OF_CITY and prov:
            expected = people.PROVINCE_OF_CITY[city]
            if expected != '—' and prov != expected:
                problems.append(
                    (name, f'استان ناهمخوان: شهر {city} → {expected} ولی نوشته {prov}'))

        # متولد خارج ایران باید صریح علامت‌گذاری شود
        born = p.get('born', 'ایران')
        if born != 'ایران':
            if city == '—':
                problems.append((name, 'متولد خارج است ولی شهر تولد ندارد'))
            if '⚠️' not in str(p.get('note', '')):
                problems.append((name, 'متولد خارج ایران است ولی یادداشت ⚠️ ندارد'))

        # نامعلوم‌ها باید هشدار داشته باشند
        if city == '—' and '⚠️' not in str(p.get('note', '')):
            problems.append((name, 'زادگاه نامعلوم است ولی هشدار ⚠️ ندارد'))

    # آمار نباید خالی باشد
    total, in_iran = people.stats()
    if total < 50:
        problems.append(('people', f'تعداد چهره‌ها کم است: {total}'))

    # هیچ شهر تکراری با دو نام نباشد
    cities = [c for c, _ in people.by_city()]
    dupes = {c for c in cities if cities.count(c) > 1}
    if dupes:
        problems.append(('people', f'شهر تکراری: {dupes}'))

    if problems:
        print(f'FAIL — {len(problems)} مشکل:')
        for n, msg in problems:
            print(f'   {n}: {msg}')
        return 1

    total, in_iran = people.stats()
    print(f'OK — {total} چهره · {in_iran} متولد ایران · '
          f'{len(people.by_city())} شهر · {len(people.by_field())} حوزه.')
    ranked = people.by_city(min_count=3)
    print('   پرچهره‌ترین شهرها: ' +
          '، '.join(f'{c} ({len(v)})' for c, v in ranked[:6]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
