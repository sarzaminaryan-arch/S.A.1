#!/usr/bin/env python3
"""Respectful live crawler for sarzaminaryan.ir — Phase-1 collector (no analysis).

Why this exists: the agent sandbox has no outbound access to the site
(TLS connect to sarzaminaryan.ir fails), so the live batch must be produced on a
machine that can reach the site (owner's PC / server / GitHub Action).

It ONLY collects and classifies. No scoring, no SEO judgement, no fixes.

Politeness / limits
  * reads robots.txt and obeys it (urllib.robotparser)
  * one request at a time, configurable delay (default 1.5s)
  * default cap 300 pages per run (use --max-pages 0 for no cap)
  * identifies itself with a contactable User-Agent
  * never submits forms, never logs in, never requests wp-admin

Outputs (all tagged data_epoch=live)
  <out>/live_robots.txt              raw robots.txt snapshot
  <out>/live_sitemaps.csv            one row per URL found in any sitemap
  <out>/live_inventory.csv           one row per fetched page (schema below)
  <out>/site_tree.json               parent/children tree + per-node metadata
  <out>/crawl_meta.json              run parameters, timings, counts, errors

Inventory columns
  url, http_status, final_url, redirected, content_type, page_type, depth, parent_url,
  discovered_via, title, meta_description, meta_description_len, lang, dir,
  h1_count, h2_count, h3_count, h4_count, h5_count, h6_count, h1_texts,
  canonical, canonical_self, robots_meta, schema_types, word_count,
  internal_links, external_links, images_total, images_without_alt,
  data_epoch, source_system, collected_at, data_date, notes

Usage
  pip install --upgrade requests beautifulsoup4 lxml
  python3 tools/site-audit/crawl_site.py --out data/site-audit/live
  python3 tools/site-audit/crawl_site.py --max-pages 30 --delay 2      # smoke test first
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import deque
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_BASE = "https://sarzaminaryan.ir"
USER_AGENT = "SarzaminAryan-SiteAudit/1.0 (+contact: owner of sarzaminaryan.ir; phase-1 inventory only)"

PAGE_TYPE_RULES = [
    (re.compile(r"^/city/[^/]+/?$"), "city"),
    (re.compile(r"^/province/[^/]+/?$"), "province"),
    (re.compile(r"^/attraction/[^/]+/?$"), "attraction"),
    (re.compile(r"^/travel-guide/[^/]+/?$"), "guide"),
    (re.compile(r"^/rankings/"), "rankings"),
    (re.compile(r"^/sports/"), "sports"),
    (re.compile(r"^/iran-map/?$"), "app"),
    (re.compile(r"^/dashboard/?$"), "app"),
    (re.compile(r"^/tarin-ha/?$"), "app"),
    (re.compile(r"^/wp-sitemap"), "sitemap"),
]


class MetaParser(HTMLParser):
    """Collects only the structural facts Phase 1 is allowed to record."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta_description = ""
        self.lang = ""
        self.dir = ""
        self.canonical = ""
        self.robots_meta = ""
        self.headings: dict[int, list[str]] = {i: [] for i in range(1, 7)}
        self.links: list[str] = []
        self.images = 0
        self.images_without_alt = 0
        self.jsonld: list[str] = []
        self._stack: list[str] = []
        self._capture: str | None = None
        self._buf: list[str] = []
        self._in_script_jsonld = False

    # -- tags ---------------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._start_capture(int(tag[1]))
        elif tag == "title":
            self._start_capture("title")
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            content = a.get("content") or ""
            if name in ("description", "og:description") and not self.meta_description:
                self.meta_description = content.strip()
            elif name == "robots":
                self.robots_meta = content.strip()
        elif tag == "html":
            self.lang = (a.get("lang") or "").strip()
            self.dir = (a.get("dir") or "").strip()
        elif tag == "link":
            if (a.get("rel") or "").lower() == "canonical":
                self.canonical = (a.get("href") or "").strip()
        elif tag == "a":
            href = (a.get("href") or "").strip()
            if href:
                self.links.append(href)
        elif tag == "img":
            self.images += 1
            if not (a.get("alt") or "").strip():
                self.images_without_alt += 1
        elif tag == "script":
            if (a.get("type") or "").lower() == "application/ld+json":
                self._in_script_jsonld = True
                self._buf = []
        self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._end_capture(int(tag[1]))
        elif tag == "title":
            self._end_capture("title")
        elif tag == "script" and self._in_script_jsonld:
            self.jsonld.append("".join(self._buf))
            self._in_script_jsonld = False
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self._capture is not None:
            self._buf.append(data)
        elif self._in_script_jsonld:
            self._buf.append(data)

    # -- capture helpers ----------------------------------------------------
    def _start_capture(self, key):
        self._capture = key
        self._buf = []

    def _end_capture(self, key):
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if key == "title":
            self.title = text
        else:
            self.headings[key].append(text)
        self._capture = None
        self._buf = []


