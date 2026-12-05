#!/usr/bin/env python3
"""
Push a pull_insights.py payload into Supabase through PostgREST (stdlib only).

    SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=... \
    python3 tools/ig-ops/supabase_sync.py --in data/ig/raw.json

Runs inside the GitHub Action (open egress) — the Arena sandbox cannot reach
supabase.co, which is why this exists. Idempotent: upserts on the primary keys.

If the service key is absent the script exits 0 with a note, so the workflow
still succeeds and the artifact can be loaded manually.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List

BATCH = 200


def rest(url: str, key: str, method: str = "GET", body: Any = None,
         prefer: str = "return=representation") -> Any:
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": prefer,
    }
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw) if raw.strip() else []
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise SystemExit(f"SUPABASE_ERROR HTTP {exc.code}: {detail}") from None


def to_row(m: Dict[str, Any]) -> Dict[str, Any]:
    def n(v: Any) -> Any:
        return v if isinstance(v, (int, float)) else None

    er = None
    reach = n(m.get("reach"))
    if reach:
        parts = [n(m.get(k)) for k in ("likes", "comments", "saves", "shares")]
        if all(p is not None for p in parts):
            er = round(sum(parts) / reach, 6)
    return {
        "id": m.get("id"),
        "caption": m.get("caption"),
        "type": m.get("type"),
        "product_type": m.get("product_type"),
        "timestamp": m.get("timestamp"),
        "permalink": m.get("permalink"),
        "likes": n(m.get("likes")),
        "comments": n(m.get("comments")),
        "reach": n(m.get("reach")),
        "saves": n(m.get("saves")),
        "shares": n(m.get("shares")),
        "views": n(m.get("views")),
        "impressions": n(m.get("impressions")),
        "total_interactions": n(m.get("total_interactions")),
        "engagement_rate": er,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync an IG payload into Supabase (PostgREST upsert).")
    parser.add_argument("--in", dest="in_path", required=True)
    parser.add_argument("--url", default=os.environ.get("SUPABASE_URL", ""))
    parser.add_argument("--key", default=os.environ.get("SUPABASE_SERVICE_ROLE_KEY", ""))
    parser.add_argument("--task-log", action="store_true", default=True)
    args = parser.parse_args()

    if not args.url or not args.key:
        print("SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY not set — skipping sync "
              "(the artifact JSON can be loaded later).")
        return 0

    with open(args.in_path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    base = args.url.rstrip("/")
    posts = [to_row(m) for m in payload.get("media", []) if m.get("id")]
    for i in range(0, len(posts), BATCH):
        rest(f"{base}/rest/v1/ig_posts?on_conflict=id", args.key, "POST", posts[i:i + BATCH],
             prefer="resolution=merge-duplicates,return=minimal")
    print(f"ig_posts upserted: {len(posts)}")

    daily = [
        {
            "date": d.get("date"),
            "followers": d.get("followers"),
            "reach": d.get("reach"),
            "profile_views": d.get("profile_views"),
            "views": d.get("views"),
            "total_interactions": d.get("total_interactions"),
        }
        for d in payload.get("daily", []) if d.get("date")
    ]
    for i in range(0, len(daily), BATCH):
        rest(f"{base}/rest/v1/ig_daily_stats?on_conflict=date", args.key, "POST", daily[i:i + BATCH],
             prefer="resolution=merge-duplicates,return=minimal")
    print(f"ig_daily_stats upserted: {len(daily)}")

    if args.task_log:
        rest(f"{base}/rest/v1/ig_tasks", args.key, "POST", {
            "type": "pull",
            "status": "done",
            "payload": {
                "window": payload.get("window"),
                "media_count": payload.get("media_count"),
                "daily_count": len(payload.get("daily", [])),
                "api_calls": payload.get("api_calls"),
                "mode": payload.get("mode"),
            },
            "result": {"warnings": (payload.get("warnings") or [])[:20]},
        }, prefer="return=minimal")
        print("ig_tasks row inserted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
