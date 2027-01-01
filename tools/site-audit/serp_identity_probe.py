#!/usr/bin/env python3
"""کاوش فقط‌خواندنی «هویت در نتایج گوگل» + نقشهٔ سایت.

چرا این ابزار: در سندباکس توسعه دسترسی به دامنهٔ ایرانی بسته است (`PIT-11`)، پس
نه نام سایت/عنوان/متای زندهٔ صفحه‌ها دیده می‌شود و نه محتوای نقشهٔ سایت. این ابزار
روی رانر GitHub Actions اجرا می‌شود و برای هر آدرس فقط GET می‌زند و این‌ها را
ثبت می‌کند: کد وضعیت، آدرس نهایی، عنوانِ سربرگ، همهٔ `<title>`های خارج از سربرگ
(برای یافتن نشتی عنوان)، `og:site_name`، متای توضیح، robots، canonical، H1 و
نام/نام‌های جایگزینِ گرهٔ `WebSite` در JSON-LD. سپس نقشهٔ سایت را می‌خواند و
شمار URL هر خانواده را می‌شمارد.

هیچ داده‌ای نوشته نمی‌شود، هیچ کوکی/توکنی فرستاده نمی‌شود و خروجی فقط CSV/JSON است.

کاربرد:
    python3 tools/site-audit/serp_identity_probe.py --out /tmp/ident.csv --json /tmp/ident.json
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.request
from html import unescape

BASE = "https://sarzaminaryan.ir"

# آدرس‌هایی که مالک در نتایج گوگل دید (دسته/فصل/نوع جاذبه/صفحه‌های کهنه) + هاب‌های تازه.
DEFAULT_PATHS = [
    ("home", "/"),
    ("hub-rankings", "/rankings/"),
    ("hub-tarin", "/tarin-ha/"),
    ("hub-sports", "/sports/"),
    ("hub-provinces", "/province/"),
    ("hub-cities", "/city/"),
    ("hub-attractions", "/attraction/"),
    ("legacy-cat-camping", "/category/camping-survival/"),
    ("legacy-cat-rankings", "/category/rankings-iran/100-rankings/"),
    ("legacy-blog", "/blog/"),
    ("legacy-page", "/page/"),
    ("legacy-quiz", "/quiz/"),
    ("legacy-family", "/family/"),
    ("legacy-village", "/village/"),
    ("legacy-forest", "/forest/"),
    ("legacy-spring", "/spring/"),
    ("legacy-summer", "/summer/"),
    ("legacy-autumn", "/autumn/"),
    ("legacy-winter", "/winter/"),
    ("tax-attraction-type", "/attraction-type/"),
    ("tax-attraction-type-forest", "/attraction-type/forest/"),
    ("tax-attraction-type-village", "/attraction-type/village/"),
    ("tax-season-winter", "/season/winter/"),
    ("tax-season-spring", "/season/spring/"),
    ("feed", "/feed/"),
    ("sitemap", "/wp-sitemap.xml"),
]

FIELDS = [
    "label",
    "path",
    "url",
    "final_url",
    "http_status",
    "content_type",
    "bytes",
    "title",
    "title_count",
    "stray_titles",
    "og_site_name",
    "meta_description",
    "robots_meta",
    "canonical",
    "h1",
    "schema_types",
    "website_name",
    "website_alternate",
    "x_robots",
    "theme_version",
    "theme_style_version",
    "collected_at",
    "error",
]

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
HEAD_RE = re.compile(r"<head[^>]*>(.*?)</head>", re.IGNORECASE | re.DOTALL)
LDJSON_RE = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.IGNORECASE | re.DOTALL,
)


def _meta(html: str, name: str) -> str:
    pattern = re.compile(
        r'<meta[^>]+(?:name|property)=["\']' + re.escape(name) + r'["\'][^>]*content=["\']([^"\']*)["\']',
        re.IGNORECASE,
    )
    match = pattern.search(html)
    if match:
        return unescape(match.group(1)).strip()[:200]
    pattern = re.compile(
        r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:name|property)=["\']' + re.escape(name) + r'["\']',
        re.IGNORECASE,
    )
    match = pattern.search(html)
    return unescape(match.group(1)).strip()[:200] if match else ""


def _link(html: str, rel: str) -> str:
    pattern = re.compile(
        r'<link[^>]+rel=["\']' + re.escape(rel) + r'["\'][^>]*href=["\']([^"\']*)["\']',
        re.IGNORECASE,
    )
    match = pattern.search(html)
    if match:
        return unescape(match.group(1)).strip()[:200]
    pattern = re.compile(
        r'<link[^>]+href=["\']([^"\']*)["\'][^>]*rel=["\']' + re.escape(rel) + r'["\']',
        re.IGNORECASE,
    )
    match = pattern.search(html)
    return unescape(match.group(1)).strip()[:200] if match else ""


def _graph(html: str) -> list[dict]:
    nodes: list[dict] = []
    for block in LDJSON_RE.findall(html):
        try:
            data = json.loads(block.strip())
        except (ValueError, TypeError):
            continue
        stack = [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                if item.get("@type"):
                    nodes.append(item)
                stack.extend(item.values())
            elif isinstance(item, list):
                stack.extend(item)
    return nodes


def probe(url: str, timeout: float = 45.0) -> dict:
    out = {key: "" for key in FIELDS}
    out["url"] = url
    req = urllib.request.Request(url, headers={"User-Agent": "SarzaminIdentityProbe/1.0 (+read-only)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            headers = resp.headers
            out["final_url"] = resp.geturl()
            out["http_status"] = resp.status
            out["bytes"] = len(body)
            out["content_type"] = (headers.get("content-type") or "")[:60]
            out["x_robots"] = (headers.get("x-robots-tag") or "")[:80]
    except urllib.error.HTTPError as exc:
        body = b""
        out["http_status"] = exc.code
        out["x_robots"] = ((exc.headers.get("x-robots-tag") if exc.headers else "") or "")[:80]
        out["error"] = f"http:{exc.code}"
    except Exception as exc:  # noqa: BLE001 — هر خطای شبکه برای گزارش یکسان است
        out["error"] = f"{type(exc).__name__}:{str(exc)[:60]}"
        out["collected_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        return out

    html = body.decode("utf-8", "replace")
    head_match = HEAD_RE.search(html)
    head = head_match.group(1) if head_match else html
    titles_head = [unescape(t).strip() for t in TITLE_RE.findall(head)]
    titles_all = [unescape(t).strip() for t in TITLE_RE.findall(html)]
    stray = [t for t in titles_all if t not in titles_head]
    out["title"] = (titles_head[0] if titles_head else (titles_all[0] if titles_all else ""))[:160]
    out["title_count"] = len(titles_all)
    out["stray_titles"] = " | ".join(stray[:3])[:200]
    out["og_site_name"] = _meta(html, "og:site_name")
    out["meta_description"] = _meta(html, "description")[:200]
    out["robots_meta"] = _meta(html, "robots")[:80]
    out["canonical"] = _link(html, "canonical")

    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.IGNORECASE | re.DOTALL)
    if h1:
        out["h1"] = unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip()[:120]

    nodes = _graph(html)
    types: list[str] = []
    for node in nodes:
        node_type = node.get("@type")
        for name in node_type if isinstance(node_type, list) else [node_type]:
            if isinstance(name, str) and name not in types:
                types.append(name)
        if node_type == "WebSite" or (isinstance(node_type, list) and "WebSite" in node_type):
            out["website_name"] = str(node.get("name") or "")[:120]
            alt = node.get("alternateName") or ""
            if isinstance(alt, list):
                alt = " | ".join(str(item) for item in alt)
            out["website_alternate"] = str(alt)[:200]
    # v2.55.47 — دارایی‌های قالب با filemtime نسخه می‌گیرند، پس ?ver= نسخه را لو نمی‌دهد؛
    # نسخهٔ نصب‌شده از سربرگ خودِ style.css خوانده می‌شود (GET عمومی، فایل ایستا).
    version = re.search(r"ver=([0-9]+\.[0-9]+\.[0-9]+)", html)
    out["theme_version"] = version.group(1)[:12] if version else ""
    out["schema_types"] = "|".join(sorted(types))[:200]
    out["collected_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return out


def installed_theme_version(base: str, timeout: float = 45.0) -> str:
    """نسخهٔ واقعی فایل style.css قالب نصب‌شده (شاهد فنی نصب، نه ادعا).

    نام پوشهٔ نصب قالب با نام بسته یکی نیست (بستهٔ تحویل `sa-gp-child` است و پوشهٔ
    سایت معمولاً `sarzaminaryan-child`)، پس هر دو نام و مسیر استاندارد وردپرس
    آزمایش می‌شوند و نخستین پاسخ ۲۰۰ با سربرگ `Version:` برگردانده می‌شود.
    """
    candidates = (
        "/wp-content/themes/sarzaminaryan-child/style.css",
        "/wp-content/themes/sa-gp-child/style.css",
    )
    for path in candidates:
        try:
            with urllib.request.urlopen(
                urllib.request.Request(
                    base + path, headers={"User-Agent": "SarzaminIdentityProbe/1.0"}
                ),
                timeout=timeout,
            ) as resp:
                head = resp.read(4096).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            continue
        match = re.search(r"^\s*Version:\s*([0-9][0-9.]+)", head, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1)[:12]
    return ""


def sitemap_summary(base: str, timeout: float = 45.0) -> dict:
    """شمار URL هر خانواده در نقشهٔ سایت + فهرست زیرنقشه‌ها."""
    summary = {"children": [], "families": {}, "total": 0, "error": ""}
    req = urllib.request.Request(base + "/wp-sitemap.xml", headers={"User-Agent": "SarzaminIdentityProbe/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            index = resp.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        summary["error"] = f"{type(exc).__name__}:{str(exc)[:60]}"
        return summary
    children = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", index)
    summary["children"] = [child for child in children if child.endswith(".xml")][:60]
    for child in summary["children"]:
        try:
            with urllib.request.urlopen(
                urllib.request.Request(child, headers={"User-Agent": "SarzaminIdentityProbe/1.0"}), timeout=timeout
            ) as resp:
                payload = resp.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", payload)
        for loc in locs:
            path = loc.replace(base, "/") or "/"
            parts = [part for part in path.split("/") if part]
            family = parts[0] if parts else "home"
            summary["families"][family] = summary["families"].get(family, 0) + 1
        summary["total"] += len(locs)
    summary["families"] = dict(sorted(summary["families"].items(), key=lambda kv: -kv[1]))
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only SERP identity + sitemap probe")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--out", default="", help="مسیر CSV خروجی")
    parser.add_argument("--json", default="", help="مسیر JSON خلاصه")
    parser.add_argument("--paths", default="", help="فهرست مسیرها با کاما (پیش‌فرض: مجموعهٔ استاندارد)")
    args = parser.parse_args()

    base = args.base.rstrip("/")
    paths = DEFAULT_PATHS
    if args.paths:
        paths = [(path.strip("/") or "home", path.strip()) for path in args.paths.split(",") if path.strip()]

    rows = []
    theme_version = installed_theme_version(base)
    print(f"installed theme style.css version: {theme_version or 'unknown'}")
    for label, path in paths:
        row = probe(base + path)
        row["label"] = label
        row["path"] = path
        row["theme_style_version"] = theme_version
        rows.append(row)
        print(
            f"{label:<26} {path:<34} {row['http_status'] or 'ERR':<4} "
            f"robots={row['robots_meta'][:24] or '-':<24} site={row['og_site_name'][:18] or '-':<18} "
            f"robots={row['robots_meta'][:18] or '-':<18} title={row['title'][:38] or '-'} {row['error']}"
        )

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {args.out}")

    if args.json:
        payload = {
            "base": base,
            "installed_theme_version": theme_version,
            "collected_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "pages": {row["path"]: {key: row[key] for key in FIELDS if key not in ("url",)} for row in rows},
            "sitemap": sitemap_summary(base),
        }
        with open(args.json, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
        print(f"wrote {args.json}")
        print("sitemap families:", json.dumps(payload["sitemap"]["families"], ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
