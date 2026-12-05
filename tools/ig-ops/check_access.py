#!/usr/bin/env python3
"""
Step 2+3 of the setup: verify the connection and audit the token's permissions.

Nothing here writes to Instagram. Read-only probes.

    python3 tools/ig-ops/check_access.py                 # human report
    python3 tools/ig-ops/check_access.py --json out.json # machine report
    IG_API_MODE=instagram python3 tools/ig-ops/check_access.py

Optional (enables the /debug_token permission list):
    IG_APP_ID=... IG_APP_SECRET=... python3 tools/ig-ops/check_access.py

The token is never printed. Only its length, expiry and scope names are shown.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ig_api import (  # noqa: E402
    HOSTS,
    REQUIRED_PERMISSIONS,
    GraphClient,
    GraphError,
    client_from_env,
    load_token,
    redact,
    resolve_host,
    resolve_version,
)

# Probe fields for the IG user object. Different login paths support different ones,
# so each field is requested on its own and a failure is reported, not guessed.
USER_FIELDS = [
    "id",
    "username",
    "media_count",
    "followers_count",
    "profile_picture_url",
    "account_type",
    "name",
    "user_id",
]

ACCOUNT_METRICS = [
    "reach",
    "views",
    "profile_views",
    "follower_count",
    "total_interactions",
    "follows_and_unfollows",
]

MEDIA_FIELDS = [
    "id",
    "caption",
    "media_product_type",
    "media_type",
    "permalink",
    "timestamp",
    "like_count",
    "comments_count",
    "saved_count",
    "shares_count",
    "is_comments_disabled",
]

# Metrics worth probing per product type (impressions is deprecated -> views).
MEDIA_METRICS = {
    "IMAGE": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "VIDEO": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "REELS": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "CAROUSEL_ALBUM": ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"],
    "STORY": ["reach", "views", "shares", "follows", "profile_visits"],
}


def probe(client: GraphClient, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """Run one probe, return {ok, data|error}. Never raises."""
    try:
        return {"ok": True, "data": client.get(path, params)}
    except GraphError as exc:
        return {"ok": False, "error": str(exc), "code": exc.code, "subcode": exc.subcode,
                "http_status": exc.http_status, "hint": exc.hint}


def probe_field(client: GraphClient, ig_id: str, field: str) -> Dict[str, Any]:
    res = probe(client, f"/{ig_id}", {"fields": field})
    if res["ok"]:
        return {"field": field, "available": True, "value_preview": _preview(res["data"].get(field))}
    return {"field": field, "available": False, "error": res["error"], "hint": res.get("hint")}


def probe_metric(client: GraphClient, media_id: str, metric: str, product: str) -> Dict[str, Any]:
    res = probe(
        client,
        f"/{media_id}/insights",
        {"metric": metric, "metric_type": "total_value"},
    )
    if res["ok"]:
        values = (res["data"].get("data") or [{}])[0].get("values") or [{}]
        return {"metric": metric, "product_type": product, "available": True,
                "latest_value": values[0].get("value")}
    return {"metric": metric, "product_type": product, "available": False,
            "error": res["error"], "hint": res.get("hint")}


def debug_token(token: str, app_id: str, app_secret: str) -> Dict[str, Any]:
    """GET /debug_token on graph.facebook.com. Returns scopes/expiry — never the token."""
    app_token = f"{app_id}|{app_secret}"
    url = (
        f"{HOSTS['facebook']}/v21.0/debug_token?"
        + urllib.parse.urlencode({"input_token": token, "access_token": app_token})
    )
    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 - fixed host
            payload = json.loads(resp.read().decode("utf-8", "replace"))
        data = payload.get("data", {})
        expires_at = data.get("expires_at")
        return {
            "ok": True,
            "app_id": data.get("app_id"),
            "user_id": data.get("user_id"),
            "type": data.get("type"),
            "is_valid": data.get("is_valid"),
            "scopes": data.get("scopes") or [],
            "expires_at": expires_at,
            "expires_at_iso": (
                datetime.fromtimestamp(expires_at, tz=timezone.utc).isoformat() if expires_at else None
            ),
        }
    except Exception as exc:  # noqa: BLE001 - report, do not crash
        return {"ok": False, "error": redact(str(exc), [token, app_secret])}


def _preview(value: Any, limit: int = 60) -> Any:
    if isinstance(value, str) and len(value) > limit:
        return value[:limit] + "…"
    return value


def run(args: argparse.Namespace) -> Dict[str, Any]:
    token = load_token(args.token_file)
    mode = args.mode or os.environ.get("IG_API_MODE") or "facebook"
    version = resolve_version(args.version)
    client = GraphClient(token=token, mode=mode, version=version)
    ig_id = (args.ig_user_id or os.environ.get("IG_USER_ID") or "").strip()

    report: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": mode,
        "host": resolve_host(mode),
        "version": version,
        "token_length": len(token),
        "token_shown": False,
        "warnings": [],
    }

    # ---- 1. identity -------------------------------------------------------
    if mode == "instagram":
        ident = probe(client, "/me", {"fields": "user_id,username"})
        if ident["ok"]:
            ig_id = ig_id or str((ident["data"].get("user_id") or ident["data"].get("id") or ""))
        report["identity"] = ident
    else:
        if not ig_id:
            report["identity"] = {"ok": False, "error": "IG_USER_ID not set and mode=facebook needs it"}
        else:
            report["identity"] = probe(client, f"/{ig_id}", {"fields": "id,username,media_count"})
            if not report["identity"]["ok"]:
                # Maybe the token is an Instagram-Login token; try /me on that host.
                alt = GraphClient(token=token, mode="instagram", version=version)
                alt_res = probe(alt, "/me", {"fields": "user_id,username"})
                if alt_res["ok"]:
                    ig_id = str(alt_res["data"].get("user_id") or alt_res["data"].get("id") or "")
                    report["identity"] = alt_res
                    report["mode"] = "instagram"
                    report["host"] = resolve_host("instagram")
                    report["warnings"].append(
                        "The token behaves like an Instagram-Login token, not a Facebook-Login one. "
                        "Switching to IG_API_MODE=instagram."
                    )

    report["ig_user_id"] = ig_id or None
    if not report["identity"]["ok"]:
        report["verdict"] = "FAIL"
        report["blocking_error"] = report["identity"].get("error")
        return report

    # ---- 2. field availability --------------------------------------------
    report["user_fields"] = [probe_field(client, ig_id, f) for f in USER_FIELDS] if ig_id else []

    # ---- 3. media list probe ----------------------------------------------
    media_probe = probe(client, f"/{ig_id}/media", {"fields": ",".join(MEDIA_FIELDS), "limit": 3})
    report["media_probe"] = {
        "ok": media_probe["ok"],
        "count": len(media_probe["data"].get("data", [])) if media_probe["ok"] else 0,
        "sample": [_preview(m, 200) for m in (media_probe["data"].get("data") or [])[:1]]
        if media_probe["ok"]
        else None,
        "error": media_probe.get("error"),
        "hint": media_probe.get("hint"),
    }
    if media_probe["ok"] and media_probe["data"].get("data"):
        sample = media_probe["data"]["data"][0]
        report["sample_media_product_type"] = sample.get("media_product_type") or sample.get("media_type")
        product = report["sample_media_product_type"]
        if product in MEDIA_METRICS:
            report["media_metric_probe"] = [
                probe_metric(client, sample["id"], m, product) for m in MEDIA_METRICS[product]
            ]

    # ---- 4. account insights probe ----------------------------------------
    since = int(time.time()) - 8 * 86400
    until = int(time.time())
    acct = probe(
        client,
        f"/{ig_id}/insights",
        {"metric": ",".join(ACCOUNT_METRICS), "period": "day", "since": since, "until": until},
    )
    report["account_insights_probe"] = {
        "ok": acct["ok"],
        "metrics_returned": [d.get("name") for d in (acct["data"].get("data") or [])] if acct["ok"] else [],
        "error": acct.get("error"),
        "hint": acct.get("hint"),
    }
    if acct["ok"]:
        got = {d.get("name") for d in (acct["data"].get("data") or [])}
        report["account_metrics_missing"] = sorted(set(ACCOUNT_METRICS) - got)

    # ---- 5. demographics probe (needs 100+ followers) ----------------------
    demo = probe(
        client,
        f"/{ig_id}/insights",
        {"metric": "follower_demographics", "breakdown": "age,city,country,gender"},
    )
    report["demographics_probe"] = {
        "ok": demo["ok"],
        "error": demo.get("error"),
        "hint": demo.get("hint"),
    }

    # ---- 6. permissions ----------------------------------------------------
    app_id = os.environ.get("IG_APP_ID") or ""
    app_secret = os.environ.get("IG_APP_SECRET") or ""
    if app_id and app_secret:
        report["debug_token"] = debug_token(token, app_id, app_secret)
        granted = set(report["debug_token"].get("scopes") or [])
    else:
        report["debug_token"] = {"ok": False, "error": "IG_APP_ID / IG_APP_SECRET not set — skipped"}
        granted = set()

    required = REQUIRED_PERMISSIONS["instagram" if report["mode"] == "instagram" else "facebook"]
    if granted:
        report["permissions"] = {
            "required": required,
            "granted": sorted(granted),
            "missing": sorted(set(required) - granted),
            "extra": sorted(granted - set(required)),
        }
    else:
        # No /debug_token: infer from what the probes actually allowed.
        inferred_missing: List[str] = []
        if not report["account_insights_probe"]["ok"]:
            inferred_missing.append("insights permission")
        if not report["media_probe"]["ok"]:
            inferred_missing.append("basic/content permission")
        report["permissions"] = {
            "required": required,
            "granted": "unknown (no /debug_token — set IG_APP_ID + IG_APP_SECRET)",
            "missing": inferred_missing or "unknown — probes partially succeeded",
            "note": (
                "Without an app token we cannot list scopes. Set IG_APP_ID and IG_APP_SECRET to get "
                "the exact list from /debug_token."
            ),
        }

    # ---- verdict ------------------------------------------------------------
    ok_identity = report["identity"]["ok"]
    ok_media = report["media_probe"]["ok"]
    ok_insights = report["account_insights_probe"]["ok"]
    if ok_identity and ok_media and ok_insights:
        report["verdict"] = "READY"
    elif ok_identity and ok_media:
        report["verdict"] = "PARTIAL (insights unavailable — check token scopes / 100-follower rule)"
    elif ok_identity:
        report["verdict"] = "PARTIAL (media unreadable — check instagram_basic / pages_read_engagement)"
    else:
        report["verdict"] = "FAIL"
    return report


def print_report(report: Dict[str, Any]) -> None:
    print("=" * 72)
    print(f"Instagram access check — {report['generated_at']}")
    print(f"mode={report['mode']}  host={report['host']}  version={report['version']}")
    print(f"token: length={report['token_length']} chars (value never printed)")
    print(f"IG user id: {report.get('ig_user_id') or 'NOT DETECTED'}")
    print("=" * 72)

    ident = report.get("identity", {})
    if ident.get("ok"):
        print("\n[1] Identity  OK")
        print("    " + json.dumps({k: _preview(v) for k, v in ident.get("data", {}).items()},
                                  ensure_ascii=False))
    else:
        print("\n[1] Identity  FAIL")
        print(f"    {ident.get('error')}")
        if ident.get("hint"):
            print(f"    hint: {ident['hint']}")
        return

    print("\n[2] User object fields")
    for f in report.get("user_fields", []):
        mark = "OK " if f["available"] else "MISS"
        val = f.get("value_preview") if f["available"] else f.get("error", "")
        print(f"    {mark} {f['field']:<22} {_preview(val, 70)}")

    mp = report.get("media_probe", {})
    print(f"\n[3] Media list    {'OK' if mp.get('ok') else 'FAIL'}  (sample returned: {mp.get('count', 0)})")
    if not mp.get("ok"):
        print(f"    {mp.get('error')}\n    hint: {mp.get('hint')}")

    for m in report.get("media_metric_probe", []):
        mark = "OK " if m["available"] else "MISS"
        val = m.get("latest_value") if m["available"] else m.get("error", "")
        print(f"    {mark} media metric {m['metric']:<20} {_preview(val, 60)}")

    ai = report.get("account_insights_probe", {})
    print(f"\n[4] Account insights  {'OK' if ai.get('ok') else 'FAIL'}")
    if ai.get("ok"):
        print(f"    returned: {ai.get('metrics_returned')}")
        if report.get("account_metrics_missing"):
            print(f"    not returned (API says unavailable): {report['account_metrics_missing']}")
    else:
        print(f"    {ai.get('error')}\n    hint: {ai.get('hint')}")

    dp = report.get("demographics_probe", {})
    print(f"\n[5] Demographics  {'OK' if dp.get('ok') else 'UNAVAILABLE'}")
    if not dp.get("ok"):
        print(f"    {dp.get('error')}\n    hint: {dp.get('hint')}")

    dt = report.get("debug_token", {})
    print("\n[6] Token / permissions")
    if dt.get("ok"):
        print(f"    app_id={dt.get('app_id')}  type={dt.get('type')}  valid={dt.get('is_valid')}")
        print(f"    expires_at={dt.get('expires_at_iso')}")
        print(f"    scopes: {', '.join(dt.get('scopes') or []) or '(none)'}")
    else:
        print(f"    {dt.get('error')}")
    perms = report.get("permissions", {})
    print(f"    required: {', '.join(perms.get('required', []))}")
    print(f"    missing : {perms.get('missing')}")
    if perms.get("note"):
        print(f"    note: {perms['note']}")

    for w in report.get("warnings", []):
        print(f"\nWARNING: {w}")
    print(f"\nVERDICT: {report.get('verdict')}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Instagram API access and audit permissions.")
    parser.add_argument("--mode", choices=["facebook", "instagram"], default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--ig-user-id", default=None)
    parser.add_argument("--token-file", default=None)
    parser.add_argument("--json", dest="json_out", default=None)
    args = parser.parse_args()

    report = run(args)
    print_report(report)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print(f"\nwrote {args.json_out}")
    return 0 if report.get("verdict") == "READY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
