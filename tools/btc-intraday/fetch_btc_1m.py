#!/usr/bin/env python3
"""دانلود دادهٔ ۱-دقیقهٔ BTCUSDT از آینهٔ گیت‌هابی Binance.

در این سندباکس تنها میزبان‌های GitHub در دسترس‌اند (api.github.com، github.com،
codeload.github.com) و API های صرافی‌ها (api.binance.com، data.binance.vision)
بسته‌اند. بنابراین دادهٔ خام ۱-دقیقه از مخزن آینهٔ عمومی
`parshant231234-eng/BTCUSDT-Historical-Data` خوانده می‌شود که فایل‌های ماهانهٔ
CSV با ستون‌های Binance klines را نگه می‌دارد.

خروجی: `data/market/btc/1m/BTCUSDT_1m_YYYY-MM.csv` (خارج از Git؛
`data/market/` در `.gitignore` است).

نمونهٔ اجرا:
    python3 tools/btc-intraday/fetch_btc_1m.py --from 2026-01 --to 2026-12
    python3 tools/btc-intraday/fetch_btc_1m.py --days 45 --refresh
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_REPO = "parshant231234-eng/BTCUSDT-Historical-Data"
DEFAULT_BRANCH = "main"
STORE = Path("data/market/btc/1m")
API = "https://api.github.com"


def _token() -> str:
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(key):
            return os.environ[key].strip()
    try:
        out = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=15
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except (FileNotFoundError, subprocess.SubprocessError):
        pass
    return ""


_TOKEN = _token()


def api_json(url: str, retries: int = 4) -> dict:
    last: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        if _TOKEN:
            req.add_header("Authorization", f"Bearer {_TOKEN}")
        req.add_header("User-Agent", "sa-btc-intraday/1.0")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:  # 403 = rate limit, 5xx = گذرا
            last = exc
            if exc.code in (403, 429, 500, 502, 503, 504):
                wait = 2 ** attempt * 3
                print(f"  … خطای {exc.code}، تلاش دوباره پس از {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as exc:
            last = exc
            time.sleep(2 ** attempt * 2)
    raise RuntimeError(f"دسترسی به API ناموفق ماند: {url} ({last})")


def list_blobs(repo: str, branch: str) -> dict[str, dict]:
    """نقشهٔ path → {sha,size} برای همهٔ فایل‌های مخزن."""
    tree = api_json(f"{API}/repos/{repo}/git/trees/{branch}?recursive=1")
    if tree.get("truncated"):
        print("هشدار: فهرست درخت بریده شد؛ ممکن است بعضی ماه‌ها دیده نشوند.", file=sys.stderr)
    return {
        item["path"]: {"sha": item["sha"], "size": item.get("size", 0)}
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
    }


def download_blob(repo: str, sha: str) -> bytes:
    blob = api_json(f"{API}/repos/{repo}/git/blobs/{sha}")
    if blob.get("encoding") != "base64":
        raise RuntimeError(f"کدگذاری ناشناخته: {blob.get('encoding')}")
    return base64.b64decode(blob["content"])


def month_range(start: str, end: str) -> list[str]:
    sy, sm = (int(x) for x in start.split("-"))
    ey, em = (int(x) for x in end.split("-"))
    if (ey, em) < (sy, sm):
        raise SystemExit("بازهٔ تاریخ وارونه است.")
    out = []
    y, m = sy, sm
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def today_utc() -> tuple[int, int]:
    t = time.gmtime()
    return t.tm_year, t.tm_mon


def months_back(days: int) -> str:
    """ماهِ شروعی که `days` روز پیش را پوشش می‌دهد (UTC)."""
    ts = time.time() - days * 86400
    t = time.gmtime(ts)
    return f"{t.tm_year:04d}-{t.tm_mon:02d}"


def inspect_csv(path: Path) -> dict:
    """بررسی سلامت فایل: تعداد ردیف، بازهٔ زمانی، شکاف‌ها."""
    rows = 0
    first = last = None
    prev_ts = None
    gaps = 0
    missing = 0
    with path.open(newline="", encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")
        idx = header.index("timestamp") if "timestamp" in header else 0
        for line in fh:
            if not line.strip():
                continue
            ts = int(line.split(",", 2)[idx])
            rows += 1
            if first is None:
                first = ts
            if prev_ts is not None and ts - prev_ts > 60_000:
                gaps += 1
                missing += (ts - prev_ts) // 60_000 - 1
            prev_ts = ts
            last = ts
    return {"rows": rows, "first_ms": first, "last_ms": last, "gaps": gaps, "missing": missing}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="دانلود دادهٔ ۱-دقیقهٔ BTCUSDT از آینهٔ گیت‌هاب")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--branch", default=DEFAULT_BRANCH)
    ap.add_argument("--from", dest="start", help="ماه شروع مثل 2026-01")
    ap.add_argument("--to", dest="end", help="ماه پایان مثل 2026-12")
    ap.add_argument("--days", type=int, help="جای بازه: چند روز اخیر")
    ap.add_argument("--store", default=str(STORE))
    ap.add_argument("--refresh", action="store_true", help="بازدانلود فایل‌های موجود")
    args = ap.parse_args(argv)

    if args.days:
        end = "%04d-%02d" % today_utc()
        start = months_back(args.days)
    else:
        end = args.end
        start = args.start
    if not start or not end:
        raise SystemExit("بازه را با --from/--to یا --days بدهید.")
    store = Path(args.store)
    store.mkdir(parents=True, exist_ok=True)

    print(f"مخزن: {args.repo}@{args.branch} · بازهٔ ماه‌ها: {start} … {end}")
    blobs = list_blobs(args.repo, args.branch)
    months = month_range(start, end)
    manifest = []
    for month in months:
        y, m = month.split("-")
        path = f"1m/{y}/{m}/BTCUSDT_1m_{month}.csv"
        dest = store / f"BTCUSDT_1m_{month}.csv"
        meta = blobs.get(path)
        if not meta:
            print(f"  ✗ {month}: در مخزن نیست (توقف؟)")
            manifest.append({"month": month, "status": "missing"})
            continue
        if dest.exists() and dest.stat().st_size == meta["size"] and not args.refresh:
            info = inspect_csv(dest)
            print(f"  = {month}: کش موجود · {info['rows']:,} کندل")
            manifest.append({"month": month, "status": "cached", **info})
            continue
        print(f"  ↓ {month}: {meta['size'] / 1e6:.1f}MB …", end="", flush=True)
        dest.write_bytes(download_blob(args.repo, meta["sha"]))
        info = inspect_csv(dest)
        print(f" {info['rows']:,} کندل · شکاف: {info['gaps']} · گمشده: {info['missing']}")
        manifest.append({"month": month, "status": "downloaded", **info})

    ok = [m for m in manifest if m.get("first_ms")]
    if not ok:
        raise SystemExit("هیچ داده‌ای ذخیره نشد.")
    cover = {"first": min(m["first_ms"] for m in ok), "last": max(m["last_ms"] for m in ok)}
    cover_txt = {
        "first_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime(cover["first"] // 1000)),
        "last_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime(cover["last"] // 1000)),
    }
    manifest_path = store / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "source_repo": args.repo,
                "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "coverage": cover_txt,
                "months": manifest,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\nپوشش داده: {cover_txt['first_utc']} → {cover_txt['last_utc']} UTC")
    print(f"فهرست: {manifest_path}")
    print("یادآوری: این آینه تا ۲۰۲۶-۱۲-۲۷ UTC داده دارد؛ کندل‌های بعد از آن موجود نیست.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
