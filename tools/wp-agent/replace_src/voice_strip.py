#!/usr/bin/env python3
"""پاک‌سازی «استناد درون‌متنی» از متن شهرستان‌ها — دستور مالک ۱۴۰۵/۰۹/۱۷.

قاعده (سند اصلی: `docs/live-site/county-selected-template.md` §۹٫۱):
متن با صدای خودِ نویسنده نوشته می‌شود؛ نام رسانه/مقام/منبع در بدنه نمی‌آید و
استناد فقط در `sa_sources` انجام می‌شود.

این ابزار جمله‌به‌جمله کار می‌کند:
  · بند استنادیِ آغاز جمله را برمی‌دارد و **داده و تاریخ** را نگه می‌دارد
    («بر پایهٔ گزارش آبان ۱۴۰۴ خبرگزاری مهر، …» ← «در آبان ۱۴۰۴ …»)
  · بندهای پرانتزیِ استناد را حذف می‌کند («، که در گزارش … آمده است،» ← «،»)
  · «همان معرفی می‌گوید X» را به «X» تبدیل می‌کند (فعل خبری حذف و جمله با «است» بسته می‌شود)
  · هر جمله‌ای که پس از اصلاح باز هم الگوی ممنوع داشته باشد یا شکسته شود،
    **دست‌نخورده** می‌ماند و در فهرست «نیازمند دست» گزارش می‌شود.

استفاده:
    python3 tools/wp-agent/replace_src/voice_strip.py --check            # فقط شمارش
    python3 tools/wp-agent/replace_src/voice_strip.py --check --slug bonab
    python3 tools/wp-agent/replace_src/voice_strip.py --apply            # اصلاح همه
    python3 tools/wp-agent/replace_src/voice_strip.py --apply --slug bonab --diff
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

DATA = pathlib.Path('tools/wp-agent/replace_src/data')


def detect_indent(raw: str) -> int:
    """تودرتوی فایل اصلی را حفظ می‌کنیم تا دیف فقط جمله‌های عوض‌شده باشد."""
    for line in raw.splitlines()[1:]:
        if line.startswith(' ') and line.strip():
            return len(line) - len(line.lstrip(' ')) or 1
        if line.strip():
            break
    return 1
BODY = ('intro', 'map', 'history', 'people', 'economy', 'stay', 'modern', 'food', 'notables')
# کلیدهایی که متن عمومی صفحه می‌شوند و باید پاک شوند
META_TEXT = ('sa_cty_climate', 'sa_cty_best_time', 'sa_cty_livelihood', 'sa_access_road',
             'sa_seo_description', 'sa_og_description', 'sa_cty_poi_heritage',
             'sa_cty_poi_nature', 'sa_cty_poi_offbeat', 'sa_cty_villages')

BANNED = re.compile(
    r'به\s*گفتهٔ?|به\s*گزارش|به\s*معرفی|بر\s*پایهٔ\s*(?:گزارش|معرفی|گفته)|طبق\s*گزارش|بر\s*اساس\s*گزارش'
    r'|در\s*گزارش|به\s*نقل\s*از|به\s*روایت|معرفی\s*سایت|(?:همان|همین)\s*(?:منبع|معرفی|گزارش|مطلب)'
    r'|خبرگزاری|به\s*نوشتهٔ?|به\s*اعلام|به\s*گواه')

# بند استنادی آغاز جمله: تا نخستین ویرگول/نقطه‌ویرگول
LEAD = re.compile(
    r'^\s*(?:همچنین\s+)?(?:بر\s*پایهٔ|به\s*گفتهٔ?|به\s*گزارش|به\s*معرفی|به\s*نقل\s*از|به\s*روایت|'
    r'طبق\s*گزارش|بر\s*اساس\s*گزارش|در\s*گزارش|در\s*معرفی|بنا\s*بر\s*گزارش|بر\s*پایه'
    r'|به\s*گواه|گزارش|گفتهٔ|معرفی)\s*(?:[^،؛]{0,90})?[،؛]\s*')

# بند پرانتزی میانی: «، که در گزارش … آمده است،»
MIDDLE = re.compile(r'[،]\s*که\s*(?:در|به)\s*(?:گزارش|گفته|معرفی|نقل)[^،؛]{0,80}[،؛]\s*')

# بند استنادی میانی بعد از ؛ یا ، : «؛ بر اساس گزارش …، فرماندار گفت …»
MID_CLAUSE = re.compile(
    r'([؛,])\s*(?:همچنین\s+)?(?:بر\s*اساس|بر\s*پایهٔ|طبق|به\s*گفتهٔ?|به\s*گزارش|به\s*گواه|در\s*گزارش|در\s*معرفی)'
    r'[^،؛.]{0,100}[،؛]\s*')
# بند انتساب به مقام با فعل خبری: «و فرماندار شهرستان … خبر داد که» ⇒ «و»
TITLE_CLAUSE = re.compile(
    r'([،؛]|\sو)\s*(?:همچنین\s+)?(?:فرماندار|شهردار|مدیر|رئیس|معاون|مسئول|کارشناس|سخنگو)\S*'
    r'[^،؛.]{0,70}?(?:گفت|خبر\s*داد|اعلام\s*کرد|تأکید\s*کرد|افزود|توضیح\s*داد|تشریح\s*کرد)(?:\s*که)?[،؛]?\s*')

# «گزارش خبرگزاری مهر آبیک را … معرفی کرده» ⇒ «آبیک … معرفی شده است»
SUBJ_REPORT = re.compile(r'^(?:گزارش|خبر|یادداشت)\s*(?:خبرگزاری|پایگاه|روزنامه|خبرنگار)?\s*[^\s،؛.]{0,25}\s+(?=\S)')
# «… را … معرفی کرده/نشان داده است» ⇒ «… معرفی شده است»
PASSIVIZE = re.compile(r'\s*(?:معرفی|توصیف|بررسی|ثبت|نشان)\s*کرده(?=\s|$)')

# «همان معرفی می‌گوید/می‌داند X» → X
SAYS = re.compile(r'^(?:همان|همین)\s*(?:معرفی|منبع|گزارش|مطلب)\s*(?:می‌گوید|می‌داند|می‌نویسد|می‌آورد|گفته\s*است|آورده\s*است)\s*')
# «… می‌گوید پل … داشته» → «… داشته است» در پایان جمله
TAIL_VERB = re.compile(r'\b(?:داشته|بوده|است|دارد|بود)\s*$')

# تاریخ‌های داخل بند حذف‌شده را نگه می‌داریم
DATE = re.compile(r'(?:فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند)\s*[۰-۹0-9]{2,4}'
                  r'|(?:سال\s*)?[۰-۹0-9]{4}')

SAFE_MIN = 25


def split_sents(text: str) -> list[str]:
    # خط‌های جدید جدا برمی‌گردند تا در چسباندن دوباره گم نشوند
    return re.findall(r'[^.!؟\n]+[.!؟]?|\n+', text)


def fix_sentence(s: str) -> tuple[str, bool]:
    """(جملهٔ اصلاح‌شده، موفق؟) — اگر نشد، همان ورودی برمی‌گردد."""
    orig = s
    kept_dates: list[str] = []
    out = s
    for _ in range(3):
        m = LEAD.match(out)
        if not m:
            break
        clause = m.group(0)
        kept_dates += DATE.findall(clause)
        out = out[m.end():]
    out = MIDDLE.sub('، ', out)
    out = MID_CLAUSE.sub(lambda m: '، ' if m.group(1) == '،' else '؛ ', out)
    out = TITLE_CLAUSE.sub(lambda m: ' و ' if m.group(1).strip() == 'و' else '، ', out)
    # حذف فاعل خبری: «گزارش خبرگزاری مهر آبیک را … معرفی کرده» ⇒ «آبیک … معرفی شده است»
    if BANNED.search(out):
        m = SUBJ_REPORT.match(out.strip())
        if m:
            body = out.strip()[m.end():]
            body = PASSIVIZE.sub(' شده', body)
            if body.endswith('.'):
                body = body[:-1].rstrip() + ' است.'
            out = body
    m = SAYS.match(out.strip())
    if m:
        body = out.strip()[m.end():].strip()
        out = body
        if not TAIL_VERB.search(out.rstrip('.')) and out.endswith('.'):
            out = out[:-1].rstrip() + ' است.'
    if kept_dates and not any(d in out for d in kept_dates):
        d = kept_dates[0]
        prefix = f'در {d}، ' if not d.startswith('سال') else f'در {d}، '
        out = prefix + out.lstrip()
    out = re.sub(r'[ \t]+', ' ', out)
    out = re.sub(r' *\n *', '\n', out).strip()
    out = re.sub(r'^[،؛]\s*', '', out)
    out = re.sub(r'([،؛])\s*\1+', r'\1', out)
    out = re.sub(r'([.!؟])(?=[\u0600-\u06FF«(])', r'\1 ', out)
    out = re.sub(r'\s+([،؛.!؟])', r'\1', out)
    if not out or len(out) < SAFE_MIN or BANNED.search(out) or out == orig.strip():
        return orig, not BANNED.search(orig) and out == orig.strip()
    return out, True


def fix_text(text: str) -> tuple[str, int, int]:
    """متن را جمله‌به‌جمله پاک می‌کند؛ (متن، اصلاح‌شده، باقی‌مانده)"""
    fixed = left = 0
    parts = []
    for sent in split_sents(text):
        if sent.strip() and BANNED.search(sent):
            new, ok = fix_sentence(sent)
            if ok and new != sent:
                fixed += 1
                parts.append(new)
                continue
            if not BANNED.search(new):
                fixed += 1
                parts.append(new)
                continue
            left += 1
        parts.append(sent)
    return ''.join(parts), fixed, left


def walk(obj, apply: bool, stats: dict, where: str, report: list):
    """پیمایش بازگشتی؛ فقط شاخه‌های متنِ عمومی."""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k == 'sources':
                continue
            if isinstance(v, str) and (where.split('/')[-1] in BODY or k in META_TEXT):
                new, fixed, left = fix_text(v)
                stats['fixed'] += fixed
                stats['left'] += left
                if left:
                    report.append(f'{where}/{k}: {left} جملهٔ نیازمند دست')
                if apply and new != v:
                    obj[k] = new
            else:
                walk(v, apply, stats, f'{where}/{k}', report)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str):
                new, fixed, left = fix_text(v)
                stats['fixed'] += fixed
                stats['left'] += left
                if left:
                    report.append(f'{where}[{i}]: {left} جملهٔ نیازمند دست')
                if apply and new != v:
                    obj[i] = new
            else:
                walk(v, apply, stats, f'{where}[{i}]', report)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--slug', action='append')
    ap.add_argument('--diff', action='store_true')
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args()
    if not (args.apply or args.check):
        ap.error('یکی از --check یا --apply لازم است')

    files = [DATA / f'{s}.json' for s in args.slug] if args.slug else sorted(DATA.glob('*.json'))
    total = {'fixed': 0, 'left': 0}
    touched = 0
    report: list[str] = []
    for path in files:
        raw = path.read_text(encoding='utf-8')
        indent = detect_indent(raw)
        data = json.loads(raw)
        before = json.dumps(data, ensure_ascii=False)
        stats = {'fixed': 0, 'left': 0}
        rep: list[str] = []
        walk(data, args.apply, stats, path.stem, rep)
        total['fixed'] += stats['fixed']
        total['left'] += stats['left']
        report.extend(rep)
        if stats['fixed']:
            touched += 1
        if args.apply and json.dumps(data, ensure_ascii=False) != before:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=indent) + '\n', encoding='utf-8')
        if args.diff and (stats['fixed'] or stats['left']):
            print(f'{path.stem}: fixed={stats["fixed"]} left={stats["left"]}')
    if not args.quiet:
        print(f'files={len(files)} touched={touched} sentences_fixed={total["fixed"]} left_for_hands={total["left"]}')
        for line in report[:60]:
            print('  ·', line)
        if len(report) > 60:
            print(f'  … {len(report) - 60} more')
    return 0


if __name__ == '__main__':
    sys.exit(main())
