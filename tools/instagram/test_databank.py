#!/usr/bin/env python3
"""نگهبان بانک اطلاعاتی: هیچ رکوردی بدون منبع، سال یا هشدار منتشر نمی‌شود.

اجرا: python3 tools/instagram/test_databank.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import databank  # noqa: E402

REQUIRED = ('id', 'cat', 'claim', 'top', 'unit', 'year', 'source', 'grade', 'postable', 'note')
GRADES = {'رسمی', 'نیمه‌رسمی', 'غیررسمی'}


def main():
    problems = []
    seen = set()

    for rec in databank.RECORDS:
        rid = rec.get('id', '<بدون شناسه>')

        # فیلدهای اجباری
        for key in REQUIRED:
            if key not in rec:
                problems.append((rid, f'فیلد «{key}» نیست'))

        # شناسهٔ یکتا
        if rid in seen:
            problems.append((rid, 'شناسهٔ تکراری'))
        seen.add(rid)

        # منبع و سال نمی‌توانند خالی باشند
        if not str(rec.get('source', '')).strip():
            problems.append((rid, 'منبع خالی است'))
        if not str(rec.get('year', '')).strip():
            problems.append((rid, 'سال/دوره خالی است'))

        # درجهٔ اعتبار معتبر
        if rec.get('grade') not in GRADES:
            problems.append((rid, f'درجهٔ اعتبار نامعتبر: {rec.get("grade")}'))

        # رتبه‌ها: حداکثر ۵، هر عضو دوگانه
        top = rec.get('top') or []
        if len(top) > 5:
            problems.append((rid, f'بيش از ۵ رتبه ({len(top)})'))
        for item in top:
            if not isinstance(item, tuple) or len(item) != 2:
                problems.append((rid, f'رتبهٔ بدشکل: {item!r}'))

        # رکورد غیررسمی بدون هشدار در یادداشت
        if rec.get('grade') == 'غیررسمی' and '⚠️' not in str(rec.get('note', '')):
            problems.append((rid, 'رکورد غیررسمی است ولی یادداشت هشدار ⚠️ ندارد'))

        # دسته باید در فهرست رسمی باشد
        if rec.get('cat') not in databank.CATEGORY_ORDER:
            problems.append((rid, f'دستهٔ ناشناخته: {rec.get("cat")}'))

    # هر دسته باید در CATEGORY_ORDER باشد یا برعکس
    used = {r['cat'] for r in databank.RECORDS}
    missing = used - set(databank.CATEGORY_ORDER)
    if missing:
        problems.append(('databank', f'دسته‌های ثبت‌نشده: {missing}'))

    if problems:
        print(f'FAIL — {len(problems)} مشکل:')
        for rid, msg in problems:
            print(f'   {rid}: {msg}')
        return 1

    total = len(databank.RECORDS)
    official = sum(1 for r in databank.RECORDS if r['grade'] == 'رسمی')
    semioff = sum(1 for r in databank.RECORDS if r['grade'] == 'نیمه‌رسمی')
    unofficial = total - official - semioff
    print(f'OK — {total} رکورد در {len(databank.by_category())} دسته.')
    print(f'   🟢 رسمی: {official} · 🟡 نیمه‌رسمی: {semioff} · 🔴 غیررسمی: {unofficial}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
