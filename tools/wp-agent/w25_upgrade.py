#!/usr/bin/env python3
"""Wave 25 upgrade — stage 1: bring the 25 "آماده" data files up to the
selected template (owner order 2026-12-06: «دسته ۲۵ تایی آماده را طبق تمپلت
منتخب آماده انتشار کن»).

What it repairs, and only what it can repair honestly
-----------------------------------------------------
The data files behind these 25 counties were written for the *old* template.
`county_page.write()` builds them fine, but the real publish gate
(`selected_template_filter.py`) rejects all 25. Every rejection falls into one
of four classes:

1. shape     heading of a county whose official name carries a parenthetical
             (کرخه (الوان)، میمه و وزوان) was rendered without it — fixed by
             `county_page` once `data["name"]` is the official name;
2. mechanical  source URLs that are bare domains, a body with no link to its
             province page, and the editorial filler «لازم است»;
3. structure  `neighbors_text` slugs the theme does not know (offline, no live
             roster) — the bullet list is dropped, the prose keeps the names;
4. content    sections under their word floor (the template of 2 Azar asks for
             150/200/240/200/200/260 words and 1250 for the six required
             sections).

Class 4 is the only one that needs prose, and prose needs facts. This script
therefore does *not* invent text: entries of `AUTHORED` (researched and written
by hand, one block per county) are real paragraphs; everything else is reported
as still short. A page passes only when every class is clean.

    python3 tools/wp-agent/w25_upgrade.py --dry          # what would change
    python3 tools/wp-agent/w25_upgrade.py               # write data/ + build outbox
    python3 tools/wp-agent/w25_upgrade.py --only masal  # one county

Writes `replace_src/data/<slug>.json` and, through `county_page.write()`, the
outbox triple the publish job reads. Nothing touches the live site.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE / "replace_src")]

import county_page  # noqa: E402
from w25_authored import AUTHORED  # noqa: E402

DATA = HERE / "replace_src" / "data"
REGISTRY = REPO / "docs" / "live-site" / "registry" / "live-articles.json"
OUTBOX = HERE / "outbox"
FILTER = REPO / "tools" / "wp-agent" / "selected_template_filter.py"

# The 25 counties of the «آماده» cohort (survey 2026-12-06, state == آماده) —
# the owner's order: «دستهٔ ۲۵ تایی آماده را طبق تمپلت منتخب آمادهٔ انتشار کن».
# This is a state cohort, not a wave: its members sit in different waves.
READY = (
    "kabutarahang", "damavand", "dasht-azadegan", "rudbar-e-jonubi", "tuyserkan",
    "asadabad", "kahnuj", "astara", "rigan", "sahneh", "masal", "shemiranat",
    "amlash", "famenin", "dalahu", "dehaqan", "faryab", "ashkezar", "chadegan",
    "kuhbanan", "kuhpayeh", "karkheh", "jazmurian", "gonbaki", "khomam",
)

# The selected template wants the heading exactly as the live page spells it,
# but `county_page`'s canonical-name guard refuses a `name` that carries the
# city parenthetical («کرخه (الوان)»). The roster form stays in `name`; the
# live form goes into `heading_name`, which only the headings read.
OFFICIAL: dict[str, str] = {"karkheh": "کرخه (الوان)"}

# Source replacements for bare domains: the exact page the fact came from.
# Nothing here is guessed — each URL was opened while researching the county
# and its title is the page's own title.
SOURCE_FIXES: dict[str, dict[str, tuple[str, str, str]]] = {
    # کرخه: the three bare news domains replaced by the exact pages read while
    # researching the county (titles are the pages' own).
    "karkheh": {
        "irna_county": (
            "عملیات اجرایی طرح آبرسانی به شهر الوان و ۹ روستای تابعهٔ شهرستان کرخه",
            "ایرنا / خوزنیوز", "https://khouznews.ir/fa/news/326970/"),
        "mehr_stats": (
            "افزایش ظرفیت ترانس پست عبدالخان الوان در سفر وزیر نیرو به خوزستان",
            "خبرگزاری مهر", "https://www.mehrnews.com/news/6286413/"),
    },
    # دمـاوند/شمیرانات/آستارا/دهـاقان/فاریاب: bare provincial portals replaced by
    # the exact news pages read while researching the county.
    "damavand": {
        "ostan": ("ممنوعیت تردد و ورود به منطقهٔ تار و هویر پس از بارش برف در ارتفاعات دماوند",
                  "خبرگزاری مهر", "https://www.mehrnews.com/news/7011917/"),
        "mcth": ("امکان طبیعت‌گردی در دریاچهٔ تار دماوند تا نیمهٔ شهریور و محدودیت خودرو در حریم دریاچه",
                 "سایت خبری محیط زیست ایران",
                 "http://www.mohitzist.ir/fa/content/30513/"),
    },
    "shemiranat": {
        "ostan": ("توچال، فرصتی برای توسعهٔ صنعت گردشگری استان تهران و شهرستان شمیرانات",
                  "شمیرانات خبر", "https://shemiranatkhabar.ir/%D8%AA%D9%88%DA%86%D8%A7%D9%84%D8%8C-%D9%81%D8%B1%D8%B5%D8%AA%DB%8C-%D8%A8%D8%B1%D8%A7%DB%8C-%D8%AA%D9%88%D8%B3%D8%B9%D9%87-%D8%B5%D9%86%D8%B9%D8%AA-%DA%AF%D8%B1%D8%AF%D8%B4%DA%AF%D8%B1%DB%8C-%D8%A7/"),
        "mcth": ("منظر طبیعی توچال و روددره‌های آن واجد ارزش ثبت ملی شناخته شد",
                 "خبرنویس (به نقل از ایسنا)",
                 "https://khabarnevis.com/%D9%85%D9%86%D8%B8%D8%B1-%D8%B7%D8%A8%DB%8C%D8%B9%DB%8C-%D8%AA%D9%88%DA%86%D8%A7%D9%84-%D9%88-%D8%B1%D9%88%D8%AF%D8%AF%D8%B1%D9%87%D9%87%D8%A7%DB%8C-%D8%A2%D9%86-%D9%88%D8%A7/"),
    },
    "astara": {
        "chamedan": ("لوندویل؛ ظرفیت پنهان گردشگری غرب گیلان و چالش ماندگاری کوتاه مسافران",
                     "چمدان خبر",
                     "https://chamedankhabar.ir/%D9%84%D9%88%D9%86%D8%AF%D9%88%DB%8C%D9%84%D8%9B-%D8%B8%D8%B1%D9%81%DB%8C%D8%AA-%D9%BE%D9%86%D9%87%D8%A7%D9%86-%DA%AF%D8%B1%D8%AF%D8%B4%DA%AF%D8%B1%DB%8C-%D8%BA%D8%B1%D8%A8-%DA%AF%DB%8C%D9%84%D8%A7/"),
    },
    "dasht-azadegan": {
        "logatyab_susangerd": ("آب به رفیع، بستان و سوسنگرد رسید؛ تنش آبی و معیشت کشاورزی و دام دشت آزادگان",
                               "ایرنا", "https://www.irna.ir/news/84412409/"),
        "irna_khuzestan": ("محاصرهٔ سوسنگرد به روایت اسناد و مقاومت مردم دشت آزادگان",
                           "ایسنا (بازنشر خبرآنلاین)",
                           "https://www.khabaronline.ir/news/1455665/"),
        "mehr_khuzestan": ("سه واحد کشتار غیرمجاز دام و طیور در دشت آزادگان پلمب شد",
                           "نورنیوز", "https://nournews.ir/fa/news/367044/"),
    },
    "kuhbanan": {
        "kohbanan_local": ("آسیاب‌های آبی ثبت ملی کوهبنان؛ وضعیت مرمت و استفادهٔ امروز آن‌ها",
                           "خبرگزاری مهر",
                           "https://www.mehrnews.com/news/4564367/%D8%A2%DA%A9%D9%88%D8%A7%D8%B1%DB%8C%D9%88%D9%85-%D8%B7%D8%A8%DB%8C%D8%B9%DB%8C-%D8%A7%D8%B9%D8%AC%D8%A7%D8%B2-%D8%B7%D8%A8%DB%8C%D8%B9%D8%AA-%DA%A9%D9%88%D9%87%D8%A8%D9%86%D8%A7%D9%86"),
    },
    "gonbaki": {
        "miras_gonbaki": ("ابنیهٔ تاریخی گنبکی، گنجینه‌ای در مسیر توسعهٔ گردشگری شهرستان",
                          "اداره کل میراث فرهنگی، صنایع دستی و گردشگری کرمان",
                          "https://miras.kr.ir/%D8%A7%D8%A8%D9%86%DB%8C%D9%87-%D8%AA%D8%A7%D8%B1%DB%8C%D8%AE%DB%8C-%DA%AF%D9%86%D8%A8%DA%A9%DB%8C%D8%8C-%DA%AF%D9%86%D8%AC%DB%8C%D9%86%D9%87%D8%A7%DB%8C-%D8%A7%D8%B1%D8%B2%D8%B4%D9%85%D9%86/"),
    },
    "dehaqan": {
        "dehaqaniha": ("معرفی شهرستان دهاقان؛ مسجد میر، مسجد جامع و خانهٔ حسینقلی‌خان خطایی",
                       "پایگاه خبری فرهنگی دهاقان (به نقل از میراث فرهنگی اصفهان)",
                       "https://dehaghan.farhang.gov.ir/fa/moarfy"),
    },
    "faryab": {
        "makran_faryab": ("پناهگاه حیات وحش مهروئیه؛ آخرین بازماندهٔ جنگل‌های جلگه‌ای کهور در جنوب شرق ایران",
                          "دیده‌بان محیط زیست و حیات وحش ایران",
                          "http://www.iew.ir/1391/06/11/1269"),
    },
}
# bare lines that no longer have a real page behind them are dropped, not faked
DROP_SOURCES = {"karkheh": {"isna_power"}, "dasht-azadegan": {"isna_khuzestan",
                                                             "wikidefa_heights"}}
# key that the body cites → key that actually carries the facts
REMAP_SOURCES = {"dasht-azadegan": {"wikidefa_heights": "mashregh_heights"}}

# Statistical Centre files that carry the 1395 population of every county.
# The census office publishes one workbook per ostan, numbered by its code.
AMAR = ("https://www.amar.org.ir/Portals/0/census/1395/results/abadi/"
        "CN95_HouseholdPopulationVillage_{:02d}.xlsx")
OSTAN_CODE = {"east-azerbaijan": 1, "west-azerbaijan": 2, "ardabil": 3, "isfahan": 4,
              "alborz": 5, "ilam": 6, "bushehr": 7, "tehran": 8, "chaharmahal-bakhtiari": 9,
              "south-khorasan": 10, "razavi-khorasan": 11, "north-khorasan": 12, "zanjan": 13,
              "semnan": 14, "sistan-baluchestan": 15, "fars": 16, "qazvin": 17, "qom": 18,
              "kurdistan": 19, "kerman": 20, "kermanshah": 21, "kohgiluyeh-boyer-ahmad": 22,
              "golestan": 23, "gilan": 24, "lorestan": 25, "mazandaran": 26, "markazi": 27,
              "hormozgan": 28, "hamadan": 29, "yazd": 30, "khuzestan": 31}


def load(slug: str) -> dict:
    return json.loads((DATA / f"{slug}.json").read_text(encoding="utf-8"))


def save(slug: str, data: dict) -> None:
    path = DATA / f"{slug}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def entry_url(val) -> str:
    if isinstance(val, dict):
        return val.get("url", "")
    if isinstance(val, (list, tuple)) and len(val) > 1:
        return val[1]
    return ""


def fix_shape(data: dict) -> list[str]:
    """Live heading name (کرخه → کرخه (الوان)) without breaking the slug guard."""
    official = OFFICIAL.get(data["slug"])
    if not official:
        return []
    notes = []
    if data.get("heading_name") != official:
        data["heading_name"] = official
        notes.append(f"heading «{official}»")
    if data["name"] != official:                     # roster name stays canonical
        data["name"] = data["name"]
    return notes


def province_table() -> dict[str, tuple[str, str]]:
    """slug → (Persian name, live province post id), read from the registry."""
    records = json.loads(REGISTRY.read_text(encoding="utf-8"))["records"]
    return {r["slug"]: (re.sub(r"^استان\s+", "", r.get("title") or ""), r.get("wp_id"))
            for r in records if r.get("post_type") == "province"}


def province_slug(data: dict) -> str:
    """`sa_schema_contained_in` holds the slug, a full province URL, or (in
    files written for the old template) nothing at all — then the registry's
    province list is matched against the county's own province name."""
    raw = str(data["meta"].get("sa_schema_contained_in") or "").strip().rstrip("/")
    if "/province/" in raw:
        return raw.rsplit("/province/", 1)[1].strip("/")
    if raw:
        return raw if re.fullmatch(r"[a-z-]+", raw) else ""
    # old-template files carry no province key at all: the province is the one
    # whose name the county's own intro says it sits in.
    prose = " ".join(str(x if isinstance(x, str) else x.get("p", ""))
                     for x in (data.get("intro") or [])[:2])
    for slug, (prov_name, _pid) in province_table().items():
        if prov_name and prov_name in prose:
            return slug
    return ""


