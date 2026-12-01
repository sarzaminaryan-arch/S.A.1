#!/usr/bin/env python3
"""همگام‌سازی وضعیت واقعی شهرستان‌ها با سایت زنده.

چرا این ابزار لازم شد
=====================
`data/counties.php` در ۱۴۰۵/۰۷/۱۰ از یک اکسپورت وردپرس ساخته شد و از آن به بعد
منجمد ماند. تا دسامبر ۲۰۲۶، ۲۸۸ شهرستان در آن «empty» ثبت بودند در حالی که
سایت زنده آن‌ها را کامل منتشر کرده بود. هر گزارشی که بر پایهٔ این فایل نوشته
شود — از جمله گزارش «کدام شهرستان خالی است» — غلط از آب درمی‌آید.

این ابزار همهٔ ۴۸۳ اسلاگ را با یک GET ساده می‌سنجد (بدون نوشتن، بدون رمز)
و فایل را بازنویسی می‌کند.

منطق سنجش
=========
- 200 → published
- 301/302 به /city/<other>/ → redirect (این اسلاگ مبدأ تغییرمسیر است)
- 404 → missing
- خطای شبکه/TLS → نامعلوم (وضعیت قبلی حفظ می‌شود، هرگز حدس زده نمی‌شود)

⚠️ نکتهٔ مهم دربارهٔ نقشهٔ سایت
============================
`wp-sitemap-posts-city-1.xml` منبع قابل‌اتکا برای شمارش نیست:
وردپرس فقط **۲۰۰۰** نشانی در هر بخش نقشه می‌گذارد و مبدأهای تغییرمسیر را
(به‌درست) حذف می‌کند. پس «نبودِ اسلاگ در نقشه» به‌معنای «نبودِ صفحه» نیست.
تنها مرجع، GET زندهٔ خودِ صفحه است.

کاربرد:
    python3 tools/ops/sync_county_status.py            # سنجش و بازنویسی
    python3 tools/ops/sync_county_status.py --dry-run  # فقط گزارش
"""
from __future__ import annotations

import argparse
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COUNTIES = ROOT / "wp-content/themes/sarzaminaryan-child/data/counties.php"
BASE = "https://sarzaminaryan.ir"
ROW_RE = re.compile(
    r"array\(\s*'slug' => '([^']*)',\s*'name' => '([^']*)',\s*"
    r"'province' => '([^']*)',\s*'status' => '([^']*)'\s*\)"
)
UA = "SA-county-status-sync/1.0 (+read-only)"


def load_rows() -> list[dict]:
    text = COUNTIES.read_text(encoding="utf-8")
    return [
        {"slug": s, "name": n, "province": p, "status": st}
        for s, n, p, st in ROW_RE.findall(text)
    ]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """تغییرمسیر را دنبال نکن — خودش داده است."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        return None


def probe(slug: str, retries: int = 2) -> tuple[str, str]:
    """(status, detail) — status یکی از published/redirect/missing/unknown."""
    ctx = ssl.create_default_context()
    url = f"{BASE}/city/{slug}/"
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        opener = urllib.request.build_opener(
            _NoRedirect, urllib.request.HTTPSHandler(context=ctx)
        )
        try:
            with opener.open(req, timeout=25) as r:
                return ("published", str(r.status)) if r.status == 200 else ("missing", str(r.status))
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 307, 308):
                loc = e.headers.get("Location", "") or ""
                m = re.search(r"/city/([^/?#]+)/?", loc)
                dest = m.group(1) if m else loc
                return "redirect", dest
            if e.code == 404:
                return "missing", "404"
            if 500 <= e.code < 600 and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return "unknown", f"HTTP {e.code}"
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as e:
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return "unknown", type(e).__name__
    return "unknown", "exhausted"


def load_live_statuses(csv_path: str | None) -> dict[str, str]:
    """نامک → وضعیت، از خروجی «مقالات زنده» پنل وردپرس (CSV).

    این مرجعِ قطعی است: وضعیتِ خودِ ردیف در دیتابیس، نه استنباط از HTTP.
    ستون‌ها: کلید، شناسه وردپرس، نوع، نامک، عنوان، وضعیت، انتشار، ...
    """
    import csv as _csv

    if not csv_path:
        return {}
    out: dict[str, str] = {}
    with open(csv_path, encoding="utf-8") as fh:
        for row in _csv.DictReader(fh):
            if (row.get("نوع") or "").strip() != "city":
                continue
            slug = (row.get("نامک") or "").strip()
            status = (row.get("وضعیت") or "").strip()
            if slug and status:
                out[slug] = status
    return out


def canonical(slug: str) -> str:
    """پسوند تمایز را برمی‌دارد — قاعدهٔ `docs/county-slug-convention.md`."""
    for suffix in ("-city", "-county"):
        if slug.endswith(suffix):
            return slug[: -len(suffix)]
    return slug


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--live-csv",
        metavar="PATH",
        help="خروجی «مقالات زنده» پنل وردپرس — مرجع قطعی وضعیت، بدون تماس با سایت",
    )
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args(argv)

    rows = load_rows()
    if not rows:
        print("هیچ ردیفی خوانده نشد.", file=sys.stderr)
        return 1
    print(f"سنجش {len(rows)} شهرستان روی {BASE} …")

    live = load_live_statuses(args.live_csv)
    results: dict[str, tuple[str, str]] = {}
    if live:
        print(f"مرجع: خروجی پنل ({len(live)} شهرستان) — بدون تماس با سایت.")
        by_canon = {canonical(k): v for k, v in live.items()}
        for row in rows:
            hit = live.get(row["slug"]) or by_canon.get(canonical(row["slug"]))
            if hit:
                results[row["slug"]] = ("published" if hit == "publish" else hit, "export")
            else:
                results[row["slug"]] = ("unknown", "not-in-export")
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for row, res in zip(rows, pool.map(lambda r: probe(r["slug"]), rows)):
                results[row["slug"]] = res

    counts = {"published": 0, "redirect": 0, "missing": 0, "unknown": 0}
    for slug, (st, _) in results.items():
        counts[st] += 1
    print("نتیجه:", counts)

    changed = 0
    for row in rows:
        st, detail = results[row["slug"]]
        if st == "unknown":
            continue  # وضعیت قبلی حفظ می‌شود
        new = "published" if st == "published" else st
        if st == "redirect":
            new = "redirect"
        if new != row["status"]:
            print(f"  {row['slug']:<26} {row['status']:<10} → {new:<10} ({detail})")
            row["status"] = new
            changed += 1

    print(f"تغییر یافته: {changed}")
    if args.dry_run:
        print("(dry-run — فایل نوشته نشد)")
        return 0

    header = COUNTIES.read_text(encoding="utf-8").split("return array(")[0]
    body = ["return array("]
    for i, row in enumerate(rows):
        if i == 0 or rows[i - 1]["province"] != row["province"]:
            body.append(f"\t// {row['province']}.")
        body.append(
            f"\tarray( 'slug' => '{row['slug']}', 'name' => '{row['name']}', "
            f"'province' => '{row['province']}', 'status' => '{row['status']}' ),"
        )
    body.append(");\n")
    COUNTIES.write_text(header + "\n".join(body), encoding="utf-8")
    print(f"نوشته شد: {COUNTIES}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
