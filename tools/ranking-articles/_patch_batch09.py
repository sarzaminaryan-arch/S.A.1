# -*- coding: utf-8 -*-
"""پچ build_batch09.py از روی build_batch08.py — بچ نهم RNK-081..090 (سلامت/امنیت/محیط).
هر فایل فقط یک‌بار و اتمیک ویرایش می‌شود (قانون ری‌انکر، pitfalls P3)."""
import io

P = "tools/ranking-articles/build_batch09.py"
s = io.open(P, encoding="utf-8").read()


def rep(old, new, tag, cnt=1):
    global s
    assert s.count(old) == cnt, f"{tag}: count={s.count(old)} expected {cnt}"
    s = s.replace(old, new)
    print("rep OK:", tag)


def splice(start_marker, end_marker, new_text, tag):
    global s
    i = s.index(start_marker)
    j = s.index(end_marker, i)
    s = s[:i] + new_text + s[j:]
    print("splice OK:", tag)


# ---------- سربرگ / مسیرها / نام خروجی‌ها ----------
rep("batch08_prose_", "batch09_prose_", "prose-imports", cnt=5)
rep('os.path.join(ROOT, "deliverables/rnk-batch08")', 'os.path.join(ROOT, "deliverables/rnk-batch09")', "OUT_DIR")
rep('"assets-batch08"', '"assets-batch09"', "IMG_SRC")
rep('("RNK-Batch08-071-to-080.zip", [f"RNK-{i:03d}" for i in range(71, 81)])',
    '("RNK-Batch09-081-to-090.zip", [f"RNK-{i:03d}" for i in range(81, 91)])', "batch_defs")
rep("deliverables/rnk-batch07/RNK-100-SEO-Schema-Clean-v8-Batch7.csv",
    "deliverables/rnk-batch08/RNK-100-SEO-Schema-Clean-v9-Batch8.csv", "csv-input")
rep('os.path.join(OUT_DIR, "RNK-100-SEO-Schema-Clean-v9-Batch8.csv")',
    'os.path.join(OUT_DIR, "RNK-100-SEO-Schema-Clean-v10-Batch9.csv")', "csv-output")
rep('r["batch"] = "Batch-08"', 'r["batch"] = "Batch-09"', "batch-label")
rep("# CSV تجمیعی v8 (از v7 بچ ۶ + به‌روزرسانی ردیف‌های بچ ۷)",
    "# CSV تجمیعی v10 (از v9 بچ ۸ + به‌روزرسانی ردیف‌های بچ ۹)", "csv-comment")
rep("if len(inter) > 25:", "if len(inter) > 12:", "antidup-gate")
rep('print(f"ANTI_DUP max 8-word overlap: {max_overlap} (batch04 precedent max: 24)")',
    'print(f"ANTI_DUP max 8-word overlap: {max_overlap} (batch09 gate: 12)")', "antidup-print")

# ---------- بخش داده ----------
DATA_NEW = '''# ----------------------------- خواندن دادهٔ منبع -----------------------------
import csv as _csv


def _read_csv(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return list(_csv.DictReader(f))


# RNK-081: نه شهرستان قطب پزشکی (ترتیب فایل = ترتیب نزولی اعضای ثبت‌شده)
MED = _read_csv("content-catalog/new-goals/medical-cities.csv")
# RNK-082/083: دادهٔ استانی با ستون‌های doctors_1405 و doctors_per_10k_1405
PROV31 = _read_csv("content-catalog/new-goals/province-data.csv")

# RNK-084..090: منابع بیرونی دومنبعی تأییدشده (۰۸۴ عمداً نگه داشته شده است)
VER = {r["id"]: r for r in json.load(io.open(
    os.path.join(ROOT, "content-catalog/external-verified/batch7-verified-sources.json"),
    encoding="utf-8"))["rows"]}
VER84 = VER["RNK-084"]


def _info_entries(rel):
    """ورودی‌های اینفوگرافیک تحویل‌شده (batch4/batch7-data.json) بر پایهٔ id."""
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


INFO4 = _info_entries("tools/infographics/batch4-data.json")
INFO7 = _info_entries("tools/infographics/batch7-data.json")

assert len(MED) == 9 and len(PROV31) == 31
assert sum(int(r["doctors_1405"]) for r in PROV31) == 176643
assert VER84["status"] == "HELD_NO_2_SOURCE_CITY_RANKING"
for _rid in ("RNK-085", "RNK-086", "RNK-087", "RNK-088", "RNK-089", "RNK-090"):
    assert VER[_rid]["status"] == "VERIFIED_2_SOURCES", _rid


'''
splice("# ----------------------------- خواندن دادهٔ منبع -----------------------------",
       "# ----------------------------- قالب‌بندی فارسی", DATA_NEW, "data")