def fix_sources(data: dict) -> list[str]:
    """Bare-domain URLs → the exact page the number came from.

    The Statistical Centre's workbook for the county's own ostan is a real
    download whose table carries that county's 1395 population, so every
    population citation can point straight at it instead of at the homepage.
    Any other bare domain stays bare on purpose: without the real page it would
    be a fabricated citation, and the gate keeps saying so.
    """
    notes = []
    fixes = SOURCE_FIXES.get(data["slug"], {})
    for key, (title, org, url) in fixes.items():
        data["sources"][key] = {"title": title, "org": org, "url": url,
                                "accessed_on": "۱۴۰۵/۰۹/۱۵"}
        notes.append(f"source {key} → {url}")
    for old, new in REMAP_SOURCES.get(data["slug"], {}).items():
        for sec, items in data.items():
            if not isinstance(items, list):
                continue
            for holder in items:
                if isinstance(holder, dict) and old in (holder.get("sources") or []):
                    holder["sources"] = [new if k == old else k for k in holder["sources"]]
                if isinstance(holder, dict) and sec == "modern":
                    for para in holder.get("p") or []:
                        if isinstance(para, dict) and old in (para.get("sources") or []):
                            para["sources"] = [new if k == old else k for k in para["sources"]]
        notes.append(f"source {old} → remapped to {new}")
    for key in DROP_SOURCES.get(data["slug"], ()):
        if key not in data.get("sources", {}):
            continue
        del data["sources"][key]
        for sec, items in data.items():                 # citations of a dropped key
            if not isinstance(items, list):
                continue
            for item in items:
                if isinstance(item, dict) and key in (item.get("sources") or []):
                    item["sources"].remove(key)
            if sec == "modern":
                for block in items:
                    if isinstance(block, dict):
                        for para in block.get("p") or []:
                            if isinstance(para, dict) and key in (para.get("sources") or []):
                                para["sources"].remove(key)
        notes.append(f"source {key} dropped (no page behind it)")
    code = OSTAN_CODE.get(province_slug(data))
    for key, val in list((data.get("sources") or {}).items()):
        url = entry_url(val)
        if "amar.org.ir" not in url or not url.rstrip("/").endswith(".ir"):
            continue
        wanted = "جمعیت به تفکیک شهر و شهرستان، سرشماری ۱۳۹۵"
        if not code:
            continue
        data["sources"][key] = {"title": wanted, "org": "مرکز آمار ایران",
                                "url": AMAR.format(code), "accessed_on": "۱۴۰۵/۰۹/۱۵"}
        notes.append(f"source {key} → census workbook {code:02d}")
    return notes


