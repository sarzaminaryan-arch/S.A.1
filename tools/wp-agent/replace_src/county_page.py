#!/usr/bin/env python3
"""County page generator — the reusable base for every county (template 2.22.92).

Why this file exists (owner order, 2026-11-17): «تمپلیت رو آپدیت کن که برای
شهرستان‌های دیگه کارکرد کامل‌تری داشته باشه». Until now every county was a
hand-written `gen_<slug>.py` copied from `gen_ahvaz.py`; 480 pages later that
pattern is where the mistakes come from (a retired section creeping back, a
Gregorian month, a missing citation, a 600-word page). This module turns the
whole thing into one data file per county and one command:

    python3 replace_src/county_page.py maragheh     # build + guard, no writes

What one county file holds (`replace_src/data/<slug>.json`):

    {
      "id": 101, "slug": "maragheh", "name": "مراغه",
      "tagline": "پایتخت علمی ایران در روزگار ایلخانی",
      "intro":  [{"p": "…", "sources": ["irib_observatory"]}, "…"],
      "map":    [...], "history": [...], "people": [...], "economy": [...],
      "stay":   [...], "notables": [...],
      "people_list": ["…"], "economy_list": ["…"],
      "sources": {"irib_observatory": ["عنوان | سازمان", "https://…"]},
      "meta": { ... }            # every sa_* / lat / lng / season_* key
    }

A paragraph is a string (no citation) or `{"p": text, "sources": [key, …]}`.
Every source key used in the body must exist in `sources`; a citation whose
number the theme would drop (wikipedia, booking…) is refused here, because a
page that promises six footnotes and renders three is a quality bug.

The command runs the same gates the publishing path runs — `fa_lint` on the
body and on the meta, `template.Template.finish()` (the registry) and
`check_template.py` (shape, words floor, bounds, similarity) — and then writes
the three outbox files that `build_section_batch.py`/the agent job need. One
failure anywhere means nothing is written.

Adding a county: copy an existing file, change the facts. Nothing else.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
sys.path.insert(0, str(HERE))

from fa_lint import scan as fa_scan, scan_meta as fa_scan_meta          # noqa: E402
from gen_lib import Page                                                # noqa: E402
from template import NEEDS, REQUIRED_IDS, Template                             # noqa: E402
from theme_sources import blocks_citation, is_forbidden                        # noqa: E402

DATA_DIR = HERE / "data"
OUTBOX = REPO / "tools" / "wp-agent" / "outbox"
WAVES_JSON = REPO / "tools" / "wp-agent" / "data" / "county-waves.json"

# معادل‌های مجاز نام شهرستان بین فایل داده و ردیف رسمی county-waves.json
NAME_ALIASES = {
    "گز": {"گز", "بندر گز"},
    "لنگه": {"لنگه", "بندر لنگه"},
    "ماهشهر": {"ماهشهر", "بندر ماهشهر"},
    "انزلی": {"انزلی", "بندر انزلی"},
    "شاهین‌شهر": {"شاهین‌شهر", "شاهین‌شهر و میمه"},
    "البرز": {"البرز", "البرز قزوین"},
    "تنگستان": {"تنگستان", "اهرم"},
    "دشتی": {"دشتی", "خورموج"},
}


def _norm_fa(text: str) -> str:
    text = (text or "").replace("ي", "ی").replace("ك", "ک").replace("ى", "ی")
    return re.sub(r"[\s\u200c\u200f]", "", text)


def _canonical_root(slug: str) -> str:
    return re.sub(r"-(?:city|county)$", "", slug or "")


def enforce_canonical_county_guard(spec_path: Path, data: dict) -> None:
    """دروازهٔ ضدتکرار و نامک کانونی ۴۸۳ شهرستان (دستور مالک، ۱۴ آذر ۱۴۰۵).

    جلوگیری قطعی از:
      ۱) ساختن فایل بازنشسته (`_retired_redirect_to`)،
      ۲) استفاده از پسوند `-county` روی نامک زنده،
      ۳) نامک خارج از فهرست کانونی ۴۸۳تایی `county-waves.json`،
      ۴) دوگانگی «شهر X / شهرستان X» یا تغییر نام شهرستان به «بندر بوشهر»،
      ۵) تکرار شناسهٔ وردپرس (`id`) یا ریشهٔ نامک (`slug` بدون `-city`/`-county`) در `replace_src/data/`.
    """
    if data.get("_retired_redirect_to"):
        raise SystemExit(
            f"{spec_path.name}: retired duplicate redirecting to «{data['_retired_redirect_to']}» — "
            "edit the single canonical county file instead"
        )
    slug = str(data.get("slug") or "")
    if slug != spec_path.stem:
        raise SystemExit(f"{spec_path.name}: slug «{slug}» must match filename «{spec_path.stem}.json»")
    if slug.endswith("-county"):
        raise SystemExit(f"{spec_path.name}: live county slug «{slug}» must never carry the -county suffix")

    name = str(data.get("name") or "").strip()
    if name.startswith(("شهر ", "شهرستان ")):
        raise SystemExit(
            f"{spec_path.name}: county name «{name}» must be the bare county name without «شهر » or «شهرستان »"
        )
    seo_title = str((data.get("meta") or {}).get("sa_seo_title") or "").strip()
    if seo_title.startswith("شهر "):
        raise SystemExit(
            f"{spec_path.name}: sa_seo_title «{seo_title}» starts with «شهر » — every city CPT post represents a county (شهرستان)"
        )

    if spec_path.parent.resolve() != DATA_DIR.resolve() or not WAVES_JSON.is_file():
        return

    waves_doc = json.loads(WAVES_JSON.read_text(encoding="utf-8"))
    wave_by_slug = {
        c["slug"]: c
        for w in waves_doc.get("waves", [])
        for c in w.get("counties", [])
    }
    if slug not in wave_by_slug:
        raise SystemExit(
            f"{spec_path.name}: slug «{slug}» is not in the 483 canonical county slugs of county-waves.json"
        )
    expected_name = wave_by_slug[slug]["name"]
    allowed_names = {_norm_fa(expected_name)} | {_norm_fa(a) for a in NAME_ALIASES.get(expected_name, set())}
    if _norm_fa(name) not in allowed_names:
        raise SystemExit(
            f"{spec_path.name}: county name «{name}» does not match canonical county name «{expected_name}» "
            "(city/county split such as «بندر بوشهر» vs «بوشهر» is forbidden)"
        )

    my_id = int(data["id"])
    my_root = _canonical_root(slug)
    for other_path in sorted(DATA_DIR.glob("*.json")):
        if other_path.resolve() == spec_path.resolve():
            continue
        other = json.loads(other_path.read_text(encoding="utf-8"))
        if other.get("_retired_redirect_to"):
            continue
        if int(other.get("id") or -1) == my_id:
            raise SystemExit(
                f"{spec_path.name}: duplicate WordPress ID {my_id} already owned by {other_path.name}"
            )
        if _canonical_root(str(other.get("slug") or "")) == my_root:
            raise SystemExit(
                f"{spec_path.name}: duplicate county root «{my_root}» already owned by {other_path.name}"
            )

# The renderers take the same argument shape, so the section table below is all
# the county file has to know. Order comes from template.SECTIONS — never here.
SECTION_ARGS = {
    "intro": ("intro", "cite"),
    "map": ("map", "neighbors"),
    "history": ("history",),
    "people": ("people", "people_list"),
    "economy": ("economy", "economy_list"),
    "stay": ("stay", "stay_list"),
    "modern": ("modern",),            # list of [heading, [paragraphs]] blocks
    "food": ("food", "food_list"),
    "notables": ("notables",),
}

# Domains behind a footnote must render; the theme's own list (inc/template-tags.php)
# plus the wiki family are read from theme_sources.py. Booking/aggregator links
# are never a source for a travel page in the first place.
BANNED_SOURCE = ("booking.com", "tripadvisor", "alibaba.ir")

TODAY = "۱۴۰۵/۰۸/۲۶"


def load(spec_path: Path) -> dict:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    if data.get("_retired_redirect_to"):
        enforce_canonical_county_guard(spec_path, data)
    for key in ("id", "slug", "name", "tagline", "meta"):
        if key not in data:
            raise SystemExit(f"{spec_path.name}: missing «{key}»")
    enforce_canonical_county_guard(spec_path, data)
    for key in REQUIRED_IDS:
        if key not in data:
            raise SystemExit(f"{spec_path.name}: required section «{key}» is missing")
    # facts without which the page would be incomplete: no coordinates means
    # the theme cannot draw the map the map section promises (Khorramshahr).
    have = set(data) | set(data["meta"])
    for section, needed in NEEDS.items():
        if section in data:
            gone = [n for n in needed if n not in have or not str(data["meta"].get(n) or have and data.get(n) or "").strip()]
            # tagline is a top-level key; lat/lng are meta keys
            gone = [n for n in needed
                    if not str(data.get(n) or data["meta"].get(n) or "").strip()]
            if gone:
                raise SystemExit(f"{spec_path.name}: «{section}» needs {gone} — the page "
                                 "would be incomplete without them")
    return data


def para(item):
    """(text, urls) from a string or {"p": text, "sources": [...]}."""
    if isinstance(item, str):
        return item, ()
    return item["p"], tuple(item.get("sources") or ())


def resolve(item, sources: dict, where: str):
    """A county paragraph with its source keys turned into real URLs."""
    text, keys = para(item)
    urls = []
    for key in keys:
        if key not in sources:
            raise SystemExit(f"{where}: unknown source key «{key}» (add it to sources)")
        url = sources[key][1] if isinstance(sources[key], list) else sources[key]["url"]
        if blocks_citation(url):
            raise SystemExit(f"{where}: source «{key}» is a wiki link the theme never renders "
                             f"behind a footnote ({url}) — cite a news/academic source here "
                             "and keep wikipedia for sa_sources only")
        if any(bad in url for bad in BANNED_SOURCE):
            raise SystemExit(f"{where}: source «{key}» is not an acceptable source ({url})")
        urls.append(url)
    return (text, *urls) if urls else text


def build(data: dict) -> tuple[str, dict, list[str]]:
    """Renders the body + meta for one county; returns (html, meta, problems)."""
    name = data["name"]
    # headings read the live form («کرخه (الوان)») when the data file gives one;
    # the canonical roster name still governs the slug guard and the meta keys.
    heading = data.get("heading_name") or name
    sources = data.get("sources") or {}
    t = Template(heading, tagline=data["tagline"], page=Page(start=1))

    for key in ("intro", "map", "history", "people", "economy", "stay",
                "modern", "food", "notables"):
        if key not in data:
            continue
        if key == "modern":
            # blocks: [{"h": "زیرساخت", "p": ["…", {"p": "…", "sources": [...]}]}]
            blocks = []
            for b in data["modern"]:
                if not (b.get("p") or b.get("ul")):
                    continue
                paras = [resolve(r, sources, f"{data['slug']}.modern")
                         for r in b.get("p") or []]
                bullets = [resolve(r, sources, f"{data['slug']}.modern")
                           for r in b.get("ul") or []]
                blocks.append((b.get("h", ""), paras, bullets) if bullets
                              else (b.get("h", ""), paras))
            if not blocks:
                continue
            t.section("modern", blocks)
            continue
        rows = [resolve(r, sources, f"{data['slug']}.{key}") for r in data[key]]
        args = [rows]
        if key == "map" and "neighbors" in data:
            args.append(data["neighbors"])
        elif key == "people" and data.get("people_list"):
            args.append(data["people_list"])
        elif key == "economy" and data.get("economy_list"):
            args.append(data["economy_list"])
        elif key == "stay" and data.get("stay_list"):
            args.append(data["stay_list"])
        elif key == "food" and data.get("food_list"):
            args.append(data["food_list"])
        t.section(key, *args)

    t.finish()                       # registry: order, no legacy/retired, nothing missing
    body = t.marked_body()           # every section one removable unit

    meta = {"sa_sources": source_lines(sources)}
    meta.update(data["meta"])
    meta.setdefault("sa_cty_neighbors", data.get("neighbors_text", ""))
    problems = fa_scan(body, "body: ") + [f"meta: {x}" for x in fa_scan_meta(meta)]
    return body, meta, problems


def source_lines(sources: dict) -> str:
    """«عنوان | سازمان | نشانی | تاریخ» per line — the shape the theme renders."""
    if not sources:
        return ""
    lines = []
    for key, val in sources.items():
        if isinstance(val, dict):
            title, org, url = val["title"], val["org"], val["url"]
        else:
            title_org, url = val
            title, _, org = title_org.partition(" | ")
        # Keep old batches reproducible; new research records its actual visit date.
        seen = val.get("accessed_on", TODAY) if isinstance(val, dict) else TODAY
        lines.append(f"{title.strip()} | {org.strip()} | {url.strip()} | {seen}")
    return "\n".join(lines)


def write(slug: str) -> Path:
    data = load(DATA_DIR / f"{slug}.json")
    body, meta, problems = build(data)
    if problems:
        for line in problems:
            print(f"      - {line}")
        raise SystemExit(f"{slug}: {len(problems)} spelling/style problem(s); nothing written")

    out = OUTBOX / f"20261117-replace-{slug}"
    out.mkdir(parents=True, exist_ok=True)
    key = f"{slug}-{data['id']}"
    sections = {}
    for m in re.finditer(r"<!-- sa:sec:([a-z]+) -->(.*?)<!-- /sa:sec:\1 -->", body, re.S):
        sections[m.group(1)] = m.group(2).strip()
    missing = [k for k in REQUIRED_IDS if k not in sections]
    if missing:                      # belt and braces: never write an unmarked body
        raise SystemExit(f"{slug}: sections missing from the marked body: {missing}")

    (out / f"{key}.json").write_text(json.dumps(sections, ensure_ascii=False, indent=1), encoding="utf-8")
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    summary = out / "summary.json"
    rows = json.loads(summary.read_text(encoding="utf-8")) if summary.exists() else []
    rows = [r for r in rows if r.get("slug") != data["slug"]]
    rows.append({"id": data["id"], "slug": data["slug"], "words_after": words,
                 "sections": list(sections), "ok": True, "fa_lint": []})
    summary.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / f"{key}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / f"{key}.html").write_text(body, encoding="utf-8", newline="")
    return out / f"{key}.html"


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    rc = 0
    for slug in args:
        html = write(slug)
        words = len(re.sub(r"<[^>]+>", " ", html.read_text(encoding="utf-8")).split())
        print(f"OK   {slug} → {html.relative_to(REPO)} ({words} words)")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