# ---------- جداول ----------
TABLES_NEW = '''def build_tables():
    T = {}
    # RNK-081 نه قطب بزرگ پزشکی؛ مرتب‌سازی پایدار نزولی بر شمار اعضای ثبت‌شده (عین ژنراتور بچ ۴)
    med_sorted = sorted(MED, key=lambda r: int(r["medical_members"]), reverse=True)
    rows = []
    for i, r in enumerate(med_sorted, 1):
        hosp = (r["hospitals"] or "").strip()
        rows.append(trow(fa_int(i), esc(r["city_fa"]), fa_int(int(r["medical_members"])),
                         fa_int(int(hosp)) if hosp else "—"))
    T["med9"] = ("جدول ۹ قطب بزرگ پزشکی ایران بر پایهٔ شمار اعضای ثبت‌شدهٔ سازمان نظام پزشکی در شهرستان‌ها (دی ۱۴۰۵) و شمار بیمارستان‌های شهرستان",
                 ["رتبه", "شهر", "اعضای سازمان نظام پزشکی", "بیمارستان در شهرستان"], rows)
    # RNK-082 ده استان نخست بر پایهٔ مجموع پزشکان شاغل (۱۴۰۵)
    prov_sorted = sorted(PROV31, key=lambda r: int(r["doctors_1405"]), reverse=True)
    rows = [trow(fa_int(i), esc(r["name_fa"]), fa_int(int(r["doctors_1405"])))
            for i, r in enumerate(prov_sorted[:10], 1)]
    T["doc_abs10"] = ("جدول ۱۰ استان نخست ایران بر پایهٔ مجموع پزشکان شاغل استان (۱۴۰۵)",
                     ["رتبه", "استان", "پزشک شاغل"], rows)
    # RNK-083 سرانهٔ پزشک: پنج استان برتر و پنج استان پایین جدول ۳۱ استان (۱۴۰۵)
    per_sorted = sorted(PROV31, key=lambda r: float(r["doctors_per_10k_1405"]), reverse=True)
    rows = [trow(fa_int(i), esc(r["name_fa"]), F(float(r["doctors_per_10k_1405"])))
            for i, r in enumerate(per_sorted[:5], 1)]
    T["per10k_top5"] = ("جدول پنج استان نخست ایران بر پایهٔ سرانهٔ پزشک به ازای هر ۱۰ هزار نفر جمعیت (۱۴۰۵)",
                        ["رتبه", "استان", "پزشک به ازای هر ۱۰ هزار نفر"], rows)
    rows = [trow(fa_int(31 - j), esc(r["name_fa"]), F(float(r["doctors_per_10k_1405"])))
            for j, r in enumerate(per_sorted[-5:][::-1])]
    T["per10k_bottom5"] = ("جدول پنج استان پایانی ایران بر پایهٔ سرانهٔ پزشک به ازای هر ۱۰ هزار نفر جمعیت (۱۴۰۵)",
                           ["رتبه در جدول ۳۱ استان", "استان", "پزشک به ازای هر ۱۰ هزار نفر"], rows)
    # RNK-084 جدول رسمی واحدی برای نرخ جرم شهرها منتشر نشده است؛ جدول وضعیت داده از ردیف نگه‌داشته‌شدهٔ منبع دومنبعی
    T["safety_facts"] = ("جدول وضعیت دادهٔ آمار جرم و امنیت شهرهای ایران در منابع بررسی‌شده",
                         ["ردیف", "موضوع", "وضعیت داده"], [
        trow("—", "جدول رسمی واحد نرخ جرم به تفکیک شهر یا استان",
             "منتشر نشده است؛ با دو منبع مستقل (تابناک و آخرین خبر، ۲۰۲۶) تأیید شده"),
        trow("—", "آمار قتل به تفکیک استان",
             "مقطعی و ناهم‌زمان است و میان سال‌ها و منابع متفاوت است؛ رتبه‌بندی واحد نمی‌سازد"),
        trow("—", "نتیجهٔ پایگاه دادهٔ سرزمین آریان",
             "بدون جدول دومنبع معتبر، فهرست «امن‌ترین شهرهای ایران» ساخته نمی‌شود"),
    ])
    # RNK-085 مراجعهٔ نزاع به پزشکی قانونی (۱۳۹۸)
    v85 = VER["RNK-085"]["data"]
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{fa_int(r['value'])} نفر") for r in v85["highest"]]
    T["conflict_top4"] = ("جدول بیشترین نرخ مراجعهٔ نزاع به پزشکی قانونی در استان‌های ایران (به ازای هر ۱۰۰ هزار نفر جمعیت، سال ۱۳۹۸؛ میانگین کشور ۶۹۲ نفر)",
                          ["رتبه", "استان", "مراجعه به پزشکی قانونی"], rows)
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{fa_int(r['value'])} نفر") for r in v85["lowest"]]
    T["conflict_bottom3"] = ("جدول کمترین نرخ مراجعهٔ نزاع به پزشکی قانونی در استان‌های ایران (به ازای هر ۱۰۰ هزار نفر جمعیت، سال ۱۳۹۸)",
                             ["رتبه در جدول ۳۱ استان", "استان", "مراجعه به پزشکی قانونی"], rows)
    # RNK-086 آلوده‌ترین و پاک‌ترین مراکز استان‌ها بر پایهٔ PM2.5 سالانه (۱۴۰۳)؛ رتبه‌ها از اینفوگرافیک تحویل‌شده
    caps = VER["RNK-086"]["data"]["capitals_pm25"]
    info86 = INFO7["RNK-086"]["items"]
    assert [c["name"] for c in caps] == [i["name"] for i in info86]
    rows = []
    for c, it in zip(caps, info86):
        days = c.get("who_days")
        rows.append(trow(fa_int(it["rank"]), esc(c["name"]), F(c["value"]),
                         fa_int(days) if days else "—"))
    T["air_main"] = ("جدول آلوده‌ترین و پاک‌ترین مراکز استان‌های ایران بر پایهٔ میانگین سالانهٔ ذرات معلق PM2.5 (میکروگرم بر مترمکعب، ۱۴۰۳)",
                     ["رتبهٔ آلودگی در مراکز استان‌ها", "مرکز استان", "PM2.5 میانگین سالانه", "روز آلوده در سال"], rows)
    # RNK-087 فوتی‌های تصادفات رانندگی (۱۴۰۳)
    v87 = VER["RNK-087"]["data"]
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{fa_int(r['value'])} نفر") for r in v87["top10"]]
    T["road_top10"] = ("جدول ۱۰ استان نخست ایران بر پایهٔ شمار فوتی‌های تصادفات رانندگی (سال ۱۴۰۳، سازمان پزشکی قانونی)",
                       ["رتبه", "استان", "فوتی تصادفات"], rows)
    rows = [trow("—", esc(r["name"]), f"{fa_int(r['value'])} نفر") for r in v87["bottom3"]]
    T["road_bottom3"] = ("جدول سه استان پایانی ایران بر پایهٔ شمار فوتی‌های تصادفات رانندگی (سال ۱۴۰۳)",
                         ["رتبه", "استان", "فوتی تصادفات"], rows)
    # RNK-088 شمار زمین‌لرزه‌های ثبت‌شده (۱۴۰۱) + رخدادهای بالای ۴ ریشتر
    v88 = VER["RNK-088"]["data"]
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{fa_int(r['value'])} زلزله") for r in v88["highest"]]
    T["quake_top3"] = ("جدول بیشترین شمار زمین‌لرزه‌های ثبت‌شده در استان‌های ایران (سال ۱۴۰۱، مرکز لرزه‌نگاری کشوری)",
                       ["رتبه", "استان", "زمین‌لرزهٔ ثبت‌شده"], rows)
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{fa_int(r['value'])} زلزله") for r in v88["lowest"]]
    T["quake_bottom3"] = ("جدول کمترین شمار زمین‌لرزه‌های ثبت‌شده در استان‌های ایران (سال ۱۴۰۱)",
                          ["رتبه در جدول ۳۱ استان", "استان", "زمین‌لرزهٔ ثبت‌شده"], rows)
    rows = [trow("—", esc(r["name"]), f"{fa_int(r['value'])} رخداد") for r in v88["over_m4_top3"]]
    T["quake_m4"] = ("جدول بیشترین رخدادهای زمین‌لرزهٔ بالای ۴ ریشتر در استان‌های ایران (سال ۱۴۰۱)",
                     ["رتبه", "استان", "زلزلهٔ بالای ۴ ریشتر"], rows)
    # RNK-089 بیشینهٔ نرخ سالانهٔ فرونشست زمین (بهمن ۱۴۰۳)؛ برچسب‌های نقطه در تصویر کوتاه شده‌اند، جدول نام کامل منبع تأییدشده را می‌آورد
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), esc(r["sub"]), f"{F(r['value'])} سانتی‌متر در سال")
            for r in VER["RNK-089"]["data"]["top10"]]
    T["subsidence10"] = ("جدول ۱۰ استان نخست ایران بر پایهٔ بیشینهٔ نرخ سالانهٔ فرونشست زمین (سانتی‌متر در سال، گزارش بهمن ۱۴۰۳)",
                         ["رتبه", "استان", "نقطهٔ بیشینهٔ فرونشست", "نرخ سالانه"], rows)
    # RNK-090 امید به زندگی (GBD 2023)
    v90 = VER["RNK-090"]["data"]
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{F(r['value'])} سال") for r in v90["top5"]]
    T["life_top5"] = ("جدول پنج استان نخست ایران بر پایهٔ امید به زندگی در بدو تولد (سال، GBD 2023؛ میانگین کشور ۷۸٫۸ سال)",
                      ["رتبه", "استان", "امید به زندگی"], rows)
    rows = [trow(fa_int(r["rank"]), esc(r["name"]), f"{F(r['value'])} سال") for r in v90["bottom5"]]
    T["life_bottom5"] = ("جدول پنج استان پایانی ایران بر پایهٔ امید به زندگی در بدو تولد (سال، GBD 2023)",
                         ["رتبه در جدول ۳۱ استان", "استان", "امید به زندگی"], rows)
    return T


'''
splice("def build_tables():", "TABLES = build_tables()", TABLES_NEW, "tables")

