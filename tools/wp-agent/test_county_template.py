#!/usr/bin/env python3
"""Offline tests for the county-generality pass (template 2026-11-17).

Two things the owner asked for and that must not silently regress:

  1) a county whose honest data has no «چهره‌های نام‌آور» and no coordinates
     still builds, is reported as incomplete (not silently rendered), and
     never gets a section heading printed above nothing;
  2) a body built with an old template — retired section, half marker pair,
     hand-written map block — is refused on the WRITE path (`update`), not
     only by the offline guard.

Runs with no network and no PHP: everything here is the Python path that the
agent job runner uses.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "replace_src"))

import wp_agent as wa  # noqa: E402
from replace_src import check_template as ct  # noqa: E402
from replace_src.county_page import build, source_lines  # noqa: E402
from replace_src.template import MARK_OPEN, MARK_CLOSE, Template  # noqa: E402


# Source dates belong to the evidence, not the day an old batch is rebuilt.
lines = source_lines({"a": ["الف | نهاد", "https://example.org/a"],
                      "b": {"title": "ب", "org": "نهاد", "url": "https://example.org/b",
                            "accessed_on": "۱۴۰۵/۰۸/۲۷"}}).splitlines()
assert lines[0].endswith(" | ۱۴۰۵/۰۸/۲۶") and lines[1].endswith(" | ۱۴۰۵/۰۸/۲۷")

# Two individually acceptable pages may exceed the editorial stage budget.
from unittest.mock import patch

wiki = "دانشنامه | https://FA.WIKIPEDIA.ORG/wiki/test"
assert ct.wikipedia_lines({"sa_sources": "تصویر | https://commons.wikimedia.org/wiki/File:X",
                           "sa_schema_sameas": "https://fa.wikipedia.org/wiki/شهر"}) == []
with tempfile.TemporaryDirectory(dir=HERE) as tmp:
    batch = Path(tmp)
    for name in ("a", "b"):
        (batch / f"{name}.html").write_text("")
        (batch / f"{name}.meta.json").write_text(json.dumps({"sa_sources": wiki}))
    with patch.object(ct, "check_html", return_value=[]), patch.object(ct, "check_meta", return_value=[]), patch.object(ct, "check_overlap", return_value=[]):
        assert ct.main(["guard", str(batch)]) == 1
        (batch / "b.meta.json").write_text('{"sa_sources":""}')
        assert ct.main(["guard", str(batch)]) == 0

# --- 1. a county with no notables -----------------------------------------
def county(notables=True, meta=None):
    data = {
        "id": 999, "slug": "testville", "name": "تست‌آباد",
        "tagline": "شهر آزمایشی برای گارد قالب",
        "intro": ["یک بند آغازین کوتاه برای آزمون قالب."],
        "map": ["یک بند جغرافیایی کوتاه."],
        "history": ["یک بند تاریخ."],
        "people": ["یک بند مردم."],
        "economy": ["یک بند اقتصاد."],
        "stay": ["یک بند راه رسیدن."],
        # تمپلیت منتخب (۲ آذر ۱۴۰۵): بخش پژوهش اجباری است؛ بلوک‌های h3 + پاراگراف
        "modern": [{"h": "زیرساخت و تحولات", "p": ["یک بند زیرساخت امروز.", "یک بند تغییرات شهری."]},
                   {"h": "چالش‌ها", "p": ["یک بند کمبودها."]}],
        "sources": {},
        "meta": meta if meta is not None else {"lat": "35.0", "lng": "51.0"},
    }
    if notables:
        data["notables"] = ["یک بند چهره‌ها."]
    return data


body, meta, problems = build(county(notables=False))
assert "چهره‌های نام‌آور" not in body, "a county without notables must not print the heading"
assert MARK_OPEN.format("notables") not in body
for key in ("intro", "map", "history", "people", "economy", "stay", "modern"):
    assert MARK_OPEN.format(key) in body and MARK_CLOSE.format(key) in body, key
assert not problems, problems
print("ok  county without notables builds, no empty heading")

# the guard accepts it: notables is optional, the six required sections are there
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    (d / "testville-999.html").write_text(body, encoding="utf-8", newline="")
    json.dump({"sa_cty_neighbors": "", "sa_cty_climate": "معتدل", "sa_cty_best_time": "بهار",
               "sa_cty_language": "فارسی", "sa_cty_livelihood": "کشاورزی",
               "sa_faq": json.dumps([{"q": "کجاست؟", "a": "اینجا."}] * 3, ensure_ascii=False),
               "sa_sources": "یک منبع | خبرگزاری صداوسیما | https://www.irib-news.ir/a | ۱۴۰۵/۰۸/۲۶\n"
                             "منبع دوم | خبرگزاری تسنیم | https://www.tasnimnews.com/b | ۱۴۰۵/۰۸/۲۶",
               "lat": "35.0", "lng": "51.0"},
              open(d / "testville-999.meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    found = ct.check_html(d / "testville-999.html")
    assert not [p for p in found if "notables" in p], found
    print("ok  guard tolerates a missing notables section")

    # --- 2. the write path refuses an old-template body --------------------
    old = body.replace(MARK_CLOSE.format("history"), MARK_CLOSE.format("history") + "\n\n"
                       + MARK_OPEN.format("tips") + "\n<h2>چند نکتهٔ کوچک از تست‌آباد</h2>"
                       + MARK_CLOSE.format("tips"))
    for broken, why in (
        (old, "retired"),
        (body.replace(MARK_CLOSE.format("stay"), ""), "half"),
        (body + '\n<figure id="sa-map"></figure>', "map"),
        (body.replace(MARK_OPEN.format("economy"), "").replace(MARK_CLOSE.format("economy"), ""),
         "required"),
    ):
        try:
            wa.check_county_shape(broken, "post 999: ")
        except wa.AgentError as err:
            assert why in str(err) or why == "half", (why, str(err))
            print(f"ok  write path refuses: {why}")
        else:
            raise AssertionError(f"write path accepted a body with the {why} problem")

    wa.check_county_shape(body, "post 999: ")          # clean body passes
    print("ok  write path accepts a conforming county body")

    # a non-county body (no markers) is none of this guard's business
    wa.check_county_shape("<p>متن سادهٔ یک برگه.</p>")
    print("ok  write path ignores non-county bodies")

# --- 2b. neighbour slugs must be counties the theme knows -----------------
known = ct.county_slugs()
assert known and "bonab" in known, "the theme county table did not load"
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    (d / "testville-999.html").write_text(body, encoding="utf-8", newline="")
    meta = {"sa_cty_neighbors": "bonab - غرب\nnosuchplace - شرق", "sa_cty_climate": "معتدل",
            "sa_cty_best_time": "بهار", "sa_cty_language": "فارسی", "sa_cty_livelihood": "کشاورزی",
            "sa_faq": json.dumps([{"q": "کجاست؟", "a": "اینجا."}] * 3, ensure_ascii=False),
            "sa_sources": "یک | صداوسیما | https://www.irib-news.ir/a | ۱۴۰۵/۰۸/۲۶\n"
                          "دو | تسنیم | https://www.tasnimnews.com/b | ۱۴۰۵/۰۸/۲۶",
            "lat": "35.0", "lng": "51.0"}
    json.dump(meta, open(d / "testville-999.meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    found = ct.check_meta(d / "testville-999.meta.json")
    assert any("nosuchplace" in x for x in found), found
    print("ok  a neighbour slug the theme cannot link is reported")

# --- 2c. the identity card prints only digits for the distance ------------
# دستهٔ ۹: «۲۵ تا ۳۰ کیلومتر تا اردبیل» روی صفحهٔ سرعین «۲٬۵۳۰ کیلومتر» چاپ شد،
# چون قالب هر نویسهٔ غیررقم را از این فیلد دور می‌اندازد.
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    (d / "testville-999.html").write_text(body, encoding="utf-8", newline="")
    base = {"sa_cty_neighbors": "bonab - غرب", "sa_cty_climate": "معتدل",
            "sa_cty_best_time": "بهار", "sa_cty_language": "فارسی", "sa_cty_livelihood": "کشاورزی",
            "sa_faq": json.dumps([{"q": "کجاست؟", "a": "اینجا."}] * 3, ensure_ascii=False),
            "sa_sources": "یک | صداوسیما | https://www.irib-news.ir/a | ۱۴۰۵/۰۸/۲۶\n"
                          "دو | تسنیم | https://www.tasnimnews.com/b | ۱۴۰۵/۰۸/۲۶",
            "lat": "35.0", "lng": "51.0"}
    for value, refused in (("۲۵ تا ۳۰ کیلومتر تا اردبیل", True), ("حدود ۴۵ کیلومتر", True),
                           ("۲۸", False), ("28", False), ("", False)):
        meta = dict(base, sa_cty_distance_center=value)
        json.dump(meta, open(d / "testville-999.meta.json", "w", encoding="utf-8"), ensure_ascii=False)
        found = [x for x in ct.check_meta(d / "testville-999.meta.json") if "distance" in x]
        assert bool(found) is refused, (value, found)
    print("ok  a distance the identity card would glue into one number is refused")

# --- 3. ordering still comes from the registry only -----------------------
t = Template("تست‌آباد", tagline="آزمون")
t.section("intro", ["آغاز"])
t.section("map", ["جغرافیا"])
t.section("stay", ["زودتر از موعد"])          # written before history/people/economy
t.section("history", ["تاریخ"])
t.section("people", ["مردم"])
t.section("economy", ["اقتصاد"])
t.section("modern", [("زیرساخت", ["بند زیرساخت."])])
try:
    t.finish()
except ValueError as err:
    assert "order" in str(err), err
    print("ok  registry still owns the order")
else:
    raise AssertionError("out-of-order sections were accepted")

# --- 3b. the selected template (۲ آذر ۱۴۰۵): `modern` is required --------------------
t3 = Template("تست‌آباد", tagline="آزمون")
t3.intro(["آغاز"]); t3.map(["جغرافیا"]); t3.history(["تاریخ"])
t3.people(["مردم"]); t3.economy(["اقتصاد"]); t3.stay(["راه"])
try:
    t3.finish()
except ValueError as err:
    assert "modern" in str(err), err
    print("ok  finish() refuses a page without the research section")
else:
    raise AssertionError("a page without `modern` was accepted")
from template import REQUIRED_IDS as _REQ, WORD_BUDGET as _WB  # noqa: E402
assert "modern" in ct.REQUIRED and "modern" in _REQ and "modern" not in ct.OPTIONAL and "modern" not in _WB
print("ok  the legacy guard demands modern and leaves its word count free")

# --- 4. the v3 model (۲ آذر ۱۴۰۵): modern + food, and never a table --------
from template import OPTIONAL_IDS, WORD_BUDGET  # noqa: E402

t = Template("تست‌آباد", tagline="آزمون")
t.intro(["آغاز"]); t.map(["جغرافیا"]); t.history(["تاریخ"])
t.people(["مردم"]); t.economy(["اقتصاد"]); t.stay(["راه"])
t.modern([("زیرساخت", ["بند زیرساخت."]), ("نقد", ["بند نقد."])])
t.food(["خوراک محلی."])
t.finish()
v3 = t.marked_body()
assert MARK_OPEN.format("modern") in v3 and MARK_OPEN.format("food") in v3
assert v3.index(MARK_OPEN.format("stay")) < v3.index(MARK_OPEN.format("modern"))
assert v3.index(MARK_OPEN.format("modern")) < v3.index(MARK_OPEN.format("food"))
print("ok  v3 sections build in registry order (stay → modern → food)")

# a block with no paragraphs is skipped, never rendered as an empty heading
t2 = Template("تست‌آباد", tagline="آزمون")
t2.intro(["آغاز"]); t2.map(["جغرافیا"]); t2.history(["تاریخ"])
t2.people(["مردم"]); t2.economy(["اقتصاد"]); t2.stay(["راه"])
t2.modern([("زیرساخت", ["بند زیرساخت."]), ("خالی", [])])
t2.finish()
assert "خالی" not in t2.marked_body()
print("ok  an empty modern block writes no heading")

# the no-tables rule: any of these in the body is a failure
for bad, label in (("<table><tr><td>x</td></tr></table>", "<table>"),
                   ("<p>الف | ب</p>", "pipe"),
                   ('<!-- wp:table --><figure></figure><!-- /wp:table -->', "table block")):
    assert ct.check_tables(bad), label
assert ct.check_tables("<p>فهرست گلوله‌ای، بدون جدول.</p>") == []
print("ok  the no-tables rule refuses tables, pipes and table blocks")

# the write path refuses a table too, not only the offline guard
try:
    wa.check_county_shape(v3 + "<table><tr><td>x</td></tr></table>", "post 999: ")
except wa.AgentError as err:
    assert "table" in str(err).lower(), err
    print("ok  write path refuses a table in a county body")
else:
    raise AssertionError("write path accepted a table")

# the budget check is v3-only: a v2 page (no modern) is never judged by it
def sec(k, w):
    return (MARK_OPEN.format(k) + "<h2>t</h2><p>" + ("کلمه " * w) + "</p>"
            + MARK_CLOSE.format(k))
thin_v3 = "".join(sec(k, w) for k, w in
                  [("intro", 180), ("map", 250), ("history", 300), ("people", 250),
                   ("economy", 40), ("stay", 300), ("modern", 350)])
assert any("economy" in p for p in ct.check_budget(thin_v3))
v2_page = "".join(sec(k, w) for k, w in
                  [("intro", 180), ("map", 250), ("history", 300), ("people", 250),
                   ("economy", 40), ("stay", 300)])
assert ct.check_budget(v2_page) == []
print("ok  the v3 word budget judges v3 pages only")

# the legacy `-city` alias is a real slug for the neighbour chips
known = ct.county_slugs()
assert "tehran" in known and "tehran-city" in known
assert "nosuchplace" not in known
print("ok  neighbour slugs accept the -city alias the renderer resolves")


# ارجاع‌های پانویس نباید به شکل «الگوی ماشینی» به نگهبان نثر برسند.
# باگ واقعی ۱۴۰۵/۰۹/۱۰: `<sup class="sa-cite"><a>1</a></sup>` تگ‌برداری می‌شد و
# شماره‌ها به آغاز جمله می‌چسبیدند («2 1»)؛ نگهبان نثر آن را تکرار آغاز جمله
# می‌خواند و صفحهٔ سالم را رد می‌کرد. رفع: هم `check_template.py` و هم
# `wp_agent.check_banned` ارجاع‌ها را پیش از سنجش حذف می‌کنند.
# بازسازی هندسی همان باگ: چند جمله با ارجاع در پایانشان، به‌قدری که از سقف ۸٪
# بگذرد. متن پایه از صفحهٔ واقعی مینودشت گرفته نشده (تست نباید به outbox وابسته
# باشد)؛ به‌جایش جمله‌های یکتا ساخته می‌شود و ارجاع‌ها روی همه می‌نشیند.
CITE = '<sup class="sa-cite"><a href="https://example.org/{n}">{n}</a></sup>'
SUBJECTS = [
    "آبشار پلکانی لوه حوضچه‌های سرد دارد و تابستان مسافر می‌گیرد",
    "کشت برنج دشت با کم‌آبی محدود شده و باغ مرکبات دامنه جایش را گرفته",
    "پارک ملی گلستان پلنگ و خرس قهوه‌ای را در جنگل هیرکانی نگه می‌دارد",
    "عسل جنگلی و ابریشم دست‌بافت سوغات بازار محلی مینودشت است",
    "راه آسفالت روستاها در بارش سنگین زیر آب می‌رود و تردد می‌بندد",
    "درمانگاه شبانه‌روزی و یک آمبولانس تنها امکانات درمانی بخش است",
    "مهمان‌پذیر ساده صبحانهٔ نان تازه و پنیر محلی سرو می‌کند",
    "خانه‌های خشتی بافت قدیم سقف چوبی و ایوان رو به حیاط دارند",
    "زائران مشهد در ترمینال شهر توقف کوتاه و چای می‌نوشند",
    "کارگاه ابریشم‌بافی چند دستگاه قدیمی و دو بافندهٔ بازنشسته دارد",
    "قنات قدیم آب باغ‌های حاشیه را تأمین می‌کرد و امروز کم‌آب شده",
    "جمعیت جوان شهر مدرسه‌های تازه و کوچه‌های پررفت‌وآمد دارد",
    "بازار هفتگی شنبه‌ها در میدان مرکزی برپا می‌شود و محصول روستا می‌آورد",
    "پل تاریخی غزنوی از دورهٔ قاجار مانده و آجرهایش هنوز پابرجاست",
    "کاخ خوش‌ییلاق در دامنهٔ جنگل بازدیدکنندهٔ تعطیلات را جذب می‌کند",
    "زیتون‌تپه درختی هزارساله دارد که تنه‌اش را مردم با پارچه می‌بندند",
    "آبشار شیرآباد غاری کنار خود دارد که مسیرش سنگ‌لاخ و پرشیب است",
    "قلعهٔ موران روی قله سه کیلومتر زمین صاف برای استقرار داشته",
    "استخر گل رامیان عمقی میان چهل‌وچهار تا هشتاد متر دارد و آبش می‌جوشد",
    "قره‌تکن نام قدیمی آزادشهر بود و پیش از انقلاب شاهپسند خوانده می‌شد",
    "هم‌زیستی سنی و شیعه در کلاله بازار و مدرسه را شریک کرده است",
    "ابریشم کلاله در دورهٔ پهلوی رونق داشت و امروز کارگاه‌های کمی مانده",
    "مختوم‌قلی فراغی در حاجی‌قوشان زاده شد و آرامگاهش زیارتگاه ترکمن‌هاست",
    "گوسفند دالاق نژاد گوشتی ترکمن است و شکرپوست می‌شود",
    "تالاب گمیشان زمستان‌گذرانی پرندگان مهاجر را پشتیبانی می‌کند",
]
# هندسهٔ واقعی: ارجاع پس از جمله و پیش از نقطه می‌آید، پس شماره‌ها به آغاز
# جملهٔ بعدی می‌چسبند («1 2») و نگهبان آن را تکرار آغاز جمله می‌خواند.
# در صفحهٔ واقعی چند پاراگراف به یک منبع مشترک ارجاع می‌دهند، پس همان جفت
# شماره («2 1») چند بار تکرار می‌شود و از سقف ۸٪ می‌گذرد. اینجا همان الگو.
cited = "".join(
    "<p>" + t + "." + (CITE.format(n=1) + CITE.format(n=2) if i % 3 == 0 else "")
    + "</p>"
    for i, t in enumerate(SUBJECTS)
)

from prose_guard import check as _pg
import re as _re

_naive = _pg(cited)
# ترتیب اعداد به ترتیب ارجاع‌ها بستگی دارد؛ مهم این است که آغاز جمله
# «عدد عدد» باشد، نه واژهٔ فارسی.
assert _naive["metrics"]["repeat_opener"]["phrase"] in {"1 2", "2 1"}, _naive["metrics"]
assert _naive["metrics"]["repeat_opener"]["count"] >= 3, _naive["metrics"]
assert not _naive["ok"], "fixture باید نگهبان نثر خام را رد کند"

_clean = _re.sub(r'<sup class="sa-cite">.*?</sup>', "", cited, flags=_re.S)
assert _pg(_clean)["ok"], _pg(_clean)["problems"]
print("ok  citation markers are stripped before the prose guard sees them")

# ---------------------------------------------------------------- نگهبان صدا
# دستور مالک ۱۴۰۵/۰۹/۱۷: هیچ استناد درون‌متنی («به گفتهٔ»، «به گزارش»، «به معرفی»،
# «همان منبع»، «به نقل از»، نام خبرگزاری یا رسانه) در بدنهٔ صفحه نمی‌آید.
import sys as _sys

_sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent / "replace_src"))
from check_template import check_voice as _voice  # noqa: E402

_BANNED_SAMPLES = [
    ("به گفتهٔ", "<p>به گفتهٔ یکی از اهالی، بازار شهر قدیمی‌تر از آن است که فکر می‌کنید.</p>"),
    ("به گزارش", "<p>به گزارش خبرگزاری مهر، پروژهٔ آب‌رسانی نیمهٔ دوم سال بهره‌برداری می‌شود.</p>"),
    ("به معرفی", "<p>به معرفی سایت گردشگری استان، این باغ یکی از قدیمی‌ترین باغ‌های منطقه است.</p>"),
    ("همان منبع", "<p>همان منبع می‌گوید شمار گردشگران امسال دو برابر شده است.</p>"),
    ("نام رسانه", "<p>ایسنا نوشت افتتاح بیمارستان تا پایان سال انجام می‌شود.</p>"),
]
for label, html in _BANNED_SAMPLES:
    problems = _voice(html)
    assert any(label in p for p in problems), (label, problems)

_CLEAN = (
    "<p>بازار شهر قدیمی‌تر از آن است که فکر می‌کنید و سقف‌های خشتی‌اش هنوز باران را رد می‌کنند.</p>"
    "<p>جشنوارهٔ گردو به معرفی برند گردوی شهرستان و جذب گردشگر پاییزی کمک کرده است.</p>"
)
assert _voice(_CLEAN) == [], _voice(_CLEAN)
print("ok  voice guard blocks in-text attribution and outlet names")

print("\nOK: county template (generality pass)")