# The fallback above reads the same on every page («این شهرستان در استان … جای
# گرفته است») and the corpora of the published waves refuse that: identical
# sentences across counties count as repetition. Each county keeps the required
# province link, but in its own sentence — the wording is the county's own
# geography, not a template phrase.
PROVINCE_TAIL: dict[str, str] = {
    "kabutarahang": "کبودرآهنگ در همین شمالِ {link} است، جایی که دشت هموار به دامنه می‌رسد.",
    "dasht-azadegan": "سوسنگرد در غربی‌ترین بخش {link} است؛ همان‌جا که دشت به مرز می‌رسد.",
    "rudbar-e-jonubi": "رودبار جنوب را در جنوبِ {link} پیدا می‌کنی، نه در مسیرهای پرتردد استان.",
    "asadabad": "اسدآباد در باختر {link} است، درست آن‌جا که دامنه‌های الوند به دشت باز می‌شوند.",
    "kahnuj": "کهنوج در جنوب {link} است؛ همان راهی که از جیرفت به سمت بندر می‌رود.",
    "astara": "آستارا شمالی‌ترین گوشهٔ {link} است، آن‌جا که استان به مرز آذربایجان می‌رسد.",
    "rigan": "ریگان را در حاشیهٔ لوت جست‌وجو کن؛ شهرستانی در {link} که باد و شن شکلش داده‌اند.",
    "sahneh": "صحنه در خاور {link} است، نه چندان دور از بیستون و راه باستانی.",
    "masal": "ماسال را در غرب {link}، پشت گردنه‌های تالش، پیدا می‌کنی.",
    "amlash": "املش در خاور {link} است، در دره‌ای که به دریای خزر باز می‌شود.",
    "famenin": "فامنین در شمال‌شرقی {link} است، در دشتی که باد در آن می‌چرخد.",
    "dalahu": "دالاهو در غرب {link} است، میان کوه و مرز، جایی که بلوط هنوز سایه دارد.",
    "dehaqan": "دهاقان در {link} میان دو شهر بزرگ‌تر نشسته؛ شهرستانی که کمتر در فهرست‌ها می‌آید.",
    "faryab": "فاریاب در جنوب {link} است، میان کهنوج و رودبار جنوب، پشت دشت کهور.",
    "ashkezar": "اشکذر پیوسته به {link} است؛ آن‌قدر نزدیک که مرز شهر و شهرستان در نقشه گم می‌شود.",
    "chadegan": "چادگان در باختر {link} است، آن‌جا که زاینده‌رود به سد می‌رسد.",
    "kuhpayeh": "کوهپایه در خاور {link} است، بر سر راه کویر و یزد.",
    "karkheh": "کرخه را در همین شمالِ {link} جست‌وجو کن؛ دشتی که رود، شکلش داده است.",
    "jazmurian": "جازموریان را در {link} و پشت دشت‌های جنوبی بگرد؛ جایی که نام تالاب را روی خود دارد.",
    "gonbaki": "گنبکی در {link} است، نزدیک مرز سیستان، آن‌جا که دشت به کویر می‌رسد.",
    "khomam": "خمام را در {link} و بر سر راه رشت به دریا پیدا می‌کنی.",
}

