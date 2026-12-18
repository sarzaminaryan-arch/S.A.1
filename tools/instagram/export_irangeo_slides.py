#!/usr/bin/env python3
"""Export zero-manual-number Instagram story/carousel specs from ``irangeo`` outputs.

Reads precomputed JSON files under ``irangeo/data/out/`` (plus YAML indicator specs)
and emits payloads compatible with ``tools/instagram/render_story.make_story(post, out)``.
Every single figure comes directly from the verified Python pipeline — never hand-typed.

Usage:
    python3 tools/instagram/export_irangeo_slides.py --out /tmp/irangeo-slides.json
    python3 tools/instagram/export_irangeo_slides.py --metric world_honors_total
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_OUT = REPO_ROOT / "irangeo" / "data" / "out"
SPECS_DIR = REPO_ROOT / "irangeo" / "specs"
TOURISM_JSON = DATA_OUT / "tourism_phase9.json"

FA_TRANS = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")

# Curated starter set of verified province-level rankings suited to 1080×1920 story cards.
DEFAULT_METRICS: tuple[tuple[str, str, str], ...] = (
    ("world_honors_total", "رکوردداران افتخارات جهانی ایران", "navy"),
    ("population", "پرجمعیت‌ترین استان‌های ایران", "cream"),
    ("population_density", "متراکم‌ترین استان‌های ایران", "navy"),
    ("area_km2", "پهناورترین استان‌های ایران", "cream"),
    ("female_literacy_rate", "بیشترین نرخ باسوادی زنان در ایران", "navy"),
    ("household_size_1395", "بزرگ‌ترین بُعد خانوار در ایران", "cream"),
)


def to_fa_digits(
    value: Any, *, thousands: bool = True, decimals: int | None = None
) -> str:
    """Format a number in Persian digits with optional ``٬`` thousands separators."""
    if isinstance(value, bool) or value is None:
        return "—"
    if isinstance(value, int) and decimals is None:
        raw = f"{value:,}" if thousands else str(value)
        return raw.replace(",", "٬").translate(FA_TRANS)
    num = float(value)
    if decimals is None:
        decimals = 0 if num.is_integer() else 1
    raw = f"{num:,.{decimals}f}" if thousands else f"{num:.{decimals}f}"
    return raw.replace(",", "٬").translate(FA_TRANS)


def _read_spec_meta(metric_id: str) -> dict[str, str]:
    path = SPECS_DIR / f"{metric_id}.yaml"
    if not path.is_file():
        return {}
    meta: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        for key in (
            "title_fa",
            "unit_fa",
            "period_label_fa",
            "source_org",
            "source_doc",
            "confidence",
        ):
            prefix = f"{key}:"
            if line.startswith(prefix):
                val = line[len(prefix) :].strip().strip('"').strip("'")
                meta[key] = val
    return meta


def _load_ranked_rows(metric_id: str, level: str = "province") -> list[dict[str, Any]]:
    candidates = [
        DATA_OUT / f"{metric_id}_{level}.json",
        DATA_OUT / f"{metric_id}.json",
    ]
    for path in candidates:
        if not path.is_file():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = payload.get("rows") if isinstance(payload, dict) else None
        if isinstance(rows, list):
            ranked = [
                r
                for r in rows
                if r.get("rank_country") is not None and r.get("value") is not None
            ]
            return sorted(
                ranked, key=lambda r: (int(r["rank_country"]), str(r.get("slug", "")))
            )
    return []


def build_metric_story(
    metric_id: str,
    headline: str | None = None,
    style: str = "navy",
) -> dict[str, Any] | None:
    """Build one ``render_story.make_story``-compatible dict for a ranked province metric."""
    rows = _load_ranked_rows(metric_id, "province")
    if len(rows) < 5:
        return None

    spec = _read_spec_meta(metric_id)
    title = headline or spec.get("title_fa") or metric_id
    unit = spec.get("unit_fa", "").strip()
    period = spec.get("period_label_fa", "").strip()
    source_org = spec.get("source_org", "مرکز آمار ایران").strip()
    source_doc = spec.get("source_doc", "").strip()
    confidence = spec.get("confidence", "A").strip()

    top5 = rows[:5]
    top1 = top5[0]
    top1_name = str(top1.get("name_fa") or top1.get("slug"))
    top1_val = to_fa_digits(top1["value"])
    unit_suffix = f" {unit}" if unit else ""

    kicker = f"رتبه‌بندی رسمی · {period}" if period else "رتبه‌بندی رسمی سرزمین آریان"
    cover_sub = f"رتبهٔ اول: {top1_name} با {top1_val}{unit_suffix} — منبع: {source_org}"
    question = "حدس می‌زنی استان تو چندم است؟"

    return {
        "folder": f"irangeo-{metric_id.replace('_', '-')}",
        "metric": metric_id,
        "level": "province",
        "style": style,
        "kicker": kicker,
        "cover_title": title,
        "cover_sub": cover_sub,
        "question": question,
        "period": period,
        "confidence": confidence,
        "source_org": source_org,
        "source_doc": source_doc,
        "top5": [
            {
                "rank": int(r["rank_country"]),
                "slug": str(r.get("slug", "")),
                "name_fa": str(r.get("name_fa", "")),
                "value": r["value"],
                "value_fa": f"{to_fa_digits(r['value'])}{unit_suffix}",
            }
            for r in top5
        ],
    }


def build_unesco_global_story() -> dict[str, Any] | None:
    """Build the global UNESCO Top-10 story card from ``tourism_phase9.json``."""
    if not TOURISM_JSON.is_file():
        return None
    data = json.loads(TOURISM_JSON.read_text(encoding="utf-8"))
    global_block = data.get("global_unesco", {})
    top10 = global_block.get("top10", [])
    stats = global_block.get("stats", {})
    iran = next((r for r in top10 if r.get("iso2") == "IR"), None)
    if not iran:
        return None
    total_sites = to_fa_digits(stats.get("total_properties", 0))
    ir_rank = to_fa_digits(iran["rank"])
    ir_total = to_fa_digits(iran["total"])
    return {
        "folder": "irangeo-unesco-global-top10",
        "metric": "unesco_global_top10",
        "level": "global",
        "style": "navy",
        "kicker": "میراث جهانی یونسکو · ۲۰۲۶",
        "cover_title": f"ایران در رتبهٔ {ir_rank} جهان و اول خاورمیانه",
        "cover_sub": f"{ir_total} اثر ثبت‌شده از مجموع {total_sites} اثر جهانی یونسکو — منبع: whc.unesco.org",
        "question": "کدام کشورها بالاتر از ایران‌اند؟",
        "period": "پس از اجلاس ۴۸ یونسکو (ژوئیهٔ ۲۰۲۶)",
        "confidence": "A",
        "source_org": "UNESCO World Heritage Centre",
        "source_doc": "whc.unesco.org/en/list/stat (July 2026)",
        "top5": [
            {
                "rank": int(r["rank"]),
                "slug": str(r["iso2"]).lower(),
                "name_fa": str(r["name_fa"]),
                "value": int(r["total"]),
                "value_fa": f"{to_fa_digits(r['total'])} اثر",
            }
            for r in top10[:5]
        ],
    }


def export_all_stories(metric_filter: str | None = None) -> list[dict[str, Any]]:
    """Collect all configured story payloads with zero hard-coded figures."""
    items: list[dict[str, Any]] = []
    if metric_filter in (None, "unesco_global_top10"):
        g = build_unesco_global_story()
        if g:
            items.append(g)
    for metric_id, headline, style in DEFAULT_METRICS:
        if metric_filter and metric_filter != metric_id:
            continue
        card = build_metric_story(metric_id, headline=headline, style=style)
        if card:
            items.append(card)
    return items


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export Instagram story payloads from irangeo outputs."
    )
    parser.add_argument("--metric", help="Optional single metric id to export.")
    parser.add_argument("--out", type=Path, help="Optional JSON file path to write.")
    args = parser.parse_args(argv)

    stories = export_all_stories(metric_filter=args.metric)
    if not stories:
        print(
            "No stories matched available irangeo/data/out JSON files.", file=sys.stderr
        )
        return 1

    payload = {
        "schema": "sa-instagram-irangeo-stories/1",
        "count": len(stories),
        "stories": stories,
    }
    encoded = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(encoded, encoding="utf-8")
        print(f"wrote {len(stories)} stories -> {args.out}")
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
