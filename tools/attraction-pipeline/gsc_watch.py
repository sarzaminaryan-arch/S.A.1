#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gsc_watch.py — دیده‌بانی هفتگی Search Console برای دسته‌های جاذبه (قدم ۸ از ۱۰).

بدون نیاز به API: خروجی CSV از Search Console را (Performance → Export) می‌خواند
و با آستانه‌های «توقف خودکار» می‌سنجد:

  • افت کلیک کل نسبت به دورهٔ قبل > ۲۰٪  → خروج ۲ + «STOP BATCH»
  • افت نمایش (impression) > ۲۵٪        → خروج ۲ + «STOP BATCH»
  • افت جایگاه میانگین > ۳ موقعیت        → خروج ۱ (هشدار)

خروجی CSV مورد انتظار (هر دو حالت پشتیبانی می‌شود):
  ۱) export معمولی GSC: ستون‌های «Query,Clicks,Impressions,CTR,Position» (Query اختیاری per-page)
  ۲) export مقایسه‌ای: دو بخش جدا با خط‌های «Date,Clicks,Impressions,CTR,Position»

استفاده:
  python3 tools/attraction-pipeline/gsc_watch.py gsc.csv            مقایسهٔ دو دوره (اگر دو بخش باشد)
  python3 tools/attraction-pipeline/gsc_watch.py --baseline gsc-prev.csv gsc-now.csv
"""
import argparse
import csv
import re
import sys

CLICK_DROP = 0.20
IMP_DROP = 0.25
POS_SLIP = 3.0


def fa_num(n):
    return str(n).translate({ord(c): '۰۱۲۳۴۵۶۷۸۹'[i] for i, c in enumerate('0123456789')})


def _num(v):
    v = (v or '').replace(',', '').strip().replace('٪', '').replace('%', '')
    try:
        return float(v)
    except ValueError:
        return 0.0


def parse_gsc(path):
    """خروجی: dict(clicks, impressions, position) مجموع/میانگین وزن‌دار."""
    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    if not rows:
        return None
    clicks = sum(_num(r.get('Clicks') or r.get('clicks')) for r in rows)
    imps = sum(_num(r.get('Impressions') or r.get('impressions')) for r in rows)
    # میانگین وزنیِ جایگاه با وزن نمایش
    pos_num = sum(_num(r.get('Position') or r.get('position')) * (_num(r.get('Impressions') or r.get('impressions')) or 1) for r in rows)
    pos = pos_num / max(imps, 1)
    return {'clicks': clicks, 'impressions': imps, 'position': pos}


def split_sections(path):
    """اگر فایل دو بخش داشته باشد (دو بلوک با هدر تکراری)، دو dict برمی‌گرداند؛ وگرنه None."""
    raw = open(path, encoding='utf-8-sig').read().strip()
    chunks = re.split(r'\n\s*\n', raw)
    if len(chunks) < 2:
        # تلاش با تکرار هدر
        header = raw.splitlines()[0] if raw else ''
        idxs = [m.start() for m in re.finditer(re.escape(header), raw)] if header else []
        if len(idxs) >= 2:
            chunks = [raw[a:b] for a, b in zip(idxs, idxs[1:] + [len(raw)])]
        else:
            return None
    dicts = []
    import io
    for ch in chunks:
        rows = list(csv.DictReader(io.StringIO(ch.strip())))
        if not rows:
            continue
        clicks = sum(_num(r.get('Clicks') or r.get('clicks')) for r in rows)
        imps = sum(_num(r.get('Impressions') or r.get('impressions')) for r in rows)
        pos_num = sum(_num(r.get('Position') or r.get('position')) * (_num(r.get('Impressions') or r.get('impressions')) or 1) for r in rows)
        dicts.append({'clicks': clicks, 'impressions': imps, 'position': pos_num / max(imps, 1)})
    return dicts if len(dicts) >= 2 else None


def compare(prev, now):
    click_drop = (prev['clicks'] - now['clicks']) / prev['clicks'] if prev['clicks'] else 0.0
    imp_drop = (prev['impressions'] - now['impressions']) / prev['impressions'] if prev['impressions'] else 0.0
    pos_slip = now['position'] - prev['position']
    lines = [
        f'کلیک: {fa_num(round(prev["clicks"]))} ← {fa_num(round(now["clicks"]))}  ({fa_num(round(click_drop * 100))}٪ افت)',
        f'نمایش: {fa_num(round(prev["impressions"]))} ← {fa_num(round(now["impressions"]))}  ({fa_num(round(imp_drop * 100))}٪ افت)',
        f'جایگاه میانگین: {prev["position"]:.1f} ← {now["position"]:.1f}  ({pos_slip:+.1f})',
    ]
    stop = click_drop > CLICK_DROP or imp_drop > IMP_DROP
    warn = pos_slip > POS_SLIP
    if stop:
        lines.append('⛔ STOP BATCH — افت فراتر از آستانه؛ دستهٔ بعدی را شروع نکنید و صفحه‌های کم‌کلیکِ دستهٔ قبلی را ادغام/بازنویسی کنید.')
        return 2, lines
    if warn:
        lines.append('⚠️ جایگاه میانگین افت کرده است؛ دستهٔ بعدی را با احتیاط و بازبینی تک‌تک صفحه‌ها پیش ببرید.')
        return 1, lines
    lines.append('✅ سلامت دسته حفظ شده؛ دستهٔ بعدی می‌تواند طبق برنامه پیش برود.')
    return 0, lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('csv_file')
    ap.add_argument('--baseline', default=None, help='CSV دورهٔ قبل (اگر فایل یک دوره است)')
    args = ap.parse_args(argv)

    sections = split_sections(args.csv_file)
    if sections:
        prev, now = sections[0], sections[-1]
    elif args.baseline:
        prev = parse_gsc(args.baseline)
        now = parse_gsc(args.csv_file)
        if not prev or not now:
            print('⚠️ CSV خوانده نشد یا خالی بود')
            return 1
    else:
        print('⚠️ این فایل فقط یک دوره دارد؛ برای مقایسه با --baseline gsc-prev.csv بدهید یا CSV مقایسه‌ای خروجی بگیرید.')
        cur = parse_gsc(args.csv_file)
        if cur:
            print(f'   کلیک: {fa_num(round(cur["clicks"]))} · نمایش: {fa_num(round(cur["impressions"]))} · جایگاه: {cur["position"]:.1f}')
        return 1

    code, lines = compare(prev, now)
    print('\n'.join(lines))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