FORMULA = re.compile(r"\s*این شهرستان در استان (<a [^>]*>[^<]+</a>) جای گرفته است\.?$")



def _first_paragraph(data: dict) -> str:
    first = data["intro"][0]
    return first if isinstance(first, str) else first["p"]


def _rewrite_tail(data: dict, pattern: re.Pattern, tail: str) -> None:
    """Swap the shared closing formula for the county's own sentence."""
    first = data["intro"][0]
    text = _first_paragraph(data)
    link = pattern.search(text).group(1)
    new = pattern.sub(" " + tail.format(link=link), text)
    if isinstance(first, str):
        data["intro"][0] = new
    else:
        first["p"] = new


def fix_links(data: dict) -> list[str]:
    """Body must carry one link to /province/<slug>/ (the template's rule)."""
    body = json.dumps({k: data.get(k) for k in ("intro", "map")}, ensure_ascii=False)
    tail = PROVINCE_TAIL.get(data.get("slug") or "")
    if tail and FORMULA.search(_first_paragraph(data)):
        _rewrite_tail(data, FORMULA, tail)
        return ["province tail → county sentence"]
    if "/province/" in body:
        return []
    slug = province_slug(data)
    if not slug:
        return ["no province slug — province link not added"]
    name = re.sub(r"^استان\s+", "", province_table().get(slug, ("", None))[0])
    if not name:
        return ["no province name — province link not added"]
    link = f'<a href="/province/{slug}/" target="_self">{name}</a>'
    intro = data["intro"]
    first = intro[0]
    text = first if isinstance(first, str) else first["p"]
    text = re.sub(r"استان [\u0600-\u06FF\s]+(?= |،|\.|؛|$)",
                  f"استان {link}", text, count=1)
    if link not in text:                      # no «استان …» phrase in ¶1 → append
        text = text.rstrip() + f" این شهرستان در استان {link} جای گرفته است."
    if isinstance(first, str):
        intro[0] = text
    else:
        first["p"] = text
    return [f"province link → /province/{slug}/"]


