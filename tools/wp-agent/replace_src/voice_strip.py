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
    r'به\s*گفتهٔ?|به\s*گزارش|به\s*معرفی\s+(?!برند|مردم|عموم|گردشگر|جهان|خود|دیگران|فرهنگ)|بر\s*پایهٔ\s*(?:گزارش|معرفی|گفته)|طبق\s*گزارش|بر\s*اساس\s*گزارش'
    r'|در\s*گزارش|به\s*نقل\s*از|به\s*روایت|معرفی\s*سایت|(?:همان|همین)\s*(?:منبع|معرفی|گزارش|مطلب)'
    r'|خبرگزاری|به\s*نوشتهٔ?|به\s*اعلام|به\s*گواه')

# نام رسانه/خبرگزاری: حتی بدون «به گفتهٔ/به گزارش» هم در بدنه نمی‌آید
OUTLET = re.compile(
    r'(?:خبرگزاری|پایگاه\s*خبری)\s*[^\s،؛.]{1,25}'
    r'|روزنامهٔ\s+[^\s،؛.]{2,20}'
    r'|(?<![\u0600-\u06FF])(?:ایسنا|ایرنا|ایمنا|ایلنا|تسنیم|تابناک|دیوارپرس|ایکنا|برنا|آفتاب\s*نیوز'
    r'|صداوسیما|باشگاه\s*خبرنگاران|جماران|اقتصاد\s*نیوز)(?![\u0600-\u06FF])')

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

# بند گزارشیِ آغاز جمله با فعل خبری: «گزارش مهر ۱۴۰۵ خبرگزاری مهر … نشان می‌دهد که» ⇒ «»
REPORT_VERB = re.compile(
    r'^\s*(?:همچنین\s+)?(?:بر\s*پایهٔ\s+|بر\s*اساس\s+|طبق\s+|مطابق\s+|بنا\s*بر\s+)?'
    r'(?:گزارش|گزارش‌های|خبر|خبرهای|یادداشت|مصاحبه|آمار|بررسی|نگاه|معرفی)\b[^.!؟]{0,110}?'
    r'(?:نشان\s*می‌دهد|نشان\s*می‌دهند|آمده\s*است|آمده|حاکی\s*است|می‌گوید|می‌نویسد|می‌آورد|'
    r'بازتاب\s*یافت|تصریح\s*کرد|اعلام\s*کرد|اعلام\s*شد|تأکید\s*کرد|نشان\s*داده\s*است|'
    r'ثبت\s*شده\s*است|گفته\s*شده)\s*(?:که)?\s*[،؛]?\s*')

# هر بند آغازینِ حاوی استناد تا نخستین ویرگول: «طبق خبر آبان ۱۴۰۵ خبرگزاری مهر، …» ⇒ «»
GEN_LEAD = re.compile(r'^\s*(?:همچنین\s+|با\s*این\s*همه[،]\s*|در\s*عین\s*حال[،]\s*|هم‌زمان\s+)?'
                      r'(?=(?:به|بر|طبق|مطابق|بنا|در|گزارش|خبر|یادداشت|معرفی|آمار)\b)'
                      r'([^.!؟«»]{1,110}?)[،؛]\s*')

# بند میانی استناد: «، که به گفتهٔ منابع … ادامه یافت،» ⇒ «، »
REL_CLAUSE = re.compile(r'[،]\s*که\s*(?:به\s*(?:گفتهٔ|روایت|گواه)|طبق|بر\s*پایهٔ|بر\s*اساس|مطابق)'
                        r'[^،؛.]{0,70}?[،]\s*')
# «، به گفتهٔ منابع محلی، …» ⇒ «، »
SAYS_MID = re.compile(r'[،]\s*(?:همچنین\s+)?به\s*(?:گفتهٔ|روایت|گواه|نقل\s*از)\s*[^،؛.]{0,45}?[،]\s*')
# «به گفتهٔ منابع محلی، …» ⇒ «» در هر جای جمله (نام منبع می‌رود، محتوا می‌ماند)
SAYS_ANY = re.compile(r'(?:همچنین\s+)?به\s*(?:گفتهٔ|روایت|گواه|نقل\s*از)\s*[^،؛.]{0,45}?[،]\s*')
# «، که به گفتهٔ … ،» ⇒ «که »
SAYS_REL = re.compile(r'[،]\s*که\s+به\s*(?:گفتهٔ|روایت|گواه)\s*[^،؛.]{0,40}?[،]\s*')
# «مطابق/طبق/بر اساس/بر پایهٔ/بنا بر گزارش …،» ⇒ «» (میان جمله هم)
SAYS_REPORT = re.compile(r'(?:مطابق|طبق|بر\s*اساس|بر\s*پایهٔ|بنا\s*بر|بر\s*پایه)\s*'
                         r'(?:گزارش|گزارش‌های|خبر|اخبار|آمار)\s*[^،؛.]{0,55}?[،]\s*')
# «در گزارش‌های … مطرح/آمده/بازتاب/اشاره/اعلام…» ⇒ فعل بی‌فاعل می‌ماند
IN_REPORT = re.compile(r'در\s*گزارش(?:‌های|ها|ی)?\s*(?:رسمی\s*|میدانی\s*|محلی\s*|استانی\s*|خبری\s*)?'
                       r'(?:[^،؛. ]{1,30}\s*){0,3}?'
                       r'(?=(?:همچنین\s+)?(?:به|از|مطرح|آمده|بازتاب|اشاره|اعلام|پیگیری|تصریح|ثبت|گفته|نشان|حاکی|منتشر|برای|در))')
