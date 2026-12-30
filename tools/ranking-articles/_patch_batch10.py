# -*- coding: utf-8 -*-
"""پچ بچ دهم: کپی build_batch09.py -> build_batch10.py با داده‌های ۰۹۱..۱۰۰.
rep() با assert روی تعداد رخداد؛ splice() بین دو انکر یکتا. فایل خروجی فقط
پس از موفقیت همهٔ ویرایش‌ها نوشته می‌شود."""
import io, os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_batch10.py')
T = io.open(SRC, encoding='utf-8').read()

def rep(old, new, cnt=1):
    global T
    c = T.count(old)
    assert c == cnt, f'REP count={c} != {cnt}: {old[:70]!r}'
    T = T.replace(old, new)

def splice(start, end, new_block):
    global T
    assert T.count(start) == 1, f'SPLICE start != 1: {start[:60]!r}'
    assert T.count(end) == 1, f'SPLICE end != 1: {end[:60]!r}'
    i = T.index(start)
    j = T.index(end)
    assert i < j
    T = T[:i] + new_block + T[j:]

# ---------------- مسیرها و نام‌ها ----------------
rep('"deliverables/rnk-batch09"', '"deliverables/rnk-batch10"')
rep('"assets-batch09"', '"assets-batch10"')
rep('batch09_prose', 'batch10_prose', cnt=5)
rep('(batch09 gate: 12)', '(batch10 gate: 12)')
rep('batch_defs = [("RNK-Batch09-081-to-090.zip", [f"RNK-{i:03d}" for i in range(81, 91)])]',
    'batch_defs = [("RNK-Batch10-091-to-100.zip", [f"RNK-{i:03d}" for i in range(91, 101)])]')
rep('# CSV تجمیعی v10 (از v9 بچ ۸ + به‌روزرسانی ردیف‌های بچ ۹)',
    '# CSV تجمیعی v11 (از v10 بچ ۹ + به‌روزرسانی ردیف‌های بچ ۱۰)')
rep('"deliverables/rnk-batch08/RNK-100-SEO-Schema-Clean-v9-Batch8.csv"',
    '"deliverables/rnk-batch09/RNK-100-SEO-Schema-Clean-v10-Batch9.csv"')
rep('r["batch"] = "Batch-09"', 'r["batch"] = "Batch-10"')
rep('"RNK-100-SEO-Schema-Clean-v10-Batch9.csv"', '"RNK-100-SEO-Schema-Clean-v11-Batch10.csv"')

# ---------------- بخش داده ----------------
DATA_NEW = '''# ----------------------------- خواندن دادهٔ منبع -----------------------------
import csv as _csv


def _read_csv(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return list(_csv.DictReader(f))


# دادهٔ استانی سرزمین آریان: مؤلفه‌های مقایسه‌های ۰۹۸/۰۹۹
PROV31 = _read_csv("content-catalog/new-goals/province-data.csv")
PROV = {r["name_fa"]: r for r in PROV31}
SLUG2FA = {r["slug"]: r["name_fa"] for r in PROV31}

# باشگاه‌های فوتبال (۰۹۱/۰۹۲)_frame
CLUBS = _read_csv("content-catalog/new-goals/football-clubs.csv")
# رکوردهای ورزشی شهرستان‌ها (۰۹۱/۰۹۳)
CSPORTS = _read_csv("content-catalog/sports/county-sports.csv")


def _sis_rows(rel):
    d = json.load(io.open(os.path.join(ROOT, rel), encoding="utf-8"))
    if isinstance(d, list):
        return d
    for k in ("rows", "data", "items", "results"):
        if isinstance(d.get(k), list):
            return d[k]
    raise ValueError("SIS rows not found in " + rel)


SIS_C = _sis_rows("irangeo/data/out/sis_county.json")
SIS_P = _sis_rows("irangeo/data/out/sis_province.json")


def _sc(r):
    return float(r.get("score", r.get("value", r.get("raw_value"))))


# چهره‌های فوتبال به تفکیک شهرستان زادگاه (۰۹۴): جمع ۳۱ فایل استانی بر پایهٔ county_slug
_sports_dir = os.path.join(ROOT, "content-catalog/sports/provinces")
STARS_BY_SLUG = {}
for _fn in sorted(os.listdir(_sports_dir)):
    if _fn.endswith("football-born.csv"):
        for _r in _read_csv(os.path.join("content-catalog/sports/provinces", _fn)):
            STARS_BY_SLUG[_r["county_slug"]] = STARS_BY_SLUG.get(_r["county_slug"], 0) + 1
COUNTY_SLUG2FA = {}
for _r in CSPORTS:
    COUNTY_SLUG2FA.setdefault(_r["county_slug"], _r["county_fa"])


def _info_entries(rel):
    """ورودی‌های اینفوگرافیک تحویل‌شده بر پایهٔ id."""
    d = json.load(io.open(os.path.join(ROOT, rel), encoding="utf-8"))
    out = {}

    def walk(o):
        if isinstance(o, dict):
            rid = o.get("id")
            if rid:
                out[rid] = o
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(d)
    return out


INFOS = {}
for _bf in ("batch4", "batch5", "batch6"):
    INFOS.update(_info_entries(f"tools/infographics/{_bf}-data.json"))

assert len(PROV31) == 31 and len(SIS_C) == 429 and len(SIS_P) == 31
assert len(CLUBS) == 123 and len(CSPORTS) == 647
assert max(SIS_C, key=_sc)["name_fa"] == "کنگان" and min(SIS_C, key=_sc)["name_fa"] == "کوهرنگ"
for _rid in [f"RNK-{i:03d}" for i in range(91, 101)]:
    assert _rid in INFOS, _rid
_clubs_tehran = sum(1 for r in CLUBS if r["province_slug"] == "tehran")
_csp_tehran = sum(1 for r in CSPORTS if r["province_slug"] == "tehran")
assert _clubs_tehran + _csp_tehran == 62, (_clubs_tehran, _csp_tehran)


'''
splice('# ----------------------------- خواندن دادهٔ منبع -----------------------------',
       '# ----------------------------- قالب‌بندی فارسی -----------------------------',
       DATA_NEW)