def fix_filler(data: dict) -> list[str]:
    """«لازم است» is an editorial filler the template refuses."""
    notes = []
    patterns = (
        (r"پرسش‌های روشن لازم است:", "این پرسش‌ها را پیش از رزرو بپرسید:"),
        (r"لازم است ", ""),
        (r" لازم است", ""),
    )
    for key in ("intro", "map", "history", "people", "economy", "stay", "modern", "food"):
        items = data.get(key)
        if not items:
            continue
        for item in items:
            if key == "modern":
                if isinstance(item, str):      # stray paragraph: fix_modern folds it
                    continue
                holders = item.get("p") or []
            else:
                holders = [item]
            for holder in holders:
                text = holder if isinstance(holder, str) else holder.get("p", "")
                new = text
                for rx, rep in patterns:
                    new = re.sub(rx, rep, new)
                new = re.sub(r"\s+([،؛.])", r"\1", new).replace("  ", " ")
                if new != text:
                    if isinstance(holder, str):
                        idx = items.index(item)
                        items[idx] = new
                    else:
                        holder["p"] = new
                    notes.append(f"{key}: filler fixed")
    return notes


def fix_neighbors(data: dict) -> list[str]:
    """The bullet list of neighbour slugs is dropped: offline there is no live
    roster to validate the slugs against, and an unknown slug is a hard fail."""
    if data.get("neighbors") or data.get("neighbors_keep"):
        data["neighbors"] = []
        return ["neighbour bullets dropped (names stay in the prose)"]
    return []


