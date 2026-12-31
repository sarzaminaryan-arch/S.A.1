#!/usr/bin/env python3
"""کاوش فقط‌خواندنی TTFB و هدر کش سرور روی صفحه‌های سنگین.

چرا این ابزار: در سندباکس توسعه، خروجی به دامنه‌های ایرانی بسته است (`PIT-11`)، پس
هیچ سنجش مستقیم TTFB/کش ممکن نیست. خزش موجودیتی موجود (`crawl_site.py`) زمان پاسخ
را ثبت نمی‌کند. این ابزار روی رانر GitHub Actions اجرا می‌شود، برای هر آدرس دو
درخواست متوالی GET می‌زند (سرد/گرم)، زمان تا نخستین بایت را اندازه می‌گیرد و هدرهای
کش (`x-litespeed-cache`, `cache-control`, `age`, `x-cache`) را ثبت می‌کند.

هیچ داده‌ای تغییر نمی‌کند، هیچ کوکی/توکنی فرستاده نمی‌شود و خروجی فقط CSV/JSON است.

کاربرد:
    python3 tools/site-audit/ttfb_cache_probe.py --out data/site-audit/live/ttfb_cache.csv
    python3 tools/site-audit/ttfb_cache_probe.py --base https://example.com --rounds 2
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import time
import urllib.error
import urllib.request

BASE = "https://sarzaminaryan.ir"

# صفحه‌های سنگین: شهرستان، استان، رتبه‌بندی، ورزش، جاذبه و صفحهٔ نخست.
DEFAULT_PATHS = [
    ("home", "/"),
    ("city", "/city/tabriz/"),
    ("city", "/city/kharadere/"),
    ("province", "/province/tehran/"),
    ("rankings", "/rankings/"),
    ("sports", "/kermanshah/"),
    ("attraction", "/attraction/si-o-se-pol/"),
]

CACHE_HEADERS = ("x-litespeed-cache", "cache-control", "age", "x-cache", "x-proxy-cache", "cf-cache-status")

FIELDS = [
    "label",
    "path",
    "url",
    "round",
    "http_status",
    "ttfb_ms",
    "total_ms",
    "bytes",
    "cache",
    "cache_control",
    "age",
    "server",
    "content_type",
    "collected_at",
    "error",
]


def probe(url: str, timeout: float = 45.0) -> dict:
    out = {key: "" for key in FIELDS}
    out["url"] = url
    req = urllib.request.Request(url, headers={"User-Agent": "SarzaminTTFBProbe/1.0 (+read-only)"})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            first = time.perf_counter()
            body = resp.read()
            done = time.perf_counter()
            headers = resp.headers
            out.update(
                {
                    "http_status": resp.status,
                    "ttfb_ms": int(round((first - started) * 1000)),
                    "total_ms": int(round((done - started) * 1000)),
                    "bytes": len(body),
                    "server": (headers.get("server") or "")[:40],
                    "content_type": (headers.get("content-type") or "")[:60],
                    "cache_control": (headers.get("cache-control") or "")[:60],
                    "age": (headers.get("age") or "")[:12],
                }
            )
            cache = []
            for key in CACHE_HEADERS:
                value = headers.get(key)
                if value and key not in ("cache-control", "age"):
                    cache.append(f"{key}={value}")
            out["cache"] = ";".join(cache)[:60]
    except urllib.error.HTTPError as exc:  # پاسخ عمدیِ خطا هم زمان دارد
        first = time.perf_counter()
        headers = exc.headers
        out.update(
            {
                "http_status": exc.code,
                "ttfb_ms": int(round((first - started) * 1000)),
                "cache_control": (headers.get("cache-control") or "")[:60] if headers else "",
                "error": f"http:{exc.code}",
            }
        )
    except Exception as exc:  # noqa: BLE001 — هر خطای شبکه برای گزارش یکسان است
        out["error"] = f"{type(exc).__name__}:{str(exc)[:60]}"

    out["collected_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only TTFB + server-cache probe")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--rounds", type=int, default=2, help="درخواست متوالی برای هر آدرس (سرد/گرم)")
    parser.add_argument("--out", default="", help="مسیر CSV خروجی")
    parser.add_argument("--json", default="", help="مسیر JSON خلاصه")
    args = parser.parse_args()

    base = args.base.rstrip("/")
    rows = []
    for label, path in DEFAULT_PATHS:
        url = base + path
        for round_no in range(1, max(1, args.rounds) + 1):
            row = probe(url)
            row["label"] = label
            row["path"] = path
            row["round"] = round_no
            rows.append(row)
            print(
                f"{label:<10} {path:<26} r{round_no} "
                f"{row['http_status'] or 'ERR':<4} ttfb={row['ttfb_ms'] or '-'}ms "
                f"cache={row['cache'] or '-'} cc={row['cache_control'] or '-'} {row['error']}"
            )

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {args.out}")

    # خلاصه: میانهٔ TTFB راند گرم (درخواست دوم) در هر خانواده + وضعیت کش.
    summary = {"base": base, "rounds": args.rounds, "pages": {}}
    for label, path in DEFAULT_PATHS:
        subset = [r for r in rows if r["path"] == path]
        warm = [r for r in subset if r["round"] == max(1, args.rounds)]
        ttfb = [r["ttfb_ms"] for r in warm if isinstance(r["ttfb_ms"], int)]
        summary["pages"][path] = {
            "label": label,
            "status": warm[0]["http_status"] if warm else None,
            "ttfb_ms_median_warm": int(statistics.median(ttfb)) if ttfb else None,
            "cache": warm[0]["cache"] if warm else "",
            "cache_control": warm[0]["cache_control"] if warm else "",
            "error": warm[0]["error"] if warm else "",
        }
    if args.json:
        with open(args.json, "w", encoding="utf-8") as stream:
            json.dump(summary, stream, ensure_ascii=False, indent=2)
        print(f"wrote {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