# ---------- تطبیق با اینفوگرافیک ----------
IMGSYNC_NEW = '''def check_img_sync():
    probs = []

    def cmp_list(tag, mine, theirs):
        if [n for n, _ in mine] != [n for n, _ in theirs]:
            probs.append(f"{tag} order: {[n for n, _ in mine]} != {[n for n, _ in theirs]}")
        elif len(mine) != len(theirs) or any(abs(float(a[1]) - float(b[1])) > 0.05 for a, b in zip(mine, theirs)):
            probs.append(f"{tag} values differ")

    med_sorted = sorted(MED, key=lambda r: int(r["medical_members"]), reverse=True)
    cmp_list("RNK-081", [(r["city_fa"], int(r["medical_members"])) for r in med_sorted],
             [(i["name"], i["value"]) for i in INFO4["RNK-081"]["items"]])
    prov_sorted = sorted(PROV31, key=lambda r: int(r["doctors_1405"]), reverse=True)
    cmp_list("RNK-082", [(r["name_fa"], int(r["doctors_1405"])) for r in prov_sorted[:10]],
             [(i["name"], i["value"]) for i in INFO4["RNK-082"]["items"]])
    per_sorted = sorted(PROV31, key=lambda r: float(r["doctors_per_10k_1405"]), reverse=True)
    cmp_list("RNK-083-top", [(r["name_fa"], float(r["doctors_per_10k_1405"])) for r in per_sorted[:5]],
             [(i["name"], i["value"]) for i in INFO4["RNK-083"]["top_items"]])
    cmp_list("RNK-083-bottom", [(r["name_fa"], float(r["doctors_per_10k_1405"])) for r in per_sorted[-5:][::-1]],
             [(i["name"], i["value"]) for i in INFO4["RNK-083"]["bottom_items"]])
    # RNK-084: اینفوگرافیکی وجود ندارد (عمداً نگه داشته شده)؛ جدول مقاله همان واقعیت‌های ردیف نگه‌داشته‌شده را حمل می‌کند
    if VER84["status"] != "HELD_NO_2_SOURCE_CITY_RANKING":
        probs.append("RNK-084 status changed: " + str(VER84["status"]))
    v85 = VER["RNK-085"]["data"]
    e85 = INFO7["RNK-085"]
    cmp_list("RNK-085-top", [(r["name"], r["value"]) for r in v85["highest"]],
             [(i["name"], i["value"]) for i in e85["top_items"]])
    cmp_list("RNK-085-bottom", [(r["name"], r["value"]) for r in v85["lowest"]],
             [(i["name"], i["value"]) for i in e85["bottom_items"]])
    cmp_list("RNK-086", [(r["name"], r["value"]) for r in VER["RNK-086"]["data"]["capitals_pm25"]],
             [(i["name"], i["value"]) for i in INFO7["RNK-086"]["items"]])
    cmp_list("RNK-087", [(r["name"], r["value"]) for r in VER["RNK-087"]["data"]["top10"]],
             [(i["name"], i["value"]) for i in INFO7["RNK-087"]["items"]])
    v88 = VER["RNK-088"]["data"]
    e88 = INFO7["RNK-088"]
    cmp_list("RNK-088-top", [(r["name"], r["value"]) for r in v88["highest"]],
             [(i["name"], i["value"]) for i in e88["top_items"]])
    cmp_list("RNK-088-bottom", [(r["name"], r["value"]) for r in v88["lowest"]],
             [(i["name"], i["value"]) for i in e88["bottom_items"]])
    cmp_list("RNK-089", [(r["name"], r["value"]) for r in VER["RNK-089"]["data"]["top10"]],
             [(i["name"], i["value"]) for i in INFO7["RNK-089"]["items"]])
    v90 = VER["RNK-090"]["data"]
    e90 = INFO7["RNK-090"]
    cmp_list("RNK-090-top", [(r["name"], r["value"]) for r in v90["top5"]],
             [(i["name"], i["value"]) for i in e90["top_items"]])
    cmp_list("RNK-090-bottom", [(r["name"], r["value"]) for r in v90["bottom5"]],
             [(i["name"], i["value"]) for i in e90["bottom_items"]])
    return probs


'''
splice("def check_img_sync():", "IMG_SYNC_PROBLEMS = check_img_sync()", IMGSYNC_NEW, "img_sync")

