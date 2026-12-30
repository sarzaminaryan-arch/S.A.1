#!/usr/bin/env python3
"""Phase-1 URL probe (read-only, GET only) for sarzaminaryan.ir.

Reads a testlist CSV (url, source_groups, gsc clicks/impressions,
candidate_counterpart) and, for each URL, records the real HTTP status
chain from a GitHub Actions runner (the dev sandbox cannot reach the
site): every redirect hop, the final status/URL, and — on a final 200 —
the rendered <title>, robots meta and canonical.

Collect-only: sends no cookies/secrets, changes nothing on the site.
Only https://sarzaminaryan.ir URLs are probed; anything else is skipped.
"""

from __future__ import annotations

import argparse
import csv
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlparse

ALLOWED_HOST = "sarzaminaryan.ir"
MAX_HOPS = 5
TIMEOUT = 20
WORKERS = 4


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        return None


def _first(pattern: str, html: str) -> str:
    import re

    m = re.search(pattern, html, re.I | re.S)
    if not m:
        return ""
    return re.sub(r"\s+", " ", m.group(1)).strip()[:200]


def probe_once(opener: urllib.request.OpenerDirector, url: str):
    """One GET with no redirect following. Returns (status, location, html)."""
    # Testlist URLs from GSC exports can carry raw non-ASCII paths or stray
    # whitespace; percent-encode them so urllib accepts the request.
    clean = url.replace("\r", "").replace("\n", "").replace("\t", "").strip()
    from urllib.parse import quote

    encoded = quote(clean, safe=":/?&=%#@!$&'()*+,;=-._~")
    req = urllib.request.Request(
        encoded, headers={"User-Agent": "SarzaminPhase1Probe/1.0 (read-only)"}
    )
    try:
        with opener.open(req, timeout=TIMEOUT) as resp:
            body = resp.read(400_000).decode("utf-8", "replace")
            return resp.status, resp.headers.get("Location", "") or "", body
    except urllib.error.HTTPError as exc:
        body = ""
        if exc.fp:
            try:
                body = exc.read(400_000).decode("utf-8", "replace")
            except Exception:  # noqa: BLE001
                body = ""
        return exc.code, exc.headers.get("Location", "") or "", body


def probe(opener: urllib.request.OpenerDirector, url: str) -> dict:
    chain: list[str] = []
    current = url
    final_status: int | None = None
    html = ""
    error = ""
    for _ in range(MAX_HOPS + 1):
        try:
            status, location, body = probe_once(opener, current)
        except Exception as exc:  # noqa: BLE001 - network error is a result
            error = f"{type(exc).__name__}: {exc}"[:200]
            break
        final_status = status
        html = body
        if status in (301, 302, 303, 307, 308) and location:
            chain.append(f"{status} {current} -> {location}")
            if location.startswith("/"):
                parsed = urlparse(url)
                location = f"{parsed.scheme}://{parsed.netloc}{location}"
            current = location
            continue
        break
    else:
        error = "redirect chain exceeded MAX_HOPS"
    return {
        "final_status": final_status if final_status is not None else "",
        "final_url": current,
        "redirect_hops": len(chain),
        "hops_detail": " | ".join(chain),
        "title": _first(r"<title[^>]*>(.*?)</title>", html),
        "meta_description": _first(
            r"<meta[^>]+name=[\"']description[\"'][^>]*content=[\"']([^\"']*)[\"']", html
        ),
        "robots_meta": _first(
            r"<meta[^>]+name=[\"']robots[\"'][^>]*content=[\"']([^\"']*)[\"']", html
        ),
        "canonical": _first(
            r"<link[^>]+rel=[\"']canonical[\"'][^>]*href=[\"']([^\"']+)[\"']", html
        ),
        "error": error,
    }


def make_opener():
    """Keep TLS certificate and hostname checks enabled on public evidence."""
    return urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl.create_default_context()), _NoRedirect
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Phase-1 read-only URL probe")
    ap.add_argument(
        "--input",
        default="data/site-audit/phase1/phase1_url_testlist.csv",
    )
    ap.add_argument(
        "--out",
        default="data/site-audit/phase1/phase1_probe_results.csv",
    )
    ap.add_argument("--limit", type=int, default=0, help="0 = all rows")
    args = ap.parse_args(argv)

    opener = make_opener()

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if args.limit:
        rows = rows[: args.limit]

    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fields = [
        "url", "source_groups", "gsc_clicks_3m", "gsc_impressions_3m",
        "in_live_crawl", "candidate_counterpart", "redirect_hops",
        "hops_detail", "final_status", "final_url", "title",
        "meta_description", "robots_meta", "canonical", "error", "collected_at",
    ]
    def work(row):
        url = (row.get("url") or "").strip()
        parsed = urlparse(url)
        if parsed.netloc != ALLOWED_HOST or parsed.scheme != "https":
            result = {
                "final_status": "", "final_url": "", "redirect_hops": "",
                "hops_detail": "", "title": "", "meta_description": "",
                "robots_meta": "", "canonical": "",
                "error": "skipped: non-allowed host/scheme",
            }
        else:
            result = probe(opener, url)
        print(f"{result['final_status'] or 'ERR'} {url}", flush=True)
        return {
            "url": url,
            "source_groups": row.get("source_groups", ""),
            "gsc_clicks_3m": row.get("gsc_clicks_3m", ""),
            "gsc_impressions_3m": row.get("gsc_impressions_3m", ""),
            "in_live_crawl": row.get("in_live_crawl", ""),
            "candidate_counterpart": row.get("candidate_counterpart", ""),
            "redirect_hops": result["redirect_hops"],
            "hops_detail": result["hops_detail"],
            "final_status": result["final_status"],
            "final_url": result["final_url"],
            "title": result["title"],
            "meta_description": result.get("meta_description", ""),
            "robots_meta": result["robots_meta"],
            "canonical": result["canonical"],
            "error": result["error"],
            "collected_at": collected_at,
        }

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        out_rows = list(pool.map(work, rows))

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    from collections import Counter

    counts = Counter(str(r["final_status"]) or "ERR" for r in out_rows)
    print("SUMMARY final_status:", dict(counts))
    print(f"Wrote {len(out_rows)} rows -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
