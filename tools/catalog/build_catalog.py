#!/usr/bin/env python3
"""Unified Master Content & SEO Catalog Builder for sarzaminaryan.ir.

Consolidates all 4 core content sections into structured, clickable, error-diagnosable
Markdown views + a machine-readable JSON index under `content-catalog/`:
  1. Counties (`city` CPT — 483 target counties across 34 waves)
  2. Provinces (`province` CPT — 31 provinces)
  3. Attractions (`attraction` CPT — live attractions + local province drafts + 100-cluster branches)
  4. Camping & Travel Guides (`post` / `guide` CPT — 67 articles + dual-URL GSC tracking)

Usage:
  python3 tools/catalog/build_catalog.py
  python3 tools/catalog/build_catalog.py --check
"""
from __future__ import annotations

import argparse
import glob
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CATALOG_DIR = ROOT / "content-catalog"
DATA_DIR = CATALOG_DIR / "data"

REGISTRY_PATH = ROOT / "docs/live-site/registry/live-articles.json"
WAVES_PATH = ROOT / "tools/wp-agent/data/county-waves.json"
CLUSTERS_PATH = ROOT / "tools/wp-agent/topic_clusters_100.json"
LINK_GRAPH_PATH = ROOT / "docs/live-site/site-link-graph.json"
GSC_PATH = DATA_DIR / "gsc-2026-12-08.json"
WAVE_PLAN_PATH = ROOT / "docs/live-site/wave-plan-w25-plus.md"

SITE_URL = "https://sarzaminaryan.ir"

# Recently published w25 & w26 slugs verified live via wp-agent receipts (20/20 each -> 335/483 live across w01..w26)
W25_LIVE_SLUGS = {
    "aqqala",
    "naqadeh",
    "gachsaran",
    "kalaleh",
    "bonab",
    "kabutarahang",
    "damavand",
    "sarab",
    "buin-zahra",
    "dasht-azadegan",
    "rudbar-e-jonubi",
    "ramhormoz",
    "masjed-soleyman",
    "firuzabad",
    "esfarayen",
    "sardasht",
    "qayenat",
    "malekan",
    "azarshahr",
    "astaneh-ye-ashrafiyeh",
}

W26_LIVE_SLUGS = {
    "bagh-e-malek",
    "aran-bidgol",
    "ganaveh",
    "tuyserkan",
    "asadabad",
    "abadeh",
    "mahmudabad",
    "konarak",
    "bavi",
    "kahnuj",
    "bostanabad",
    "damghan",
    "eqlid",
    "shahin-dezh",
    "omidiyeh",
    "lamerd",
    "astara",
    "sepidan",
    "bijar",
    "rigan",
}

SUPABASE_DRAFT_SLUGS = {
    "qods",
    "kashan",
    "malard",
    "shahriar",
    "dezful",
    "neyshabur",
    "babol",
    "khomeyni-shahr",
    "sabzevar",
    "baharestan",
    "amol",
    "pakdasht",
    "dargaz",
    "sheshtamad",
    "davarzan",
    "jovein",
    "khaf",
    "kuhsorkh",
    "bagh-e-malek",
}


def _norm_url(url: str) -> str:
    u = (url or "").strip()
    if "#" in u:
        u = u.split("#", 1)[0]
    if u and not u.endswith("/"):
        u += "/"
    return u


def load_gsc_by_url() -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    if not GSC_PATH.exists():
        return {}, {}
    raw = json.loads(GSC_PATH.read_text(encoding="utf-8"))
    by_url: dict[str, dict[str, Any]] = {}
    for row in raw.get("pages", []):
        u = _norm_url(row.get("url", ""))
        if not u:
            continue
        if u not in by_url or row.get("impressions", 0) > by_url[u].get("impressions", 0):
            by_url[u] = row
    return by_url, raw


def discover_live_updates_from_results() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Scan tools/wp-agent/results/*.json for post-snapshot city & attraction updates."""
    city_updates: dict[str, dict[str, Any]] = {}
    attr_updates: dict[str, dict[str, Any]] = {}
    results_dir = ROOT / "tools/wp-agent/results"
    if not results_dir.exists():
        return city_updates, attr_updates

    for rf in sorted(results_dir.glob("*.json")):
        try:
            data = json.loads(rf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or not data.get("ok"):
            continue
        rel_rf = rf.relative_to(ROOT).as_posix()
        for step in data.get("steps", []):
            res = step.get("result")
            items: list[dict[str, Any]] = []
            if isinstance(res, dict):
                if isinstance(res.get("items"), list):
                    items.extend(x for x in res["items"] if isinstance(x, dict))
                else:
                    items.append(res)
                if isinstance(res.get("pages"), list):
                    for pg in res["pages"]:
                        if isinstance(pg, dict) and pg.get("status") == 200:
                            url = str(pg.get("url") or "")
                            if "/attraction/" in url:
                                s = url.rstrip("/").rsplit("/", 1)[-1]
                                cur = attr_updates.setdefault(s, {})
                                cur.setdefault("slug", s)
                                cur.setdefault("permalink", _norm_url(url))
                                if pg.get("title"):
                                    cur.setdefault("title", pg["title"].split("|")[0].strip())
                                cur["last_receipt"] = rel_rf
                            elif "/city/" in url:
                                s = url.rstrip("/").rsplit("/", 1)[-1]
                                cur = city_updates.setdefault(s, {})
                                cur["last_receipt"] = rel_rf
            for it in items:
                link = str(it.get("link") or it.get("url") or "")
                ptype = it.get("type")
                status = it.get("status")
                if status not in (None, "publish"):
                    continue
                if ptype == "attraction" or "/attraction/" in link:
                    s = it.get("slug") or (link.rstrip("/").rsplit("/", 1)[-1] if "/attraction/" in link else "")
                    if not s:
                        continue
                    cur = attr_updates.setdefault(s, {})
                    if it.get("id"):
                        cur["wp_id"] = it["id"]
                    if it.get("title"):
                        cur["title"] = it["title"]
                    if it.get("words"):
                        cur["words"] = it["words"]
                    if it.get("featured_media"):
                        cur["has_featured"] = True
                    cur["slug"] = s
                    cur["permalink"] = _norm_url(link or f"{SITE_URL}/attraction/{s}/")
                    cur["last_receipt"] = rel_rf
                elif ptype == "city" or "/city/" in link:
                    s = it.get("slug") or (link.rstrip("/").rsplit("/", 1)[-1] if "/city/" in link else "")
                    if not s:
                        continue
                    cur = city_updates.setdefault(s, {})
                    if it.get("id"):
                        cur["wp_id"] = it["id"]
                    if it.get("words"):
                        cur["words"] = it["words"]
                    cur["last_receipt"] = rel_rf
    return city_updates, attr_updates


def scan_county_markdown_files() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for p in sorted((ROOT / "docs/live-site/county-articles").glob("*.md")):
        if p.name == "INDEX.md":
            continue
        head = p.read_text(encoding="utf-8", errors="ignore")[:800]
        m = re.search(r"^slug:\s*([a-z0-9-]+)\s*$", head, re.M)
        if m:
            mapping[m.group(1)] = p.relative_to(ROOT).as_posix()
    return mapping


def scan_province_markdown_files() -> dict[str, str]:
    mapping: dict[str, str] = {}
    idx = ROOT / "docs/live-site/province-articles/INDEX.md"
    by_title: dict[str, str] = {}
    for p in sorted((ROOT / "docs/live-site/province-articles").glob("*.md")):
        if p.name == "INDEX.md":
            continue
        by_title[p.stem.strip()] = p.relative_to(ROOT).as_posix()
    if idx.exists():
        for line in idx.read_text(encoding="utf-8").splitlines():
            parts = [c.strip() for c in line.strip("|").split("|")]
            if len(parts) >= 3 and parts[0].isdigit():
                slug, title = parts[1], parts[2]
                if title in by_title:
                    mapping[slug] = by_title[title]
    return mapping


def scan_attraction_drafts() -> list[dict[str, Any]]:
    drafts: list[dict[str, Any]] = []
    base = ROOT / "docs/live-site/attraction-drafts"
    if not base.exists():
        return drafts
    for p in sorted(base.glob("*/*.md")):
        if p.name == "INDEX.md":
            continue
        prov = p.parent.name
        if prov == "live-replacements":
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        words = len(re.findall(r"\S+", txt))
        title_m = re.search(r"^#\s+(.+)$", txt, re.M)
        title = title_m.group(1).strip() if title_m else p.stem
        drafts.append(
            {
                "slug": p.stem,
                "province_slug": prov,
                "title": title,
                "words": words,
                "file": p.relative_to(ROOT).as_posix(),
            }
        )
    return drafts


