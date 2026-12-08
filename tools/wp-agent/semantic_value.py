#!/usr/bin/env python3
"""معیار مستقل «Semantic Information Uniqueness & Content Value» — تمپلیت منتخب شهرستان (§۸٫۱).

این معیار **جایگزین** کنترل‌های واژگانی نیست. کنترل تکرار واژه/عبارت/شینگل
(`selected_template_filter.check_duplicates`، `wave_overlap.py`) سر جای خود و بدون تغییر
اجرا می‌شود؛ این ماژول کنار آن‌ها، سه پرسش دیگر را می‌سنجد:

  ۱. آیا جمله‌ها اطلاع مشخص دارند یا فقط «پرکننده»اند؟         (check «ارزش محتوا»)
  ۲. آیا یک مفهوم در چند بخش همان صفحه یا در چند شهرستان تکرار شده است؟  (check «تکرار مفهوم»)
  ۳. آیا بخش‌های اقامت/دسترسی/ایمنی/درمان نیازهای مخاطب را پوشش می‌دهند؟  (check «پوشش نیاز»)

تفکیک «تکرار ضروری» و «غیرضروری» (§۸٫۱): هر شینگلِ مشترک، اگر فقط از واژگان
عمومی/تخصصی/نام مکان/واحد/ساختار دستوری ساخته شده باشد، **ضروری** است؛ در غیر این صورت
**غیرضروری**. `classify_shared_shingle()` این تفکیک را برای گزارش ارائه می‌دهد؛ فقط
شمار «غیرضروری»ها در گزارش می‌آید و گِیت `wave_overlap` تغییری نمی‌کند.

سطح‌ها:
  FAIL  پرکننده‌های بی‌نشانه؛ مفهومِ تکراریِ بین بخش‌های یک صفحه؛ جملهٔ بی‌نشانهٔ تکراری در ≥۳ شهرستان
  NOTE  هم‌مفهومیِ بین شهرستان‌ها با نشانه؛ بخش بیش از نیمه بی‌نشانه؛ توصیهٔ بی‌مشخصه؛ پوشش ناقص نیاز

محدودیت صادقانه: این سنجه‌ها قاعده‌ای و تقریبی‌اند. «ارزش واقعی» یک جمله را فقط بازبین
انسانی و منبع می‌سنجد؛ این ابزار فقط جمله‌های بی‌نشانه و تکراری را پیدا می‌کند. آستانه‌ها با مشاهدهٔ خروجی ۱۶ صفحهٔ w25 تنظیم شده‌اند و هنوز کالیبره نشده‌اند (`docs/live-site/county-selected-template.md` §۸٫۱).
"""
from __future__ import annotations

import re
from collections import defaultdict

# -- آستانه‌ها (تنظیم‌شده با مشاهدهٔ خروجی w25، ۷ دسامبر ۲۰۲۶؛ هنوز کالیبره نشده) --------
MIN_CONTENT_WORDS = 6        # جملهٔ کم‌تر از این، برای سنجهٔ مفهوم بررسی نمی‌شود
IN_PAGE_JACCARD = 0.6        # دو جمله در دو بخش یک صفحه با این شباهت = تکرار مفهوم (FAIL)
CROSS_NOTE_JACCARD = 0.6     # هم‌مفهومی بین شهرستان‌ها (NOTE)
CROSS_FAIL_JACCARD = 0.7     # هم‌مفهومی بی‌نشانه بین ≥۳ شهرستان (FAIL)
CROSS_FAIL_COUNTIES = 3
UNANCHORED_SECTION_RATIO = 0.5

# -- واژگان ----------------------------------------------------------------------------
STOP = set("""
و در از به که با را این آن است بود بوده می شود شده شد شدند برای همین یک های ها هم تا بر نیز یا
اما اگر هر بین میان روی کنار پس چون او وی آنها ما شما من هستند هست باشد باشند داشته دارد دارند
دارای خود نیست کرد کند کنند شوند گرفته گیرد همه بسیار زیر بالا پایین سوی اش ای ی ترین تر
همچنین چنین نیز البته حدود تقریباً حتی فقط هنوز بیش کم ها ی
""".split())