# «در همین گزارش آمده است که» / «در همین گزارش‌ها اشاره شد که» ⇒ «»
SAME_REPORT = re.compile(r'(?:همچنین\s+)?در\s*همین\s*گزارش(?:‌ها|ها)?\s*(?:همچنین\s*)?'
                         r'(?:آمده\s*است|اشاره\s*شد|گفته\s*شد|آمده)?\s*(?:که)?\s*')


# «همان معرفی می‌گوید/می‌داند X» → X
SAYS = re.compile(r'^(?:همان|همین)\s*(?:معرفی|منبع|گزارش|مطلب)\s*(?:می‌گوید|می‌داند|می‌نویسد|می‌آورد|گفته\s*است|آورده\s*است)\s*')
# «… می‌گوید پل … داشته» → «… داشته است» در پایان جمله
TAIL_VERB = re.compile(r'\b(?:داشته|بوده|است|دارد|بود)\s*$')

# تاریخ‌های داخل بند حذف‌شده را نگه می‌داریم
DATE = re.compile(r'(?:فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند)\s*[۰-۹0-9]{2,4}'
                  r'|(?:سال\s*)?[۰-۹0-9]{4}')

SAFE_MIN = 25

# پیش‌نویس‌های نسل قبل که بخش «modern» ندارند و سازندهٔ فعلی آن‌ها را نمی‌سازد؛
# پاک‌سازی‌شان تا بازنویسی با اسکیمای تازه به تعویق افتاده و در آمار «legacy» می‌آید.
def legacy_slugs() -> set[str]:
    table = DATA.parent / 'voice_manual_fixes.json'
    if not table.exists():
        return set()
    try:
        data = json.loads(table.read_text(encoding='utf-8'))
    except (json.JSONDecodeError, OSError):
        return set()
    pending = data.get('legacy_drafts_pending_rewrite') or {}
    return set(pending.get('slugs') or [])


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
    for _ in range(2):
        m = REPORT_VERB.match(out)
        if not m:
            break
        kept_dates += DATE.findall(m.group(0))
        out = out[m.end():]
    m = GEN_LEAD.match(out)
    if m and (BANNED.search(m.group(1)) or OUTLET.search(m.group(1))):
        kept_dates += DATE.findall(m.group(1))
        out = out[m.end():]
    out = SAME_REPORT.sub('', out)
    out = SAYS_REL.sub('که ', out)
    out = SAYS_REPORT.sub('', out)
    out = IN_REPORT.sub('', out)
    out = SAYS_ANY.sub('', out)
    out = MIDDLE.sub('، ', out)
    out = REL_CLAUSE.sub('، ', out)
    out = SAYS_MID.sub('، ', out)
    out = MID_CLAUSE.sub(lambda m: '، ' if m.group(1) == '،' else '؛ ', out)
    out = TITLE_CLAUSE.sub(lambda m: ' و ' if m.group(1).strip() == 'و' else '، ', out)
    # حذف فاعل خبری: «گزارش خبرگزاری مهر آبیک را … معرفی کرده» ⇒ «آبیک … معرفی شده است»
    if BANNED.search(out) or OUTLET.search(out):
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
        lead = sent[:len(sent) - len(sent.lstrip())]
        if sent.strip() and (BANNED.search(sent) or OUTLET.search(sent)):
            new, ok = fix_sentence(sent)
            if ok and new != sent:
                fixed += 1
                parts.append(lead + new)
                continue
            if not (BANNED.search(new) or OUTLET.search(new)):
                fixed += 1
                parts.append(lead + new)
                continue
            left += 1
        parts.append(sent)
    return ''.join(parts), fixed, left


def is_content_path(path: str) -> bool:
    """آیا این شاخه از JSON متنِ عمومی صفحه است (و نه فراداده یا منابع)؟"""
    parts = [re.sub(r'\[\d+\]', '', part) for part in path.split('/')]
    return any(part in BODY or part in META_TEXT or part == 'sa_faq' for part in parts)


def walk(obj, apply: bool, stats: dict, where: str, report: list):
    """پیمایش بازگشتی؛ رشته‌ها در هر عمقی اصلاح و مقدار تازه برگردانده می‌شوند."""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k in ('sources', 'sa_sources'):
                continue
            obj[k] = walk(v, apply, stats, where + '/' + k, report)
        return obj
    if isinstance(obj, list):
        for i, v in enumerate(obj):
            obj[i] = walk(v, apply, stats, f'{where}[{i}]', report)
        return obj
    if isinstance(obj, str) and is_content_path(where):
        new, fixed, left = fix_text(obj)
        stats['fixed'] += fixed
        stats['left'] += left
        if left:
            report.append(f'{where}: {left} جملهٔ نیازمند دست')
        return new if apply else obj
    return obj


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
    legacy = legacy_slugs()
    legacy_hits = 0
    for path in files:
        raw = path.read_text(encoding='utf-8')
        indent = detect_indent(raw)
        data = json.loads(raw)
        before = json.dumps(data, ensure_ascii=False)
        stats = {'fixed': 0, 'left': 0}
        rep: list[str] = []
        walk(data, args.apply, stats, path.stem, rep)
        if path.stem in legacy and (stats['fixed'] or stats['left']):
            legacy_hits += stats['left'] or stats['fixed']
            stats['fixed'] = stats['left'] = 0
            rep = []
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
        print(f'files={len(files)} touched={touched} sentences_fixed={total["fixed"]} left_for_hands={total["left"]}'
              f' legacy_pending={legacy_hits} (legacy files: {len(legacy)})')
        for line in report[:60]:
            print('  ·', line)
        if len(report) > 60:
            print(f'  … {len(report) - 60} more')
    return 0


if __name__ == '__main__':
    sys.exit(main())
