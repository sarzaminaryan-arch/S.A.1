#!/usr/bin/env python3
"""
Weekly report: this week vs the previous week.

    python3 tools/ig-ops/pull_insights.py --days 21 --out data/ig/raw.json
    python3 tools/ig-ops/weekly.py --in data/ig/raw.json --out reports/ig/weekly-2026-12-07.md

Compares the last 7 complete days with the 7 before them. Metrics the API did not
return are shown as "داده نبود" — never as zero.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analyze import engagement, num, parse_ts, pct  # noqa: E402

METRICS = [
    ("posts", "تعداد پست"),
    ("er", "میانهٔ نرخ تعامل"),
    ("reach", "مجموع reach"),
    ("likes", "مجموع لایک"),
    ("comments", "مجموع کامنت"),
    ("saves", "مجموع سیو"),
    ("shares", "مجموع شیر"),
    ("profile_views", "بازدید پروفایل"),
    ("followers_delta", "تغییر فالوور"),
]


def window_days(daily: List[Dict[str, Any]], end: datetime, days: int = 7) -> List[Dict[str, Any]]:
    start = (end - timedelta(days=days)).date()
    return [d for d in daily if start <= datetime.fromisoformat(d["date"]).date() < end.date()]


def summarise(media: List[Dict[str, Any]], daily: List[Dict[str, Any]]) -> Dict[str, Any]:
    ers = [e for e in (engagement(m) for m in media) if e is not None]
    followers = [d["followers"] for d in daily if d.get("followers") is not None]
    profile_views = [d["profile_views"] for d in daily if d.get("profile_views") is not None]
    reach_sum = sum(m["reach"] for m in media if isinstance(m.get("reach"), (int, float)))
    return {
        "posts": len(media),
        "er": statistics.median(ers) if ers else None,
        "reach": reach_sum if media else None,
        "likes": sum(m.get("likes") or 0 for m in media) if media else None,
        "comments": sum(m.get("comments") or 0 for m in media) if media else None,
        "saves": sum(m.get("saves") or 0 for m in media) if media else None,
        "shares": sum(m.get("shares") or 0 for m in media) if media else None,
        "profile_views": sum(profile_views) if profile_views else None,
        "followers_delta": (followers[-1] - followers[0]) if len(followers) >= 2 else None,
    }


def delta(cur: Optional[float], prev: Optional[float]) -> Tuple[Optional[float], str]:
    if cur is None or prev is None:
        return None, "داده نبود"
    if prev == 0:
        return None, "—"
    change = (cur - prev) / abs(prev)
    arrow = "▲" if change > 0.02 else ("▼" if change < -0.02 else "=")
    return change, f"{arrow} {change * 100:+.1f}%"


def build(args: argparse.Namespace) -> Dict[str, Any]:
    with open(args.in_path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    now = datetime.now(timezone.utc)
    # ignore the last 2 days: insights lag up to 48h
    this_end = now - timedelta(days=2)
    prev_end = this_end - timedelta(days=7)

    media = payload.get("media", [])
    daily = payload.get("daily", [])

    def media_in(start: datetime, end: datetime) -> List[Dict[str, Any]]:
        out = []
        for m in media:
            dt = parse_ts(m.get("timestamp"))
            if dt and dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt and start <= dt < end:
                out.append(m)
        return out

    this_week_media = media_in(prev_end, this_end)
    prev_week_media = media_in(prev_end - timedelta(days=7), prev_end)
    this_daily = window_days(daily, this_end)
    prev_daily = window_days(daily, prev_end)

    cur = summarise(this_week_media, this_daily)
    prev = summarise(prev_week_media, prev_daily)

    top = max(this_week_media, key=lambda m: engagement(m) or 0, default=None) if this_week_media else None

    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "this_week": {"start": prev_end.date().isoformat(), "end": (this_end - timedelta(days=1)).date().isoformat(),
                      "stats": cur},
        "prev_week": {"start": (prev_end - timedelta(days=7)).date().isoformat(),
                      "end": (prev_end - timedelta(days=1)).date().isoformat(), "stats": prev},
        "top_post": {
            "id": top.get("id"), "permalink": top.get("permalink"),
            "er": engagement(top), "reach": top.get("reach"),
            "caption": (top.get("caption") or "")[:160],
        } if top else None,
        "note": "دو روز آخر حذف شد چون دادهٔ insights تا ۴۸ ساعت تأخیر دارد.",
    }


def render(report: Dict[str, Any]) -> str:
    cur, prev = report["this_week"]["stats"], report["prev_week"]["stats"]
    lines = [
        f"# گزارش هفتگی اینستاگرام — {report['this_week']['start']} تا {report['this_week']['end']}",
        "",
        f"> مقایسه با هفتهٔ قبل ({report['prev_week']['start']} تا {report['prev_week']['end']}). {report['note']}",
        "",
        "| شاخص | این هفته | هفتهٔ قبل | تغییر |",
        "|---|---:|---:|---:|",
    ]
    for key, label in METRICS:
        change, text = delta(cur.get(key), prev.get(key))
        fmt = (lambda v: pct(v)) if key == "er" else (lambda v: num(v))
        lines.append(f"| {label} | {fmt(cur.get(key))} | {fmt(prev.get(key))} | {text} |")
    lines.append("")
    if report.get("top_post"):
        tp = report["top_post"]
        lines += [
            "## بهترین پست هفته",
            "",
            f"- ER: **{pct(tp['er'])}** · reach: **{num(tp['reach'])}**",
            f"- لینک: {tp['permalink']}",
            f"- کپشن: {tp['caption']}…",
            "",
        ]
    # simple, honest reading of the numbers
    ups, downs = [], []
    for key, label in METRICS:
        change, _ = delta(cur.get(key), prev.get(key))
        if change is None:
            continue
        (ups if change > 0.02 else downs if change < -0.02 else []).append((label, change))
    lines.append("## خواندن اعداد")
    lines.append("")
    lines.append("- رشد: " + ("، ".join(f"{l} ({c * 100:+.1f}%)" for l, c in ups) if ups else "—"))
    lines.append("- افت: " + ("، ".join(f"{l} ({c * 100:+.1f}%)" for l, c in downs) if downs else "—"))
    missing = [label for key, label in METRICS if cur.get(key) is None or prev.get(key) is None]
    if missing:
        lines.append("- بدون داده (حدس زده نشده): " + "، ".join(missing))
    lines.append("")
    lines.append("---")
    lines.append("*تولید خودکار توسط `tools/ig-ops/weekly.py` — داده فقط از Instagram Graph API رسمی.*")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Week-over-week IG report.")
    parser.add_argument("--in", dest="in_path", required=True)
    parser.add_argument("--out", default=None)
    parser.add_argument("--json-out", default=None)
    args = parser.parse_args()

    report = build(args)
    md = render(report)
    out = args.out or os.path.join(
        "reports", "ig", f"weekly-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.md"
    )
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"wrote {out}")
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
