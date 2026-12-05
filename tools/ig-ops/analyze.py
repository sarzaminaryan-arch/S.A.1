#!/usr/bin/env python3
"""
Turn a pull_insights.py JSON payload into the analysis + report.

Everything here is pure computation over the JSON — no network. That means it can be
unit-tested on fixtures (see tests/test_analyze.py) and re-run without touching Instagram.

    python3 tools/ig-ops/analyze.py --in data/ig/raw.json \
        --out reports/ig/analysis-2026-12-04.md --json-out reports/ig/analysis-2026-12-04.json

Formulas (as specified by the page owner):
    engagement_rate = (likes + comments + saves + shares) / reach
Any input the API did not return stays null and is reported as "unavailable".
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple

HASHTAG_RE = re.compile(r"#[\w\u0600-\u06FF]+")
URL_RE = re.compile(r"https?://\S+")
MENTION_RE = re.compile(r"@\w+")
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]"
)
WEEKDAYS_FA = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"]

MIN_REACH_FOR_RANKING = 10  # below this, ER is noise (a handful of views)
MIN_SAMPLE = 3              # minimum posts to call a pattern "significant"


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------


def parse_ts(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S+%f%z", "%Y-%m-%d %H:%M:%S%z"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def local_hour(ts: Optional[str], tz_offset_hours: float) -> Optional[int]:
    dt = parse_ts(ts)
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return (dt + timedelta(hours=tz_offset_hours)).hour


def local_weekday(ts: Optional[str], tz_offset_hours: float) -> Optional[int]:
    """0 = Monday … 6 = Sunday, in the audience's local time."""
    dt = parse_ts(ts)
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return (dt + timedelta(hours=tz_offset_hours)).weekday()


def engagement(row: Dict[str, Any]) -> Optional[float]:
    """(likes+comments+saves+shares)/reach. None if any required input is missing."""
    reach = row.get("reach")
    if not isinstance(reach, (int, float)) or reach <= 0:
        return None
    parts = [row.get(k) for k in ("likes", "comments", "saves", "shares")]
    if any(p is None or not isinstance(p, (int, float)) for p in parts):
        return None
    return (sum(parts)) / reach


def caption_stats(caption: Optional[str]) -> Dict[str, Any]:
    text = caption or ""
    clean = URL_RE.sub("", MENTION_RE.sub("", text)).strip()
    first_line = clean.split("\n")[0].strip() if clean else ""
    return {
        "chars": len(clean),
        "words": len(clean.split()),
        "lines": len([l for l in clean.split("\n") if l.strip()]),
        "hashtags": HASHTAG_RE.findall(text),
        "has_question_hook": bool(re.search(r"[؟?]\s*$", first_line)),
        "has_did_you_know": bool(re.search(r"آیا\s*می.?دانستید|می.?دانستید", first_line)),
        "has_number_in_hook": bool(re.search(r"\d", first_line)),
        "emoji_count": len(EMOJI_RE.findall(text)),
        "first_line": first_line[:120],
    }


def safe_median(values: Iterable[float]) -> Optional[float]:
    vals = [v for v in values if isinstance(v, (int, float))]
    return statistics.median(vals) if vals else None


def mean(values: Iterable[float]) -> Optional[float]:
    vals = [v for v in values if isinstance(v, (int, float))]
    return statistics.fmean(vals) if vals else None


def pct(value: Optional[float], digits: int = 2) -> str:
    if value is None:
        return "—"
    return f"{value * 100:.{digits}f}%"


def num(value: Optional[float], digits: int = 0) -> str:
    if value is None:
        return "—"
    if digits == 0:
        return f"{int(round(value)):,}".replace(",", "٬")
    return f"{value:,.{digits}f}"


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------


