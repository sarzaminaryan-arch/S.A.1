#!/usr/bin/env python3
"""خواندن گزارش پیوند Broken Link Checker و بیرون‌کشیدن یافته‌های قابل اقدام.

چرا این ابزار: اعداد خام گزارش (۴۴٬۳۳۱ پیوند، ۲۵٬۸۸۳ «اصلی»، ۵۱۴ «قابل تطبیق»)
کنار هم شبیه ایراد خوانده می‌شوند. سند `docs/link-report-2026-12-01.md` تفسیر
درست را ثبت کرده؛ این ابزار همان را روی هر گزارش تازه اجرا می‌کند.

کاربرد:
    python3 tools/ops/read_link_report.py sa-links-2026-12-01.json
    python3 tools/ops/read_link_report.py <file> --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def analyse(d: dict) -> dict:
    pages = d.get("pages") or []
    summary = d.get("summary") or {}

    # ⚠️ کلیدهای incomingInternalOccurrences اسلش پایانی ندارند، ولی url دارد.
    key = {
        k.replace(d.get("site", ""), "").rstrip("/") or "/": v
        for k, v in (d.get("incomingInternalOccurrences") or {}).items()
    }

    orphans, thin = [], []
    for p in pages:
        path = p["url"].replace(d.get("site", ""), "").rstrip("/") or "/"
        if key.get(path, 0) == 0:
            orphans.append({"url": path, "type": p.get("type")})
        main = (p.get("totals") or {}).get("main", 0)
        if p.get("type") == "city" and main < 20:
            thin.append({"url": path, "main": main})

    ext = Counter()
    for p in pages:
        for dst in p.get("destinations") or []:
            if dst.get("kind") == "external":
                m = re.match(r"https?://([^/]+)", dst.get("href", ""))
                if m:
                    ext[m.group(1).replace("www.", "")] += dst.get("count", 0)

    by_type: dict[str, list[int]] = {}
    for p in pages:
        by_type.setdefault(p.get("type", "?"), []).append((p.get("totals") or {}).get("main", 0))

    return {
        "site": d.get("site"),
        "inventory": d.get("inventory"),
        "inventory_complete": d.get("inventoryComplete"),
        "healthy": summary.get("errors") == 0,
        "ok": summary.get("ok"),
        "errors": summary.get("errors"),
        "geo_checked": summary.get("geoChecked"),
        "geo_issues": summary.get("geoIssues"),
        "pages_by_type": dict(Counter(p.get("type") for p in pages)),
        "totals": summary.get("totals"),
        "orphans": orphans,
        "thin_cities": sorted(thin, key=lambda x: x["main"]),
        "link_density": {
            t: {
                "pages": len(v),
                "avg": round(sum(v) / len(v), 1) if v else 0,
                "min": min(v) if v else 0,
                "max": max(v) if v else 0,
            }
            for t, v in sorted(by_type.items())
        },
        "external_domains": ext.most_common(15),
    }


def report(a: dict) -> None:
    print(f"=== {a['site']} ===")
    print(f"صفحهٔ اسکن‌شده: {a['inventory']} | کامل: {a['inventory_complete']}")
    flag = "✅" if a["healthy"] else "❌"
    print(f"{flag} سالم: {a['ok']} | خطا: {a['errors']} | ایراد جغرافیایی: {a['geo_issues']} از {a['geo_checked']} بررسی")
    print(f"\nترکیب: {a['pages_by_type']}")

    t = a["totals"] or {}
    print(f"\nپیوندها: کل {t.get('total'):,} | داخلی {t.get('internal'):,} | خارجی {t.get('external'):,} "
          f"| fragment {t.get('fragment'):,} | ویکی‌پدیا {t.get('wikipedia'):,}")

    print(f"\nیتیم (بدون ورودی): {len(a['orphans'])}")
    for o in a["orphans"]:
        print(f"  [{o['type']}] {o['url']}")

    print(f"\nشهرستان کم‌پیوند (<۲۰): {len(a['thin_cities'])}")
    for c in a["thin_cities"]:
        print(f"  {c['main']:>3}  {c['url']}")

    print("\nتراکم پیوند اصلی:")
    for t2, v in a["link_density"].items():
        print(f"  {t2:<12} {v['pages']:>4} صفحه  میانگین {v['avg']:>6}  ({v['min']}–{v['max']})")

    print("\nدامنه‌های خارجی:")
    for dom, n in a["external_domains"]:
        print(f"  {n:>5}  {dom}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--json", action="store_true", help="خروجی JSON به‌جای متن")
    args = ap.parse_args(argv)

    if not Path(args.report).is_file():
        print(f"فایل نیست: {args.report}", file=sys.stderr)
        return 1

    a = analyse(load(args.report))
    if args.json:
        print(json.dumps(a, ensure_ascii=False, indent=1))
    else:
        report(a)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
