#!/usr/bin/env python3
"""نگهبان بانک شهرها: هر «ترین» باید منبع، درجه، و جزئیات داشته باشد.

اجرا: python3 tools/instagram/test_cities.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cities  # noqa: E402

GRADES = {'رسمی', 'نیمه‌رسمی', 'غیررسمی'}


def main():
    problems = []
    seen_cities = set()

    for c in cities.CITIES:
        city = c.get('city', '<بی‌نام>')

        for key in ('city', 'province', 'titles', 'losses'):
            if key not in c:
                problems.append((city, f'فیلد «{key}» نیست'))

        if city in seen_cities:
            problems.append((city, 'شهر تکراری در بانک'))
        seen_cities.add(city)

        if not c.get('titles') and not c.get('losses'):
            problems.append((city, 'نه ترین دارد نه کمبود — چرا در بانک است؟'))

        for t in c.get('titles', []):
            for key in ('t', 'd', 'y', 's', 'g'):
                if key not in t:
                    problems.append((city, f'ترین «{t.get("t", "?")}» فیلد {key} ندارد'))
            if t.get('g') not in GRADES:
                problems.append((city, f'درجهٔ نامعتبر: {t.get("g")}'))

            # رکورد غیررسمی باید صریح بگوید غیررسمی است
            if t.get('g') == 'غیررسمی':
                text = (t.get('d', '') + t.get('s', ''))
                hints = ('ادعا', 'اظهارنظر', 'رایج', 'منتشر نمی‌شود')
                if not any(h in text for h in hints):
                    problems.append((city, f'غیررسمی ولی بدون هشدار: {t["t"]}'))

            # جزئیات نباید خالی باشد
            if len(str(t.get('d', '')).strip()) < 10:
                problems.append((city, f'جزئیات کوتاه: {t["t"]}'))

        for l in c.get('losses', []):
            for key in ('what', 'y', 'd', 's'):
                if key not in l:
                    problems.append((city, f'کمبود فیلد {key} ندارد'))

    # دسته‌ها باید کامل باشند
    if not cities.CORRECTIONS:
        problems.append(('cities', 'بخش تصحیح‌ها خالی است'))

    for corr in cities.CORRECTIONS:
        for key in ('claim', 'verdict', 'fact', 'correct'):
            if key not in corr:
                problems.append(('CORRECTIONS', f'فیلد {key} نیست'))

    if problems:
        print(f'FAIL — {len(problems)} مشکل:')
        for city, msg in problems:
            print(f'   {city}: {msg}')
        return 1

    n_city, n_title, n_loss, n_off = cities.stats()
    print(f'OK — {n_city} شهر · {n_title} ترین · {n_loss} کمبود · '
          f'{n_off} ترین رسمی ({n_off * 100 // n_title}٪).')
    print(f'   {len(cities.CORRECTIONS)} تصحیح ثبت شده.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