def analyse(payload: Dict[str, Any], tz_offset_hours: float = 3.5) -> Dict[str, Any]:
    media = [m for m in payload.get("media", []) if m.get("id")]
    for row in media:
        row["_er"] = engagement(row)
        row["_cs"] = caption_stats(row.get("caption"))
        row["_hour"] = local_hour(row.get("timestamp"), tz_offset_hours)
        row["_weekday"] = local_weekday(row.get("timestamp"), tz_offset_hours)
        row["_dt"] = parse_ts(row.get("timestamp"))

    with_er = [m for m in media if m["_er"] is not None]
    ranked = [m for m in with_er if (m.get("reach") or 0) >= MIN_REACH_FOR_RANKING]

    out: Dict[str, Any] = {
        "window": payload.get("window"),
        "generated_at": payload.get("generated_at"),
        "coverage": {
            "media_total": len(media),
            "media_with_reach": sum(1 for m in media if m.get("reach") is not None),
            "media_with_er": len(with_er),
            "media_rankable": len(ranked),
            "daily_rows": len(payload.get("daily", [])),
            "demographics_available": bool(payload.get("demographics", {}).get("available")),
        },
        "totals": {
            "likes": sum(m.get("likes") or 0 for m in media),
            "comments": sum(m.get("comments") or 0 for m in media),
            "saves": sum(m.get("saves") or 0 for m in media),
            "shares": sum(m.get("shares") or 0 for m in media),
            "reach": sum(m.get("reach") or 0 for m in media),
            "views": sum(m.get("views") or 0 for m in media),
        },
    }

    er_values = [m["_er"] for m in with_er]
    out["headline"] = {
        "median_er": safe_median(er_values),
        "mean_er": mean(er_values),
        "median_reach": safe_median([m.get("reach") for m in media]),
        "median_likes": safe_median([m.get("likes") for m in media]),
        "median_comments": safe_median([m.get("comments") for m in media]),
        "median_saves": safe_median([m.get("saves") for m in media]),
        "median_shares": safe_median([m.get("shares") for m in media]),
    }

    # --- growth -------------------------------------------------------------
    daily = [d for d in payload.get("daily", []) if d.get("followers") is not None]
    growth: Dict[str, Any] = {"available": False}
    if len(daily) >= 2:
        first, last = daily[0], daily[-1]
        span_days = max(1, (datetime.fromisoformat(last["date"]) - datetime.fromisoformat(first["date"])).days)
        delta = last["followers"] - first["followers"]
        growth = {
            "available": True,
            "start_date": first["date"],
            "end_date": last["date"],
            "followers_start": first["followers"],
            "followers_end": last["followers"],
            "net_delta": delta,
            "growth_rate": (delta / first["followers"]) if first["followers"] else None,
            "per_day": delta / span_days,
            "series": daily,
        }
    else:
        growth["reason"] = (
            "follower_count was not returned by the API for this account/window "
            "(needs 100+ followers). No growth number is invented."
        )
    out["growth"] = growth

    # --- by product type ----------------------------------------------------
    by_type: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"n": 0, "er": [], "reach": [], "likes": []})
    for m in ranked:
        key = m.get("product_type") or m.get("type") or "UNKNOWN"
        bucket = by_type[key]
        bucket["n"] += 1
        bucket["er"].append(m["_er"])
        bucket["reach"].append(m.get("reach") or 0)
        bucket["likes"].append(m.get("likes") or 0)
    out["by_product_type"] = {
        k: {
            "n": v["n"],
            "median_er": safe_median(v["er"]),
            "mean_er": mean(v["er"]),
            "median_reach": safe_median(v["reach"]),
            "significant": v["n"] >= MIN_SAMPLE,
        }
        for k, v in sorted(by_type.items(), key=lambda kv: -(safe_median(kv[1]["er"]) or 0))
    }

    # --- by weekday / hour --------------------------------------------------
    def bucketise(key: str, labeler) -> List[Dict[str, Any]]:
        groups: Dict[Any, List[float]] = defaultdict(list)
        for m in ranked:
            bucket = m.get(key)
            if bucket is None:
                continue
            groups[bucket].append(m["_er"])
        rows = [
            {"bucket": labeler(k), "key": k, "n": len(v), "median_er": safe_median(v)}
            for k, v in groups.items()
        ]
        rows.sort(key=lambda r: -(r["median_er"] or 0))
        return rows

    out["by_weekday"] = bucketise("_weekday", lambda k: WEEKDAYS_FA[k])
    out["by_hour"] = bucketise("_hour", lambda k: f"{k:02d}:00")

    # --- top / bottom -------------------------------------------------------
    def brief(m: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": m.get("id"),
            "permalink": m.get("permalink"),
            "timestamp": m.get("timestamp"),
            "product_type": m.get("product_type"),
            "er": m["_er"],
            "reach": m.get("reach"),
            "likes": m.get("likes"),
            "comments": m.get("comments"),
            "saves": m.get("saves"),
            "shares": m.get("shares"),
            "hook": m["_cs"]["first_line"],
            "caption_chars": m["_cs"]["chars"],
            "hashtags": m["_cs"]["hashtags"],
        }

    ordered = sorted(ranked, key=lambda m: -m["_er"])
    out["top_posts"] = [brief(m) for m in ordered[:10]]
    out["bottom_posts"] = [brief(m) for m in ordered[-10:][::-1]]

    # --- hashtags -----------------------------------------------------------
    tag_posts: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for m in media:
        for tag in m["_cs"]["hashtags"]:
            tag_posts[tag.lower()].append(m)
    account_median = safe_median(er_values)
    tag_rows = []
    for tag, posts in tag_posts.items():
        ers = [p["_er"] for p in posts if p["_er"] is not None]
        if not ers:
            continue
        tag_rows.append(
            {
                "tag": tag,
                "n": len(posts),
                "median_er": safe_median(ers),
                "delta_vs_account": (safe_median(ers) - account_median)
                if account_median is not None and safe_median(ers) is not None
                else None,
            }
        )
    tag_rows.sort(key=lambda r: (-(r["delta_vs_account"] or -999), -r["n"]))
    out["hashtags"] = {"total_unique": len(tag_rows), "rows": tag_rows}

    # --- caption length + hook patterns -------------------------------------
    def bucket_stats(label: str, predicate) -> Dict[str, Any]:
        sel = [m for m in ranked if predicate(m)]
        ers = [m["_er"] for m in sel]
        return {"label": label, "n": len(sel), "median_er": safe_median(ers),
                "significant": len(sel) >= MIN_SAMPLE}

    out["caption_length"] = [
        bucket_stats("کوتاه (<۱۵۰ نویسه)", lambda m: m["_cs"]["chars"] < 150),
        bucket_stats("متوسط (۱۵۰–۴۰۰)", lambda m: 150 <= m["_cs"]["chars"] <= 400),
        bucket_stats("بلند (>۴۰۰)", lambda m: m["_cs"]["chars"] > 400),
    ]
    out["hooks"] = [
        bucket_stats("سؤال در خط اول", lambda m: m["_cs"]["has_question_hook"]),
        bucket_stats("«آیا می‌دانستید»", lambda m: m["_cs"]["has_did_you_know"]),
        bucket_stats("عدد در خط اول", lambda m: m["_cs"]["has_number_in_hook"]),
        bucket_stats("بدون هیچ قلابی", lambda m: not (m["_cs"]["has_question_hook"]
                                                     or m["_cs"]["has_did_you_know"]
                                                     or m["_cs"]["has_number_in_hook"])),
    ]

    # --- what top posts have in common --------------------------------------
    top = [m for m in ordered[: max(3, len(ordered) // 5)]] or ordered[:3]
    bottom = [m for m in ordered[-max(3, len(ordered) // 5):]] or ordered[-3:]

    def profile(posts: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not posts:
            return {}
        types: Dict[str, int] = defaultdict(int)
        for m in posts:
            types[m.get("product_type") or m.get("type") or "?"] += 1
        hours = [m["_hour"] for m in posts if m["_hour"] is not None]
        return {
            "n": len(posts),
            "median_er": safe_median([m["_er"] for m in posts]),
            "median_caption_chars": safe_median([m["_cs"]["chars"] for m in posts]),
            "median_hashtags": safe_median([len(m["_cs"]["hashtags"]) for m in posts]),
            "median_emoji": safe_median([m["_cs"]["emoji_count"] for m in posts]),
            "question_hook_rate": sum(1 for m in posts if m["_cs"]["has_question_hook"]) / len(posts),
            "dysk_rate": sum(1 for m in posts if m["_cs"]["has_did_you_know"]) / len(posts),
            "number_hook_rate": sum(1 for m in posts if m["_cs"]["has_number_in_hook"]) / len(posts),
            "median_hour": safe_median([float(h) for h in hours]) if hours else None,
            "types": dict(types),
            "saves_per_reach": (
                safe_median([m.get("saves") or 0 for m in posts])
                / safe_median([m.get("reach") or 0 for m in posts])
                if safe_median([m.get("reach") or 0 for m in posts])
                else None
            ),
        }

    out["pattern_comparison"] = {"top": profile(top), "bottom": profile(bottom)}
    out["demographics"] = payload.get("demographics", {"available": False})
    out["warnings"] = payload.get("warnings", [])
    return out


# ---------------------------------------------------------------------------
# Findings (data-driven, with explicit "not enough data" statements)
# ---------------------------------------------------------------------------


def findings(analysis: Dict[str, Any]) -> Tuple[List[str], List[str], List[Dict[str, str]]]:
    works: List[str] = []
    doesnt: List[str] = []
    recs: List[Dict[str, str]] = []

    types = analysis["by_product_type"]
    sig_types = {k: v for k, v in types.items() if v["significant"] and v["median_er"] is not None}
    if sig_types:
        best = max(sig_types.items(), key=lambda kv: kv[1]["median_er"])
        worst = min(sig_types.items(), key=lambda kv: kv[1]["median_er"])
        works.append(
            f"بهترین فرمت: **{best[0]}** با میانهٔ نرخ تعامل {pct(best[1]['median_er'])} "
            f"روی {best[1]['n']} پست."
        )
        if worst[0] != best[0]:
            doesnt.append(
                f"ضعیف‌ترین فرمت: **{worst[0]}** با میانهٔ {pct(worst[1]['median_er'])} "
                f"({worst[1]['n']} پست)."
            )
    else:
        doesnt.append("هیچ فرمتی به حد نصاب نرسید — داده برای مقایسهٔ فرمت کافی نیست.")

    days = [d for d in analysis["by_weekday"] if d["n"] >= MIN_SAMPLE]
    if days:
        works.append(f"بهترین روز: **{days[0]['bucket']}** (میانهٔ {pct(days[0]['median_er'])}, {days[0]['n']} پست).")
        doesnt.append(f"ضعیف‌ترین روز: **{days[-1]['bucket']}** (میانهٔ {pct(days[-1]['median_er'])}).")
    hours = [h for h in analysis["by_hour"] if h["n"] >= MIN_SAMPLE]
    if hours:
        works.append(f"بهترین ساعت (به وقت ایران): **{hours[0]['bucket']}** (میانهٔ {pct(hours[0]['median_er'])}).")

    hooks = {h["label"]: h for h in analysis["hooks"] if h["significant"]}
    if hooks:
        best_hook = max(hooks.items(), key=lambda kv: kv[1]["median_er"] or 0)
        worst_hook = min(hooks.items(), key=lambda kv: kv[1]["median_er"] or 999)
        works.append(f"قلابِ برنده در کپشن: **{best_hook[0]}** (میانهٔ {pct(best_hook[1]['median_er'])}).")
        if worst_hook[1]["median_er"] is not None:
            doesnt.append(f"قلابی که کار نمی‌کند: **{worst_hook[0]}** (میانهٔ {pct(worst_hook[1]['median_er'])}).")

    lengths = {l["label"]: l for l in analysis["caption_length"] if l["significant"]}
    if lengths:
        best_len = max(lengths.items(), key=lambda kv: kv[1]["median_er"] or 0)
        works.append(f"طول کپشنِ مؤثر: **{best_len[0]}** (میانهٔ {pct(best_len[1]['median_er'])}).")

    tags = [t for t in analysis["hashtags"]["rows"] if t["n"] >= 2 and t["delta_vs_account"] is not None]
    if tags:
        up = [t for t in tags if t["delta_vs_account"] > 0][:5]
        down = [t for t in tags if t["delta_vs_account"] < 0][-5:]
        if up:
            works.append("هشتگ‌هایی که بالاتر از میانهٔ حساب عمل می‌کنند: "
                         + "، ".join(f"#{t['tag']} ({pct(t['median_er'])})" for t in up))
        if down:
            doesnt.append("هشتگ‌هایی زیر میانهٔ حساب: "
                          + "، ".join(f"#{t['tag']} ({pct(t['median_er'])})" for t in down))
    else:
        doesnt.append("تحلیل هشتگ: یا هشتگی حداقل دو بار استفاده شده یا reach ندارند — داده کافی نیست.")

    cov = analysis["coverage"]
    if cov["media_with_reach"] < cov["media_total"]:
        doesnt.append(
            f"پوشش داده: برای {cov['media_total'] - cov['media_with_reach']} پست از {cov['media_total']} "
            f"مقدار reach برنگشته — آن‌ها در محاسبهٔ نرخ تعامل حذف شده‌اند (حدس زده نشده)."
        )
    if not analysis["growth"]["available"]:
        doesnt.append("رشد فالوور: " + analysis["growth"].get("reason", "داده نبود."))
    if not cov["demographics_available"]:
        doesnt.append("دموگرافی مخاطب: API چیزی برنمی‌گرداند (قانون ۱۰۰+ فالوور). در گزارش ذکر شد.")

    # --- 5 prioritised recommendations -------------------------------------
    priority = 1

    def add(action: str, why: str, metric: str) -> None:
        nonlocal priority
        recs.append({"priority": priority, "action": action, "why": why, "metric": metric})
        priority += 1

    if sig_types:
        best_type = max(sig_types.items(), key=lambda kv: kv[1]["median_er"])[0]
        add(
            f"حجم تولید محتوای **{best_type}** را در ۳۰ روز آینده به ۶۰٪ پست‌ها برسان.",
            "بالاترین میانهٔ نرخ تعامل بین فرمت‌های دارای حد نصاب.",
            "سهم فرمت برنده از کل پست‌ها + میانهٔ ER",
        )
    if days:
        add(
            f"زمان‌بندی انتشار را روی **{days[0]['bucket']}**"
            + (f" و ساعت **{hours[0]['bucket']}**" if hours else "")
            + " بگذار (تقویم ۳۰ روزه بر همین اساس ساخته می‌شود).",
            "بیشترین میانهٔ نرخ تعامل در آن بازهٔ زمانی.",
            "میانگین ER پست‌های آن روز/ساعت",
        )
    if hooks:
        best_hook = max(hooks.items(), key=lambda kv: kv[1]["median_er"] or 0)[0]
        add(
            f"الگوی «{best_hook}» را در خط اول همهٔ کپشن‌ها و کاور اسلاید اول تکرار کن.",
            "تفاوت میانهٔ ER بین قلاب‌های معنادار.",
            "نرخ ورق‌زدن/کامنت در ۱۰ پست بعدی",
        )
    if tags:
        best_tags = [t["tag"] for t in sorted(tags, key=lambda r: -(r["delta_vs_account"] or 0))[:6]]
        add(
            "ست هشتگ ثابت بساز از: " + " ".join(f"#{t}" for t in best_tags) + " (۵ تا ۸ هشتگ، نه بیشتر).",
            "هشتگ‌هایی که بالاتر از میانهٔ حساب عمل کرده‌اند.",
            "سهم reach از کاوش (explore) و فالوورهای جدید",
        )
    add(
        "برای هر پست، اسلاید/کپشن را طوری بنویس که **save** تولید کند (جدول، لیست، نقشه، آمار قابل ذخیره).",
        "save و share در الگوریتم اینستاگرام وزن بالایی دارند و در این حساب معمولاً گم‌شدنی‌ترین شاخص است.",
        "میانگین saves per reach",
    )
    if cov["media_with_reach"] < cov["media_total"]:
        add(
            "۴۸ ساعت صبر کن و pull را دوباره اجرا کن تا reach پست‌های تازه کامل شود، بعد گزارش نهایی را صادر کن.",
            "دادهٔ insights تا ۴۸ ساعت تأخیر دارد.",
            "درصد پوشش reach",
        )
    add(
        "گزارش هفتگی را خودکار کن (هر دوشنبه) تا روند قبل/بعد از هر تغییر دیده شود.",
        "بدون خط پایهٔ هفتگی، تشخیص اثر تغییرات ممکن نیست.",
        "تغییر هفتگی ER، reach و فالوور",
    )
    return works, doesnt, recs[:7]


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------


def render_markdown(analysis: Dict[str, Any], brand: Dict[str, Any]) -> str:
    works, doesnt, recs = findings(analysis)
    h = analysis["headline"]
    cov = analysis["coverage"]
    window = analysis.get("window") or {}
    lines: List[str] = []

    lines.append(f"# گزارش تحلیل اینستاگرام — {brand.get('page_name', 'سرزمین آریان')}")
    lines.append("")
    lines.append(f"- **بازهٔ تحلیل:** {str(window.get('since'))[:10]} تا {str(window.get('until'))[:10]} "
                 f"({window.get('days')} روز)")
    lines.append(f"- **تاریخ تولید:** {analysis.get('generated_at')}")
    lines.append(f"- **منبع داده:** Instagram Graph API (رسمی) — نه اسکرپینگ")
    lines.append(f"- **پوشش داده:** {cov['media_with_er']} پست قابل محاسبهٔ نرخ تعامل از {cov['media_total']} پست")
    lines.append("")

    lines.append("## ۱. خلاصه")
    lines.append("")
    summary_bits = [
        f"میانهٔ نرخ تعامل **{pct(h['median_er'])}**",
        f"میانهٔ reach هر پست **{num(h['median_reach'])}**",
        f"مجموع لایک **{num(analysis['totals']['likes'])}**، کامنت **{num(analysis['totals']['comments'])}**، "
        f"سیو **{num(analysis['totals']['saves'])}**، شیر **{num(analysis['totals']['shares'])}**",
    ]
    if analysis["growth"]["available"]:
        g = analysis["growth"]
        summary_bits.append(
            f"رشد فالوور در بازه: **{num(g['net_delta'])}** "
            f"({pct(g['growth_rate'])}، از {num(g['followers_start'])} به {num(g['followers_end'])})"
        )
    else:
        summary_bits.append("رشد فالوور قابل محاسبه نیست (دادهٔ follower_count برنگشت)")
    lines.append(" · ".join(summary_bits) + ".")
    lines.append("")

    lines.append("## ۲. شاخص‌های کلیدی")
    lines.append("")
    lines.append("| شاخص | مقدار |")
    lines.append("|---|---|")
    lines.append(f"| میانهٔ نرخ تعامل (ER) | {pct(h['median_er'])} |")
    lines.append(f"| میانگین ER | {pct(h['mean_er'])} |")
    lines.append(f"| میانهٔ reach | {num(h['median_reach'])} |")
    lines.append(f"| میانهٔ لایک | {num(h['median_likes'])} |")
    lines.append(f"| میانهٔ کامنت | {num(h['median_comments'])} |")
    lines.append(f"| میانهٔ سیو | {num(h['median_saves'])} |")
    lines.append(f"| میانهٔ شیر | {num(h['median_shares'])} |")
    if analysis["growth"]["available"]:
        g = analysis["growth"]
        lines.append(f"| رشد خالص فالوور | {num(g['net_delta'])} در {g['start_date']}→{g['end_date']} |")
        lines.append(f"| نرخ رشد روزانه | {g['per_day']:.2f} فالوور در روز |")
    else:
        lines.append("| رشد فالوور | **داده نبود** |")
    lines.append("")

    lines.append("### کارایی فرمت‌ها")
    lines.append("")
    lines.append("| فرمت | تعداد پست | میانهٔ ER | میانهٔ reach | حد نصاب؟ |")
    lines.append("|---|---:|---:|---:|---|")
    for name, row in analysis["by_product_type"].items():
        lines.append(
            f"| {name} | {row['n']} | {pct(row['median_er'])} | {num(row['median_reach'])} | "
            f"{'بله' if row['significant'] else 'خیر (نمونه کم)'} |"
        )
    lines.append("")

    lines.append("### بهترین روز و ساعت (به وقت ایران)")
    lines.append("")
    top_days = [d for d in analysis["by_weekday"] if d["n"] >= 2][:3]
    top_hours = [d for d in analysis["by_hour"] if d["n"] >= 2][:5]
    lines.append("- روز: " + ("، ".join(f"{d['bucket']} — {pct(d['median_er'])} (n={d['n']})" for d in top_days) or "داده کافی نیست"))
    lines.append("- ساعت: " + ("، ".join(f"{d['bucket']} — {pct(d['median_er'])} (n={d['n']})" for d in top_hours) or "داده کافی نیست"))
    lines.append("")

    lines.append("## ۳. چه کار می‌کند")
    lines.append("")
    lines.extend(f"- {w}" for w in works) if works else lines.append("- (داده کافی نیست)")
    lines.append("")
    lines.append("## ۴. چه کار نمی‌کند")
    lines.append("")
    lines.extend(f"- {d}" for d in doesnt) if doesnt else lines.append("- (داده کافی نیست)")
    lines.append("")

    lines.append("## ۵. پست‌های برتر (۱۰ مورد اول)")
    lines.append("")
    lines.append("| # | فرمت | ER | reach | سیو | قلاب (خط اول کپشن) | زمان |")
    lines.append("|---:|---|---:|---:|---:|---|---|")
    for i, p in enumerate(analysis["top_posts"], 1):
        hook = (p.get("hook") or "").replace("|", "/")[:60]
        lines.append(
            f"| {i} | {p.get('product_type')} | {pct(p.get('er'))} | {num(p.get('reach'))} | "
            f"{num(p.get('saves'))} | {hook} | {str(p.get('timestamp'))[:16].replace('T', ' ')} |"
        )
    lines.append("")
    lines.append("## ۶. پست‌های ضعیف (۱۰ مورد آخر)")
    lines.append("")
    lines.append("| # | فرمت | ER | reach | قلاب | زمان |")
    lines.append("|---:|---|---:|---:|---|---|")
    for i, p in enumerate(analysis["bottom_posts"], 1):
        hook = (p.get("hook") or "").replace("|", "/")[:60]
        lines.append(
            f"| {i} | {p.get('product_type')} | {pct(p.get('er'))} | {num(p.get('reach'))} | "
            f"{hook} | {str(p.get('timestamp'))[:16].replace('T', ' ')} |"
        )
    lines.append("")

    lines.append("## ۷. الگوی مشترک پست‌های خوب")
    lines.append("")
    tp, bp = analysis["pattern_comparison"]["top"], analysis["pattern_comparison"]["bottom"]
    if tp and bp:
        lines.append("| ویژگی | پست‌های برتر | پست‌های ضعیف |")
        lines.append("|---|---:|---:|")
        lines.append(f"| تعداد نمونه | {tp['n']} | {bp['n']} |")
        lines.append(f"| میانهٔ ER | {pct(tp['median_er'])} | {pct(bp['median_er'])} |")
        lines.append(f"| میانهٔ طول کپشن | {num(tp['median_caption_chars'])} | {num(bp['median_caption_chars'])} |")
        lines.append(f"| میانهٔ تعداد هشتگ | {num(tp['median_hashtags'])} | {num(bp['median_hashtags'])} |")
        lines.append(f"| میانهٔ ایموجی | {num(tp['median_emoji'])} | {num(bp['median_emoji'])} |")
        lines.append(f"| نرخ قلاب سؤال | {pct(tp['question_hook_rate'], 0)} | {pct(bp['question_hook_rate'], 0)} |")
        lines.append(f"| نرخ «آیا می‌دانستید» | {pct(tp['dysk_rate'], 0)} | {pct(bp['dysk_rate'], 0)} |")
        lines.append(f"| نرخ عدد در قلاب | {pct(tp['number_hook_rate'], 0)} | {pct(bp['number_hook_rate'], 0)} |")
        lines.append(f"| ساعت میانهٔ انتشار | {tp['median_hour']} | {bp['median_hour']} |")
        lines.append("")
        lines.append(f"فرمت‌های پست‌های برتر: {tp['types']} · پست‌های ضعیف: {bp['types']}")
    else:
        lines.append("- داده کافی برای مقایسهٔ الگو نیست.")
    lines.append("")

    lines.append("## ۸. عملکرد هشتگ")
    lines.append("")
    rows = [t for t in analysis["hashtags"]["rows"] if t["n"] >= 2][:15]
    if rows:
        lines.append("| هشتگ | تعداد پست | میانهٔ ER | نسبت به میانهٔ حساب |")
        lines.append("|---|---:|---:|---:|")
        for t in rows:
            delta = t["delta_vs_account"]
            arrow = "▲" if (delta or 0) > 0 else ("▼" if (delta or 0) < 0 else "=")
            lines.append(f"| #{t['tag']} | {t['n']} | {pct(t['median_er'])} | {arrow} {pct(abs(delta) if delta is not None else None)} |")
    else:
        lines.append("- هیچ هشتگی دو بار استفاده نشده یا reach ندارد → تحلیلی موجود نیست.")
    lines.append("")

    lines.append("## ۹. مخاطب (دموگرافی)")
    lines.append("")
    demo = analysis.get("demographics", {})
    if demo.get("available"):
        for name, results in (demo.get("breakdowns") or {}).items():
            lines.append(f"**{name}**")
            lines.append("")
            for item in results[:15]:
                title = item.get("title") or item.get("name") or item.get("value")
                value = item.get("value") or item.get("result")
                lines.append(f"- {title}: {value}")
            lines.append("")
    else:
        lines.append("- **در دسترس نیست.** Meta فقط با ۱۰۰+ فالوور و حداکثر ۴۵ ورودی برتر دموگرافی می‌دهد. "
                     "این عدد را از خود نمی‌سازیم؛ از Business Suite/Insights خود اپ قابل مشاهده است.")
        lines.append("")

    lines.append("## ۱۰. پنج توصیهٔ عملی")
    lines.append("")
    for r in recs[:5]:
        lines.append(f"{r['priority']}. **{r['action']}**")
        lines.append(f"   - چرا: {r['why']}")
        lines.append(f"   - سنجش با: {r['metric']}")
    lines.append("")

    lines.append("## ۱۱. فهرست اقدامات با اولویت")
    lines.append("")
    lines.append("| اولویت | اقدام | معیار سنجش | وضعیت |")
    lines.append("|---:|---|---|---|")
    for r in recs:
        lines.append(f"| {r['priority']} | {r['action']} | {r['metric']} | در انتظار |")
    lines.append("")

    if analysis.get("warnings"):
        lines.append("## پیوست: هشدارهای داده")
        lines.append("")
        seen = set()
        for w in analysis["warnings"]:
            key = w[:80]
            if key in seen:
                continue
            seen.add(key)
            lines.append(f"- {w}")
        lines.append("")

    lines.append("---")
    lines.append(f"*لحن و برند طبق `tools/ig-ops/brand.json`: {brand.get('tone', '—')} · "
                 f"مخاطب: {brand.get('audience', '—')} · زبان کپشن: {brand.get('caption_language', '—')}*")
    return "\n".join(lines)


DEFAULT_BRAND = {
    "page_name": "سرزمین آریان",
    "niche": "جغرافیا و دانستنی‌های ایران",
    "audience": "ایرانیِ علاقه‌مند به جغرافیا و دانستنی، نه متخصص آمار",
    "tone": "کنجکاو و صمیمی («آیا می‌دانستید؟»)",
    "caption_language": "فارسی",
    "source_policy": "منبع فقط sarzaminaryan.ir",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyse an IG insights payload and write a report.")
    parser.add_argument("--in", dest="in_path", required=True)
    parser.add_argument("--out", default=None)
    parser.add_argument("--json-out", default=None)
    parser.add_argument("--tz-offset", type=float, default=3.5, help="audience UTC offset (Iran = 3.5)")
    parser.add_argument("--brand", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand.json"))
    args = parser.parse_args()

    with open(args.in_path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    brand = DEFAULT_BRAND
    if os.path.exists(args.brand):
        with open(args.brand, "r", encoding="utf-8") as fh:
            brand = {**DEFAULT_BRAND, **json.load(fh)}

    analysis = analyse(payload, tz_offset_hours=args.tz_offset)
    markdown = render_markdown(analysis, brand)

    out_path = args.out or os.path.join(
        "reports", "ig", f"analysis-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.md"
    )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(markdown)
    print(f"wrote {out_path} ({len(markdown)} chars)")

    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)) or ".", exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(analysis, fh, ensure_ascii=False, indent=2, default=str)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
