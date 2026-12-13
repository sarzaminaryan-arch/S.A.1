# -*- coding: utf-8 -*-
"""موتور ساخت نوبت ۷ — ۱۴ شهرستان (نگارش پژوهش‌محور با مجوز مالک)
خروجی هر شهرستان = <slug>.zip (article.json + content.html + filter-report.md) — اسکیمای sa-county-article/1.0
مبدأ متای جمعیت: master-catalog (رجیستری ۴۸۳ شهرستان) طبق §7 سند تحویل."""
import json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_batch1 import (paras, validate, para_blocks, h2_block, h3_block,
                          list_block, section)
from batch7_data import PROVINCE, DATA
from batch7_data2 import DATA2
from batch7_data3 import DATA3
from batch7_data4 import DATA4
from batch7_data5 import DATA5
DATA.update(DATA2); DATA.update(DATA3); DATA.update(DATA4); DATA.update(DATA5)

try:
    from batch7_fix import FINAL7
except ImportError:
    FINAL7 = []
try:
    from batch7_extra import EXTRA7
except ImportError:
    EXTRA7 = {}

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "tools/wp-agent/out/b7")
os.makedirs(OUT, exist_ok=True)

PROV_FA = {"markazi": "مرکزی", "razavi-khorasan": "خراسان رضوی",
           "ardabil": "اردبیل", "chaharmahal-bakhtiari": "چهارمحال و بختیاری",
           "ilam": "ایلام", "north-khorasan": "خراسان شمالی",
           "sistan-baluchestan": "سیستان و بلوچستان", "zanjan": "زنجان",
           "azarbaijan-sharqi": "آذربایجان شرقی", "hormozgan": "هرمزگان", "fars": "فارس", "qazvin": "قزوین",
           "kohgiluyeh-boyer-ahmad": "کهگیلویه و بویراحمد",
           "south-khorasan": "خراسان جنوبی", "isfahan": "اصفهان",
           "lorestan": "لرستان", "semnan": "سمنان"}

# جمعیت رجیستری master-catalog (مبدأ متا طبق §7) — اختلاف با ویکی در filter-report قید می‌شود
REG_POP = {"rostam": 44386, "avaj": 43798, "arsanjan": 42725, "dena": 42539,
           "kuhrang": 41535, "khonj": 41359, "hamun": 41017, "sarbisheh": 40959,
           "zirkuh": 40155, "mahneshan": 39425, "nain": 39261, "rumeshkan": 39058,
           "meyami": 38718, "sarvestan": 38114}
POP_FLAGS = {"zirkuh": "۴۸٬۳۵۲ (متن ویکی/۱۳۹۵) ↔ ۴۰٬۱۵۵ (جدول ویکی و رجیستری/متا)",
             "rumeshkan": "۵۸٬۴۲۷ (جعبهٔ اطلاعات ویکی) ↔ ۳۹٬۰۵۸ (سرشماری و رجیستری/متا)",
             "arsanjan": "۲۲٬۷۲۷ (ویکی/۱۳۹۸) ↔ ۴۲٬۷۲۵ (رجیستری/متا)",
             "rostam": "نزدیک ۶۰ هزار (منابع محلی) ↔ ۴۴٬۳۸۶ (سرشماری ۱۳۹۵/متا)",
             "avaj": "جمعیت شهر آوج ۵٬۱۴۲ تا ۹٬۱۴۲ در منابع مختلف آمده است",
             "dena": "جمعیت شهر سی‌سخت ۷٬۸۵۵ تا نزدیک ۱۰ هزار در منابع مختلف آمده است",
             "sarvestan": "جمعیت شهر سروستان ۱۸٬۱۸۷ تا ۲۰٬۱۸۲ در منابع مختلف آمده است",
             "meyami": "فرمانداری: نزدیک ۵۰ هزار (گزارش محلی) ↔ ۳۸٬۷۱۸ (سرشماری و رجیستری/متا)",
             "hamun": "برآورد ۱۴۰۳: ۴۴٬۲۲۰ (منابع محلی) ↔ ۴۱٬۰۱۷ (سرشماری ۱۳۹۵ و رجیستری/متا)"}