def fetch(url: str, timeout: int = 30) -> tuple[int, str, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "fa,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            ctype = resp.headers.get("Content-Type", "")
            charset = "utf-8"
            m = re.search(r"charset=([\w-]+)", ctype, re.I)
            if m:
                charset = m.group(1)
            return resp.status, resp.geturl(), ctype, raw.decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception:  # noqa: BLE001 - collector must never crash on a page
            pass
        return exc.code, url, exc.headers.get("Content-Type", "") if exc.headers else "", body
    except Exception as exc:  # noqa: BLE001
        return 0, url, "", f"__ERROR__ {type(exc).__name__}: {exc}"


def page_type(path: str) -> str:
    for rx, name in PAGE_TYPE_RULES:
        if rx.search(path):
            return name
    if path in ("/", ""):
        return "home"
    if path.endswith(".xml") or path.endswith(".txt"):
        return "feed"
    if re.match(r"^/city/?$", path):
        return "archive"
    if re.match(r"^/(province|attraction|travel-guide)/?$", path):
        return "archive"
    return "page"


def norm(base: str, href: str) -> str | None:
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
        return None
    absolute = urllib.parse.urljoin(base, href)
    parts = urllib.parse.urlsplit(absolute)
    if parts.scheme not in ("http", "https"):
        return None
    path = re.sub(r"/{2,}", "/", parts.path)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, parts.query, ""))


def sitemap_urls(base: str, out_dir: Path, delay: float, log) -> list[tuple[str, str]]:
    """Returns [(url, sitemap_url)] from /wp-sitemap.xml and /sitemap_index.xml."""
    found: list[tuple[str, str]] = []
    queue = [f"{base}/wp-sitemap.xml", f"{base}/sitemap_index.xml", f"{base}/sitemap.xml"]
    seen_sitemaps: set[str] = set()
    while queue:
        sm = queue.pop(0)
        if sm in seen_sitemaps:
            continue
        seen_sitemaps.add(sm)
        status, final, ctype, body = fetch(sm)
        log(f"sitemap {status} {sm}")
        if status != 200 or "<" not in body:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body)
        is_index = "<sitemapindex" in body
        for loc in locs:
            loc = loc.replace("&amp;", "&").strip()
            if is_index:
                if loc not in seen_sitemaps:
                    queue.append(loc)
            else:
                found.append((loc, sm))
        time.sleep(delay)
    return found


