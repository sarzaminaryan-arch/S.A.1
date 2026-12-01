# -*- coding: utf-8 -*-
"""کارگر مرحلهٔ اول: زادگاه را از ویکی‌پدیای فارسی بیرون می‌کشد.

چرا این‌طور:
    - exintro زادگاه ندارد.
    - action=raw فقط یک مقاله در هر درخواست می‌دهد.
    - اینترنت bash بسته است، پس فراخوانی از مدل انجام می‌شود.
    - پس اسکریپت فقط پارس می‌کند و ورودی را از stdin می‌گیرد.

ورودی:  JSON از {"request": "...", "pages": [...], "result": {...}}
خروجی:  TSV  نام<TAB>زادگاه<TAB>تاریخ<TAB>مرگ

اجرا:
    python3 tools/instagram/parse_places.py < dump.json
    python3 tools/instagram/parse_places.py --merge dump.json
"""
import json
import re
import sys

# الگوی مقدار فیلد تا اولین «|» یا انتهای خط.
# مهم: [^|\n] تا تاریخ تولد به‌عنوان زادگاه خوانده نشود.
FIELD = re.compile(r'^\s*\|\s*{name}\s*=\s*([^|\n]*)', re.M)


def field(text, name):
    m = FIELD.search(text.replace('\\n', '\n'))
    return m.group(1).strip() if m else ''


LINK = re.compile(r'\[\[([^\]|]*?)(?:\|([^\]]*?))?\]\]')
REF = re.compile(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>', re.S)
TMPL = re.compile(r'\{\{[^{}]*\}\}')


def clean(val):
    if not val:
        return ''
    val = REF.sub('', val)
    for _ in range(3):                      # الگوهای تودرتو
        val = TMPL.sub('', val)
    val = LINK.sub(lambda m: (m.group(2) or m.group(1)).strip(), val)
    val = val.replace("'''", '').replace("''", '')
    val = re.sub(r'\s+', ' ', val)
    return val.strip(' ,،;.(')


def place(raw_val):
    """[[جویبار (مازندران)|جویبار]]، [[ایران]] → جویبار"""
    out = clean(raw_val)
    if '(' in out:
        out = out.split('(')[0].strip()
    for tail in ('، ایران', ' ایران'):
        if out.endswith(tail):
            out = out[:-len(tail)].strip(' ،,')
    return out


def parse_pages(pages):
    rows = []
    for page in pages:
        title = page.get('title', '')
        content = page.get('content', '')
        if not content:
            rows.append((title, '', '', '?'))
            continue

        birth = place(field(content, 'birth_place'))
        bdate = clean(field(content, 'birth_date'))
        death = place(field(content, 'death_place'))

        if not birth:
            # تکیه‌گاه دوم: «زادهٔ ... در X»
            m = re.search(r'زادهٔ?[^.]{0,80}?در\s+([^\s،.]{2,25})', content)
            if m:
                birth = place(m.group(1))

        note = ''
        if not birth:
            note = 'زادگاه در جعبهٔ اطلاعات نیست'
        rows.append((title, birth, bdate, note or death or ''))
    return rows


def main():
    args = sys.argv[1:]
    if args and args[0] == '--merge':
        data = json.load(open(args[1], encoding='utf-8'))
        rows = parse_pages(data.get('pages', []))
        for r in rows:
            print('\t'.join(r))
        return 0

    data = json.load(sys.stdin)
    rows = parse_pages(data.get('pages', []))
    for r in rows:
        print('\t'.join(r))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
