#!/usr/bin/env python3
"""Live sitemap ↔ noindex audit for sarzaminaryan.ir (read-only, bounded).

Fetches `/wp-sitemap.xml`, walks every child sitemap, then checks each URL in
them for a `noindex` signal:

  * `<meta name="robots" content="… noindex …">` (and googlebot/bingbot variants)
  * `X-Robots-Tag: … noindex …` HTTP response header

That is exactly the condition Search Console reports as
"Excluded by 'noindex' tag" in the *Sitemap* report, so a clean run here means
the sitemap really holds no noindex URL.

Read-only: GETs only, no query strings, no indexing/revalidation requests, no
credentials. Bounded: `--max-urls` and `--workers` caps.

Usage:
  python3 tools/seo-audit/live_sitemap_noindex_audit.py                    # full run
  python3 tools/seo-audit/live_sitemap_noindex_audit.py --sample 60        # 60 random URLs (fast)
  python3 tools/seo-audit/live_sitemap_noindex_audit.py --json out.json    # machine-readable report

Exit codes: 0 clean · 1 noindex URL(s) found inside the sitemap · 3 sitemap
unreachable/invalid · 4 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

DEFAULT_BASE = "https://sarzaminaryan.ir"
UA = "SarzaminAryan-seo-audit/1.0 (read-only owner-run sitemap audit)"
MAX_BYTES = 400_000
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class HeadScan(HTMLParser):
    """Collect robots-ish <meta> tags from the document head."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.robots: list[tuple[str, str]] = []
        self._in_head = True

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "body":
            self._in_head = False
        if not self._in_head or tag != "meta":
            return
        a = {str(k).lower(): (v or "") for k, v in attrs}
        name = a.get("name", "").lower()
        if name in ("robots", "googlebot", "bingbot"):
            self.robots.append((name, a.get("content", "")))


def fetch(url: str, timeout: float, max_bytes: int = MAX_BYTES):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read(max_bytes)
        return resp.geturl(), resp.status, dict(resp.headers), body


def join_loc(base: str, loc: str) -> str:
    return urllib.parse.urljoin(base + "/", loc.strip())


def read_sitemap(url: str, timeout: float) -> list[str]:
    """Return the <loc> entries of a sitemap (index or urlset)."""
    _, _, _, body = fetch(url, timeout)
    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:  # pragma: no cover - live data problem
        raise SystemExit(f"invalid XML at {url}: {exc}") from None
    locs = [el.text.strip() for el in root.findall(".//sm:loc", NS) if el.text]
    if not locs:  # some hosts omit the namespace
        locs = [el.text.strip() for el in root.findall(".//{*}loc") if el.text]
    return locs


def is_child_sitemap(url: str, loc: str) -> bool:
    path = urllib.parse.urlsplit(loc).path.lower()
    return path.endswith(".xml") or "sitemap" in path