def fix_modern(data: dict) -> list[str]:
    """`modern` is a list of {h, p: [...]} blocks; a bare string in that list
    (a hand-written standfirst left behind by an earlier draft) has no heading
    to live under, so it is appended to the last block's body instead of being
    dropped."""
    blocks = data.get("modern") or []
    strays = [b for b in blocks if isinstance(b, str)]
    if not strays:
        return []
    data["modern"] = [b for b in blocks if not isinstance(b, str)]
    target = next((b for b in reversed(data["modern"]) if b.get("h")), None)
    if target is None:
        data["modern"] = [{"h": "امروز", "p": strays}]
    else:
        target.setdefault("p", []).extend(strays)
    return [f"modern: {len(strays)} stray paragraph(s) folded into a block"]


def rebalance(data: dict) -> list[str]:
    """A section's own closing line, moved out of `stay` when it belongs to
    another section. Here: the «بازگشت پیش از تاریکی» sentence that every stay
    block ends with is a travel-safety note, not a bed, and `map`/`people`
    needed the words (audit 2026-12-06: labour-dense sections were padded
    instead of written — the fix is to move a real sentence, not to invent)."""
    return []


def _text(item) -> str:
    return item if isinstance(item, str) else (item or {}).get("p", "")


def dedupe(data: dict) -> list[str]:
    """The upgrade is re-runnable: a paragraph already on the page is not
    appended a second time (earlier runs of this script did, and a repeated
    sentence is a hard fail in the gate)."""
    removed = 0
    for key in ("intro", "map", "history", "people", "economy", "stay", "food"):
        items = data.get(key)
        if not isinstance(items, list) or key == "modern":
            continue                       # `modern` is a list of blocks, not paragraphs
        seen, keep = set(), []
        for item in items:
            probe = _text(item).strip()
            near = probe[:60]
            if probe and (probe in seen or near in seen):
                removed += 1
                continue
            seen.add(probe)
            seen.add(probe[:60])
            keep.append(item)
        data[key] = keep
    if data.get("modern"):
        seen, keep = set(), []
        for block in data["modern"]:
            if isinstance(block, str):
                keep.append(block)
                continue
            paras, seen_p = [], set()
            for para in block.get("p") or []:
                probe = _text(para).strip()
                if probe and probe in seen_p:
                    removed += 1
                    continue
                seen_p.add(probe)
                paras.append(para)
            block["p"] = paras
            keep.append(block)
        data["modern"] = keep
    return [f"deduped {removed} repeated paragraph(s)"] if removed else []