def build_master_data() -> dict[str, Any]:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    waves_doc = json.loads(WAVES_PATH.read_text(encoding="utf-8"))
    clusters_doc = json.loads(CLUSTERS_PATH.read_text(encoding="utf-8"))
    gsc_by_url, gsc_raw = load_gsc_by_url()
    city_updates, attr_updates = discover_live_updates_from_results()
    county_md_map = scan_county_markdown_files()
    prov_md_map = scan_province_markdown_files()
    attr_local_drafts = scan_attraction_drafts()

    reg_by_type_slug: dict[tuple[str, str], dict[str, Any]] = {}
    for r in reg.get("records", []):
        reg_by_type_slug[(r["post_type"], r["slug"])] = r

    # 1. Counties (483 canonical wave entries)
    replace_src_slugs = {
        p.stem.replace("_", "-")
        for p in (ROOT / "tools/wp-agent/replace_src/data").glob("*.py")
        if p.name != "__init__.py"
    } | {
        p.stem
        for p in (ROOT / "tools/wp-agent/replace_src/data").glob("*.json")
    }
    # Check actual filenames in replace_src/data
    raw_replace_files = {p.stem: p.relative_to(ROOT).as_posix() for p in (ROOT / "tools/wp-agent/replace_src/data").iterdir() if p.is_file() and not p.name.startswith("_")}

    cluster_by_city: dict[str, dict[str, Any]] = {
        c["city_slug"]: c for c in clusters_doc.get("clusters", [])
    }

    counties: list[dict[str, Any]] = []
    for w in waves_doc.get("waves", []):
        wid = w["id"]
        for c in w.get("counties", []):
            slug = c["slug"]
            r = reg_by_type_slug.get(("city", slug)) or reg_by_type_slug.get(("city", c.get("registry_slug", "")))
            permalink = _norm_url(r["permalink"] if r else f"{SITE_URL}/city/{slug}/")
            wp_id = (city_updates.get(slug, {}).get("wp_id")) or (r["wp_id"] if r else 0)
            is_v3_live = (
                bool(c.get("delivered"))
                or (wid == "w25" and slug in W25_LIVE_SLUGS)
                or (wid == "w26" and slug in W26_LIVE_SLUGS)
            )
            has_replace_src = slug in raw_replace_files or slug.replace("-", "_") in raw_replace_files
            replace_path = raw_replace_files.get(slug) or raw_replace_files.get(slug.replace("-", "_")) or ""
            brief_path = f"docs/live-site/briefs/{slug}.md" if (ROOT / f"docs/live-site/briefs/{slug}.md").exists() else ""
            md_path = county_md_map.get(slug, "")

            if is_v3_live:
                stage = "live_v3"
            elif wid == "w25":
                stage = "w25_batch_t_dedup"
            elif has_replace_src:
                stage = "draft_ready_dedup"
            else:
                stage = "needs_writing"

            gsc = gsc_by_url.get(permalink, {})
            clicks = int(gsc.get("clicks", 0))
            impr = int(gsc.get("impressions", 0))
            ctr = float(gsc.get("ctr", 0.0))
            pos = float(gsc.get("position", 0.0))

            words = city_updates.get(slug, {}).get("words") or (r["word_count"] if r else 0)
            diag: list[str] = []
            if impr >= 500 and ctr < 1.5:
                diag.append("CTR_LOW_HIGH_IMPR")
            if words and words < 900 and not is_v3_live:
                diag.append("THIN_LEGACY")
            if r and "missing_featured_image" in r.get("flags", []):
                diag.append("NO_COVER_IN_SNAP")
            if slug in SUPABASE_DRAFT_SLUGS:
                diag.append("IN_SUPABASE")

            counties.append(
                {
                    "slug": slug,
                    "name": c["name"],
                    "province": c["province"],
                    "province_slug": c["province_slug"],
                    "wave": wid,
                    "stage": stage,
                    "wp_id": wp_id,
                    "permalink": permalink,
                    "words": words,
                    "population_1395": c.get("population_1395", 0),
                    "cluster_rank": cluster_by_city.get(slug, {}).get("rank"),
                    "gsc_clicks": clicks,
                    "gsc_impressions": impr,
                    "gsc_ctr": ctr,
                    "gsc_position": pos,
                    "replace_src": replace_path,
                    "brief_file": brief_path,
                    "md_file": md_path,
                    "diagnostics": diag,
                }
            )

    # 2. Provinces (31)
    provinces: list[dict[str, Any]] = []
    for (pt, slug), r in sorted(reg_by_type_slug.items(), key=lambda x: x[1]["wp_id"]):
        if pt != "province":
            continue
        permalink = _norm_url(r["permalink"])
        gsc = gsc_by_url.get(permalink, {})
        prov_counties = [c for c in counties if c["province_slug"] == slug]
        live_c = sum(1 for c in prov_counties if c["stage"] == "live_v3")
        provinces.append(
            {
                "wp_id": r["wp_id"],
                "slug": slug,
                "title": r["title"],
                "permalink": permalink,
                "words": r["word_count"],
                "counties_total": len(prov_counties),
                "counties_v3_live": live_c,
                "md_file": prov_md_map.get(slug, ""),
                "gsc_clicks": int(gsc.get("clicks", 0)),
                "gsc_impressions": int(gsc.get("impressions", 0)),
                "gsc_position": float(gsc.get("position", 0.0)),
                "flags": [f for f in r.get("flags", []) if f != "not_in_repo_baseline"],
            }
        )

    # 3. Attractions (live + local drafts)
    live_attractions: dict[str, dict[str, Any]] = {}
    for (pt, slug), r in reg_by_type_slug.items():
        if pt != "attraction":
            continue
        permalink = _norm_url(r["permalink"])
        gsc = gsc_by_url.get(permalink, {})
        rel = r.get("relations", {})
        live_attractions[slug] = {
            "slug": slug,
            "wp_id": r["wp_id"],
            "title": r["title"],
            "permalink": permalink,
            "province_slug": rel.get("province") or (r.get("terms", {}).get("province_tax") or [""])[0],
            "city_slug": rel.get("city", ""),
            "words": r["word_count"],
            "status": "live",
            "source": "registry-2026-11-11",
            "gsc_clicks": int(gsc.get("clicks", 0)),
            "gsc_impressions": int(gsc.get("impressions", 0)),
            "diagnostics": [
                *(["NUMERIC_SLUG_PREFIX"] if re.match(r"^\d+-", slug) else []),
                *(["THIN_ATTRACTION"] if r["word_count"] < 1000 else []),
            ],
        }

    for slug, upd in attr_updates.items():
        permalink = upd.get("permalink") or f"{SITE_URL}/attraction/{slug}/"
        gsc = gsc_by_url.get(permalink, {})
        if slug in live_attractions:
            if upd.get("words"):
                live_attractions[slug]["words"] = upd["words"]
            if upd.get("wp_id"):
                live_attractions[slug]["wp_id"] = upd["wp_id"]
            live_attractions[slug]["source"] = upd.get("last_receipt", live_attractions[slug]["source"])
        else:
            live_attractions[slug] = {
                "slug": slug,
                "wp_id": upd.get("wp_id", 0),
                "title": upd.get("title", slug),
                "permalink": permalink,
                "province_slug": "",
                "city_slug": "",
                "words": upd.get("words", 0),
                "status": "live",
                "source": upd.get("last_receipt", "wp-agent-results"),
                "gsc_clicks": int(gsc.get("clicks", 0)),
                "gsc_impressions": int(gsc.get("impressions", 0)),
                "diagnostics": ["NUMERIC_SLUG_PREFIX"] if re.match(r"^\d+-", slug) else [],
            }

    draft_by_slug = {d["slug"]: d for d in attr_local_drafts}
    for slug, item in live_attractions.items():
        if slug in draft_by_slug:
            item["draft_file"] = draft_by_slug[slug]["file"]
            if not item["province_slug"]:
                item["province_slug"] = draft_by_slug[slug]["province_slug"]
        else:
            item["draft_file"] = ""

    unpublished_attr_drafts = [
        d for d in attr_local_drafts if d["slug"] not in live_attractions
    ]

    # 4. Camping & Survival Guides (67)
    guides: list[dict[str, Any]] = []
    for (pt, slug), r in sorted(reg_by_type_slug.items(), key=lambda x: x[1]["slug"]):
        if pt != "post":
            continue
        legacy_url = _norm_url(f"{SITE_URL}/{slug}/")
        cpt_url = _norm_url(f"{SITE_URL}/travel-guide/{slug}/")
        g_leg = gsc_by_url.get(legacy_url, {})
        g_cpt = gsc_by_url.get(cpt_url, {})
        md_rel = f"docs/camping-education/articles/{slug}.md"
        has_md = (ROOT / md_rel).exists()
        md_txt = (ROOT / md_rel).read_text(encoding="utf-8", errors="ignore")[:900] if has_md else ""
        has_faq_note = "FAQPage" in md_txt

        diag = []
        if g_leg and g_cpt:
            diag.append("DUAL_URL_INDEXED")
        if has_faq_note:
            diag.append("LEGACY_FAQPAGE_NOTE_IN_DRAFT")

        guides.append(
            {
                "wp_id": r["wp_id"],
                "slug": slug,
                "title": r["title"],
                "legacy_url": legacy_url,
                "cpt_url": cpt_url,
                "words": r["word_count"],
                "md_file": md_rel if has_md else "",
                "legacy_clicks": int(g_leg.get("clicks", 0)),
                "legacy_impressions": int(g_leg.get("impressions", 0)),
                "cpt_clicks": int(g_cpt.get("clicks", 0)),
                "cpt_impressions": int(g_cpt.get("impressions", 0)),
                "total_clicks": int(g_leg.get("clicks", 0)) + int(g_cpt.get("clicks", 0)),
                "total_impressions": int(g_leg.get("impressions", 0)) + int(g_cpt.get("impressions", 0)),
                "diagnostics": diag,
            }
        )

    return {
        "generated_on": "2026-12-08",
        "summary": {
            "counties_total": len(counties),
            "counties_v3_live": sum(1 for c in counties if c["stage"] == "live_v3"),
            "counties_remaining": sum(1 for c in counties if c["stage"] != "live_v3"),
            "counties_w25_batch_t": sum(1 for c in counties if c["stage"] == "w25_batch_t_dedup"),
            "counties_draft_ready_dedup": sum(1 for c in counties if c["stage"] == "draft_ready_dedup"),
            "counties_needs_writing": sum(1 for c in counties if c["stage"] == "needs_writing"),
            "provinces_total": len(provinces),
            "attractions_live_discovered": len(live_attractions),
            "attractions_unpublished_local_drafts": len(unpublished_attr_drafts),
            "topic_clusters_total": clusters_doc["summary"]["total_clusters"],
            "topic_cluster_branches_total": clusters_doc["summary"]["total_branches"],
            "guides_total": len(guides),
            "guides_dual_url_in_gsc": sum(1 for g in guides if "DUAL_URL_INDEXED" in g["diagnostics"]),
        },
        "counties": counties,
        "provinces": provinces,
        "live_attractions": sorted(live_attractions.values(), key=lambda x: (-x["gsc_impressions"], x["slug"])),
        "unpublished_attraction_drafts": unpublished_attr_drafts,
        "guides": sorted(guides, key=lambda x: (-x["total_clicks"], -x["total_impressions"], x["slug"])),
        "gsc_raw": gsc_raw,
    }