# ---------- منابع و دوره ----------
SRC_NEW = '''# ----------------------------- منابع -----------------------------
SRC_MED = {
    "title": "آمار اعضای سازمان نظام پزشکی به تفکیک شهرستان و شمار بیمارستان‌ها (دی ۱۴۰۵)",
    "org": "پایگاه دادهٔ سلامت سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_PROV31 = {
    "title": "پایگاه دادهٔ استانی سرزمین آریان — پزشکان شاغل و سرانهٔ پزشک استان‌ها (۱۴۰۵)",
    "org": "سرزمین آریان", "url": "https://sarzaminaryan.ir/", "date": "۱۴۰۵",
}
SRC_084A = {
    "title": "گزارش نبود جدول واحد آمار جرم شهرها در ایران",
    "org": "تابناک", "url": "https://tabnak.ir/fa/news/1394733/", "date": "۲۰۲۶",
}
SRC_084B = {
    "title": "گزارش نبود آمار واحد جرم به تفکیک شهر و استان",
    "org": "آخرین خبر", "url": "https://akharinkhabar.ir/local/11007852/", "date": "۲۰۲۶",
}
SRC_085 = {
    "title": "آمار مراجعهٔ نزاع به پزشکی قانونی به تفکیک استان (۱۳۹۸)",
    "org": "سازمان پزشکی قانونی کشور", "url": "https://www.javanonline.ir/fa/news/1010191/", "date": "۱۳۹۸",
}
SRC_086 = {
    "title": "میانگین سالانهٔ ذرات معلق PM2.5 مراکز استان‌ها (۱۴۰۳)",
    "org": "وزارت بهداشت، درمان و آموزش پزشکی",
    "url": "https://www.zoomit.ir/tech-iran/451670-iran-air-pollution-crisis-deaths-closures-1403-report/", "date": "۱۴۰۳",
}
SRC_087 = {
    "title": "آمار فوتی‌های تصادفات رانندگی به تفکیک استان (۱۴۰۳)",
    "org": "سازمان پزشکی قانونی کشور",
    "url": "https://transportsafety.ir/%D8%A2%D9%85%D8%A7%D8%B1-%D8%AA%D8%B5%D8%A7%D8%AF%D9%81%D8%A7%D8%AA-%DB%B1%DB%B4%DB%B0%DB%B3/", "date": "۱۴۰۳",
}
SRC_088 = {
    "title": "گزارش زمین‌لرزه‌های ثبت‌شدهٔ استان‌ها (۱۴۰۱)",
    "org": "مرکز لرزه‌نگاری کشوری دانشگاه تهران", "url": "https://www.mehrnews.com/news/5734767/", "date": "۱۴۰۱",
}
SRC_089 = {
    "title": "گزارش فرونشست زمین در استان‌های ایران (بهمن ۱۴۰۳)",
    "org": "سازمان نقشه‌برداری کشور", "url": "https://ensafnews.com/574698/", "date": "بهمن ۱۴۰۳",
}
SRC_090 = {
    "title": "امید به زندگی در بدو تولد در ۳۱ استان ایران (GBD 2023)",
    "org": "پژوهش بار جهانی بیماری‌ها (GBD)، مجلهٔ لنست",
    "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13122295/", "date": "۲۰۲۳",
}
SOURCES = {
    "RNK-081": [SRC_MED], "RNK-082": [SRC_PROV31], "RNK-083": [SRC_PROV31],
    "RNK-084": [SRC_084A, SRC_084B], "RNK-085": [SRC_085], "RNK-086": [SRC_086],
    "RNK-087": [SRC_087], "RNK-088": [SRC_088], "RNK-089": [SRC_089], "RNK-090": [SRC_090],
}
PERIOD = {
    "RNK-081": "اعضای سازمان نظام پزشکی شهرستان‌ها (دی ۱۴۰۵) و بیمارستان‌های شهرستان‌ها",
    "RNK-082": "پزشکان شاغل استان‌ها در سال ۱۴۰۵ (هر ۳۱ استان)",
    "RNK-083": "سرانهٔ پزشک به ازای هر ۱۰ هزار نفر جمعیت در سال ۱۴۰۵ (۳۱ استان)",
    "RNK-084": "بررسی منابع منتشرشده تا ۲۰۲۶ — جدول واحد رسمی نرخ جرم شهرها منتشر نشده است",
    "RNK-085": "مراجعه به پزشکی قانونی در نزاع (سال ۱۳۹۸؛ میانگین کشور ۶۹۲ در هر ۱۰۰ هزار نفر)",
    "RNK-086": "میانگین سالانهٔ PM2.5 مراکز استان‌ها (۱۴۰۳)",
    "RNK-087": "فوتی‌های تصادفات رانندگی به تفکیک استان (سال ۱۴۰۳)",
    "RNK-088": "زمین‌لرزه‌های ثبت‌شدهٔ استان‌ها (سال ۱۴۰۱)",
    "RNK-089": "بیشینهٔ نرخ سالانهٔ فرونشست زمین در استان‌ها (گزارش بهمن ۱۴۰۳)",
    "RNK-090": "امید به زندگی در بدو تولد در ۳۱ استان ایران (GBD 2023، منتشرشده در ۲۰۲۶)",
}


'''
splice("# ----------------------------- منابع -----------------------------", "def img_paths(aid):", SRC_NEW, "sources")

io.open(P, "w", encoding="utf-8").write(s)
print("PATCH DONE, len:", len(s))
