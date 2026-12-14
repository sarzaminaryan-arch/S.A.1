#!/usr/bin/env python3
"""دریافت مستقیم دادهٔ عملکرد جست‌وجو از Google Search Console API (فقط‌خواندنی).

این ابزار با کلید یک سرویس‌اکانت که در Search Console به‌عنوان کاربر
`Restricted` (فقط خواندن) اضافه شده است، از نقطهٔ پایانی Search Analytics
دادهٔ «کلیک / نمایش / CTR / جایگاه» را برای صفحه‌ها و عبارت‌های جست‌وجو
می‌گیرد و فایلی دقیقاً با ساختار `content-catalog/data/gsc-2026-12-08.json`
می‌سازد:

    content-catalog/data/gsc-<snapshot_date>.json

ساختار خروجی: `source`, `snapshot_date`, `notes`, `pages[]`,
`duplicate_guide_url_pairs[]`, `top_queries[]` — همان کلیدهایی که
`tools/catalog/build_catalog.py` از `gsc-*.json` می‌خواند.

هیچ نوشتنی روی سایت یا Search Console انجام نمی‌شود؛ فقط خواندن گزارش.

نمونهٔ اجرا (در گردش‌کار `.github/workflows/gsc-sync.yml` هم همین است):

    pip install google-auth
    python3 tools/ops/gsc_search_analytics.py \\
        --service-account /path/to/gsc-readonly.json \\
        --site-url https://sarzaminaryan.ir/ \\
        --days 28
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from gsc_wave_index_audit import (  # noqa: E402
    DEFAULT_SITE_URL,
    GSC_SCOPE,
    normalize_url,
)

ANALYTICS_ENDPOINT = "https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query"
ROW_LIMIT = 1000
MAX_ROWS = 25000  # سقف startRow در Search Analytics API
TRAVEL_GUIDE_RE = re.compile(r"^(https://[^/]+)/travel-guide/([^/]+)/$")


def endpoint_for(site_url: str) -> str:
    """نشانی نقطهٔ پایانی با siteUrl کدگذاری‌شده (پشتیبانی از sc-domain: هم هست)."""
    return ANALYTICS_ENDPOINT.format(site=urllib.parse.quote(site_url.strip(), safe=""))


def fetch_analytics_page(
    token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    dimensions: list[str],
    row_limit: int = ROW_LIMIT,
    start_row: int = 0,
    timeout: int = 60,
) -> list[dict]:
    """یک صفحه از پاسخ Search Analytics API را برمی‌گرداند."""
    payload = json.dumps(
        {
            "startDate": start_date,
            "endDate": end_date,
            "dimensions": list(dimensions),
            "rowLimit": int(row_limit),
            "startRow": int(start_row),
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        endpoint_for(site_url),
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Search Analytics HTTP {err.code}: {detail[:500]}") from err
    rows = body.get("rows") or []
    if not isinstance(rows, list):
        raise RuntimeError("Search Analytics response has no `rows` list")
    return [r for r in rows if isinstance(r, dict)]


def fetch_all_rows(
    token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    dimensions: list[str],
    row_limit: int = ROW_LIMIT,
    fetch=fetch_analytics_page,
    max_rows: int = MAX_ROWS,
) -> list[dict]:
    """همهٔ صفحه‌های نتیجه را تا وقتی صفحهٔ آخر (کمتر از row_limit) برسد می‌خواند."""
    rows: list[dict] = []
    start = 0
    while start < max_rows:
        chunk = fetch(token, site_url, start_date, end_date, dimensions, row_limit=row_limit, start_row=start)
        rows.extend(chunk)
        if len(chunk) < row_limit:
            break
        start += row_limit
    return rows


def _metrics(row: dict) -> tuple[float, float, float]:
    return (
        float(row.get("clicks", 0) or 0),
        float(row.get("impressions", 0) or 0),
        float(row.get("position", 0) or 0),
    )


def _weighted_position(pos_weighted: float, impressions: float) -> float:
    if impressions <= 0:
        return 0.0
    return round(pos_weighted / impressions, 2)


def aggregate_pages(rows: list[dict]) -> list[dict]:
    """ردیف‌های دارای بُعد `page` را بر اساس نشانی نرمال‌شده جمع می‌زند.

    ردیف‌های دارای `#fragment` (مثل `#sa-sec-…`) در همان نشانی پایه جمع می‌شوند
    تا جمع کلیک/نمایش صفحه از دست نرود.
    """
    agg: dict[str, dict[str, float]] = {}
    for row in rows:
        keys = row.get("keys") or []
        raw_url = keys[0] if keys else ""
        url = normalize_url(str(raw_url))
        if not url:
            continue
        clicks, impressions, position = _metrics(row)
        cur = agg.setdefault(url, {"clicks": 0.0, "impressions": 0.0, "pos_weighted": 0.0})
        cur["clicks"] += clicks
        cur["impressions"] += impressions
        cur["pos_weighted"] += position * impressions

    pages: list[dict] = []
    for url, cur in agg.items():
        clicks = int(round(cur["clicks"]))
        impressions = int(round(cur["impressions"]))
        ctr = round(clicks * 100.0 / impressions, 2) if impressions else 0.0
        pages.append(
            {
                "url": url,
                "clicks": clicks,
                "impressions": impressions,
                "ctr": ctr,
                "position": _weighted_position(cur["pos_weighted"], cur["impressions"]),
            }
        )
    pages.sort(key=lambda p: (-p["impressions"], -p["clicks"], p["url"]))
    return pages


def aggregate_queries(rows: list[dict], limit: int = 50) -> list[dict]:
    """ردیف‌های دارای بُعد `query` را مرتب‌شده بر پایهٔ نمایش برمی‌گرداند."""
    queries: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        keys = row.get("keys") or []
        query = str(keys[0] if keys else "").strip()
        if not query or query in seen:
            continue
        seen.add(query)
        clicks, impressions, position = _metrics(row)
        ctr = round(clicks * 100.0 / impressions, 2) if impressions else 0.0
        queries.append(
            {
                "query": query,
                "clicks": int(round(clicks)),
                "impressions": int(round(impressions)),
                "ctr": ctr,
                "position": round(position, 2),
            }
        )
    queries.sort(key=lambda q: (-q["impressions"], -q["clicks"], q["query"]))
    return queries[:limit]


def duplicate_guide_url_pairs(pages: list[dict]) -> list[dict]:
    """جفت‌های نشانی هم‌زمان ایندکس‌شده: `/<slug>/` قدیمی و `/travel-guide/<slug>/`."""
    by_url = {p["url"]: p for p in pages}
    pairs: list[dict] = []
    for page in pages:
        m = TRAVEL_GUIDE_RE.match(page["url"])
        if not m:
            continue
        host, slug = m.group(1), m.group(2)
        legacy_url = f"{host}/{slug}/"
        legacy = by_url.get(legacy_url)
        if not legacy:
            continue
        pairs.append(
            {
                "legacy": f"/{slug}/",
                "cpt": f"/travel-guide/{slug}/",
                "legacy_clicks": legacy["clicks"],
                "cpt_clicks": page["clicks"],
            }
        )
    pairs.sort(key=lambda p: (-(p["legacy_clicks"] + p["cpt_clicks"]), p["legacy"]))
    return pairs


def build_snapshot(
    page_rows: list[dict],
    query_rows: list[dict],
    snapshot_date: str,
    site_url: str = DEFAULT_SITE_URL,
    query_limit: int = 50,
) -> dict:
    """ساخت اسنپ‌شات با همان ساختار `content-catalog/data/gsc-2026-12-08.json`."""
    pages = aggregate_pages(page_rows)
    queries = aggregate_queries(query_rows, limit=query_limit)
    return {
        "source": f"Google Search Console API — Search Analytics ({site_url.strip()})",
        "snapshot_date": snapshot_date,
        "notes": (
            "ردیف‌های Performance API بر اساس نشانی نرمال‌شده جمع شده‌اند؛ "
            "جایگاه = میانگین وزن‌دار با نمایش؛ CTR = درصد (۰ تا ۱۰۰)."
        ),
        "pages": pages,
        "duplicate_guide_url_pairs": duplicate_guide_url_pairs(pages),
        "top_queries": queries,
    }


def date_range(days: int, end: date | None = None) -> tuple[str, str]:
    """بازهٔ گزارش؛ دادهٔ Search Console با تأخیر ~۲ روزه است، پس پایان = امروز−۲."""
    days = max(1, int(days))
    end_day = end or (date.today() - timedelta(days=2))
    start_day = end_day - timedelta(days=days - 1)
    return start_day.isoformat(), end_day.isoformat()


def refresh_token(service_account_path: Path) -> str:
    """توکن دسترسی کوتاه‌عمر از کلید سرویس‌اکانت (نیازمند بستهٔ google-auth)."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
    except ImportError as exc:
        raise RuntimeError(
            "برای حالت API بستهٔ `google-auth` لازم است: pip install google-auth"
        ) from exc
    creds = service_account.Credentials.from_service_account_file(
        str(service_account_path), scopes=[GSC_SCOPE]
    )
    creds.refresh(Request())
    if not creds.token:
        raise RuntimeError("دریافت توکن از سرویس‌اکانت ناموفق بود")
    return creds.token