# واژگان «ضروری» تکرار: عمومی، تخصصی، نام مکان/استان، واحد، آماری، تیترهای قالب
NECESSARY = set("""
استان شهرستان شهر شهرها روستا روستاها مرکز کیلومتر هزار نفر درصد میلیارد تومان هکتار متر ریشتر
سرشماری بخش دهستان گردشگران مسافران ساکنان مردم کشاورزی جاده راه محور فارسی ترکی گویش
سال ماه فصل بهار تابستان پاییز زمستان جمعیت مساحت ارتفاع دشت کوه کوهستان رود رودخانه
۱۳۹۵ ۱۴۰۵ آذربایجان خراسان گیلان مازندران فارس کرمان یزد اصفهان خوزستان کردستان لرستان
گلستان سیستان بلوچستان هرمزگان بوشهر کهگیلویه ایلام همدان زنجان قزوین قم البرز تهران سمنان
کرمانشاه چهارمحال مرکزی قم اردبیل گیلان
""".split())

# واحد/عدد به‌صورت «واژهٔ کامل» (نه زیررشته): «تنوری» و «مترو» واحد نیستند
UNIT_WORDS = {'تن', 'نفر', 'سال', 'ماه', 'ساعت', 'دقیقه', 'کیلومتر', 'هکتار', 'درصد', 'متر', 'تومان',
              'میلیون', 'میلیارد', 'ریشتر', 'کیلومتری', 'متری', 'ساعته', 'سالگی', 'ماهه', 'هزار'}
UNIT_PREFIX = ('کیلومتر', 'هکتار', 'درصد', 'میلیون', 'میلیارد', 'تومان', 'ریشتر', 'دقیقه')
NUM_TOKEN = re.compile(r'[0-9۰-۹٫٪%.,/]+')
LINK_RE = re.compile(r'<a\b', re.I)

# پرکننده‌های بی‌ارزش (§۸ تمپلیت منتخب + الگوهای رایج‌تر همین نوع)
FILLER_RE = re.compile(
    r'ظرفیت(?:\u200c|\s)?های فراوان|لذت ببرند|اهمیت زیادی|پتانسیل قابل توجه|زیبایی(?:\u200c|\s)?های طبیعی'
    r'|از نظر گردشگری دارای|امکانات رفاهی در این شهرستان اهمیت|از جاذبه‌های بی‌شمار|منطقه‌ای پرجاذبه'
    r'|همواره یکی از مقاصد|جایگاه ویژه‌ای دارد|قابل توجه است|سرزمینی پرجاذبه'
)

# توصیه/هشدار: جمله‌ای که مخاطب را به کاری فرا می‌خواند
RECO_RE = re.compile(r'بروید|بپرسید|همراه داشته باشید|موکول کنید|توصیه می|حرکت کنید|بهتر است|بگیرید|ببینید|بخرید|بمانید|پیش از|صبح زود|کنید\b|کنند\b')

# پوشش نیازهای مخاطب در بخش stay (§۳٫۶) و درمان در stay یا modern (§۵)
COVERAGE_STAY = {
    'دسترسی': re.compile(r'جاده|راه|مسیر|دسترسی|محور'),
    'اقامت': re.compile(r'اقامت|هتل|مهمان.?پذیر|اقامتگاه|بوم.?گردی'),
    'ایمنی': re.compile(r'خطر|ایمن|هشدار|سیل|برف|لغزنده|گرما|گرمای|یخ'),
    'سوخت': re.compile(r'سوخت|پمپ|بنزین'),
    'خانواده': re.compile(r'خانواده|کودک|سالمند|خانوادگی|سالخورده'),
}
COVERAGE_HEALTH = re.compile(r'بیمارستان|درمان|اورژانس|داروخانه|درمانگاه|۱۱۵')


