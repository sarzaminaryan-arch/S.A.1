#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ai_patterns.py — خانوادهٔ «AI» برای لینت فارسی: ۲۶ نشانهٔ «نوشتار هوش مصنوعی»
برگرفته از فهرست «Signs of AI writing» ویکی‌پدیا (blader/humanizer, MIT) و
ترجمه‌نشده‌های مکانیکی رایج در فارسی ماشینی.

هدف: شناسایی و حذف نشانه‌ها از متن پیش از انتشار — نه پنهان‌سازی آن‌ها.
هیچ‌کدام از این قواعد «دور زدن گوگل» نیست؛ گوگل به ارزش محتوا نگاه می‌کند.

خروجی: فهرست Finding(code, severity, line, message, excerpt) با کدهای AI-01..AI-26.
یافته‌ها «هشدار»اند؛ انتشار فقط با تأیید مالک انجام می‌شود.

استفادهٔ مستقل:
  python3 ai_patterns.py FILE.md            گزارش متنی
  python3 ai_patterns.py --json FILE.md     خروجی JSON
یا از داخل content_lint.py (اگر در همان پوشه باشد، خودکار بارگذاری می‌شود).
"""
import json
import os
import re
import sys
from collections import Counter

PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'

def _fa_num(n: int) -> str:
    return str(n).translate({ord(c): PERSIAN_DIGITS[i] for i, c in enumerate('0123456789')})

# هر قاعده: (code, severity, ساخت regex فارسی/انگلیسی, پیام, آستانهٔ شمارشی یا ۱)
# آستانهٔ ۱ = هر بار حضور هشدار می‌دهد؛ آستانهٔ >۱ یعنی «بیش از این تعداد» هشدار می‌دهد.
RULES = [
    # — افتتاحیه‌ها و اتکا به لحن چت‌باتی
    ('AI-01', 'warn', r'(در دنیای امروز|امروزه،|در عصر حاضر|در دنیای پیچیدهٔ|در این عصر)', 'افتتاحیهٔ کلیشه‌ای «در دنیای امروز…» — با یک واقعیت مشخص شروع کن', 1),
    ('AI-02', 'warn', r'(لازم به ذکر است|قابل ذکر است|شایان ذکر است|ذکر این نکته ضروری است|گفتن ندارد)', '«لازم به ذکر است» — جمله را مستقیم و بدون این مقدمه بنویس', 1),
    ('AI-03', 'warn', r'(از اهمیت[\s\u200c]*(ویژه|بسزایی|بالایی|زیادی)[\s\u200c]*(ای)?[\s\u200c]*برخوردار|اهمیت بسزایی)', '«از اهمیت ویژه‌ای برخوردار است» — به‌جای صفت انتزاعی، دلیل اهمیت را بگو', 1),
    ('AI-04', 'warn', r'(بی‌تردید|بدون شک|بدون تردید|شکی نیست که|تردیدی نیست که)', 'ادعای مطلق «بی‌تردید» — با منبع یا مثال پشتیبانی کن یا حذفش کن', 2),
    ('AI-05', 'warn', r'(در نهایت|در پایان|جمع‌بندی کنیم|به‌طور خلاصه می‌توان گفت)', 'مؤخرهٔ خلاصه‌ساز «در نهایت…» — نتیجه را مستقیم و عملی بنویس', 1),
    ('AI-06', 'warn', r'(به\s?طور کلی|به‌طور کلی)', '«به‌طور کلی» پرکنندهٔ اول جمله است — حذفش کن', 2),
    # — پُرکاربردهای ترجمه‌ای و اداری
    ('AI-07', 'warn', r'(به منظور)', '«به منظور» — ساد‌ه‌تر بنویس: «برای»', 1),
    ('AI-08', 'warn', r'(مورد (استفاده|توجه|بررسی|بازدید|بحث) قرار (می‌گیرد|گرفت|می‌گیرند))', '«مورد … قرار گرفتن» مجهول اداری — مفعول و فاعل را صریح کن', 1),
    ('AI-09', 'warn', r'(صورت می‌گیرد|صورت پذیرفته|انجام پذیر)', '«صورت می‌گیرد» پرکنندهٔ اداری — فعل مناسب جا بزن (می‌شود/انجام می‌شود با دلیل)', 2),
    ('AI-10', 'warn', r'(در راستای|در خصوص)', '«در راستای/در خصوص» اداری — «برای/دربارهٔ» کافی است', 2),
    # — اغراق و صفت‌تورم
    ('AI-11', 'warn', r'(بی‌نظیر|شگفت‌انگیز|خیره‌کننده|فوق‌العاده زیبا|پنج ستاره|افسانه‌ای|محشر|جادویی)', 'صفت متورم («بی‌نظیر/شگفت‌انگیز») — به‌جای آن مشخصهٔ واقعی بنویس', 2),
    ('AI-12', 'warn', r'(منحصربه‌فرد|فراموش‌نشدنی|یک عمر)', '«تجربه‌ای فراموش‌نشدنی/منحصربه‌فرد» — کلیشهٔ تبلیغاتی؛ حذفش کن', 1),
    ('AI-13', 'warn', r'(دنیایی (از|پر)|دنیای (جدید|عجیب|زیبا))', '«دنیایی از …» — استعارهٔ تکراری ماشینی', 1),
    ('AI-14', 'warn', r'(غرق در|غوطه‌ور در|با آغوش باز)', '«غرق در …» — حس‌بازی ماشینی؛ محسوس و واقعی بنویس', 1),
    # — اتصال‌های تکراری (آمار شمارشی)
    ('AI-15', 'warn', r'(?<![\w])همچنین(?![\w])', '«همچنین» پُربسامد — بیش از ۳ بار در مقاله هشدار است؛ با و/که جایگزین کن یا حذفش کن', 3),
    ('AI-16', 'warn', r'علاوه بر این', '«علاوه بر این» پُربسامد — بیش از ۲ بار نشانهٔ اتصال ماشینی است', 2),
    ('AI-17', 'warn', r'(?<![\w])در واقع(?![\w])', '«در واقع» پُربسامد — بیش از ۲ بار هشدار؛ معمولاً حذفش کن', 2),
    ('AI-18', 'warn', r'(?<![\w])با این حال(?![\w])', '«با این حال» پُربسامد — بیش از ۲ بار نشانهٔ نثر مقطّع ماشینی است', 2),
    ('AI-19', 'warn', r'(?<![\w])علاوه بر آنچه|فراتر از آن|ورای آن', '«فراتر از آن» — اتصال تبلیغاتی؛ مستقیم برو سر اصل مطلب', 1),
    # — کمی‌سازی نادقیق و اطمینان‌سازی دروغین
    ('AI-20', 'warn', r'(بیش از پیش|هرگز در طول تاریخ)', '«بیش از پیش/هرگز در تاریخ» — بزرگ‌نمایی بی‌منبع؛ منبع یا حذف', 1),
    ('AI-21', 'warn', r'(می‌تواند|می‌توانند)', '«می‌تواند» محتاط‌ساز — بیش از ۴ بار نشانهٔ نثر هژمونیک ماشینی؛ دست‌کم نیمی را به فعل قطعی تغییر بده', 4),
    ('AI-22', 'warn', r'(به‌طور (مستقیم|خاص|ویژه)|به‌صورتی (مستقیم|کامل|فعال))', 'قیود توکّن‌خوردهٔ «به‌طور …» — اغلب حذفش کن بدون آنکه معنی عوض شود', 2),
    ('AI-23', 'warn', r'(گامی (مهم|اساسی|بلند) در (راستای|جهت)|سرآغاز تحولی|آغازی تازه)', '«گامی مهم در راستای…» — جملات انگیزشی توخالی؛ مستند و مشخص بنویس', 1),
    # — نشانه‌های فنی/املایی خروجی خام مدل
    ('AI-24', 'warn', r'\s—\s|—\s|\s—', 'خط تیرهٔ بلند « — » بیش از ۵ بار؛ فارسی لهجه‌دار را با ویرگول/پرانتز ساختاری کن', 5),
    ('AI-25', 'warn', r'[“”‘’]', 'کوتیشن انگلیسی/خمیده؛ در متن فارسی از «گیومه» استفاده کن', 1),
    ('AI-26', 'warn', r'(؟![\s\S])', 'عبارت‌های «همهٔ کسانی که…» / «هر آنچه باید بدانید» — تیتر-کلیک ماشینی (اگر تکرار شد هشدار)', 99),
]


def _compile_rules():
    out = []
    for code, sev, pat, msg, threshold in RULES:
        out.append((code, sev, re.compile(pat), msg, threshold))
    return out

_COMPILED = _compile_rules()

# AI-26 را جداگانه به‌صورت شمارشی روی کل متن اعمال می‌کنیم (آستانه ۱ ولی پیام هشدار)
_CLICKBAIT = re.compile(r'(هر آنچه (باید|لازم است) بدانید|همه[ٔ\u200c ]چیزی که باید)')


def scan_lines(lines, front_end=None):
    """خطوط را بررسی کن؛ خروجی: فهرست دیکته‌های یافته."""
    findings = []
    body_start = 0
    if front_end is not None:
        body_start = front_end
    for idx, raw in enumerate(lines):
        if raw.lstrip().startswith('```'):
            continue
        line = raw.rstrip('\n')
        if not line.strip():
            continue
        for code, sev, pat, msg, threshold in _COMPILED:
            if threshold >= 99:
                continue
            if code == 'AI-26':
                continue
            if code == 'AI-24' and re.match(r'^\s*[-*]\s', line):
                # خط تیره در فهرست‌های تعریفی «**اصطلاح** — توضیح» الگوی نگارشی عمدی سایت است؛ نشانهٔ AI محسوب نمی‌شود
                continue
            hits = pat.findall(line)
            if hits:
                findings.append({
                    'code': code,
                    'severity': sev,
                    'line': idx + 1,
                    'message': msg,
                    'count': len(hits) if isinstance(hits[0], str) else len(hits),
                    'excerpt': line.strip()[:120],
                })
    # قاعدهٔ کلیشی تیترکلیک — روی کل متن
    full = '\n'.join(lines)
    for m in _CLICKBAIT.finditer(full):
        ln = full[:m.start()].count('\n') + 1
        findings.append({'code': 'AI-26', 'severity': 'warn', 'line': ln,
                         'message': 'تیتر/عبارت «هر آنچه باید بدانید» — تیترکلیک ماشینی؛ مشخص‌تر بنویس',
                         'count': 1, 'excerpt': m.group(0)})
    return findings


def apply_thresholds(findings):
    """قواعد شمارشی: فقط وقتی مجموعِ رخدادها از آستانه بگذرد یافتهٔ نهایی می‌شوند."""
    totals = Counter()
    thresholds = {c: t for c, _, _, _, t in _COMPILED}
    for f in findings:
        totals[f['code']] += int(f.get('count', 1))
    agg, rest = {}, []
    for f in findings:
        t = thresholds.get(f['code'], 1)
        if t <= 1:
            rest.append(f)
        elif totals[f['code']] > t:
            agg.setdefault(f['code'], []).append(f)
    for code, items in agg.items():
        t = thresholds[code]
        first = items[0]
        rest.append({
            'code': code,
            'severity': first['severity'],
            'line': first['line'],
            'message': f'{first["message"]} (مجموع این متن {_fa_num(totals[code])} بار به‌کار رفته؛ آستانه {_fa_num(t)})',
            'count': totals[code],
            'excerpt': first['excerpt'],
        })
    rest.sort(key=lambda f: (f['line'], f['code']))
    return rest


def scan_file(path):
    lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
    # end of YAML frontmatter (if any)
    front_end = None
    if lines and lines[0].strip() == '---':
        for i in range(1, len(lines)):
            if lines[i].strip() == '---':
                front_end = i + 1
                break
    raw = scan_lines(lines, front_end)
    return apply_thresholds(raw)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = '--json' in argv
    files = [a for a in argv if a != '--json']
    if not files:
        print('usage: ai_patterns.py [--json] FILE.md …', file=sys.stderr)
        return 2
    bad = False
    out_all = {}
    for f in files:
        findings = scan_file(f)
        out_all[f] = findings
        bad = bad or any(x['severity'] == 'warn' for x in findings)
        if not as_json:
            print(f'— {f}: {_fa_num(len(findings))} هشدار AI')
            for x in findings:
                loc = f'خط {_fa_num(x["line"])}' if x['line'] else 'کل فایل'
                print(f'  [{x["code"]}] {loc}: {x["message"]}')
    if as_json:
        print(json.dumps(out_all, ensure_ascii=False, indent=2))
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