def summarize(snapshot: dict, top: int = 10) -> str:
    """خلاصهٔ خوانا (فارسی) برای stdout و GITHUB_STEP_SUMMARY."""
    pages = snapshot["pages"]
    queries = snapshot["top_queries"]
    total_clicks = sum(p["clicks"] for p in pages)
    total_impr = sum(p["impressions"] for p in pages)
    lines = [
        f"## دادهٔ Search Console — {snapshot['snapshot_date']}",
        "",
        f"- صفحه‌های دارای نمایش: {len(pages)} · عبارت‌های برتر: {len(queries)}",
        f"- جمع کلیک: {total_clicks} · جمع نمایش: {total_impr}",
        f"- جفت نشانی دوگانهٔ راهنما (قدیمی + /travel-guide/): {len(snapshot['duplicate_guide_url_pairs'])}",
        "",
        f"### {top} صفحهٔ برتر (بر پایهٔ نمایش)",
        "",
        "| کلیک | نمایش | CTR٪ | جایگاه | نشانی |",
        "|---:|---:|---:|---:|---|",
    ]
    for p in pages[:top]:
        lines.append(f"| {p['clicks']} | {p['impressions']} | {p['ctr']} | {p['position']} | {p['url']} |")
    lines.extend(["", f"### {top} عبارت برتر", "", "| کلیک | نمایش | CTR٪ | جایگاه | عبارت |", "|---:|---:|---:|---:|---|"])
    for q in queries[:top]:
        lines.append(f"| {q['clicks']} | {q['impressions']} | {q['ctr']} | {q['position']} | {q['query']} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fetch Search Console performance data via the Search Analytics API")
    ap.add_argument("--service-account", type=Path, required=True, help="کلید JSON سرویس‌اکانت با نقش Restricted در GSC")
    ap.add_argument("--site-url", default=DEFAULT_SITE_URL, help="ملک Search Console (مثل https://sarzaminaryan.ir/ یا sc-domain:sarzaminaryan.ir)")
    ap.add_argument("--days", type=int, default=28, help="طول بازهٔ گزارش (پیش‌فرض ۲۸ روز)")
    ap.add_argument("--end-date", default=None, help="پایان بازه YYYY-MM-DD (پیش‌فرض: امروز−۲ روز)")
    ap.add_argument("--out", type=Path, default=None, help="مسیر خروجی JSON (پیش‌فرض: content-catalog/data/gsc-<end>.json)")
    ap.add_argument("--query-limit", type=int, default=50, help="تعداد عبارت‌های ذخیره‌شده")
    args = ap.parse_args(argv)

    if not args.service_account.exists():
        ap.error("--service-account باید فایل موجود باشد")

    end_day = date.fromisoformat(args.end_date) if args.end_date else None
    start_date, end_date = date_range(args.days, end=end_day)
    out_path = args.out or (ROOT / "content-catalog" / "data" / f"gsc-{end_date}.json")

    token = refresh_token(args.service_account)
    page_rows = fetch_all_rows(token, args.site_url, start_date, end_date, ["page"])
    query_rows = fetch_all_rows(token, args.site_url, start_date, end_date, ["query"])

    snapshot = build_snapshot(page_rows, query_rows, end_date, site_url=args.site_url, query_limit=args.query_limit)
    snapshot["notes"] = (
        f"{snapshot['notes']} بازهٔ {start_date} تا {end_date}؛ "
        f"ردیف خام صفحه‌ها {len(page_rows)} و عبارت‌ها {len(query_rows)}."
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(summarize(snapshot))
    print(f"snapshot: {out_path} ({len(snapshot['pages'])} pages, {len(snapshot['top_queries'])} queries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