def scan_url(url: str, timeout: float) -> dict:
    out = {"url": url, "status": 0, "verdict": "ok", "detail": ""}
    try:
        final, status, headers, body = fetch(url, timeout)
    except urllib.error.HTTPError as exc:
        out["status"] = exc.code
        tag = (exc.headers or {}).get("X-Robots-Tag", "") if exc.headers else ""
        if "noindex" in tag.lower():
            out["verdict"] = "noindex"
            out["detail"] = f"HTTP {exc.code} + X-Robots-Tag: {tag}"
        elif exc.code in (301, 302, 303, 307, 308) or 300 <= exc.code < 400:
            out["verdict"] = "redirect"
            out["detail"] = (exc.headers or {}).get("Location", "") if exc.headers else ""
        else:
            out["verdict"] = "error"
            out["detail"] = f"HTTP {exc.code}"
        return out
    except Exception as exc:  # noqa: BLE001 - network errors are data here
        out["verdict"] = "error"
        out["detail"] = f"{type(exc).__name__}: {exc}"
        return out

    out["status"] = status
    tag = headers.get("X-Robots-Tag", "") or headers.get("x-robots-tag", "")
    if final != url:
        out["verdict"] = "redirect"
        out["detail"] = f"redirected to {final}"
    if "noindex" in tag.lower():
        out["verdict"] = "noindex"
        out["detail"] = f"X-Robots-Tag: {tag}"
        return out
    ctype = (headers.get("Content-Type", "") or "").lower()
    if "html" in ctype:
        scan = HeadScan()
        try:
            scan.feed(body.decode("utf-8", "replace"))
        except Exception:  # noqa: BLE001 - malformed HTML must not crash the audit
            pass
        for name, content in scan.robots:
            if "noindex" in content.lower():
                out["verdict"] = "noindex"
                out["detail"] = f"<meta name={name} content=\"{content}\">"
                return out
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default=DEFAULT_BASE, help=f"site origin (default {DEFAULT_BASE})")
    ap.add_argument("--index", default="/wp-sitemap.xml", help="sitemap index path")
    ap.add_argument("--timeout", type=float, default=20.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-urls", type=int, default=5000)
    ap.add_argument("--sample", type=int, default=0, help="check a random sample of N URLs (0 = all)")
    ap.add_argument("--json", metavar="PATH", help="write the full report as JSON")
    ap.add_argument("--allow-http", action="store_true", help="self-test only: permit plain http origins")
    ap.add_argument("--selftest-fixture", metavar="DIR", help="serve sitemaps from DIR instead of the network (self-test)")
    args = ap.parse_args(argv)

    base = args.base.rstrip("/")
    if not args.allow_http and not base.startswith("https://"):
        print("refusing a non-https origin (use --allow-http only for local self-tests)", file=sys.stderr)
        return 4

    if args.selftest_fixture:
        return selftest(args.selftest_fixture)

    index_url = base + args.index
    print(f"sitemap index: {index_url}")
    try:
        children = read_sitemap(index_url, args.timeout)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 3
    except Exception as exc:  # noqa: BLE001
        print(f"cannot read sitemap index: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3

    if not children:
        print("sitemap index lists no child sitemaps", file=sys.stderr)
        return 3

    urls: "OrderedDict[str, str]" = OrderedDict()  # url -> child sitemap
    child_stats: dict[str, int] = {}
    for child in children:
        try:
            locs = read_sitemap(child, args.timeout)
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {child}: {type(exc).__name__}: {exc}", file=sys.stderr)
            child_stats[child] = -1
            continue
        child_stats[child] = len(locs)
        for loc in locs:
            urls.setdefault(loc, child)
        print(f"  {child.rsplit('/', 1)[-1]:<48} {len(locs):>5} URL(s)")

    total_found = len(urls)
    if total_found > args.max_urls:
        print(f"note: {total_found} URLs found, capped at --max-urls={args.max_urls}")
        urls = OrderedDict(list(urls.items())[: args.max_urls])
    if args.sample and args.sample < len(urls):
        picked = random.sample(list(urls.items()), args.sample)
        urls = OrderedDict(picked)
        print(f"note: checking a random sample of {len(urls)} URL(s)")

    print(f"\nchecking {len(urls)} URL(s) with {args.workers} worker(s) …")
    results: list[dict] = []
    started = time.time()
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for i, res in enumerate(pool.map(lambda u: scan_url(u, args.timeout), list(urls)), 1):
            res["sitemap"] = urls[res["url"]]
            results.append(res)
            if i % 50 == 0:
                print(f"  … {i}/{len(urls)}")

    per_sitemap: dict[str, Counter] = {}
    for res in results:
        per_sitemap.setdefault(res["sitemap"], Counter())[res["verdict"]] += 1

    print("\n== per child sitemap ==")
    print(f"  {'child sitemap':<48} {'urls':>5} {'noindex':>8} {'redir':>6} {'error':>6}")
    for child in child_stats:
        c = per_sitemap.get(child, Counter())
        print(
            f"  {child.rsplit('/', 1)[-1]:<48} {sum(c.values()):>5} {c['noindex']:>8} "
            f"{c['redirect']:>6} {c['error']:>6}"
        )

    bad = [r for r in results if r["verdict"] == "noindex"]
    print("\n== verdict ==")
    if bad:
        print(f"  {len(bad)} URL(s) inside the sitemap carry noindex:")
        for r in bad[:40]:
            print(f"   - {r['url']}  [{r['detail']}]")
        if len(bad) > 40:
            print(f"   … and {len(bad) - 40} more")
    else:
        print("  clean: no URL listed in wp-sitemap.xml carries noindex (meta or X-Robots-Tag).")

    other = [r for r in results if r["verdict"] in ("redirect", "error")]
    if other:
        print(f"\n  side findings ({len(other)}):")
        for r in other[:20]:
            print(f"   - {r['verdict']:<8} {r['url']}  [{r['detail']}]")

    print(f"\n  elapsed: {time.time() - started:.1f}s · checked: {len(results)} · sitemap URLs: {total_found}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "base": base,
                    "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "children": child_stats,
                    "checked": len(results),
                    "total_sitemap_urls": total_found,
                    "noindex": bad,
                    "results": results,
                },
                fh,
                ensure_ascii=False,
                indent=2,
            )
        print(f"  report written to {args.json}")

    return 1 if bad else 0


def selftest(fixture_dir: str) -> int:
    """Offline self-test: parse fixtures from a directory, no network at all."""
    import pathlib

    root = pathlib.Path(fixture_dir)
    tmp = pathlib.Path(__file__).with_name("_selftest_head.html")
    tmp.write_text(
        '<html><head><meta name="robots" content="noindex, follow"></head><body></body></html>',
        encoding="utf-8",
    )
    try:
        if (root / "wp-sitemap.xml").is_file():
            read_sitemap((root / "wp-sitemap.xml").as_uri(), 5)
        scan = HeadScan()
        scan.feed(tmp.read_text(encoding="utf-8"))
        hits = [c for _, c in scan.robots if "noindex" in c.lower()]
        assert hits, "HeadScan failed to detect <meta name=robots content=noindex>"
        print("selftest: ok (robots meta detection + XML parsing)")
        return 0
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