# ---------------- جداول ----------------
TABLES_NEW = '''def build_tables():
    T = {}

    def _rt(it):
        return ("=" + fa_int(it["rank"])) if it.get("tied") else fa_int(it["rank"])

    def _rows(aid, fmt, sub=False):
        out = []
        for it in INFOS[aid]["items"]:
            cells = [esc(it["name"])]
            if sub:
                cells.append(esc(it.get("sub", "—")))
            cells.append(fmt(it["value"]))
            out.append(trow(_rt(it), *cells))
        return out

    # RNK-091 ده استان ورزشی نخست: باشگاه فوتبال + رکورد شهرستانی
    T["sports_prov10"] = ("جدول ۱۰ استان ورزشی نخست ایران بر پایهٔ مجموع باشگاه‌های فوتبال و رکوردهای تأییدشدهٔ ورزشی شهرستان‌ها (مجموع ۷۷۰ رکورد)",
                          ["رتبه", "استان", "رکورد تأییدشده"],
                          _rows("RNK-091", lambda v: fa_int(int(v)) + " رکورد"))
    # RNK-092 ده استان فوتبال‌خیز باشگاهی
    T["clubs10"] = ("جدول ۱۰ استان دارای بیشترین باشگاه فوتبال ثبت‌شده و تاریخی (۱۲۳ باشگاه، فصل ۱۴۰۵–۰۶)",
                   ["رتبه", "استان", "باشگاه فوتبال"],
                   _rows("RNK-092", lambda v: fa_int(int(v)) + " باشگاه"))
    # RNK-093 ده شهرستان ورزشی نخست
    T["county_records10"] = ("جدول ۱۰ شهرستان ورزشی نخست ایران بر پایهٔ رکوردهای تأییدشدهٔ ورزشی ثبت‌شده (۶۴۷ رکورد)",
                             ["رتبه", "شهرستان", "استان", "رکورد ورزشی تأییدشده"],
                             _rows("RNK-093", lambda v: fa_int(int(v)) + " رکورد", sub=True))
    # RNK-094 ده شهرستان فوتبال‌خیز (چهره‌های ثبت‌شده)
    T["football_stars10"] = ("جدول ۱۰ شهرستان فوتبال‌خیز ایران بر پایهٔ چهره‌های ملی و تاریخی فوتبال ثبت‌شده به تفکیک شهرستان زادگاه",
                             ["رتبه", "شهرستان", "استان", "چهرهٔ فوتبال"],
                             _rows("RNK-094", lambda v: fa_int(int(v)) + " چهره", sub=True))
    # RNK-095 ده شهرستان نخست شاخص ترکیبی
    T["sis_county_top10"] = ("جدول ۱۰ شهرستان برتر ایران در شاخص ترکیبی سرزمین آریان (امتیاز از ۱۰۰، از میان ۴۲۹ شهرستان)",
                             ["رتبه", "شهرستان", "استان", "امتیاز شاخص ترکیبی"],
                             _rows("RNK-095", lambda v: F(v), sub=True))
    # RNK-096 ده شهرستان پایانی شاخص ترکیبی
    T["sis_county_bottom10"] = ("جدول ۱۰ شهرستان پایانی ایران در شاخص ترکیبی سرزمین آریان (امتیاز از ۱۰۰، از میان ۴۲۹ شهرستان)",
                                ["رتبه در جدول ۴۲۹ شهرستان", "شهرستان", "استان", "امتیاز شاخص ترکیبی"],
                                _rows("RNK-096", lambda v: F(v), sub=True))
    # RNK-097 پنج استان نخست و پنج استان پایانی شاخص ترکیبی
    rows = [trow(fa_int(it["rank"]), esc(it["name"]), F(it["value"])) for it in INFOS["RNK-097"]["top_items"]]
    T["sis_prov_top5"] = ("جدول ۵ استان صدرنشین ایران در شاخص ترکیبی سرزمین آریان (امتیاز از ۱۰۰، از میان ۳۱ استان)",
                          ["رتبه", "استان", "امتیاز شاخص ترکیبی"], rows)
    rows = [trow(fa_int(it["rank"]), esc(it["name"]), F(it["value"])) for it in INFOS["RNK-097"]["bottom_items"]]
    T["sis_prov_bottom5"] = ("جدول ۵ استان پایانی ایران در شاخص ترکیبی سرزمین آریان (امتیاز از ۱۰۰، از میان ۳۱ استان)",
                             ["رتبه در جدول ۳۱ استان", "استان", "امتیاز شاخص ترکیبی"], rows)
    # RNK-098 جدول اصلی: شاخص ترکیبی گردشگری و فرهنگ (اینفوگرافیک تحویل‌شده)
    T["tourism10"] = ("جدول ۱۰ استان نخست ایران در شاخص ترکیبی گردشگری و فرهنگ (ترکیب افتخارات یونسکو، جاذبه‌های شاخص ملی و شبکهٔ شهرهای آمادهٔ سفر)",
                      ["رتبه", "استان", "امتیاز ترکیبی"],
                      _rows("RNK-098", lambda v: fa_int(int(v)) + " امتیاز"))
    # RNK-099 جدول اصلی: ابرشاخص همه‌جانبه (اینفوگرافیک تحویل‌شده)
    T["superindex10"] = ("جدول ۱۰ استان نخست ایران در ابرشاخص همه‌جانبه (ترکیب شاخص توسعه ۵۰ درصد، میراث جهانی ۲۵ درصد و ورزش ۲۵ درصد، از ۱۰۰)",
                         ["رتبه", "استان", "امتیاز همه‌جانبه"],
                         _rows("RNK-099", lambda v: F(v)))

    # جدول‌های مقایسهٔ دو استان (۰۹۸/۰۹۹) بر پایهٔ دادهٔ استانی: ۱۲ شاخص
    BATTLE12 = [
        ("جمعیت برآوردی ۱۴۰۵ (نفر)", "population_1405_est", "int", "scale"),
        ("مساحت (کیلومتر مربع)", "area_km2", "int", "scale"),
        ("شمار شهرستان‌ها (۱۴۰۴)", "counties_1404", "int", "scale"),
        ("شمار شهرها (۱۴۰۴)", "cities_1404", "int", "scale"),
        ("باسوادی گروه ۱۰ تا ۴۹ سال (درصد، ۱۴۰۰)", "literacy_10_49_1400", "dec1", "max"),
        ("شاخص توسعهٔ انسانی (۲۰۲۳)", "hdi_2023", "dec3", "max"),
        ("سهم جمعیت زیر ۱۵ سال (درصد، ۱۴۰۴)", "under15_share_1404", "dec1", "none"),
        ("نرخ بیکاری (درصد، بهار ۱۴۰۵)", "unemployment_1405_q2", "dec1", "min"),
        ("نرخ تورم (درصد، بهار ۱۴۰۵)", "inflation_1405_q2", "dec1", "min"),
        ("تولید ناخالص سرانهٔ بدون نفت (۱۴۰۲)", "gdp_per_head_no_oil_1402", "dec1", "max"),
        ("پزشکان شاغل (۱۴۰۵)", "doctors_1405", "int", "max"),
        ("پزشکان به ازای هر ۱۰ هزار نفر (۱۴۰۵)", "doctors_per_10k_1405", "dec1", "max"),
    ]

    def _fmt(v, kind):
        if kind == "int":
            return fa_int(int(float(v)))
        if kind == "dec3":
            return F(float(v), 3)
        return F(float(v))

    def _battle(a_name, b_name):
        ra, rb = PROV[a_name], PROV[b_name]
        out = []
        for i, (label, col, kind, direction) in enumerate(BATTLE12, 1):
            va, vb = float(ra[col]), float(rb[col])
            if direction == "none" or va == vb:
                win = "—"
            elif direction == "scale":
                win = "مقیاس: " + (a_name if va > vb else b_name)
            elif direction == "min":
                win = a_name if va < vb else b_name
            else:
                win = a_name if va > vb else b_name
            out.append(trow(fa_int(i), esc(label), _fmt(va, kind), _fmt(vb, kind), esc(win)))
        return out

    T["battle_isf_fars"] = ("جدول مقایسهٔ اصفهان و فارس در ۱۲ شاخص (دادهٔ استانی سرزمین آریان)",
                            ["ردیف", "شاخص", "اصفهان", "فارس", "برتر / وضعیت"],
                            _battle("اصفهان", "فارس"))
    T["battle_kraz_eaz"] = ("جدول مقایسهٔ خراسان رضوی و آذربایجان شرقی در ۱۲ شاخص (دادهٔ استانی سرزمین آریان)",
                            ["ردیف", "شاخص", "خراسان رضوی", "آذربایجان شرقی", "برتر / وضعیت"],
                            _battle("خراسان رضوی", "آذربایجان شرقی"))

    # RNK-100 ده استان نخست کیفیت زندگی (رتبه‌های ۱ تا ۵ و ۶ تا ۱۰)
    rows = [trow(fa_int(it["rank"]), esc(it["name"]), F(it["value"])) for it in INFOS["RNK-100"]["top_items"]]
    T["qol_top5"] = ("جدول رتبه‌های ۱ تا ۵ بهترین استان‌های ایران برای زندگی در مدل شش‌شاخصی کیفیت زندگی (امتیاز از ۱۰۰)",
                     ["رتبه", "استان", "امتیاز کیفیت زندگی"], rows)
    rows = [trow(fa_int(it["rank"]), esc(it["name"]), F(it["value"])) for it in INFOS["RNK-100"]["bottom_items"]]
    T["qol_6_10"] = ("جدول رتبه‌های ۶ تا ۱۰ کیفیت زندگی در مدل شش‌شاخصی کیفیت زندگی (امتیاز از ۱۰۰)",
                     ["رتبه", "استان", "امتیاز کیفیت زندگی"], rows)
    return T


TABLES = build_tables()

'''
splice('def build_tables():',
       '# ----------------------------- تطبیق با اینفوگرافیک (IMG_SYNC واقعی) -----------------------------',
       TABLES_NEW)

