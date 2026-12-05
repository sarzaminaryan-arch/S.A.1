#!/usr/bin/env python3
"""
Build the 30-day content calendar from the analysis + the existing topic banks.

    python3 tools/ig-ops/content_calendar.py --analysis reports/ig/analysis.json \
        --days 30 --start 2026-12-06 --out reports/ig/calendar.json

Inputs
  * analysis JSON produced by `analyze.py --json-out`
  * topic banks: tools/instagram/databank.py (RECORDS), cities.py (CITIES), people.py
  * brand.json (caption rules, hashtags, site link, avoid-list)

Output
  * JSON plan (consumed by publish.py --plan ... --day N --approve)
  * Markdown table for humans / Google Sheets
  * SQL for the ig_calendar table

Nothing is published here. The plan is `status: draft` until the owner approves.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from analyze import HASHTAG_RE, pct  # noqa: E402

WEEKDAYS_FA = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"]
TOPIC_MODULES = ["databank.py", "cities.py", "people.py"]


def load_module(path: str):
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)  # type: ignore[union-attr]
    except Exception as exc:  # noqa: BLE001
        print(f"  ! could not import {path}: {exc}")
        return None
    return module


def first_attr(module: Any, names: List[str]) -> Optional[List[Any]]:
    for name in names:
        value = getattr(module, name, None)
        if isinstance(value, list) and value:
            return value
    return None


def load_topics() -> List[Dict[str, Any]]:
    """Normalise every bank into {topic, claim, detail, city, province, category, grade, source}."""
    topics: List[Dict[str, Any]] = []
    for fname in TOPIC_MODULES:
        module = load_module(os.path.join(REPO, "tools", "instagram", fname))
        if module is None:
            continue
        records = first_attr(module, ["RECORDS", "POSTS", "ITEMS"])
        cities = first_attr(module, ["CITIES"])
        people = first_attr(module, ["PEOPLE", "FACES"])

        for r in records or []:
            if isinstance(r, dict) and r.get("postable") is False:
                continue
            top = r.get("top") or []
            answer = "، ".join(f"{name} ({value})" for name, value in top[:3]) if top else ""
            topics.append({
                "source_bank": fname,
                "topic": r.get("claim") or r.get("id") or "",
                "category": r.get("cat") or "",
                "detail": answer,
                "unit": r.get("unit") or "",
                "year": str(r.get("year") or ""),
                "grade": r.get("grade") or "",
                "note": r.get("note") or "",
                "id": r.get("id"),
            })
        for c in cities or []:
            for t in (c.get("titles") or [])[:2]:
                topics.append({
                    "source_bank": fname,
                    "topic": f"{c.get('city')}: {t.get('t')}",
                    "category": c.get("province") or "",
                    "detail": t.get("d") or "",
                    "unit": "",
                    "year": str(t.get("y") or ""),
                    "grade": t.get("g") or "",
                    "note": "",
                    "city": c.get("city"),
                    "province": c.get("province"),
                    "id": t.get("t"),
                })
        for p in people or []:
            topics.append({
                "source_bank": fname,
                "topic": f"{p.get('name')}: {p.get('claim') or p.get('field') or ''}".strip(": "),
                "category": p.get("field") or p.get("category") or "",
                "detail": p.get("detail") or p.get("note") or "",
                "unit": "",
                "year": str(p.get("year") or ""),
                "grade": p.get("grade") or "",
                "note": "",
                "city": p.get("city") or p.get("birth_city"),
                "id": p.get("id") or p.get("name"),
            })
    # de-duplicate on topic text
    seen = set()
    unique = []
    for t in topics:
        key = re.sub(r"\s+", " ", (t.get("topic") or "").strip())
        if not key or key in seen:
            continue
        seen.add(key)
        unique.append(t)
    return unique


def hashtag_pool(analysis: Dict[str, Any], brand: Dict[str, Any]) -> List[str]:
    pool: List[str] = []
    for row in (analysis.get("hashtags", {}).get("rows") or []):
        if row.get("n", 0) >= 2 and (row.get("delta_vs_account") or 0) >= 0:
            pool.append(row["tag"] if row["tag"].startswith("#") else f"#{row['tag']}")
    for base in ["#iran", "#سرزمین_آریان", "#جغرافیا", "#آمار", "#ایران"]:
        if base not in pool:
            pool.append(base)
    return pool


def pick_format(analysis: Dict[str, Any]) -> str:
    types = {k: v for k, v in (analysis.get("by_product_type") or {}).items() if v.get("significant")}
    if not types:
        return "CAROUSEL"
    best = max(types.items(), key=lambda kv: kv[1].get("median_er") or 0)
    mapping = {"CAROUSEL_ALBUM": "CAROUSEL", "REELS": "REELS", "IMAGE": "IMAGE", "VIDEO": "REELS"}
    return mapping.get(best[0], "CAROUSEL")


def best_slots(analysis: Dict[str, Any]) -> Dict[str, Any]:
    days = [d for d in (analysis.get("by_weekday") or []) if d.get("n", 0) >= 3]
    hours = [h for h in (analysis.get("by_hour") or []) if h.get("n", 0) >= 3]
    return {
        "best_weekday": days[0]["key"] if days else None,
        "best_weekday_label": days[0]["bucket"] if days else None,
        "worst_weekday": days[-1]["key"] if days else None,
        "best_hour": int(hours[0]["key"]) if hours else 19,
        "best_hour_label": hours[0]["bucket"] if hours else "19:00",
        "evidence": {"days": days[:3], "hours": hours[:5]},
    }


def build_caption(topic: Dict[str, Any], brand: Dict[str, Any], tags: List[str],
                  slot: Dict[str, Any]) -> str:
    site = brand.get("site", "https://sarzaminaryan.ir")
    title = topic.get("topic") or "یک دانستنی"
    city = topic.get("city") or topic.get("category") or ""
    hook = f"آیا می‌دانستید؟ {title}" if not title.strip().endswith(("؟", "?")) else title
    lines = [hook, ""]
    if topic.get("detail"):
        clue_count = topic["detail"].count("،") + 1
        label = "سه سرنخ:" if clue_count >= 3 else ("دو سرنخ:" if clue_count == 2 else "سرنخ:")
        lines += [label, f"• {topic['detail']}", ""]
    if topic.get("year") or topic.get("grade"):
        lines.append(f"دوره: {topic.get('year') or '—'} · درجهٔ اعتبار: {topic.get('grade') or '—'}")
        lines.append("")
    lines += [
        "این عدد قطعی نیست؛ آمار بسیاری از شاخص‌ها به تفکیک شهر/استان شفاف منتشر نمی‌شود.",
        "حدس تو چه بود؟ 👇",
        "",
        f"جزئیات و منبع: {site}",
        "",
        " ".join(tags[: brand.get("caption_rules", {}).get("hashtags_max", 10)]),
    ]
    return "\n".join(lines)


def build_plan(args: argparse.Namespace) -> Dict[str, Any]:
    with open(args.analysis, "r", encoding="utf-8") as fh:
        analysis = json.load(fh)
    brand_path = args.brand or os.path.join(HERE, "brand.json")
    brand = {}
    if os.path.exists(brand_path):
        with open(brand_path, "r", encoding="utf-8") as fh:
            brand = json.load(fh)

    topics = load_topics()
    if not topics:
        raise SystemExit("No topics found in tools/instagram/{databank,cities,people}.py")

    slots = best_slots(analysis)
    default_format = pick_format(analysis)
    pool = hashtag_pool(analysis, brand)
    start = date.fromisoformat(args.start) if args.start else date.today()

    days: List[Dict[str, Any]] = []
    for i in range(args.days):
        d = start + timedelta(days=i)
        topic = topics[i % len(topics)]
        # worst weekday -> lighter format (single image) instead of a full carousel
        fmt = "IMAGE" if (slots["best_weekday"] is not None and d.weekday() == slots["best_weekday"]
                          and slots["worst_weekday"] == d.weekday()) else default_format
        hour = slots["best_hour"] if d.weekday() != (slots["worst_weekday"] or -1) else max(12, slots["best_hour"] - 3)
        tags = pool[:8] if i % 3 else pool[:6]
        caption = build_caption(topic, brand, tags, slots)
        days.append({
            "day": i + 1,
            "planned_date": d.isoformat(),
            "planned_weekday": WEEKDAYS_FA[d.weekday()],
            "planned_hour": hour,
            "topic": topic.get("topic"),
            "category": topic.get("category"),
            "format": fmt,
            "caption_draft": caption,
            "hashtags": tags,
            "first_comment_draft": (
                f"✅ پاسخ: {topic.get('detail') or topic.get('topic')} — منبع این عدد در سایت هست و "
                "غیررسمی علامت خورده. حدس تو چه بود؟ 👇"
            ),
            "image_placeholder": f"{(topic.get('id') or 'post')}-{d.isoformat()}.jpg",
            "source_bank": topic.get("source_bank"),
            "topic_id": topic.get("id"),
            "status": "draft",
            "rationale": (
                f"فرمت از میانهٔ ER گذشته ({default_format})؛ ساعت {hour:02d}:00 از بهترین ساعت؛ "
                f"موضوع از بانک {topic.get('source_bank')}"
            ),
        })

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "window": {"start": start.isoformat(), "days": args.days},
        "strategy": {
            "default_format": default_format,
            "slots": slots,
            "hashtag_pool": pool,
            "account_median_er": (analysis.get("headline") or {}).get("median_er"),
            "brand": brand.get("page_name"),
        },
        "topics_available": len(topics),
        "days": days,
    }


def to_markdown(plan: Dict[str, Any]) -> str:
    s = plan["strategy"]
    lines = [
        f"# تقویم محتوایی ۳۰ روزه — {s.get('brand') or 'سرزمین آریان'}",
        "",
        f"- بازه: {plan['window']['start']} تا {plan['window']['days']} روز",
        f"- فرمت پیش‌فرض: **{s['default_format']}** (بر پایهٔ میانهٔ نرخ تعامل)",
        f"- ساعت پیش‌فرض: **{s['slots']['best_hour_label']}** به وقت ایران",
        f"- بهترین روز: **{s['slots']['best_weekday_label'] or '—'}** · "
        f"ضعیف‌ترین: **{(WEEKDAYS_FA[s['slots']['worst_weekday']] if s['slots']['worst_weekday'] is not None else '—')}**",
        f"- ست هشتگ: {' '.join(s['hashtag_pool'][:10])}",
        f"- موضوعات در بانک: {plan['topics_available']}",
        "",
        "> وضعیت همهٔ ردیف‌ها `draft` است. هیچ‌کدام بدون تأیید مالک منتشر نمی‌شود.",
        "",
        "| روز | تاریخ | ساعت | فرمت | موضوع | بانک |",
        "|---:|---|---:|---|---|---|",
    ]
    for d in plan["days"]:
        lines.append(
            f"| {d['day']} | {d['planned_date']} ({d['planned_weekday']}) | {d['planned_hour']:02d}:00 | "
            f"{d['format']} | {d['topic']} | {d['source_bank']} |"
        )
    lines += ["", "## نمونهٔ کپشن (روز ۱)", "", "```", plan["days"][0]["caption_draft"], "```", ""]
    return "\n".join(lines)


def to_sql(plan: Dict[str, Any]) -> str:
    def q(v: Any) -> str:
        if v is None:
            return "NULL"
        if isinstance(v, (int, float)):
            return str(v)
        if isinstance(v, list):
            arr = "{" + ",".join('"' + str(x).replace('"', '\\"') + '"' for x in v) + "}"
            return f"'{arr}'::text[]"
        return "'" + str(v).replace("'", "''") + "'"

    lines = ["-- generated by tools/ig-ops/content_calendar.py", "BEGIN;"]
    for d in plan["days"]:
        lines.append(
            "INSERT INTO public.ig_calendar (planned_date, planned_hour, topic, format, caption_draft, "
            "hashtags, slide_plan, status) VALUES ("
            + ", ".join([q(d["planned_date"]), q(d["planned_hour"]), q(d["topic"]), q(d["format"]),
                         q(d["caption_draft"]), q(d["hashtags"]),
                         q(json.dumps({"first_comment": d["first_comment_draft"],
                                       "image": d["image_placeholder"],
                                       "rationale": d["rationale"]}, ensure_ascii=False)),
                         q("draft")])
            + ") ON CONFLICT (planned_date, topic) DO UPDATE SET "
              "caption_draft=EXCLUDED.caption_draft, format=EXCLUDED.format, hashtags=EXCLUDED.hashtags;"
        )
    lines.append("COMMIT;")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a 30-day IG content calendar from the analysis.")
    parser.add_argument("--analysis", required=True)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--start", default=None, help="YYYY-MM-DD (default: today)")
    parser.add_argument("--brand", default=None)
    parser.add_argument("--out", default=os.path.join("data", "ig", "calendar.json"))
    parser.add_argument("--md-out", default=None)
    parser.add_argument("--sql-out", default=None)
    args = parser.parse_args()

    plan = build_plan(args)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, ensure_ascii=False, indent=2)

    md = to_markdown(plan)
    md_path = args.md_out or os.path.join(os.path.dirname(os.path.abspath(args.out)) or ".", "calendar.md")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(md)

    if args.sql_out:
        with open(args.sql_out, "w", encoding="utf-8") as fh:
            fh.write(to_sql(plan))

    print(f"topics in banks : {plan['topics_available']}")
    print(f"default format  : {plan['strategy']['default_format']}")
    print(f"best hour       : {plan['strategy']['slots']['best_hour_label']} (Iran)")
    print(f"plan days       : {len(plan['days'])}")
    print(f"wrote {args.out}")
    print(f"wrote {md_path}")
    if args.sql_out:
        print(f"wrote {args.sql_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