def _norm(text: str) -> str:
    t = re.sub(r'<[^>]+>', ' ', text).replace('\u200c', ' ')
    t = re.sub(r'[«»"\'()\[\]،؛:.!?؟…—–\-]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip().lower()


def content_words(text: str) -> set[str]:
    """واژه‌های محتوایی: بدون واژهٔ ایست و بدون واژگان ضروری تکرار."""
    return {w for w in _norm(text).split() if len(w) >= 2 and w not in STOP and w not in NECESSARY}


def has_anchor(sentence_html: str) -> bool:
    """نشانهٔ مشخص: عدد/واحد (به‌صورت واژهٔ کامل)، یا پیوند درونی/بیرونی در جمله."""
    if LINK_RE.search(sentence_html):
        return True
    for tok in _norm(sentence_html).split():
        if tok in UNIT_WORDS or tok.startswith(UNIT_PREFIX) or NUM_TOKEN.fullmatch(tok):
            return True
    return False


def classify_shared_shingle(shingle: str) -> str:
    """«ضروری» اگر همهٔ واژه‌های شینگل ایست یا ضروری باشند؛ وگرنه «غیرضروری»."""
    words = _norm(shingle).split()
    return 'ضروری' if words and all(w in STOP or w in NECESSARY for w in words) else 'غیرضروری'


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def split_sentences(paragraph_html: str) -> list[str]:
    plain = re.sub(r'<[^>]+>', lambda m: m.group(0) if m.group(0).lower().startswith('<a') else '', paragraph_html)
    return [s.strip() for s in re.split(r'(?<=[.!؟?])\s+', plain) if len(_norm(s).split()) >= MIN_CONTENT_WORDS]


# -- ورودی: هر صفحه به صورت فهرست (بخش، ¶، جمله‌ها) --------------------------------------
def page_units(sections: list[tuple[str, list[str]]]) -> list[tuple[str, int, str]]:
    """sections: [(section_id, [paragraph_html, ...]), ...] → [(section, ¶n, sentence_html)]."""
    out = []
    for sid, paras in sections:
        for n, p in enumerate(paras, 1):
            for s in split_sentences(p):
                out.append((sid, n, s))
    return out


def cross_index(pages: dict[str, list[tuple[str, int, str]]]) -> dict:
    """ایندکس معکوس واژه ← (شهرستان، شماره جمله). برای سنجهٔ بین شهرستان‌ها."""
    inv: dict[str, set[tuple[str, int]]] = defaultdict(set)
    sets: dict[tuple[str, int], set[str]] = {}
    for slug, units in pages.items():
        for i, (_sid, _n, s) in enumerate(units):
            cw = content_words(s)
            if len(cw) < MIN_CONTENT_WORDS:
                continue
            sets[(slug, i)] = cw
            for w in cw:
                inv[w].add((slug, i))
    return {'inv': inv, 'sets': sets}


def evaluate(slug: str, units: list[tuple[str, int, str]], index: dict | None = None,
             stay_units: list[str] | None = None, health_units: list[str] | None = None) -> list[tuple]:
    """فهرستی از (سطح، بررسی، محل، شرح، تکهٔ جمله). همهٔ بررسی‌ها مستقل از شینگل‌اند."""
    out: list[tuple] = []

    # ۱) پرکننده‌های بی‌نشانه
    for sid, n, s in units:
        if FILLER_RE.search(_norm(s)) and not has_anchor(s):
            out.append(('FAIL', 'ارزش محتوا', f'بخش {sid} ¶{n}',
                        'جملهٔ عمومی و بی‌نشانه — اطلاع مشخص یا توصیهٔ مشخص به آن اضافه کن', s))

    # ۲) نسبت بی‌نشانه در هر بخش
    by_sec: dict[str, list[str]] = defaultdict(list)
    for sid, _n, s in units:
        by_sec[sid].append(s)
    for sid, sents in by_sec.items():
        if not sents:
            continue
        ratio = sum(1 for s in sents if not has_anchor(s)) / len(sents)
        if ratio > UNANCHORED_SECTION_RATIO and len(sents) >= 4:
            out.append(('NOTE', 'ارزش محتوا', f'بخش {sid}',
                        f'{round(ratio * 100)}٪ جمله‌ها بی‌نشانه‌اند (عدد، واحد یا پیوند ندارند)', ''))

    # ۳) توصیهٔ بی‌مشخصه
    for sid, n, s in units:
        if RECO_RE.search(_norm(s)) and not has_anchor(s) and not re.search(r'صبح|عصر|شب|ساعت|گچ|مسیر|بازار|روستا|حسنلو|آبشار|سد|پل|بیمارستان', _norm(s)):
            out.append(('NOTE', 'ارزش محتوا', f'بخش {sid} ¶{n}',
                        'توصیه بدون جای، زمان یا شرط مشخص — به ویژگی همین شهرستان گره بزن', s))

    # ۴) تکرار مفهوم در بخش‌های مختلف همان صفحه
    cw = [(sid, n, s, content_words(s)) for sid, n, s in units]
    cw = [x for x in cw if len(x[3]) >= MIN_CONTENT_WORDS]
    reported: set[tuple[int, int]] = set()
    for i in range(len(cw)):
        for j in range(i + 1, len(cw)):
            a, b = cw[i], cw[j]
            if a[0] == b[0]:
                continue
            if _jaccard(a[3], b[3]) >= IN_PAGE_JACCARD and (i, j) not in reported:
                reported.add((i, j))
                out.append(('FAIL', 'تکرار مفهوم', f'بخش {b[0]} ¶{b[1]}',
                            f'همان مفهوم در بخش {a[0]} ¶{a[1]} آمده با واژگان دیگر — یک‌بار بگو', b[2]))

    # ۵) هم‌مفهومی بین شهرستان‌ها
    if index:
        for i, (sid, n, s) in enumerate(units):
            key = (slug, i)
            if key not in index['sets']:
                continue
            mine = index['sets'][key]
            cands: dict[str, float] = defaultdict(float)
            seen: set[tuple[str, int]] = set()
            for w in mine:
                for other in index['inv'].get(w, ()):
                    if other[0] == slug or other in seen:
                        continue
                    seen.add(other)
                    sim = _jaccard(mine, index['sets'][other])
                    if sim >= CROSS_NOTE_JACCARD:
                        cands[other[0]] = max(cands[other[0]], sim)
            if not cands:
                continue
            anchored = has_anchor(s)
            n_other = len(cands)
            if not anchored and n_other >= CROSS_FAIL_COUNTIES and max(cands.values()) >= CROSS_FAIL_JACCARD:
                out.append(('FAIL', 'تکرار مفهوم', f'بخش {sid} ¶{n}',
                            f'همین مفهوم بی‌نشانه در {n_other} شهرستان دیگر آمده — اطلاع اختصاصی این شهرستان را جای آن بگذار', s))
            else:
                out.append(('NOTE', 'تکرار مفهوم', f'بخش {sid} ¶{n}',
                            f'هم‌مفهوم با {n_other} شهرستان دیگر (شباهت تا {round(max(cands.values()) * 100)}٪) — اگر واقعیت مشترک است مجاز است؛ اگر قالبی است بازنویسی کن', s))

    # ۶) پوشش نیازهای مخاطب
    if stay_units is not None:
        blob = ' '.join(stay_units)
        missing = [k for k, rx in COVERAGE_STAY.items() if not rx.search(blob)]
        if missing:
            out.append(('NOTE', 'پوشش نیاز', 'بخش stay',
                        'نیاز بدون پوشش: ' + '، '.join(missing) + ' (دسترسی، اقامت، ایمنی، سوخت، خانواده)', ''))
    if health_units is not None:
        if not COVERAGE_HEALTH.search(' '.join(health_units)):
            out.append(('NOTE', 'پوشش نیاز', 'stay/modern',
                        'درمان: بیمارستان، اورژانس (۱۱۵) یا نزدیک‌ترین مرکز درمانی ذکر نشده است', ''))
    return out