def crawl(args) -> int:
    base = args.base.rstrip("/")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def log(msg: str) -> None:
        print(msg, flush=True)

    # robots.txt -----------------------------------------------------------
    rp = urllib.robotparser.RobotFileParser()
    status, _final, _ctype, robots_body = fetch(f"{base}/robots.txt")
    (out_dir / "live_robots.txt").write_text(robots_body, encoding="utf-8")
    rp.parse(robots_body.splitlines())
    log(f"robots.txt {status} ({len(robots_body)} bytes)")

    # sitemaps -------------------------------------------------------------
    sm_rows = sitemap_urls(base, out_dir, args.delay, log)
    with (out_dir / "live_sitemaps.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["url", "sitemap", "data_epoch", "source_system", "collected_at", "data_date"])
        for url, sm in sm_rows:
            w.writerow([url, sm, "live", "sitemap.xml", collected_at, data_date])
    log(f"sitemap urls: {len(sm_rows)}")

    def write_outputs(complete: bool, queue_len: int = 0) -> None:
        fieldnames: list[str] = []
        for r in rows:
            for k in r:
                if k not in fieldnames:
                    fieldnames.append(k)
        with (out_dir / "live_inventory.csv").open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames, restval="")
            w.writeheader()
            w.writerows(rows)
        tree = {"generated_at": collected_at, "base": base, "data_epoch": "live",
                "source_system": "live crawl (crawl_site.py)", "roots": [start], "nodes": nodes}
        (out_dir / "site_tree.json").write_text(json.dumps(tree, ensure_ascii=False, indent=1), encoding="utf-8")
        meta = {
            "generated_at": collected_at, "base": base, "max_pages": args.max_pages, "delay": args.delay,
            "no_follow": bool(getattr(args, "no_follow", False)),
            "complete": complete, "queue_remaining": queue_len,
            "pages_fetched": len(rows), "sitemap_urls": len(sm_rows), "errors": errors[:200],
            "error_count": len(errors), "robots_status": status,
            "data_epoch": "live", "source_system": "live crawl (crawl_site.py)",
        }
        (out_dir / "crawl_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    # crawl queue ----------------------------------------------------------
    start = f"{base}/"
    queue: deque[tuple[str, int, str | None, str]] = deque([(start, 0, None, "seed")])
    for url, _sm in sm_rows:
        queue.append((url, 1, None, "sitemap"))
    seen: set[str] = set()
    rows: list[dict] = []
    errors: list[str] = []
    nodes: dict[str, dict] = {}
    limit = args.max_pages if args.max_pages > 0 else 10 ** 9

    while queue and len(rows) < limit:
        url, depth, parent, discovered = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        if not rp.can_fetch(USER_AGENT, url):
            rows.append({"url": url, "http_status": "blocked_by_robots", "data_epoch": "live",
                         "source_system": "live crawl", "collected_at": collected_at,
                         "data_date": data_date, "depth": depth, "parent_url": parent or "",
                         "discovered_via": discovered})
            continue

        status, final, ctype, body = fetch(url, timeout=args.timeout)
        path = urllib.parse.urlsplit(url).path
        row = {
            "url": url,
            "http_status": status,
            "final_url": final,
            "redirected": "yes" if final and final != url else "no",
            "content_type": ctype.split(";")[0],
            "page_type": page_type(path),
            "depth": depth,
            "parent_url": parent or "",
            "discovered_via": discovered,
            "data_epoch": "live",
            "source_system": "live crawl (crawl_site.py)",
            "collected_at": collected_at,
            "data_date": data_date,
            "notes": "",
        }
        if status == 200 and "html" in (ctype or "").lower():
            p = MetaParser()
            try:
                p.feed(body)
            except Exception as exc:  # noqa: BLE001
                row["notes"] = f"parser_error:{type(exc).__name__}"
            text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
            text = re.sub(r"<[^>]+>", " ", text)
            words = [w for w in re.split(r"\s+", text) if len(w) > 1]
            internal = external = 0
            children: list[str] = []
            for href in p.links:
                target = norm(base, href)
                if not target:
                    continue
                if urllib.parse.urlsplit(target).netloc == urllib.parse.urlsplit(base).netloc:
                    internal += 1
                    if target.startswith(base) and target not in seen and target not in children:
                        children.append(target)
                        if not args.no_follow:
                            queue.append((target, depth + 1, url, "internal_link"))
                else:
                    external += 1
            schema_types: list[str] = []
            for blob in p.jsonld:
                try:
                    data = json.loads(blob)
                except Exception:  # noqa: BLE001
                    continue
                stack = [data]
                while stack:
                    obj = stack.pop()
                    if isinstance(obj, dict):
                        if "@type" in obj:
                            t = obj["@type"]
                            schema_types.extend(t if isinstance(t, list) else [t])
                        stack.extend(v for v in obj.values() if isinstance(v, (dict, list)))
                    elif isinstance(obj, list):
                        stack.extend(obj)
            row.update({
                "title": p.title,
                "meta_description": p.meta_description,
                "meta_description_len": len(p.meta_description),
                "lang": p.lang,
                "dir": p.dir,
                "h1_count": len(p.headings[1]),
                "h2_count": len(p.headings[2]),
                "h3_count": len(p.headings[3]),
                "h4_count": len(p.headings[4]),
                "h5_count": len(p.headings[5]),
                "h6_count": len(p.headings[6]),
                "h1_texts": " | ".join(p.headings[1]),
                "canonical": p.canonical,
                "canonical_self": "yes" if p.canonical and norm(base, p.canonical) == url else "no",
                "robots_meta": p.robots_meta,
                "schema_types": "|".join(sorted(set(schema_types))),
                "word_count": len(words),
                "internal_links": internal,
                "external_links": external,
                "images_total": p.images,
                "images_without_alt": p.images_without_alt,
            })
            nodes[url] = {"type": row["page_type"], "status": status, "depth": depth,
                          "children": children, "parent": parent, "source": discovered}
        elif status == 0:
            errors.append(f"{url} :: {body[:200]}")
        rows.append(row)
        if len(rows) % 25 == 0:
            log(f"fetched {len(rows)} pages (queue {len(queue)})")
        if args.flush_every and len(rows) % args.flush_every == 0:
            write_outputs(False, len(queue))
            log(f"flushed partial outputs at {len(rows)} rows (queue {len(queue)})")
        time.sleep(args.delay)

    write_outputs(True, len(queue))
    log(f"done: {len(rows)} rows, {len(errors)} errors -> {out_dir}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase-1 respectful crawler (collect only)")
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--out", default="data/site-audit/live")
    ap.add_argument("--max-pages", type=int, default=300)
    ap.add_argument("--delay", type=float, default=1.5)
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--no-follow", action="store_true",
                    help="fetch only seed + sitemap URLs; record internal links but do not enqueue them")
    ap.add_argument("--flush-every", type=int, default=100,
                    help="flush partial outputs every N rows (0 = only at end)")
    return crawl(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