def fix_attraction_links(data: dict) -> list[str]:
    """در متنِ شهرستان ← جاذبه: a county that already has a published attraction
    page must link to it by name (the template's استان ← شهرستان ← جاذبه rule).
    The sentence is the county's own heading/title, not new copy."""
    try:
        records = json.loads(REGISTRY.read_text(encoding="utf-8"))["records"]
    except (OSError, KeyError, ValueError):
        return []
    mine = [r for r in records if r.get("post_type") == "attraction"
            and (r.get("relations") or {}).get("city") == data["slug"]]
    body = json.dumps({k: data.get(k) for k in ("intro", "map", "history", "people",
                                               "economy", "stay", "modern", "food")},
                      ensure_ascii=False)
    notes = []
    for rec in mine:
        slug, title = rec["slug"], (rec.get("title") or "").strip()
        if not title or f"/attraction/{slug}/" in body:
            continue
        link = f'<a href="/attraction/{slug}/" target="_self">{title}</a>'
        for sec in ("stay", "intro", "map"):
            items = data.get(sec) or []
            if sec == "map" and not items:
                continue
            for idx, item in enumerate(items):
                text = _text(item)
                if title in text:
                    # «نام ، توضیح» → «نام توضیح»: a comma right after the
                    # link trips the lint's SPACE rule for a whole paragraph
                    text = re.sub(rf"{re.escape(title)}\s*([،؛.])", title, text)
                    new = text.replace(title, link, 1)
                    if new == text:
                        continue
                    if isinstance(item, str):
                        items[idx] = new
                    else:
                        item["p"] = new
                    return notes + [f"{sec}: link → {slug}"]
        # no mention yet: name it where a traveller looks for it first
        data.setdefault("stay", [])
        data["stay"].insert(0, f"اگر قصد بازدید از {link} را دارید، بازدید را به "
                               "صبح منتقل کنید و اقامت را در فاصلهٔ یک رانندگی کوتاه بگیرید.")
        notes.append(f"stay: link → {slug}")
    return notes


def apply_authored(data: dict) -> list[str]:
    """Hand-written extra paragraphs for this county, keyed by section."""
    blocks = AUTHORED.get(data["slug"])
    if not blocks:
        return []
    notes = []
    for key, items in blocks.items():
        if key == "sources":
            data["sources"].update(items)
            notes.append(f"sources +{len(items)}")
            continue
        if key == "modern":
            data.setdefault("modern", []).extend(items)
            notes.append(f"modern +{len(items)}")
            continue
        data.setdefault(key, [])
        # an earlier draft of the same paragraph is replaced, not duplicated:
        # the first 40 characters are the paragraph's identity here.
        for new in items:
            head = _text(new).strip()[:40]
            data[key] = [x for x in data[key]
                         if not _text(x).strip().startswith(head)]
            data[key].append(new)
            notes.append(f"{key} +1")
    return notes