DIST_FLAGS = {"rostam": "فاصله تا شیراز در منابع ۱۵۴ تا ۱۸۵ کیلومتر آمده؛ رقم کمتر انتخاب شد",
              "khonj": "فاصله تا شیراز ۲۶۵ تا ۲۷۰ کیلومتر در منابع آمده؛ رقم کمتر انتخاب شد",
              "kuhrang": "فاصله تا شهرکرد ۸۵ تا ۸۸ کیلومتر در منابع آمده؛ رقم کمتر انتخاب شد",
              "sarbisheh": "فاصله تا بیرجند ۶۵ تا ۶۶ کیلومتر در منابع آمده؛ رقم کمتر انتخاب شد",
              "nain": "فاصله تا اصفهان ۱۴۰ تا ۱۴۵ کیلومتر در منابع آمده؛ رقم کمتر انتخاب شد",
              "hamun": "distance_center تخمینی است (از مختصات محمدآباد تا زابل برآورد شده)",
              "zirkuh": "distance_center تخمینی است (منبع صریح برای حاجی‌آباد تا بیرجند یافت نشد)",
              "rumeshkan": "distance_center تخمینی است (منبع صریح برای چقابل تا خرم‌آباد یافت نشد)",
              "meyami": "distance_center تخمینی است (منبع صریح برای میامی تا سمنان یافت نشد)",
              "sarvestan": "distance_center تخمینی است (منابع فقط «یک ساعت از شیراز» آورده‌اند)"}
COORD_FLAGS = {"rostam", "dena", "kuhrang", "hamun", "sarbisheh", "zirkuh",
               "mahneshan", "nain", "rumeshkan", "meyami", "sarvestan"}
EST_FLAGS = {"rostam": "مساحت شهرستان در منابع ۱٬۰۵۴ تا ۱٬۲۰۰ کیلومتر مربع آمده؛ رقم کمتر انتخاب شد",
             "avaj": "مساحت در منابع ۲٬۶۹۴ تا ۲٬۷۷۶ کیلومتر مربع آمده؛ رقم بالاتر انتخاب شد",
             "arsanjan": "مساحت در منابع ۱٬۴۳۹ تا ۱٬۴۹۶ کیلومتر مربع آمده؛ رقم کمتر انتخاب شد",
             "dena": "مساحت در منابع ۱٬۱۰۱ تا ۱٬۸۲۱ کیلومتر مربع آمده؛ رقم کمتر انتخاب شد",
             "khonj": "مساحت در منابع ۴٬۱۲۴ تا ۴٬۴۲۰ و ارتفاع ۶۷۰ تا ۱٬۰۴۴ متر آمده؛ رقم کمتر هر دو انتخاب شد",
             "sarbisheh": "مساحت در منابع ۷٬۹۲۸ تا ۸٬۲۵۱ کیلومتر مربع آمده؛ رقم کمتر انتخاب شد",
             "zirkuh": "مساحت در منابع ۸٬۰۵۸ تا ۹٬۱۸۵ کیلومتر مربع آمده؛ رقم بالاتر انتخاب شد",
             "mahneshan": "تعداد روستاها در منابع ۱۲۸ تا ۱۵۳ آمده است",
             "nain": "تعداد دهستان‌ها در منابع ۵ تا ۸ آمده است",
             "sarvestan": "تأسیس شهرستان در منابع ۱۳۸۳ تا ۱۳۸۶ آمده؛ تأسیس ۱۳۸۳ ذکر شد"}

H3_INFRA = "زیرساخت‌های ۱۰ سال اخیر"
H3_PROM = "وعده‌ها و پروژه‌های رفاهی: چه شد؟"
H3_PROB = "مشکلات امروز شهرستان"
H3_NEED = "مردم چه می‌خواهند؟"
PDIG = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
MISSES = []


def to_int(v):
    if v is None:
        return None
    s = str(v).translate(PDIG).replace("٬", "").replace(",", "")
    m = re.search(r"-?\d+", s)
    return int(m.group()) if m else v


def pick_sources(slug, d):
    cand = []
    for i, v in enumerate(d["sources"]):
        title, org, url = v.get("title", ""), v.get("org", ""), v.get("url", "")
        date = v.get("date", "—")
        netloc = url.split("/")[2] if "//" in url and len(url.split("/")) > 2 else ""
        if not netloc:
            continue
        s = (5 if any(x in netloc for x in ("wikipedia", "cgie", "irna", "mehrnews",
                                            "iribnews", "tasnim", "farhang.gov", ".gov")) else 0) \
            + (2 if date != "—" else 0) + (1 if len(title) > 4 else 0) - i * 0.01
        cand.append((s, i, title, org, url, date, netloc))
    cand.sort(reverse=True)
    out, seen = [], set()
    for s, i, title, org, url, date, netloc in cand:
        if netloc in seen:
            continue
        seen.add(netloc)
        out.append({"title": title, "org": org, "url": url, "date": date})
        if len(out) == 4:
            break
    out.sort(key=lambda x: d["sources"].index(
        next(z for z in d["sources"] if z["url"] == x["url"])))
    return out


