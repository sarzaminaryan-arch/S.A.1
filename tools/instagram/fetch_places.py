# -*- coding: utf-8 -*-
"""استخراج زادگاه از ویکی‌پدیای فارسی با API خام.

هر مدخل را از action=raw می‌گیرد و فیلد birth_place را بیرون می‌کشد.
ساخته شده چون exintro زادگاه را ندارد و raw فقط یک مقاله می‌دهد.

اجرا:
    python3 tools/instagram/fetch_places.py
خروجی: tools/instagram/_places.json  (کش موقت، gitignore شده)
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '_places.json')

UA = 'sarzaminaryan-databank/1.0 (educational; contact: sarzaminaryan.ir)'


def raw(title):
    url = ('https://fa.wikipedia.org/w/index.php?title='
           + urllib.parse.quote(title.replace(' ', '_'))
           + '&action=raw')
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode('utf-8', 'replace')


LINK = re.compile(r'\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]')


def clean(val):
    """از مقدار ویکی به متن ساده."""
    if not val:
        return ''
    val = val.split('<ref')[0]
    val = re.sub(r'\{\{[^{}]*\}\}', '', val)
    # پیوند: [[مقصد|نمایش]] → نمایش
    def repl(m):
        return (m.group(2) or m.group(1)).strip()
    val = LINK.sub(repl, val)
    val = val.replace("'''", '').replace("''", '')
    val = re.sub(r'\s+', ' ', val).strip(' ,،;')
    return val


def field(text, name):
    """مقدار یک پارامتر از جعبهٔ اطلاعات یا نخستین خط."""
    m = re.search(r'\|\s*' + name + r'\s*=(.*?)(?=\n\s*\||\n\}\})', text, re.S)
    return clean(m.group(1)) if m else ''


def parse(title):
    try:
        text = raw(title)
    except Exception as e:                       # noqa: BLE001
        return {'title': title, 'error': str(e)}

    out = {'title': title}
    # جعبهٔ اطلاعات: sportsperson / person / football biography
    out['birth_place'] = field(text, 'birth_place') or field(text, 'زادگاه')
    out['birth_date'] = field(text, 'birth_date') or field(text, 'زادروز')
    out['death_place'] = field(text, 'death_place')
    # شهر در پیوند ممکن است به شکل «جویبار (مازندران)» باشد
    if '(' in out['birth_place']:
        out['birth_place'] = out['birth_place'].split('(')[0].strip()
    # حذف «ایران» از انتها برای یکدست‌سازی
    for tail in ('، ایران', ' ایران', ', Iran'):
        if out['birth_place'].endswith(tail):
            out['birth_place'] = out['birth_place'][:-len(tail)].strip(' ،,')

    # اگر جعبه نداشت، از جملهٔ اول
    if not out['birth_place']:
        m = re.search(r'زادهٔ?\s*[^()]{0,40}\(\s*(?:در\s*)?([^\s()]{2,30})', text)
        out['birth_place'] = clean(m.group(1)) if m else ''
    return out


def main(names):
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding='utf-8') as fh:
            cache = json.load(fh)

    todo = [n for n in names if n not in cache]
    print(f'{len(names)} نام · {len(todo)} تازه · {len(names) - len(todo)} از کش')
    for i, name in enumerate(todo, 1):
        cache[name] = parse(name)
        p = cache[name].get('birth_place', '')
        print(f'  [{i}/{len(todo)}] {name} → {p or "؟"}')
        time.sleep(0.12)

    with open(CACHE, 'w', encoding='utf-8') as fh:
        json.dump(cache, fh, ensure_ascii=False, indent=1)
    return cache


if __name__ == '__main__':
    names = sys.argv[1:]
    if not names:
        print('نام بده: python3 fetch_places.py "علی دایی" "علی کریمی"')
        sys.exit(1)
    main(names)