def render_markdown_files(data: dict[str, Any]) -> dict[Path, str]:
    s = data["summary"]
    files: dict[Path, str] = {}

    # 1. README.md (Master Hub with visible links to every work section)
    readme = f"""# کاتالوگ جامع محتوا، سئو و عیب‌یابی سرزمین آریان (`sarzaminaryan.ir`)

> **آخرین بازتولید خودکار:** `2026-12-08` (`۱۴۰۵/۰۹/۱۷`) | **ابزار بازتولید:** `python3 tools/catalog/build_catalog.py`
> این پوشه مرجع واحد، طبقه‌بندی‌شده و قابل‌ردیابی تمام بخش‌های کاری سایت است و داده‌های **رجیستری سایت زنده**، **جدول ۳۴ موج شهرستان‌ها**، **خوشه‌های ۱۰۰گانه**، **پیش‌نویس‌های محلی/سوپابیس** و **گزارش سرچ کنسول گوگل (`2026-12-08`)** را در یک نما یکپارچه می‌کند.

---

## ۱. پیوندهای مستقیم و نمایان همهٔ بخش‌های کاری (سایت زنده + مخزن + ابزارهای متصل)

| بخش کاری | پیوند زنده روی سایت | کاتالوگ تحلیلی و عیب‌یابی در مخزن | پوشهٔ پیش‌نویس / منبع داده در مخزن | وضعیت کلان |
|---|---|---|---|---|
| **صفحهٔ اصلی و هاب‌ها** | [sarzaminaryan.ir](https://sarzaminaryan.ir/) | [گزارش فرصت‌های سئو و عیب‌یابی](./SEO-DIAGNOSTICS-2026.md) | [`docs/live-site/site-link-graph.md`](../docs/live-site/site-link-graph.md) | فعال |
| **۱. شهرستان‌ها (`city` CPT)** | [آرشیو شهرستان‌ها](https://sarzaminaryan.ir/city/) | [**کاتالوگ ۴۸۳ شهرستان (موج ۱ تا ۳۴)**](./01-counties.md) | [`tools/wp-agent/replace_src/data/`](../tools/wp-agent/replace_src/data/) · [`docs/live-site/county-articles/`](../docs/live-site/county-articles/INDEX.md) · [`docs/live-site/briefs/`](../docs/live-site/briefs/) | **{s['counties_v3_live']}** نسخهٔ v3 زنده / **{s['counties_remaining']}** باقی‌مانده |
| **۲. استان‌ها (`province` CPT)** | [آرشیو استان‌ها](https://sarzaminaryan.ir/province/) | [**کاتالوگ ۳۱ استان ایران**](./02-provinces.md) | [`docs/live-site/province-articles/`](../docs/live-site/province-articles/INDEX.md) | **{s['provinces_total']}/۳۱** استان منتشرشده |
| **۳. جاذبه‌های گردشگری (`attraction` CPT)** | [آرشیو جاذبه‌ها](https://sarzaminaryan.ir/attraction/) | [**کاتالوگ جاذبه‌های زنده و پیش‌نویس‌های خوشه‌ای**](./03-attractions.md) | [`docs/live-site/attraction-drafts/`](../docs/live-site/attraction-drafts/) · [`topic_clusters_100.json`](../tools/wp-agent/topic_clusters_100.json) | **{s['attractions_live_discovered']}** جاذبهٔ زنده + **{s['attractions_unpublished_local_drafts']}** پیش‌نویس محلی آماده |
| **۴. آموزش‌های کمپینگ و سفر (`post` / `guide`)** | [هاب راهنماهای سفر](https://sarzaminaryan.ir/travel-guide/) | [**کاتالوگ ۶۷ مقالهٔ کمپینگ و بقا**](./04-camping-guides.md) | [`docs/camping-education/articles/`](../docs/camping-education/articles/) · [`ARTICLE-STANDARD.md`](../docs/camping-education/ARTICLE-STANDARD.md) | **{s['guides_total']}/۶۷** زنده ({s['guides_dual_url_in_gsc']} جفت URL دوگانه در GSC) |
| **۵. قالب مرجع مارک‌داون ۲۰۲۶** | — | [**قالب استاندارد YAML + Markdown مقالات**](./TEMPLATE-2026-ARTICLE.md) | [`docs/live-site/county-selected-template.md`](../docs/live-site/county-selected-template.md) | هم‌تراز با استاندارد ۲۰۲۶ گوگل |

### پیوندهای سامانه‌های بیرونی متصل (High-Value Connectors)
- **Google Sheets (سرچ کنسول ۲۰۲۶-۱۲-۰۸):** [گزارش عملکرد سرچ کنسول گوگل (`1qoV_r3Z7IU...`)](https://docs.google.com/spreadsheets/d/1qoV_r3Z7IU-gtDc0YcrqTxrZG246Lc0eo0LSyNnKSvY/edit) — ذخیرهٔ ساختاریافته در [`content-catalog/data/gsc-2026-12-08.json`](./data/gsc-2026-12-08.json)
- **Linear (مدیریت دسته‌های ۵تایی):** تیم `LAK` — پروژه‌های `Sarzamin Aryan — SEO Audit & Content Roadmap` و `S.A.1 — رفع ۱۱ ایراد بازبینی v1`
- **Notion (ثبت یافته‌های سئو و متدولوژی ممیزی):** دیتابیس `SEO Findings Register — Sarzamin Aryan` (`fd266d34-d94c-441f-b354-aab492dac51a`) و سند `SEO audit — workstreams & benchmark method`
- **Supabase (بانک پیش‌نویس و ۲۰۴ منبع مستند):** پروژهٔ `yesseutgyatmxsaswghb` (`public.articles`: ۱۹ ردیف، `public.sources`: ۲۰۴ منبع و URL رسمی)

---

## ۲. خلاصهٔ وضعیت عددی کل محتوای سایت

| شاخص | مقدار | توضیح عملیاتی |
|---|---:|---|
| کل شهرستان‌های هدف (`county-waves.json`) | **{s['counties_total']}** | در قالب ۳۴ موج استاندارد |
| شهرستان‌های بازنویسی‌شده و زنده (نسخهٔ منتخب v3) | **{s['counties_v3_live']}** | موج‌های `w01` تا `w24` کامل + ۱۳ شهر موج `w25` (دسته‌های الف، ب، پ) |
| شهرستان‌های در صف فوری (`w25` دستهٔ ت) | **{s['counties_w25_batch_t']}** | `firuzabad`, `esfarayen`, `sardasht`, `qayenat`, `azarshahr`, `astaneh-ashrafiyeh`, `malekan` |
| شهرستان‌های دارای پیش‌نویس خام در `replace_src` (`w26`–`w34`) | **{s['counties_draft_ready_dedup']}** | نیازمند ضدتکرار، بومی‌سازی و عبور از گیت‌ها |
| شهرستان‌های نیازمند نگارش از صفر (`w26`–`w34`) | **{s['counties_needs_writing']}** | دسته‌های ۵تایی در Linear |
| استان‌های زنده | **{s['provinces_total']}** | هر ۳۱ استان دارای نسخهٔ مارک‌داون در `docs/live-site/province-articles/` |
| جاذبه‌های زندهٔ شناسایی‌شده | **{s['attractions_live_discovered']}** | ۳۹ مورد در اسنپ‌شات پایه + ۵۵+ مورد منتشرشده در موج‌های تهران، گیلان، مشهد و اصفهان |
| پیش‌نویس‌های محلی منتشرنشدهٔ جاذبه | **{s['attractions_unpublished_local_drafts']}** | تفکیک‌شده بر پایهٔ استان در `docs/live-site/attraction-drafts/` |
| مقالات کمپینگ و بقا در طبیعت | **{s['guides_total']}** | ۶۷ فایل مارک‌داون هم‌نام با اسلاگ در `docs/camping-education/articles/` |

---

## ۳. گردش‌کار اجرایی هر دستهٔ ۵تایی مقالات (استاندارد عملیاتی)

1. **گام ۱ — تعریف تسک دسته در Linear:** ایجاد/به‌روزرسانی ایشو برای ۵ شهرستان یا شاخهٔ خوشه در پروژهٔ `Sarzamin Aryan — SEO Audit & Content Roadmap` (جلوگیری از سرریز توکن).
2. **گام ۲ — استخراج داده و پیش‌نویس خام:** خواندن دادهٔ محلی از `docs/live-site/briefs/<slug>.md`، `replace_src/data/`، منابع تاییدشدهٔ `Supabase` (`public.sources`) و کوئری‌های واقعی سرچ کنسول در `gsc-2026-12-08.json`.
3. **گام ۳ — بازنویسی طبق استاندارد ۲۰۲۶ گوگل و قواعد سرزمین آریان:**
   - پاسخ مستقیم در پاراگراف اول به قصد جست‌وجوی کاربر («کجاست»، «جمعیت بر پایهٔ سرشماری ۱۳۹۵»، «زبان مردم»، «مسیر رسیدن»).
   - حذف کامل واژگان هوش مصنوعی/فرایندی، حذف ارجاع درون‌متنی به رسانه‌ها (انتقال منابع به `sa_sources`)، پرهیز از پروژه‌های افتتاح‌نشده و رعایت سقف **یک بار** برای هر لینک داخلی.
   - هم‌خوانی ۱۰۰٪ متن دیدنی صفحه با JSON-LD (با توجه به بازنشستگی ریچ‌ریزالت `FAQPage` در می ۲۰۲۶ گوگل، پرسش‌های متداول برای کاربر و موتورهای پاسخ‌گو در متن حفظ می‌شوند اما تکیهٔ اصلی سئو بر ساختار تیترها، `AdministrativeArea`/`TouristDestination`/`TouristAttraction`، `BreadcrumbList` و متادیتای دقیق است).
4. **گام ۴ — اجرای گیت‌های آفلاین و ضدتکرار:** اجرای `fa_lint.py`، `prose_guard.py`، `county_template_gate.py`، `selected_template_filter.py`، `wave_dup_worklist.py` و `build_link_graph.py`.
5. **گام ۵ — ثبت نسخهٔ مارک‌داون + انتشار امن مسیر A:** ذخیرهٔ فایل استاندارد با YAML Frontmatter، به‌روزرسانی کاتالوگ با `python3 tools/catalog/build_catalog.py` و انتشار روی اسلاگ موجود پس از سبز شدن تمام گیت‌ها.
"""
    files[CATALOG_DIR / "README.md"] = readme

    # 2. 01-counties.md
    stage_labels = {
        "live_v3": "زنده (v3)",
        "w25_batch_t_dedup": "صف فوری (w25-ت)",
        "draft_ready_dedup": "پیش‌نویس آمادهٔ ضدتکرار",
        "needs_writing": "نیازمند نگارش",
    }
    w25_t = [c for c in data["counties"] if c["stage"] == "w25_batch_t_dedup"]
    high_opp = sorted(
        [c for c in data["counties"] if c["gsc_impressions"] >= 300],
        key=lambda x: (-x["gsc_impressions"], x["slug"]),
    )[:25]

    lines_c = [
        "# کاتالوگ جامع ۴۸۳ شهرستان ایران (`city` CPT)",
        "",
        "> **بازگشت به فهرست اصلی:** [README کاتالوگ](./README.md) | **نقشهٔ موج‌ها:** [`docs/live-site/wave-plan-w25-plus.md`](../docs/live-site/wave-plan-w25-plus.md) | **آرشیو زنده:** [sarzaminaryan.ir/city](https://sarzaminaryan.ir/city/)",
        "",
        "## الف) صف فوری اقدام: ۷ شهرستان باقی‌ماندهٔ موج `w25` (دستهٔ ت)",
        "",
        "| اسلاگ | شهرستان | استان | لینک زنده | WP ID | ایمپرشن GSC | کلیک GSC | رتبهٔ GSC | فایل منبع `replace_src` | پروندهٔ شاهد (`brief`) |",
        "|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for c in w25_t:
        rsrc = f"[`{Path(c['replace_src']).name}`](../{c['replace_src']})" if c["replace_src"] else "—"
        brf = f"[`{c['slug']}.md`](../{c['brief_file']})" if c["brief_file"] else "—"
        pos_s = f"{c['gsc_position']:.2f}" if c["gsc_impressions"] else "—"
        lines_c.append(
            f"| `{c['slug']}` | {c['name']} | {c['province']} | [{c['slug']}]({c['permalink']}) | {c['wp_id'] or '—'} | {c['gsc_impressions']} | {c['gsc_clicks']} | {pos_s} | {rsrc} | {brf} |"
        )

    lines_c.extend(
        [
            "",
            "## ب) ۲۵ شهرستان دارای بیشترین ایمپرشن سرچ کنسول (فرصت فوری ارتقای CTR و عنوان سئو)",
            "",
            "| شهرستان | استان | موج | وضعیت نسخه | لینک زنده | ایمپرشن | کلیک | CTR | رتبه | برچسب عیب‌یابی |",
            "|---|---|---|---|---|---:|---:|---:|---:|---|",
        ]
    )
    for c in high_opp:
        diags = ", ".join(f"`{d}`" for d in c["diagnostics"]) or "—"
        lines_c.append(
            f"| {c['name']} | {c['province']} | `{c['wave']}` | {stage_labels[c['stage']]} | [`/city/{c['slug']}/`]({c['permalink']}) | {c['gsc_impressions']} | {c['gsc_clicks']} | {c['gsc_ctr']:.2f}% | {c['gsc_position']:.2f} | {diags} |"
        )

    lines_c.extend(
        [
            "",
            "## پ) جدول کامل ۴۸۳ شهرستان به تفکیک ۳۴ موج (`w01` تا `w34`)",
            "",
            "| موج | شهرستان | استان | لینک زنده | WP ID | وضعیت | واژه | ایمپرشن GSC | کلیک | فایل‌ها در مخزن | عیب‌یابی |",
            "|---|---|---|---|---:|---|---:|---:|---:|---|---|",
        ]
    )
    for c in data["counties"]:
        repo_links = []
        if c["md_file"]:
            repo_links.append(f"[MD](../{c['md_file']})")
        if c["replace_src"]:
            repo_links.append(f"[SRC](../{c['replace_src']})")
        if c["brief_file"]:
            repo_links.append(f"[Brief](../{c['brief_file']})")
        repo_cell = " · ".join(repo_links) if repo_links else "—"
        diags = ", ".join(f"`{d}`" for d in c["diagnostics"]) or "—"
        lines_c.append(
            f"| `{c['wave']}` | {c['name']} | {c['province']} | [`/city/{c['slug']}/`]({c['permalink']}) | {c['wp_id'] or '—'} | {stage_labels[c['stage']]} | {c['words'] or '—'} | {c['gsc_impressions']} | {c['gsc_clicks']} | {repo_cell} | {diags} |"
        )
    files[CATALOG_DIR / "01-counties.md"] = "\n".join(lines_c) + "\n"

    # 3. 02-provinces.md
    lines_p = [
        "# کاتالوگ جامع ۳۱ استان ایران (`province` CPT)",
        "",
        "> **بازگشت به فهرست اصلی:** [README کاتالوگ](./README.md) | **پوشهٔ مارک‌داون استان‌ها:** [`docs/live-site/province-articles/`](../docs/live-site/province-articles/INDEX.md) | **آرشیو زنده:** [sarzaminaryan.ir/province](https://sarzaminaryan.ir/province/)",
        "",
        "| WP ID | استان | اسلاگ | لینک زنده | فایل مارک‌داون مخزن | واژه | پوشش شهرستان‌های v3 | ایمپرشن GSC | کلیک GSC | رتبهٔ GSC | پرچم‌ها |",
        "|---:|---|---|---|---|---:|---|---:|---:|---:|---|",
    ]
    for p in data["provinces"]:
        md_link = f"[مارک‌داون](../{p['md_file']})" if p["md_file"] else "—"
        pos_s = f"{p['gsc_position']:.2f}" if p["gsc_impressions"] else "—"
        flags_s = ", ".join(f"`{f}`" for f in p["flags"]) or "سالم"
        lines_p.append(
            f"| {p['wp_id']} | {p['title']} | `{p['slug']}` | [`/province/{p['slug']}/`]({p['permalink']}) | {md_link} | {p['words']} | {p['counties_v3_live']}/{p['counties_total']} | {p['gsc_impressions']} | {p['gsc_clicks']} | {pos_s} | {flags_s} |"
        )
    files[CATALOG_DIR / "02-provinces.md"] = "\n".join(lines_p) + "\n"

    # 4. 03-attractions.md
    lines_a = [
        "# کاتالوگ جامع جاذبه‌های گردشگری (`attraction` CPT + پیش‌نویس‌های خوشه‌ای)",
        "",
        "> **بازگشت به فهرست اصلی:** [README کاتالوگ](./README.md) | **نقشهٔ ۱۰۰ خوشه:** [`tools/wp-agent/topic_clusters_100.json`](../tools/wp-agent/topic_clusters_100.json) | **آرشیو زنده:** [sarzaminaryan.ir/attraction](https://sarzaminaryan.ir/attraction/)",
        "",
        f"## الف) جاذبه‌های منتشرشده در سایت زنده ({len(data['live_attractions'])} مورد شناسایی‌شده در رجیستری و رسیدهای انتشار)",
        "",
        "| WP ID | عنوان / نام | لینک زنده | استان | شهرستان مادر | واژه | ایمپرشن GSC | کلیک GSC | پیش‌نویس مخزن | عیب‌یابی |",
        "|---:|---|---|---|---|---:|---:|---:|---|---|",
    ]
    for a in data["live_attractions"]:
        dlink = f"[MD](../{a['draft_file']})" if a.get("draft_file") else "—"
        diags = ", ".join(f"`{d}`" for d in a["diagnostics"]) or "—"
        lines_a.append(
            f"| {a['wp_id'] or '—'} | {a['title']} | [`/attraction/{a['slug']}/`]({a['permalink']}) | `{a['province_slug'] or '—'}` | `{a['city_slug'] or '—'}` | {a['words'] or '—'} | {a['gsc_impressions']} | {a['gsc_clicks']} | {dlink} | {diags} |"
        )

    lines_a.extend(
        [
            "",
            f"## ب) پیش‌نویس‌های محلی آمادهٔ بررسی و انتشار ({len(data['unpublished_attraction_drafts'])} فایل مارک‌داون در `docs/live-site/attraction-drafts/`)",
            "",
            "| استان | اسلاگ پیشنهادی | عنوان پیش‌نویس | واژه | فایل مارک‌داون در مخزن | آدرس هدف پس از انتشار |",
            "|---|---|---|---:|---|---|",
        ]
    )
    for d in data["unpublished_attraction_drafts"]:
        target_u = f"{SITE_URL}/attraction/{d['slug']}/"
        lines_a.append(
            f"| `{d['province_slug']}` | `{d['slug']}` | {d['title']} | {d['words']} | [`{d['slug']}.md`](../{d['file']}) | `{target_u}` |"
        )
    files[CATALOG_DIR / "03-attractions.md"] = "\n".join(lines_a) + "\n"

    # 5. 04-camping-guides.md
    lines_g = [
        "# کاتالوگ جامع ۶۷ مقالهٔ آموزش کمپینگ، بقا و سفر ایمن (`post` / `guide` CPT)",
        "",
        "> **بازگشت به فهرست اصلی:** [README کاتالوگ](./README.md) | **استاندارد نگارش بخش:** [`docs/camping-education/ARTICLE-STANDARD.md`](../docs/camping-education/ARTICLE-STANDARD.md) | **هاب زنده:** [sarzaminaryan.ir/travel-guide](https://sarzaminaryan.ir/travel-guide/)",
        "",
        "| WP ID | عنوان مقاله | لینک مسیر قدیم (`/<slug>/`) | لینک مسیر راهنما (`/travel-guide/<slug>/`) | فایل مارک‌داون مخزن | واژه | کلیک کل GSC | ایمپرشن کل GSC | تفکیک کلیک (قدیم / جدید) | عیب‌یابی سئو |",
        "|---:|---|---|---|---|---:|---:|---:|---|---|",
    ]
    for g in data["guides"]:
        md_cell = f"[`{g['slug']}.md`](../{g['md_file']})" if g["md_file"] else "—"
        diags = ", ".join(f"`{d}`" for d in g["diagnostics"]) or "—"
        lines_g.append(
            f"| {g['wp_id']} | {g['title']} | [`/{g['slug']}/`]({g['legacy_url']}) | [`/travel-guide/{g['slug']}/`]({g['cpt_url']}) | {md_cell} | {g['words']} | {g['total_clicks']} | {g['total_impressions']} | {g['legacy_clicks']} / {g['cpt_clicks']} | {diags} |"
        )
    files[CATALOG_DIR / "04-camping-guides.md"] = "\n".join(lines_g) + "\n"

    # 6. SEO-DIAGNOSTICS-2026.md
    seo_doc = f"""# گزارش عیب‌یابی فنی، یافته‌های سرچ کنسول و استانداردهای ۲۰۲۶ گوگل

> **مبنای داده:** خروجی زندهٔ Google Search Console (`2026-12-08`) + رجیستری مقالات + بررسی کد قالب فرزند (`wp-content/themes/sarzaminaryan-child/`).

---

## ۱. استانداردهای الزامی ۲۰۲۶ گوگل برای سایت‌های جغرافیایی، گردشگری و آموزشی

1. **اولویت مطلق تجربه و اصالت محلی (People-First & E-E-A-T پس از آپدیت‌های مارس و می ۲۰۲۶):**
   - صفحات مقاصد سفر که صرفاً بازنویسی منابع عمومی یا پاراگراف‌های تکراری بین شهرها هستند افت رتبه می‌گیرند؛ هر شهرستان باید هویت متمایز، مسیر واقعی دسترسی، فواصل دقیق، اقلیم و نکات میدانی ویژهٔ همان نقطه را داشته باشد (گیت `wave_dup_worklist.py` و `selected_template_filter.py` دقیقاً همین خطا را مهار می‌کنند).
2. **بهینه‌سازی هم‌زمان برای جست‌وجوی کلاسیک و موتورهای پاسخ‌گو (SEO + GEO):**
   - کوئری‌های واقعی سرچ کنسول سایت نشان می‌دهد کاربران بیش از هر چیز به دنبال **«`<شهر>` کجاست»**، **«جمعیت `<شهر>`»** و **«زبان مردم `<شهر>`»** هستند. قرار دادن پاسخ مستقیم ۴۰ تا ۶۰ واژه‌ای در ابتدای مقاله و زیرتیترهای شفاف، نرخ نمایش در AI Overviews و Featured Snippets را به حداکثر می‌رساند.
3. **قواعد دادهٔ ساخت‌یافته (JSON-LD) در سال ۲۰۲۶:**
   - ریچ‌ریزالت `FAQPage` از **۷ می ۲۰۲۶** برای سایت‌های غیردولتی/غیربهداشتی در نتایج گوگل غیرفعال شده است. بنابراین نباید در اسناد آموزشی جدید روی گرفتن ریچ‌ریزالت FAQ حساب کرد؛ بخش پرسش‌های متداول باید برای کاربر در بدنهٔ دیدنی حفظ شود و تمرکز اسکیما روی `AdministrativeArea`، `TouristDestination`، `TouristAttraction`، `Article`، `BreadcrumbList` و مختصات `GeoCoordinates` با **هم‌خوانی ۱۰۰٪ با متن صفحه** بماند (که در `inc/schema.php` قالب فرزند به‌درستی پیاده شده است).

---

## ۲. عارضه‌های شناسایی‌شده در سرچ کنسول (`2026-12-08`) و وضعیت فرامرزی آن‌ها

### عارضهٔ ۱ (مهم — نیازمند تصمیم مالک پیش از هر اقدام روی سایت زنده): ایندکس هم‌زمان دو مسیر برای ۶۷ مقالهٔ کمپینگ
- **شواهد دقیق از شیت سرچ کنسول:** در خروجی `2026-12-08`، دست‌کم **{s['guides_dual_url_in_gsc']}** مقالهٔ کمپینگ هم‌زمان روی دو آدرس ایمپرشن و کلیک می‌گیرند؛ نمونهٔ شاخص:
  - [`https://sarzaminaryan.ir/trash-bag-emergency-raincoat/`](https://sarzaminaryan.ir/trash-bag-emergency-raincoat/) ← **۱۲۸ کلیک، ۸۳۹ ایمپرشن، رتبهٔ ۳٫۴۲**
  - [`https://sarzaminaryan.ir/travel-guide/trash-bag-emergency-raincoat/`](https://sarzaminaryan.ir/travel-guide/trash-bag-emergency-raincoat/) ← **۱۵ کلیک، ۱۴۵ ایمپرشن، رتبهٔ ۲٫۷۸**
- **ریشه‌یابی در کد مخزن:** زیرساخت مهاجرت امن و ریدایرکت ۳۰۱ در `wp-content/themes/sarzaminaryan-child/inc/guide-migrate.php` آماده است و به دستور پیشین مالک فقط با فشردن دکمهٔ مهاجرت در پیشخوان وردپرس فعال می‌شود.
- **حکم ایمنی (توقف و پرسش):** چون نهایی‌سازی مهاجرت یا تغییر ریدایرکت بین نوشته‌های عمومی (`post`) و پست‌تایپ راهنما (`guide`) دو بخش سایت را تحت تاثیر قرار می‌دهد، **هیچ تغییری بدون تایید صریح شما روی آن اعمال نشد**.

### عارضهٔ ۲ (فرصت طلایی رشد ترافیک بدون ریسک جانبی): شهرستان‌های پرنمایش با CTR زیر ۱٫۵٪ در صفحهٔ اول گوگل
- صفحات زیر همین حالا در رتبه‌های **۷ تا ۹٫۹ گوگل** هستند و هزاران ایمپرشن دارند، اما به‌دلیل عنوان سئو/توضیح متای قدیمی یا متن پیش از بازنویسی، کلیک کمی می‌گیرند:
  1. [`/city/andika/`](https://sarzaminaryan.ir/city/andika/) — **۴٬۹۸۸ ایمپرشن**، ۲۲ کلیک، CTR `0.44%`، رتبهٔ `7.10`
  2. [`/city/baharestan/`](https://sarzaminaryan.ir/city/baharestan/) — **۳٬۶۳۰ ایمپرشن**، ۳۷ کلیک، CTR `1.02%`، رتبهٔ `9.64`
  3. [`/city/andimeshk/`](https://sarzaminaryan.ir/city/andimeshk/) — **۲٬۳۶۹ ایمپرشن**، ۱۸ کلیک، CTR `0.76%`، رتبهٔ `9.09`
  4. [`/city/shahreza/`](https://sarzaminaryan.ir/city/shahreza/) — **۲٬۰۹۸ ایمپرشن**، ۲۴ کلیک، CTR `1.14%`، رتبهٔ `8.86`
  5. [`/city/karun/`](https://sarzaminaryan.ir/city/karun/) — **۱٬۷۲۳ ایمپرشن**، ۸ کلیک، CTR `0.46%`، رتبهٔ `8.03`
  6. [`/city/roshtkhar/`](https://sarzaminaryan.ir/city/roshtkhar/) — **۱٬۵۵۱ ایمپرشن**، ۱۱ کلیک، CTR `0.71%`، رتبهٔ `10.09`
  7. [`/city/raz-jargalan/`](https://sarzaminaryan.ir/city/raz-jargalan/) — **۱٬۴۳۰ ایمپرشن**، ۱۳ کلیک، CTR `0.91%`، رتبهٔ `8.87`
  8. [`/city/dezpart/`](https://sarzaminaryan.ir/city/dezpart/) — **۱٬۳۵۵ ایمپرشن**، ۹ کلیک، CTR `0.66%`، رتبهٔ `8.39`
  9. [`/city/miandoab/`](https://sarzaminaryan.ir/city/miandoab/) — **۱٬۳۴۸ ایمپرشن**، ۱۴ کلیک، CTR `1.04%`، رتبهٔ `8.72`
  10. [`/city/jajarm/`](https://sarzaminaryan.ir/city/jajarm/) — **۱٬۳۲۲ ایمپرشن**، ۱۸ کلیک، CTR `1.36%`، رتبهٔ `9.89`
  11. [`/city/qayenat/`](https://sarzaminaryan.ir/city/qayenat/) — **۱٬۲۰۳ ایمپرشن**، ۴ کلیک، CTR `0.33%`، رتبهٔ `8.75` *(در صف فوری موج `w25` دستهٔ ت!)*
  12. [`/city/esfarayen/`](https://sarzaminaryan.ir/city/esfarayen/) — **۹۵۸ ایمپرشن**، ۶ کلیک، CTR `0.63%`، رتبهٔ `9.74` *(در صف فوری موج `w25` دستهٔ ت!)*

### عارضهٔ ۳ (بهداشت ایندکس و اسلاگ‌های عددی قدیمی):
- در سرچ کنسول آثار URLهایی مانند `/سلام-دنیا/` (۴ ایمپرشن)، `/category/دستهبندی-نشده/` (۱۴ ایمپرشن) و چند اسلاگ عددی جاذبه مانند `/attraction/9235-tang-e-sayad-national-park/` در کنار `/attraction/tang-e-sayad-national-park/` و `/attraction/23328-sar-agha-seyed-village/` در کنار `/attraction/sar-agha-seyed-village/` دیده می‌شود که در کاتالوگ جاذبه‌ها با برچسب `NUMERIC_SLUG_PREFIX` علامت‌گذاری شده‌اند تا با ریدایرکت ۳۰۱ استاندارد یکپارچه شوند.
"""
    files[CATALOG_DIR / "SEO-DIAGNOSTICS-2026.md"] = seo_doc
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify catalog files are up to date without writing.")
    args = ap.parse_args()

    data = build_master_data()
    json_out = DATA_DIR / "master-catalog.json"
    json_str = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    md_files = render_markdown_files(data)

    if args.check:
        if not json_out.exists() or json_out.read_text(encoding="utf-8") != json_str:
            print(f"OUT OF DATE: {json_out}")
            return 1
        for path, content in md_files.items():
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                print(f"OUT OF DATE: {path}")
                return 1
        print("OK: content-catalog is in sync.")
        return 0

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json_str, encoding="utf-8")
    for path, content in md_files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(
        f"Generated content-catalog: {data['summary']['counties_total']} counties, "
        f"{data['summary']['provinces_total']} provinces, "
        f"{data['summary']['attractions_live_discovered']} live attractions, "
        f"{data['summary']['guides_total']} camping guides."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