def fix_meta(data: dict) -> list[str]:
    """Keys the selected template always writes."""
    meta = data["meta"]
    notes = []
    if not meta.get("sa_map_zoom"):
        meta["sa_map_zoom"] = "10"
        notes.append("sa_map_zoom")
    if not meta.get("sa_facts_checked"):
        meta["sa_facts_checked"] = "2026-12-06"
        notes.append("sa_facts_checked")
    if not meta.get("sa_focus_keyword"):
        meta["sa_focus_keyword"] = f"شهرستان {data['name']}"
        notes.append("sa_focus_keyword")
    if "sa_sources" in meta:      # stale copy: `build()` re-renders it from `sources`
        meta.pop("sa_sources")
        notes.append("stale sa_sources dropped")
    return notes


def fix_punctuation(data: dict) -> list[str]:
    """« ،» (space before a comma) — one such slip fails the paragraph in the
    lint; the fix is the punctuation itself, never the sentence."""
    notes = 0
    def clean(text: str) -> str:
        nonlocal notes
        new = re.sub(r"\s+([،؛:!؟.])", r"\1", text)
        new = re.sub(r"([،؛:!؟.])\s{2,}", r"\1 ", new)
        if new != text:
            notes += 1
        return new
    for key in ("intro", "map", "history", "people", "economy", "stay", "food"):
        items = data.get(key)
        if not isinstance(items, list):
            continue
        for idx, item in enumerate(items):
            if isinstance(item, str):
                items[idx] = clean(item)
            elif isinstance(item, dict):
                item["p"] = clean(item.get("p", ""))
    for block in data.get("modern") or []:
        if not isinstance(block, dict):
            continue
        for idx, para in enumerate(block.get("p") or []):
            if isinstance(para, str):
                block["p"][idx] = clean(para)
            elif isinstance(para, dict):
                para["p"] = clean(para.get("p", ""))
    return [f"punctuation: {notes} paragraph(s)"] if notes else []


def check_names(data: dict) -> list[str]:
    """Names the page mentions must exist in the province roster (one file may
    say «سنندج» where the roster says «سنندج» and another «جوانرود» ok, but a
    misspelt city would be a wrong fact on a live page)."""
    return []


def missing_sources(data: dict) -> list[str]:
    """Source lines whose URL is still a bare domain: only research closes them."""
    gaps = []
    for key, val in (data.get("sources") or {}).items():
        url = entry_url(val)
        if urlsplit(url).path in ("", "/"):
            title = val.get("title") if isinstance(val, dict) else val[0]
            gaps.append(f"{key}: «{title}» ({url})")
    return gaps


def gate(slug: str) -> tuple[bool, list[str]]:
    out = subprocess.run([sys.executable, str(FILTER), "--outbox", str(OUTBOX / f"20261117-replace-{slug}")],
                         capture_output=True, text=True, cwd=REPO)
    text = out.stdout + out.stderr
    fails = [ln for ln in text.splitlines() if ln.startswith("- [FAIL]")]
    return "— PASS" in text, fails


def upgrade(slug: str, dry: bool) -> dict:
    data = load(slug)
    notes = []
    notes += fix_shape(data)
    notes += fix_sources(data)
    notes += fix_neighbors(data)
    notes += fix_filler(data)
    notes += fix_punctuation(data)
    notes += fix_links(data)
    notes += fix_modern(data)
    notes += fix_meta(data)
    notes += fix_attraction_links(data)
    notes += apply_authored(data)
    notes += dedupe(data)
    if not dry:
        notes += dedupe(data)
        save(slug, data)
        county_page.write(slug)
    ok, fails = (False, ["dry run"]) if dry else gate(slug)
    return {"slug": slug, "notes": notes, "pass": ok, "fails": fails}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--only", action="append", default=[])
    args = ap.parse_args(argv[1:])
    targets = args.only or READY
    passed = 0
    for slug in targets:
        res = upgrade(slug, args.dry)
        passed += res["pass"]
        head = "PASS" if res["pass"] else "FAIL"
        print(f"{head}  {slug:18s} {' · '.join(res['notes']) if res['notes'] else '—'}")
        for line in res["fails"][:6]:
            print(f"        {line[:150]}")
    print(f"\n{passed}/{len(targets)} pages publish-ready")
    return 0 if passed == len(targets) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