def build(slug):
    d = DATA[slug]
    prov, prov_slug = PROVINCE[slug]
    name, tagline = d["name"], d["tagline"]
    m = d["modern"]
    md = d["meta"]

    core = {k: paras(d[k]) for k in
            ["intro", "map", "history", "people", "economy", "stay"]}
    ex = {}
    s = EXTRA7.get(slug, {})
    for k, ps in s.get("extra", {}).items():
        ex.setdefault("extra", {}).setdefault(k, []).extend(ps)
    for k, v in s.get("lists", {}).items():
        ex.setdefault("lists", {}).setdefault(k, []).extend(v)
    for k, v in s.get("modern", {}).items():
        cur = ex.get("modern", {}).get(k, "")
        ex.setdefault("modern", {})[k] = (cur + "\n\n" + v).strip()
    for k, ps in ex.get("extra", {}).items():
        if k in core:
            core[k] = core[k] + list(ps)

    link = '<a href="https://sarzaminaryan.com/province/%s">استان %s</a>' % (prov_slug, prov)
    def provfix(txt):
        return re.sub(r"\[([^\]]*)\]\(https://sarzaminaryan\.com/province/([a-z-]+)\)",
                      r'<a href="https://sarzaminaryan.com/province/\2">\1</a>', txt)
    for k in core:
        core[k] = [provfix(p) for p in core[k]]

    ib = []
    for i, para in enumerate(core["intro"]):
        if i == 0 and "/province/" not in para:
            para = para + " " + link
        ib.append(para)

    blocks = []
    blocks.append(section("intro", tagline, para_blocks(ib)))
    blocks.append(section("map", "شهرستان %s کجاست؟ موقعیت، جغرافیا و همسایه‌ها" % name, para_blocks(core["map"])))
    blocks.append(section("history", "تاریخچه، پیشینه و میراث تاریخی %s" % name, para_blocks(core["history"])))
    xm = ex.get("modern", {})
    def xtxt(key):
        base = m[key]
        return base + ("\n\n" + xm[key] if key in xm else "")
    def listof(key):
        return list(d.get(key) or []) + list(ex.get("lists", {}).get(key, []))

    inner = para_blocks(core["people"])
    if listof("people_list"):
        inner += "\n" + list_block(paras(listof("people_list")))
    blocks.append(section("people", "مردم، زبان، فرهنگ و هنرهای بومی", inner))
    inner = para_blocks(core["economy"])
    if listof("economy_list"):
        inner += "\n" + list_block(paras(listof("economy_list")))
    blocks.append(section("economy", "اقتصاد، مشاغل و محصولات شاخص %s" % name, inner))
    inner = para_blocks(core["stay"])
    if listof("stay_list"):
        inner += "\n" + list_block(paras(listof("stay_list")))
    blocks.append(section("stay", "راهنمای سفر به %s؛ مسیرها، اقامت و نکات ایمنی" % name, inner))
    mb = [h3_block(H3_INFRA), para_blocks(paras(xtxt("infra"))),
          h3_block(H3_PROM), para_blocks(paras(xtxt("promises_txt"))),
          h3_block(H3_PROB), para_blocks(paras(xtxt("problems_txt"))),
          h3_block(H3_NEED), para_blocks(paras(xtxt("needs_txt")))]
    blocks.append(section("modern", "%s امروز؛ زیرساخت، تحولات و چهرهٔ معاصر" % name, "\n".join(mb)))

    content = "\n".join(blocks)
    for sg, old, new in FINAL7:
        if sg == slug and old in content:
            content = content.replace(old, new)
        elif sg == slug:
            MISSES.append((slug, old[:60]))
    if len(re.findall(r'href="[^"]*/province/', content)) == 0:
        content = content.replace("<p>", "<p>%s " % link, 1)
    elif len(re.findall(r'href="[^"]*/province/', content)) > 1:
        seen = [False]
        def dedup(mt):
            if not seen[0]:
                seen[0] = True
                return mt.group(0)
            return re.sub(r"<a [^>]*>([^<]*)</a>", r"\1", mt.group(0))
        content = re.sub(r'<a href="[^"]*/province/[a-z-]+/?">[^<]*</a>', dedup, content)

    sources = pick_sources(slug, d)
    faq_items = d["faq"][:5]
    rows_v, health, w = validate(content, sources, faq_items, name)

    pop = REG_POP.get(slug, to_int(md.get("population")))
    meta = {
        "sa_city_slug": slug, "sa_cty_population": pop,
        "sa_cty_census_year": to_int(md.get("census_year")),
        "sa_cty_center": md.get("center"),
        "sa_cty_districts": to_int(md.get("districts")),
        "sa_cty_cities": to_int(md.get("cities")),
        "sa_cty_rural_districts": to_int(md.get("rural_districts")),
        "sa_city_latitude": md.get("lat"), "sa_city_longitude": md.get("lng"),
        "sa_cty_climate": md.get("climate"), "sa_cty_best_time": md.get("best_time"),
        "sa_cty_language": md.get("language"), "sa_cty_livelihood": md.get("livelihood"),
        "sa_cty_poi_heritage": md.get("poi_heritage"), "sa_cty_poi_nature": md.get("poi_nature"),
        "sa_cty_poi_offbeat": md.get("poi_offbeat"), "sa_city_schema_type": md.get("schema_type"),
        "sa_schema_contained_in": prov_slug,
        "sa_google_map_url": md.get("google_map_url"),
        "lat": md.get("lat"), "lng": md.get("lng"),
        "sa_cty_promises": m["promises"], "sa_cty_problems": m["problems"], "sa_cty_needs": m["needs"],
        "sa_sources": "\n".join("%s | %s | %s | %s" % (s["title"], s["org"], s["url"], s["date"]) for s in sources),
    }
    for opt in ("area", "distance_center", "elevation"):
        if md.get(opt) is not None:
            meta[{"area": "sa_cty_area", "distance_center": "sa_cty_distance_center",
                  "elevation": "sa_city_elevation"}[opt]] = to_int(md[opt])

    excerpt = "%s. این گزارش، زیرساخت‌های اخیر، وعده‌های رفاهی و خواسته‌های مردم %s را با منابع محلی بررسی می‌کند." % (tagline, name)
    article = {
        "schema": "sa-county-article/1.0", "slug": slug, "registry_slug": slug, "post_type": "city",
        "name": name, "excerpt": excerpt, "meta": meta, "sources": sources,
        "seo": d["seo"], "faq": faq_items,
    }

    icon = {"green": "✅", "yellow": "⚠️", "red": "❌"}
    fr = ["# گزارش فیلتر — %s (%s)" % (name, slug), "",
          "بررسی محلی مطابق اعتبارسنج افزونهٔ درون‌ریزی شهرستان‌ها (نتیجهٔ نهایی را ابزار وردپرس نشان می‌دهد).",
          "", "| بررسی | وضعیت | نتیجه |", "|---|---|---|"]
    for lv, label, res in rows_v:
        fr.append("| %s | %s | %s |" % (label, icon[lv], res))
    notes = []
    if slug in POP_FLAGS:
        notes.append("جمعیت: متا = رجیستری master-catalog (§7). اختلاف با منابع: %s" % POP_FLAGS[slug])
    if slug in DIST_FLAGS:
        notes.append("distance_center: %s" % DIST_FLAGS[slug])
    if slug in COORD_FLAGS:
        notes.append("مختصات: از فراخوانی مدل است؛ در نقشه قابل راستی‌آزمایی است.")
    if slug in EST_FLAGS:
        notes.append("سایر ارقام: %s" % EST_FLAGS[slug])
    if notes:
        fr += ["", "## قیدها", ""]
        fr += ["- " + n for n in notes]

    return article, content, "\n".join(fr) + "\n", rows_v, health, w


if __name__ == "__main__":
    slugs = sys.argv[1:] or list(DATA.keys())
    bad = 0
    for slug in slugs:
        article, content, frep, rows_v, health, w = build(slug)
        probs = [r for r in rows_v if r[0] == "red"]
        status = "GREEN" if not probs and 1000 <= w <= 1550 else "RED"
        if status == "RED":
            bad += 1
        print("%-16s %5d w  %s %s" % (slug, w, status, probs if probs else ""))
        with zipfile.ZipFile(os.path.join(OUT, "%s.zip" % slug), "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("article.json", json.dumps(article, ensure_ascii=False, indent=2))
            z.writestr("content.html", content)
            z.writestr("filter-report.md", frep)
    print("BAD:", bad)
    for slug, old in MISSES:
        print("MISS:", slug, "|", old)