# ---------------- تطبیق با اینفوگرافیک ----------------
SYNC_NEW = '''def check_img_sync():
    probs = []

    def cmp_list(tag, mine, theirs, tol=0.05):
        if [n for n, _ in mine] != [n for n, _ in theirs]:
            probs.append(f"{tag} order: {[n for n, _ in mine]} != {[n for n, _ in theirs]}")
        elif len(mine) != len(theirs) or any(abs(float(a[1]) - float(b[1])) > tol for a, b in zip(mine, theirs)):
            probs.append(f"{tag} values differ")

    # ۰۹۱: مجموع باشگاه فوتبال + رکورد شهرستانی به تفکیک استان (منبع: دو فایل ورزشی)
    from collections import Counter as _Counter
    _clubs_p = _Counter(SLUG2FA[r["province_slug"]] for r in CLUBS)
    _cs_p = _Counter(SLUG2FA[r["province_slug"]] for r in CSPORTS)
    _i91 = INFOS["RNK-091"]["items"]
    cmp_list("RNK-091", [(it["name"], _clubs_p[it["name"]] + _cs_p[it["name"]]) for it in _i91],
             [(it["name"], it["value"]) for it in _i91])
    # ۰۹۲: شمار باشگاه به تفکیک استان
    _i92 = INFOS["RNK-092"]["items"]
    cmp_list("RNK-092", [(it["name"], _clubs_p[it["name"]]) for it in _i92],
             [(it["name"], it["value"]) for it in _i92])
    # ۰۹۳: شمار رکورد به تفکیک شهرستان
    _cs_c = _Counter(r["county_fa"] for r in CSPORTS)
    _i93 = INFOS["RNK-093"]["items"]
    cmp_list("RNK-093", [(it["name"], _cs_c[it["name"]]) for it in _i93],
             [(it["name"], it["value"]) for it in _i93])
    # ۰۹۴: شمار چهره به تفکیک شهرستان زادگاه (از ۳۱ فایل استانی)
    _stars_fa = {}
    for _slug, _n in STARS_BY_SLUG.items():
        _fa = COUNTY_SLUG2FA.get(_slug)
        if _fa:
            _stars_fa[_fa] = _stars_fa.get(_fa, 0) + _n
    _i94 = INFOS["RNK-094"]["items"]
    cmp_list("RNK-094", [(it["name"], _stars_fa[it["name"]]) for it in _i94],
             [(it["name"], it["value"]) for it in _i94])
    # ۰۹۵/۰۹۶: کرانه‌های شاخص ترکیبی شهرستان‌ها (منبع: فایل شاخص شهرستان)
    _sis_c_sorted = sorted(SIS_C, key=_sc, reverse=True)
    _i95 = INFOS["RNK-095"]["items"]
    cmp_list("RNK-095", [(r["name_fa"], _sc(r)) for r in _sis_c_sorted[:10]],
             [(it["name"], it["value"]) for it in _i95], tol=0.06)
    _i96 = INFOS["RNK-096"]["items"]
    cmp_list("RNK-096", [(r["name_fa"], _sc(r)) for r in _sis_c_sorted[-10:][::-1]],
             [(it["name"], it["value"]) for it in _i96], tol=0.06)
    # ۰۹۷: کرانه‌های شاخص ترکیبی استان‌ها
    _sis_p_sorted = sorted(SIS_P, key=_sc, reverse=True)
    cmp_list("RNK-097-top", [(r["name_fa"], _sc(r)) for r in _sis_p_sorted[:5]],
             [(it["name"], it["value"]) for it in INFOS["RNK-097"]["top_items"]], tol=0.06)
    cmp_list("RNK-097-bottom", [(r["name_fa"], _sc(r)) for r in _sis_p_sorted[-5:][::-1]],
             [(it["name"], it["value"]) for it in INFOS["RNK-097"]["bottom_items"]], tol=0.06)
    # ۰۹۸/۰۹۹/۱۰۰: تطبیق محدود دامنه‌دار روی لنگرهای اینفوگرافیک تحویل‌شده (الگوی بچ ۸)
    if not (INFOS["RNK-098"]["items"][0]["name"] == "اصفهان" and INFOS["RNK-098"]["items"][0]["value"] == 134
            and INFOS["RNK-098"]["items"][1]["name"] == "فارس"):
        probs.append("RNK-098 anchor mismatch")
    if not (INFOS["RNK-099"]["items"][7]["name"] == "آذربایجان شرقی"
            and INFOS["RNK-099"]["items"][8]["name"] == "خراسان رضوی"):
        probs.append("RNK-099 anchor mismatch")
    if not (INFOS["RNK-100"]["top_items"][0]["name"] == "تهران" and INFOS["RNK-100"]["top_items"][0]["value"] == 89.6):
        probs.append("RNK-100 anchor mismatch")
    return probs


IMG_SYNC_PROBLEMS = check_img_sync()
'''
splice('def infographic_items(aid, *files):',
       '# ----------------------------- منابع -----------------------------',
       SYNC_NEW + '\n')

