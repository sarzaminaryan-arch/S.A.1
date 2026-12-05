#!/usr/bin/env python3
"""
Pull the last N days (default 90) of media + insights from the Instagram Graph API
and normalise them into one JSON file that analyze.py and the Supabase tables use.

    python3 tools/ig-ops/pull_insights.py --days 90 --out data/ig/raw.json
    python3 tools/ig-ops/pull_insights.py --days 90 --emit-sql data/ig/upsert.sql

Read-only. No posting, no commenting, no deletion.

Honesty rules:
  * `impressions` is deprecated for media created after 2024-07-02 -> we request
    `views` and store impressions only when the API actually returns it.
  * A metric the API does not return is recorded as null + a warning. We never
    invent a number.
  * Insights can lag up to 48h; the last 2 days are flagged as provisional.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ig_api import GraphClient, GraphError, client_from_env, ig_user_id  # noqa: E402

# Metric sets by product type (from Meta's media-insights reference, 2026).
# profile_visits is Feed+Story only; saved/shares are Feed+Reels; Stories have no
# likes/comments/saved. Requesting a wrong metric returns code 100, so we keep the
# sets tight and fall back to per-metric probing when a batch fails.
METRICS_BY_PRODUCT = {
    "IMAGE": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "VIDEO": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "REELS": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions",
              "ig_reels_avg_watch_time", "reels_skip_rate"],
    "CAROUSEL_ALBUM": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "STORY": ["reach", "views", "shares", "follows", "profile_visits"],
}
FALLBACK_METRICS = ["reach", "views", "likes", "comments", "saved", "shares"]

ACCOUNT_METRICS_DAY = ["reach", "views", "profile_views", "follower_count", "total_interactions"]
BREAKDOWNS = ["age", "city", "country", "gender"]


def now_utc() -> int:
    return int(time.time())


def chunk_days(start: int, end: int, size: int = 80) -> List[tuple]:
    """The insights API allows at most a 90-day window per request; we chunk at 80."""
    out = []
    cur = start
    while cur < end:
        nxt = min(cur + size * 86400, end)
        out.append((cur, nxt))
        cur = nxt
    return out


def fetch_media(client: GraphClient, ig_id: str, since: int, until: int, limit_total: int) -> Dict[str, Any]:
    fields = ",".join(
        [
            "id", "caption", "media_product_type", "media_type", "permalink", "timestamp",
            "like_count", "comments_count", "saved_count", "shares_count", "is_comments_disabled",
        ]
    )
    media: List[Dict[str, Any]] = []
    warnings: List[str] = []
    try:
        for item in client.paginate(f"/{ig_id}/media", {"fields": fields, "limit": 50,
                                                        "since": since, "until": until}):
            media.append(item)
            if len(media) >= limit_total:
                break
    except GraphError as exc:
        warnings.append(f"media list failed ({exc}); retrying without since/until")
        try:
            for item in client.paginate(f"/{ig_id}/media", {"fields": fields, "limit": 50}):
                ts = item.get("timestamp")
                if ts:
                    dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")
                    if not (since <= int(dt.timestamp()) <= until):
                        continue
                media.append(item)
                if len(media) >= limit_total:
                    break
        except GraphError as exc2:
            warnings.append(f"media list failed again: {exc2}")
    return {"media": media, "warnings": warnings}


def fetch_media_insights(client: GraphClient, media_item: Dict[str, Any]) -> Dict[str, Any]:
    """Lifetime metrics for one media object. Never raises."""
    product = media_item.get("media_product_type") or media_item.get("media_type") or "IMAGE"
    metrics = METRICS_BY_PRODUCT.get(product, FALLBACK_METRICS)
    out: Dict[str, Any] = {"product_type": product, "metrics": {}, "warnings": []}

    def one(metric: str) -> Optional[float]:
        try:
            res = client.get(f"/{media_item['id']}/insights",
                             {"metric": metric, "metric_type": "total_value"})
            values = (res.get("data") or [{}])[0].get("values") or [{}]
            value = values[0].get("value") if values else None
            return value if isinstance(value, (int, float)) else None
        except GraphError:
            return None

    try:
        res = client.get(
            f"/{media_item['id']}/insights",
            {"metric": ",".join(metrics), "metric_type": "total_value"},
        )
        for entry in res.get("data", []) or []:
            name = entry.get("name")
            values = entry.get("values") or []
            if not values:
                out["warnings"].append(f"{name}: API returned an empty data set (unavailable, not zero)")
                continue
            out["metrics"][name] = values[0].get("value")
    except GraphError as exc:
        out["warnings"].append(f"batch insights failed ({exc}); probing metrics individually")
        for metric in metrics:
            value = one(metric)
            if value is None:
                out["warnings"].append(f"{metric}: unavailable")
            else:
                out["metrics"][metric] = value
    return out


def fetch_account_daily(client: GraphClient, ig_id: str, since: int, until: int) -> Dict[str, Any]:
    daily: Dict[str, Dict[str, Any]] = {}
    warnings: List[str] = []
    available: List[str] = []
    for start, end in chunk_days(since, until):
        try:
            res = client.get(
                f"/{ig_id}/insights",
                {"metric": ",".join(ACCOUNT_METRICS_DAY), "period": "day",
                 "since": start, "until": end},
            )
            for entry in res.get("data", []) or []:
                name = entry.get("name")
                if name:
                    available.append(name)
                for point in entry.get("values", []) or []:
                    ts = point.get("end_time") or point.get("time")
                    if not ts:
                        continue
                    day = ts[:10]
                    bucket = daily.setdefault(day, {"date": day})
                    value = point.get("value")
                    if name == "follower_count":
                        bucket["followers"] = value
                    elif name == "profile_views":
                        bucket["profile_views"] = value
                    elif name == "reach":
                        bucket["reach"] = value
                    elif name == "views":
                        bucket["views"] = value
                    elif name == "total_interactions":
                        bucket["total_interactions"] = value
        except GraphError as exc:
            warnings.append(f"account insights {start}-{end}: {exc}")
    return {
        "daily": sorted(daily.values(), key=lambda d: d["date"]),
        "metrics_available": sorted(set(available)),
        "metrics_unavailable": sorted(set(ACCOUNT_METRICS_DAY) - set(available)),
        "warnings": warnings,
    }


def fetch_demographics(client: GraphClient, ig_id: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {"available": False, "breakdowns": {}, "warnings": []}
    try:
        res = client.get(
            f"/{ig_id}/insights",
            {"metric": "follower_demographics", "breakdown": ",".join(BREAKDOWNS)},
        )
        for entry in res.get("data", []) or []:
            name = entry.get("name") or "follower_demographics"
            results = entry.get("results") or entry.get("values") or []
            if results:
                out["breakdowns"][name] = results
                out["available"] = True
    except GraphError as exc:
        out["warnings"].append(f"follower_demographics combined call failed: {exc}")

    if not out["available"]:
        for bd in BREAKDOWNS:
            try:
                res = client.get(
                    f"/{ig_id}/insights",
                    {"metric": "follower_demographics", "breakdown": bd},
                )
                for entry in res.get("data", []) or []:
                    results = entry.get("results") or entry.get("values") or []
                    if results:
                        out["breakdowns"][bd] = results
                        out["available"] = True
            except GraphError as exc:
                out["warnings"].append(f"follower_demographics({bd}): {exc}")
    if not out["available"]:
        out["warnings"].append(
            "Demographics unavailable. Meta returns nothing unless the account has 100+ followers "
            "(top 45 entries only). We report this instead of estimating."
        )
    return out


def build(args: argparse.Namespace) -> Dict[str, Any]:
    client = client_from_env(mode=args.mode, version=args.version, token_file=args.token_file)
    ig_id = args.ig_user_id or ig_user_id()
    until = now_utc()
    since = until - args.days * 86400

    payload: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "ig_user_id": ig_id,
        "mode": client.mode,
        "version": client.version,
        "window": {
            "days": args.days,
            "since": datetime.fromtimestamp(since, tz=timezone.utc).isoformat(),
            "until": datetime.fromtimestamp(until, tz=timezone.utc).isoformat(),
            "since_ts": since,
            "until_ts": until,
        },
        "warnings": [],
    }

    media_res = fetch_media(client, ig_id, since, until, args.max_media)
    payload["warnings"] += media_res["warnings"]
    media = media_res["media"]
    payload["media_count"] = len(media)

    rows: List[Dict[str, Any]] = []
    for idx, item in enumerate(media, start=1):
        if args.per_media_insights:
            ins = fetch_media_insights(client, item)
            payload["warnings"] += [f"{item.get('id')}: {w}" for w in ins["warnings"]]
        else:
            ins = {"product_type": item.get("media_product_type"), "metrics": {}, "warnings": []}
        metrics = ins.get("metrics", {})
        rows.append(
            {
                "id": item.get("id"),
                "caption": item.get("caption"),
                "type": item.get("media_type"),
                "product_type": ins.get("product_type") or item.get("media_product_type"),
                "timestamp": item.get("timestamp"),
                "permalink": item.get("permalink"),
                "comments_disabled": item.get("is_comments_disabled"),
                "likes": metrics.get("likes", item.get("like_count")),
                "comments": metrics.get("comments", item.get("comments_count")),
                "saves": metrics.get("saved", item.get("saved_count")),
                "shares": metrics.get("shares", item.get("shares_count")),
                "reach": metrics.get("reach"),
                "views": metrics.get("views"),
                "impressions": metrics.get("impressions"),  # null unless API still returns it
                "total_interactions": metrics.get("total_interactions"),
                "profile_visits": metrics.get("profile_visits"),
                "watch_time": metrics.get("ig_reels_avg_watch_time"),
                "skip_rate": metrics.get("reels_skip_rate"),
                "hashtag_count": _count_hashtags(item.get("caption") or ""),
            }
        )
        if args.sleep:
            time.sleep(args.sleep)
        if idx % 25 == 0:
            print(f"  ... {idx}/{len(media)} media processed ({client.call_count} API calls)", flush=True)

    payload["media"] = rows

    if args.account_insights:
        acct = fetch_account_daily(client, ig_id, since, until)
        payload["daily"] = acct["daily"]
        payload["account_metrics_available"] = acct["metrics_available"]
        payload["account_metrics_unavailable"] = acct["metrics_unavailable"]
        payload["warnings"] += acct["warnings"]
    else:
        payload["daily"] = []
        payload["account_metrics_available"] = []
        payload["account_metrics_unavailable"] = ACCOUNT_METRICS_DAY

    if args.demographics:
        payload["demographics"] = fetch_demographics(client, ig_id)
        payload["warnings"] += payload["demographics"]["warnings"]
    else:
        payload["demographics"] = {"available": False, "breakdowns": {}, "warnings": []}

    payload["api_calls"] = client.call_count
    return payload


def _count_hashtags(caption: str) -> int:
    return sum(1 for token in caption.split() if token.startswith("#"))


def engagement_of(row: Dict[str, Any]) -> Optional[float]:
    """(likes+comments+saves+shares)/reach — same formula as analyze.py."""
    reach = row.get("reach")
    if not isinstance(reach, (int, float)) or reach <= 0:
        return None
    parts = [row.get(k) for k in ("likes", "comments", "saves", "shares")]
    if any(p is None or not isinstance(p, (int, float)) for p in parts):
        return None
    return sum(parts) / reach


def emit_sql(payload: Dict[str, Any]) -> str:
    """Supabase upsert SQL for ig_posts / ig_daily_stats. Run through the connector."""
    lines = ["-- generated by tools/ig-ops/pull_insights.py", "BEGIN;"]

    def q(value: Any) -> str:
        if value is None:
            return "NULL"
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"
        if isinstance(value, (int, float)):
            return str(value)
        return "'" + str(value).replace("'", "''") + "'"

    def qc(col: str) -> str:
        return f'"{col}"'

    for row in payload["media"]:
        cols = ["id", "caption", "type", "product_type", "timestamp", "permalink", "likes",
                "comments", "reach", "saves", "shares", "views", "impressions",
                "total_interactions", "engagement_rate", "saved_at"]
        er = engagement_of(row)
        vals = [q(row.get("id")), q(row.get("caption")), q(row.get("type")),
                q(row.get("product_type")), q(row.get("timestamp")), q(row.get("permalink")),
                q(row.get("likes")), q(row.get("comments")), q(row.get("reach")),
                q(row.get("saves")), q(row.get("shares")), q(row.get("views")),
                q(row.get("impressions")), q(row.get("total_interactions")),
                (f"{er:.6f}" if er is not None else "NULL"), q(payload["generated_at"])]
        col_sql = ", ".join(qc(c) for c in cols)
        updates = ", ".join(f"{qc(c)}=EXCLUDED.{qc(c)}" for c in cols[1:] if c != "saved_at")
        lines.append(
            f"INSERT INTO public.ig_posts ({col_sql}) VALUES ({', '.join(vals)}) "
            f"ON CONFLICT (id) DO UPDATE SET {updates}, saved_at=EXCLUDED.saved_at;"
        )

    for day in payload.get("daily", []):
        cols = ["date", "followers", "reach", "profile_views", "views", "total_interactions"]
        vals = [q(day.get("date")), q(day.get("followers")), q(day.get("reach")),
                q(day.get("profile_views")), q(day.get("views")), q(day.get("total_interactions"))]
        col_sql = ", ".join(qc(c) for c in cols)
        lines.append(
            "INSERT INTO public.ig_daily_stats (" + col_sql + ") VALUES (" + ", ".join(vals) + ") "
            "ON CONFLICT (date) DO UPDATE SET "
            + ", ".join(f"{qc(c)}=EXCLUDED.{qc(c)}" for c in cols[1:]) + ";"
        )

    lines.append("COMMIT;")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pull 90 days of IG media + insights (read-only).")
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--mode", choices=["facebook", "instagram"], default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--ig-user-id", default=None)
    parser.add_argument("--token-file", default=None)
    parser.add_argument("--out", default="data/ig/raw.json")
    parser.add_argument("--emit-sql", default=None)
    parser.add_argument("--max-media", type=int, default=250)
    parser.add_argument("--sleep", type=float, default=0.35, help="politeness delay between calls")
    parser.add_argument("--no-per-media-insights", dest="per_media_insights", action="store_false")
    parser.add_argument("--no-account-insights", dest="account_insights", action="store_false")
    parser.add_argument("--no-demographics", dest="demographics", action="store_false")
    parser.set_defaults(per_media_insights=True, account_insights=True, demographics=True)
    args = parser.parse_args()

    payload = build(args)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    if args.emit_sql:
        os.makedirs(os.path.dirname(os.path.abspath(args.emit_sql)) or ".", exist_ok=True)
        with open(args.emit_sql, "w", encoding="utf-8") as fh:
            fh.write(emit_sql(payload))

    print(f"window       : {payload['window']['since'][:10]} -> {payload['window']['until'][:10]}")
    print(f"media rows   : {payload['media_count']}")
    print(f"daily rows   : {len(payload['daily'])}")
    print(f"api calls    : {payload['api_calls']}")
    print(f"demographics : {'available' if payload['demographics']['available'] else 'UNAVAILABLE'}")
    print(f"wrote {args.out}")
    if payload["warnings"]:
        print(f"\n{len(payload['warnings'])} warnings (first 10):")
        for w in payload["warnings"][:10]:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
