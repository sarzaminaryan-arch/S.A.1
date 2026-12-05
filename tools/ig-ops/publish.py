#!/usr/bin/env python3
"""
Publish one post to Instagram — container -> status check -> media_publish.

APPROVAL GATE (hard rule from the page owner):
    Without `--approve` this script ONLY prints a preview and exits with code 2.
    It never calls a write endpoint. With `--approve` it publishes exactly one post.

    python3 tools/ig-ops/publish.py --preview-only            # safe default
    python3 tools/ig-ops/publish.py --plan data/ig/calendar.json --day 3 --approve
    python3 tools/ig-ops/publish.py --caption-file cap.txt --image-url https://... --approve

Limits respected:
    * max 100 API-published posts per 24h (owner's rule) — tracked in
      data/ig/publish_log.json; the script refuses past the cap and warns at 50%.
    * one container per run; no batching, no loops.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ig_api import GraphClient, GraphError, client_from_env  # noqa: E402

MAX_POSTS_PER_24H = 100
WARN_AT = 50
LOG_PATH = os.path.join("data", "ig", "publish_log.json")


def _supabase() -> Tuple[str, str]:
    return os.environ.get("SUPABASE_URL", "").rstrip("/"), os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")


def remote_count_24h() -> Optional[int]:
    """Count published tasks in the last 24h from ig_tasks, so the cap survives
    across CI runs (a fresh runner has an empty local log)."""
    import urllib.error
    import urllib.request

    url, key = _supabase()
    if not url or not key:
        return None
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    endpoint = (f"{url}/rest/v1/ig_tasks?select=id&type=eq.publish"
                f"&status=eq.done&created_at=gte.{since}")
    req = urllib.request.Request(endpoint, headers={
        "apikey": key, "Authorization": f"Bearer {key}",
        "Prefer": "count=exact", "Range-Unit": "items", "Range": "0-0",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed host
            content_range = resp.headers.get("Content-Range") or ""
            if "/" in content_range:
                return int(content_range.split("/")[-1])
            body = json.loads(resp.read().decode("utf-8") or "[]")
            return len(body) if isinstance(body, list) else None
    except Exception as exc:  # noqa: BLE001 - never block a publish on telemetry
        print(f"  ! could not read the remote 24h counter: {exc}")
        return None


def remote_log_task(entry: Dict[str, Any]) -> None:
    import urllib.error
    import urllib.request

    url, key = _supabase()
    if not url or not key:
        return
    req = urllib.request.Request(
        f"{url}/rest/v1/ig_tasks",
        data=json.dumps(entry).encode("utf-8"),
        headers={"apikey": key, "Authorization": f"Bearer {key}",
                 "Content-Type": "application/json", "Prefer": "return=minimal"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed host
            resp.read()
        print("  · ig_tasks row written")
    except urllib.error.HTTPError as exc:
        print(f"  ! ig_tasks insert failed HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:200]}")


def load_log(path: str = LOG_PATH) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        try:
            return json.load(fh)
        except json.JSONDecodeError:
            return []


def count_last_24h(log: List[Dict[str, Any]]) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    n = 0
    for entry in log:
        ts = entry.get("published_at")
        if not ts or entry.get("status") != "published":
            continue
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            continue
        if dt >= cutoff:
            n += 1
    return n


def build_container_args(item: Dict[str, Any], token: str) -> Dict[str, Any]:
    """Translate a calendar item into Graph API container parameters."""
    fmt = (item.get("format") or "IMAGE").upper()
    args: Dict[str, Any] = {}
    if item.get("caption"):
        args["caption"] = item["caption"]
    if fmt == "CAROUSEL":
        children = item.get("children") or []
        if not children:
            raise SystemExit("PREVIEW: format=CAROUSEL needs a `children` list of public image URLs.")
        args["media_type"] = "CAROUSEL"
        args["children"] = children  # expanded below into child containers
    elif fmt == "REELS":
        args["media_type"] = "REELS"
        args["video_url"] = item.get("video_url")
        if item.get("share_to_feed", True):
            args["share_to_feed"] = "true"
    else:
        args["image_url"] = item.get("image_url")
    if not any(k in args for k in ("image_url", "video_url", "children")):
        raise SystemExit("PREVIEW: item has no image_url / video_url / children — nothing to publish.")
    return args


def preview(item: Dict[str, Any]) -> str:
    lines = ["=" * 72, "PREVIEW — nothing has been published", "=" * 72]
    lines.append(f"format   : {item.get('format', 'IMAGE')}")
    lines.append(f"planned  : {item.get('planned_date')} {item.get('planned_hour', '')}:00 (Iran, UTC+3:30)")
    lines.append(f"topic    : {item.get('topic')}")
    if item.get("image_url"):
        lines.append(f"image    : {item['image_url']}")
    if item.get("video_url"):
        lines.append(f"video    : {item['video_url']}")
    if item.get("children"):
        lines.append(f"slides   : {len(item['children'])}")
        for c in item["children"]:
            lines.append(f"           - {c}")
    caption = item.get("caption") or ""
    lines.append(f"caption  : {len(caption)} chars")
    lines.append("-" * 72)
    lines.append(caption)
    lines.append("=" * 72)
    return "\n".join(lines)


def wait_for_container(client: GraphClient, container_id: str, ig_id: str,
                       timeout_s: int = 180) -> Dict[str, Any]:
    """Containers can stay in IN_PROGRESS while Meta downloads the media."""
    deadline = time.time() + timeout_s
    last: Dict[str, Any] = {}
    while time.time() < deadline:
        last = client.get(f"/{container_id}", {"fields": "id,status_code,status"})
        status = last.get("status_code")
        if status == "FINISHED":
            return last
        if status == "ERROR":
            raise GraphError(f"container {container_id} failed with status ERROR",
                             hint="Usually an unreachable image_url, a non-JPEG image, or wrong aspect ratio. "
                                  "The URL must be public and fetchable by Meta's servers.")
        if status == "EXPIRED":
            raise GraphError(f"container {container_id} EXPIRED", hint="Create a new container.")
        time.sleep(5)
    raise GraphError(f"container {container_id} still {last.get('status_code')} after {timeout_s}s")


def publish(client: GraphClient, ig_id: str, item: Dict[str, Any]) -> Dict[str, Any]:
    args = build_container_args(item, client.token)
    result: Dict[str, Any] = {"item": {k: item.get(k) for k in ("topic", "format", "planned_date")}}

    children = args.pop("children", None)
    if children:
        child_ids = []
        for url in children:
            res = client.post(f"/{ig_id}/media", {"image_url": url, "is_carousel_item": "true"})
            child_ids.append(res["id"])
        args["children"] = ",".join(child_ids)

    container = client.post(f"/{ig_id}/media", args)
    container_id = container.get("id")
    result["container_id"] = container_id
    status = wait_for_container(client, container_id, ig_id)
    result["container_status"] = status.get("status_code")

    published = client.post(f"/{ig_id}/media_publish", {"creation_id": container_id})
    result["media_id"] = published.get("id")
    result["permalink"] = published.get("permalink")
    result["status"] = "published"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish ONE Instagram post (approval required).")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--plan", help="calendar JSON produced by content_calendar.py")
    src.add_argument("--day", type=int, help="1-based index into the plan (used with --plan)")
    src.add_argument("--caption-file")
    src.add_argument("--inline", help="raw JSON item on the command line")
    parser.add_argument("--image-url")
    parser.add_argument("--video-url")
    parser.add_argument("--format", default=None)
    parser.add_argument("--approve", action="store_true",
                        help="REQUIRED to actually publish. Without it: preview only, exit code 2.")
    parser.add_argument("--mode", choices=["facebook", "instagram"], default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--ig-user-id", default=None)
    parser.add_argument("--token-file", default=None)
    parser.add_argument("--log", default=LOG_PATH)
    args = parser.parse_args()

    # ---- assemble the item --------------------------------------------------
    if args.plan:
        with open(args.plan, "r", encoding="utf-8") as fh:
            plan = json.load(fh)
        items = plan.get("days") or plan.get("calendar") or []
        if not (1 <= args.day <= len(items)):
            raise SystemExit(f"--day must be between 1 and {len(items)}")
        item = items[args.day - 1]
    elif args.inline:
        item = json.loads(args.inline)
    else:
        with open(args.caption_file, "r", encoding="utf-8") as fh:
            caption = fh.read().strip()
        item = {"caption": caption, "format": args.format or "IMAGE",
                "image_url": args.image_url, "video_url": args.video_url}

    if args.image_url:
        item["image_url"] = args.image_url
    if args.video_url:
        item["video_url"] = args.video_url
    if args.format:
        item["format"] = args.format

    # ---- gate ---------------------------------------------------------------
    print(preview(item))
    used = count_last_24h(load_log(args.log))
    remote = remote_count_24h()
    if remote is not None:
        used = max(used, remote)
        print(f"\nposts published in the last 24h: {used} / {MAX_POSTS_PER_24H} (from ig_tasks)")
    else:
        print(f"\nposts published in the last 24h: {used} / {MAX_POSTS_PER_24H} (local log only — "
              "set SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY for a durable counter)")
    if used >= MAX_POSTS_PER_24H:
        print("REFUSED: 24h publishing cap reached. Wait for the window to roll over.")
        return 3
    if used >= WARN_AT:
        print(f"WARNING: at {used}/{MAX_POSTS_PER_24H} — slow down.")

    if not args.approve:
        print("\nNOT APPROVED — nothing was sent to Instagram. Re-run with --approve to publish.")
        return 2

    # ---- publish ------------------------------------------------------------
    client = client_from_env(mode=args.mode, version=args.version, token_file=args.token_file)
    ig_id = args.ig_user_id or os.environ.get("IG_USER_ID") or ""
    if not ig_id:
        raise SystemExit("MISSING_IG_USER_ID")

    try:
        result = publish(client, ig_id, item)
    except GraphError as exc:
        print(f"\nPUBLISH FAILED: {exc}")
        if exc.hint:
            print(f"cause/fix: {exc.hint}")
        _append_log(args.log, {"status": "failed", "error": str(exc), "topic": item.get("topic")})
        remote_log_task({"type": "publish", "status": "failed",
                         "payload": {"topic": item.get("topic")}, "result": {"error": str(exc)}})
        return 1

    result["published_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _append_log(args.log, result)
    remote_log_task({
        "type": "publish",
        "status": "done",
        "payload": {"topic": item.get("topic"), "format": item.get("format"),
                    "planned_date": item.get("planned_date"), "day": item.get("day")},
        "result": {"media_id": result.get("media_id"), "permalink": result.get("permalink"),
                   "published_at": result["published_at"]},
    })
    print(f"\nPUBLISHED media_id={result.get('media_id')} permalink={result.get('permalink')}")
    print("Next step: post the first comment with the answer (see comments.py) — also needs approval.")
    return 0


def _append_log(path: str, entry: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    log = load_log(path)
    log.append(entry)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(log, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    raise SystemExit(main())