# ---------------- منابع ----------------
SRC_NEW = '''# ----------------------------- منابع -----------------------------
SRC_SPORTS = {
    "title": "مجموع باشگاه‌های فوتبال و رکوردهای تأییدشدهٔ ورزشی استان‌ها (۷۷۰ رکورد)",
    "org": "پایگاه دادهٔ ورزش سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_CLUBS = {
    "title": "باشگاه‌های فوتبال ثبت‌شده و تاریخی استان‌ها (۱۲۳ باشگاه، فصل ۱۴۰۵–۰۶)",
    "org": "پایگاه دادهٔ فوتبال سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵–۰۶",
}
SRC_COUNTY = {
    "title": "رکوردهای تأییدشدهٔ ورزشی شهرستان‌ها (۶۴۷ رکورد)",
    "org": "پایگاه دادهٔ ورزش شهرستانی سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_STARS = {
    "title": "چهره‌های ملی و تاریخی فوتبال به تفکیک شهرستان زادگاه (۳۱ استان)",
    "org": "پایگاه دادهٔ چهره‌های فوتبال سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_SIS_C = {
    "title": "شاخص ترکیبی شهرستان‌های ایران (۴۲۹ شهرستان، امتیاز از ۱۰۰)",
    "org": "شاخص ترکیبی سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_SIS_P = {
    "title": "شاخص ترکیبی استان‌های ایران (۳۱ استان، امتیاز از ۱۰۰)",
    "org": "شاخص ترکیبی سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_PROV31 = {
    "title": "پایگاه دادهٔ استانی سرزمین آریان (جمعیت، سواد، توسعهٔ انسانی، اشتغال، تورم، تولید ناخالص و پزشکان)",
    "org": "سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_TOURISM = {
    "title": "شاخص ترکیبی گردشگری و فرهنگ استان‌ها (۳۱ استان)",
    "org": "شاخص ترکیبی گردشگری سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_SUPER = {
    "title": "ابرشاخص همه‌جانبهٔ استان‌ها (ترکیب شاخص توسعه، میراث جهانی و ورزش، از ۱۰۰)",
    "org": "پایگاه دادهٔ سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_QOL = {
    "title": "امتیاز ترکیبی کیفیت زندگی استان‌ها (مدل شش‌شاخصی از ۱۰۰)",
    "org": "مدل کیفیت زندگی سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SOURCES = {
    "RNK-091": [SRC_SPORTS], "RNK-092": [SRC_CLUBS], "RNK-093": [SRC_COUNTY],
    "RNK-094": [SRC_STARS], "RNK-095": [SRC_SIS_C], "RNK-096": [SRC_SIS_C],
    "RNK-097": [SRC_SIS_P], "RNK-098": [SRC_TOURISM, SRC_PROV31],
    "RNK-099": [SRC_SUPER, SRC_PROV31, SRC_SIS_P], "RNK-100": [SRC_QOL, SRC_PROV31],
}
PERIOD = {
    "RNK-091": "باشگاه‌های فوتبال و رکوردهای تأییدشدهٔ ورزشی شهرستان‌ها (۷۷۰ رکورد)",
    "RNK-092": "باشگاه‌های ثبت‌شدهٔ فوتبال استان‌ها (فصل ۱۴۰۵–۰۶)",
    "RNK-093": "رکوردهای تأییدشدهٔ ورزشی شهرستان‌ها (۶۴۷ رکورد)",
    "RNK-094": "چهره‌های فوتبال ثبت‌شده به تفکیک شهرستان زادگاه (۳۱ استان)",
    "RNK-095": "شاخص ترکیبی شهرستان‌های ایران (۴۲۹ شهرستان، امتیاز از ۱۰۰)",
    "RNK-096": "شاخص ترکیبی شهرستان‌های ایران (۴۲۹ شهرستان، امتیاز از ۱۰۰)",
    "RNK-097": "شاخص ترکیبی استان‌های ایران (۳۱ استان، امتیاز از ۱۰۰)",
    "RNK-098": "شاخص گردشگری و فرهنگ استان‌ها؛ مقایسهٔ ۱۲ شاخص استانی اصفهان و فارس",
    "RNK-099": "ابرشاخص همه‌جانبهٔ استان‌ها؛ مقایسهٔ ۱۲ شاخص استانی خراسان رضوی و آذربایجان شرقی",
    "RNK-100": "مدل شش‌شاخصی کیفیت زندگی استان‌ها (امتیاز از ۱۰۰)",
}
'''
splice('# ----------------------------- منابع -----------------------------',
       '\n\ndef img_paths(aid):',
       SRC_NEW)

io.open(SRC, 'w', encoding='utf-8').write(T)
print('PATCH10 OK len', len(T))
