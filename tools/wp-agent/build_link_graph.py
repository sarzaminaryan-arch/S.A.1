#!/usr/bin/env python3
"""ابزار آفلاین گراف پیوندهای داخلی و بیرونی سایت (Offline Site Link-Graph Builder).

هدف:
  بدون هیچ درخواستی به سایت زنده، کل گراف پیوندهای درونی و ساختاری سرزمین آریان را از روی:
    ۱. رجیستری مقالات زنده (`google_drive/live-articles-*.json` یا `docs/live-site/registry/live-articles.json`)
    ۲. خروجی‌های بازنویسی‌شدهٔ موج‌ها (`tools/wp-agent/outbox/20261117-replace-<slug>/`)
    ۳. گزارش‌های انتشار (`tools/wp-agent/results/20261203-w*-publish.json`)
    ۴. رجیستری قالب (`wp-content/themes/sarzaminaryan-child/data/{provinces,counties,redirects}.php`)
    ۵. جدول ۴۹ موج (`tools/wp-agent/data/county-waves.json`)
  می‌سازد و گزارش‌های دقیق تشخیصی را در `docs/live-site/site-link-graph.{json,md}` تولید می‌کند.

ویژگی‌ها:
  * تفکیک پیوندهای درون‌متنی (`body_*`) از پیوندهای ساختاری قالب (`template_*`: استان، همسایه‌ها،
    شهرهای هم‌استان، پیوندهای جاذبه←شهر/استان، و ریل ۱۰ مطلب «جدیدترین‌ها» صفحهٔ اصلی).
  * شناسایی پیوندهای شکسته (۴۰۴ بالقوه)، هدف‌های ریدایرکت ۳۰۱، تکرار مقصد در یک مقاله،
    همسایه‌های نامعتبر در `sa_cty_neighbors`، صفحات یتیم (`orphan`)، بن‌بست (`dead-end`)،
    و شهرستان‌های موج که هنوز به استان یا جاذبه‌های زندهٔ خود پیوند نداده‌اند.
  * محاسبهٔ شاخص‌های گراف: `in_degree` / `out_degree` (متنی و کل)، عمق کلیک (BFS) و PageRank.
  * قابلیت `--wave w07` برای آدیت پیش از انتشارِ یک موج تازه پیش از ادغام PR.
"""
from __future__ import annotations

import argparse
import html
import json
import re
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
SITE_HOST = "sarzaminaryan.ir"
WAVES_FILE = ROOT / "tools/wp-agent/data/county-waves.json"
REGISTRY_FALLBACK = ROOT / "docs/live-site/registry/live-articles.json"
OUTBOX_ROOT = ROOT / "tools/wp-agent/outbox"
RESULTS_DIR = ROOT / "tools/wp-agent/results"
PROVINCES_PHP = ROOT / "wp-content/themes/sarzaminaryan-child/data/provinces.php"
COUNTIES_PHP = ROOT / "wp-content/themes/sarzaminaryan-child/data/counties.php"
REDIRECTS_PHP = ROOT / "wp-content/themes/sarzaminaryan-child/data/redirects.php"
DEFAULT_OUT_JSON = ROOT / "docs/live-site/site-link-graph.json"
DEFAULT_OUT_MD = ROOT / "docs/live-site/site-link-graph.md"

RECENT_POST_TYPES = {"attraction", "city", "province", "post", "guide", "travel_guide", "local_food", "souvenir"}


class _AnchorParser(HTMLParser):
    """استخراج پیوندهای `<a>` همراه با متن انکر از بدنهٔ HTML مقاله."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            href = dict(attrs).get("href")
            if href is not None:
                self._href = href.strip()
                self._buf = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href is not None:
            anchor = " ".join("".join(self._buf).split())
            self.links.append((self._href, anchor))
            self._href = None
            self._buf = []


def extract_anchors(raw_html: str) -> list[tuple[str, str]]:
    parser = _AnchorParser()
    parser.feed(raw_html or "")
    parser.close()
    return parser.links


def normalize_internal_path(href: str) -> tuple[bool, str, str]:
    """Return `(is_internal, path_or_url, domain)`."""
    href = (href or "").strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return False, "", ""
    if href.startswith("/"):
        parsed = urlparse(href)
        path = unquote(parsed.path or "/")
        if not path.startswith("/"):
            path = "/" + path
        if path != "/" and not path.endswith("/") and "." not in Path(path).name:
            path += "/"
        return True, path, SITE_HOST
    parsed = urlparse(href)
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if host in (SITE_HOST, "sarzamin-aryan.ir", "sarzaminarayan.ir"):
        path = unquote(parsed.path or "/")
        if not path.startswith("/"):
            path = "/" + path
        if path != "/" and not path.endswith("/") and "." not in Path(path).name:
            path += "/"
        return True, path, host
    if parsed.scheme in ("http", "https") and host:
        return False, href, host
    return False, href, ""


def classify_path(path: str) -> str:
    if path == "/":
        return "home"
    parts = [p for p in path.strip("/").split("/") if p]
    if not parts:
        return "home"
    head = parts[0]
    if head in ("city", "province", "attraction", "travel-guide", "guide", "category", "region"):
        return head
    return "other"


def parse_php_provinces(path: Path = PROVINCES_PHP) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    pat = re.compile(
        r"array\(\s*'slug'\s*=>\s*'([^']+)'\s*,\s*'name'\s*=>\s*'([^']+)'\s*,\s*'en'\s*=>\s*'([^']+)'\s*,\s*'center'\s*=>\s*'([^']+)'",
        re.MULTILINE,
    )
    return [
        {"slug": m.group(1), "name": m.group(2), "en": m.group(3), "center": m.group(4)}
        for m in pat.finditer(text)
    ]


def parse_php_counties(path: Path = COUNTIES_PHP) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    pat = re.compile(
        r"array\(\s*'slug'\s*=>\s*'([^']+)'\s*,\s*'name'\s*=>\s*'([^']+)'\s*,\s*'province'\s*=>\s*'([^']+)'\s*,\s*'status'\s*=>\s*'([^']+)'\s*\)"
    )
    return [
        {"slug": m.group(1), "name": m.group(2), "province": m.group(3), "status": m.group(4)}
        for m in pat.finditer(text)
    ]


def parse_php_redirects(path: Path = REDIRECTS_PHP) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    pat = re.compile(r"'(/[^']+)'\s*=>\s*'(/[^']+)'")
    return {m.group(1): m.group(2) for m in pat.finditer(text)}


def parse_neighbor_slugs(raw_neighbors: str | None) -> list[str]:
    """استخراج اسلاگ همسایه‌ها از `sa_cty_neighbors` (هر سطر به شکل `slug - جهت`)."""
    out: list[str] = []
    if not raw_neighbors:
        return out
    for line in str(raw_neighbors).splitlines():
        line = line.strip()
        if not line:
            continue
        first = re.split(r"\s+[-–—]\s+", line, maxsplit=1)[0].strip()
        if re.fullmatch(r"[a-z0-9-]+", first):
            out.append(first)
    return out


def find_latest_live_corpus(explicit: Path | None = None) -> tuple[Path, str]:
    if explicit is not None:
        return explicit, "explicit"
    gd_files = sorted((ROOT / "google_drive").glob("live-articles-*.json"))
    if gd_files:
        return gd_files[-1], "google_drive"
    return REGISTRY_FALLBACK, "registry"


def load_published_wave_records(results_dir: Path = RESULTS_DIR) -> dict[str, dict]:
    """Map county slug -> latest publish metadata (`wp_id`, `wave_id`, `modified_gmt`, `url`)."""
    published: dict[str, dict] = {}
    for p in sorted(results_dir.glob("20261203-w*-publish.json")):
        m = re.search(r"-(w\d+)-publish\.json$", p.name)
        wave_id = m.group(1) if m else ""
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not data.get("ok"):
            continue
        for step in data.get("steps", []):
            if step.get("cmd") not in ("update", "replace-post", "create"):
                continue
            slug = step.get("slug")
            res = step.get("result") or {}
            if slug:
                published[slug] = {
                    "slug": slug,
                    "wave_id": wave_id,
                    "wp_id": res.get("id"),
                    "modified_gmt": res.get("modified_gmt", ""),
                    "url": res.get("url", f"https://{SITE_HOST}/city/{slug}/"),
                    "result_file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                }
    return published


def load_outbox_bundle(slug: str, wp_id: int | None = None, outbox_root: Path = OUTBOX_ROOT) -> tuple[str, dict, Path] | None:
    d = outbox_root / f"20261117-replace-{slug}"
    if not d.is_dir():
        return None
    html_candidates = sorted(d.glob(f"{slug}-*.html"))
    if not html_candidates:
        html_candidates = sorted(d.glob("*.html"))
    if not html_candidates:
        return None
    chosen_html = html_candidates[-1]
    if wp_id is not None:
        exact = d / f"{slug}-{wp_id}.html"
        if exact.exists():
            chosen_html = exact
    meta_path = chosen_html.with_suffix(".meta.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    return chosen_html.read_text(encoding="utf-8"), meta, chosen_html


def parse_modified_ts(raw: str | None) -> float:
    if not raw:
        return 0.0
    s = str(raw).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            dt = datetime.strptime(s[:19], fmt[: len(s[:19])] if "T" in fmt else fmt).replace(tzinfo=timezone.utc)
            return dt.timestamp()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0


def compute_pagerank(nodes: list[str], out_edges: dict[str, list[str]], damping: float = 0.85, iters: int = 35) -> dict[str, float]:
    n = len(nodes)
    if n == 0:
        return {}
    rank = {u: 1.0 / n for u in nodes}
    unique_out = {u: list(dict.fromkeys(out_edges.get(u, []))) for u in nodes}
    for _ in range(iters):
        dangling_sum = sum(rank[u] for u in nodes if not unique_out[u])
        base = (1.0 - damping) / n + damping * dangling_sum / n
        nxt = {u: base for u in nodes}
        for u in nodes:
            targets = unique_out[u]
            if not targets:
                continue
            share = damping * rank[u] / len(targets)
            for v in targets:
                if v in nxt:
                    nxt[v] += share
        rank = nxt
    return rank


def compute_bfs_depth(roots: list[str], out_edges: dict[str, list[str]]) -> dict[str, int]:
    dist: dict[str, int] = {}
    q: deque[str] = deque()
    for r in roots:
        if r not in dist:
            dist[r] = 0
            q.append(r)
    while q:
        u = q.popleft()
        d = dist[u]
        for v in out_edges.get(u, []):
            if v not in dist:
                dist[v] = d + 1
                q.append(v)
    return dist


def build_graph(
    corpus_path: Path | None = None,
    outbox_mode: str = "published",
    preview_waves: list[str] | None = None,
    preview_slugs: list[str] | None = None,
    outbox_root: Path = OUTBOX_ROOT,
    results_dir: Path = RESULTS_DIR,
    waves_file: Path = WAVES_FILE,
) -> dict:
    corpus_file, corpus_kind = find_latest_live_corpus(corpus_path)
    corpus_raw = json.loads(corpus_file.read_text(encoding="utf-8"))
    records = corpus_raw.get("records", [])

    waves_data = json.loads(waves_file.read_text(encoding="utf-8"))
    wave_by_slug: dict[str, dict] = {}
    wave_slugs_by_id: dict[str, list[str]] = {}
    for w in waves_data.get("waves", []):
        wid = w["id"]
        wave_slugs_by_id[wid] = []
        for c in w.get("counties", []):
            wave_slugs_by_id[wid].append(c["slug"])
            info = {
                "wave_id": wid,
                "rank": c.get("rank"),
                "registry_slug": c.get("registry_slug"),
                "province": c.get("province_slug"),
            }
            wave_by_slug[c["slug"]] = info
            if c.get("registry_slug"):
                wave_by_slug.setdefault(c["registry_slug"], info)

    provinces_php = parse_php_provinces()
    counties_php = parse_php_counties()
    redirects_php = parse_php_redirects()
    published_wave_map = load_published_wave_records(results_dir)
    published_wave_by_stripped = {re.sub(r"-(city|county)$", "", k): v for k, v in published_wave_map.items()}

    overlay_slugs: set[str] = set()
    if outbox_mode == "published":
        for s in published_wave_map.keys():
            overlay_slugs.add(s)
            overlay_slugs.add(re.sub(r"-(city|county)$", "", s))
    elif outbox_mode == "all":
        for d in outbox_root.glob("20261117-replace-*"):
            if d.is_dir():
                overlay_slugs.add(d.name.removeprefix("20261117-replace-"))
    for wid in preview_waves or []:
        for s in wave_slugs_by_id.get(wid, []):
            overlay_slugs.add(s)
            reg_s = wave_by_slug.get(s, {}).get("registry_slug")
            if reg_s:
                overlay_slugs.add(reg_s)
    for s in preview_slugs or []:
        overlay_slugs.add(s)

    nodes: dict[str, dict] = {
        "/": {
            "path": "/",
            "wp_id": 0,
            "post_type": "home",
            "slug": "home",
            "title": "سرزمین آریان",
            "status": "publish",
            "source": "virtual",
            "modified_gmt": "",
        }
    }
    for arch_path, arch_title in [
        ("/city/", "شهرستان‌های ایران"),
        ("/province/", "استان‌های ایران"),
        ("/attraction/", "دیدنی‌های ایران"),
        ("/travel-guide/", "آموزش سفر"),
        ("/guide/", "راهنمای سفر"),
        ("/tarin-ha/", "ترین‌های سرزمین آریان"),
    ]:
        nodes[arch_path] = {
            "path": arch_path,
            "wp_id": 0,
            "post_type": "archive",
            "slug": arch_path.strip("/"),
            "title": arch_title,
            "status": "publish",
            "source": "virtual",
            "modified_gmt": "",
            "body_links_raw": [],
            "precomputed_internal_links": [],
        }

    city_slug_to_path: dict[str, str] = {}
    prov_slug_to_path: dict[str, str] = {}
    wp_id_to_path: dict[int, str] = {}
    attractions_by_city_slug: dict[str, list[str]] = defaultdict(list)

    for rec in records:
        if rec.get("status") != "publish":
            continue
        is_int, path, _ = normalize_internal_path(rec.get("permalink") or f"/{rec.get('post_type')}/{rec.get('slug')}/")
        if not is_int or not path:
            continue
        ptype = rec.get("post_type", "")
        slug = rec.get("slug", "")
        wp_id = int(rec.get("wp_id") or 0)
        relations = rec.get("relations") or {}
        meta = rec.get("meta") or {}

        node = {
            "path": path,
            "wp_id": wp_id,
            "post_type": ptype,
            "slug": slug,
            "title": rec.get("title", ""),
            "status": rec.get("status", ""),
            "source": corpus_kind,
            "modified_gmt": rec.get("date_modified", ""),
            "word_count": rec.get("word_count", 0),
            "relations": relations,
            "body_links_raw": None,
            "precomputed_internal_links": rec.get("internal_links") or [],
            "external_link_count_corpus": rec.get("external_link_count", 0),
            "neighbors_raw": meta.get("sa_cty_neighbors", ""),
            "sources_raw": meta.get("sa_sources", ""),
            "province_id_meta": meta.get("sa_province_id"),
            "city_id_meta": meta.get("sa_city_id"),
            "has_outbox_overlay": False,
            "wave_id": wave_by_slug.get(slug, {}).get("wave_id"),
            "wave_rank": wave_by_slug.get(slug, {}).get("rank"),
            "wave_published": slug in published_wave_map,
        }
        if isinstance(rec.get("content"), str) and rec.get("content"):
            node["body_links_raw"] = extract_anchors(rec["content"])

        if ptype == "city":
            stripped_slug = re.sub(r"-(city|county)$", "", slug)
            pub = published_wave_map.get(slug) or published_wave_map.get(stripped_slug) or published_wave_by_stripped.get(stripped_slug)
            if pub and pub.get("modified_gmt"):
                node["modified_gmt"] = pub["modified_gmt"]
            node["wave_published"] = bool(pub)

        if ptype == "city" and slug in overlay_slugs:
            pub_slug = pub.get("slug") if pub else None
            bundle = None
            for cand_slug in [pub_slug, slug, re.sub(r"-(city|county)$", "", slug)]:
                if cand_slug:
                    bundle = load_outbox_bundle(cand_slug, wp_id or None, outbox_root)
                    if bundle is not None:
                        break
            if bundle is not None:
                b_html, b_meta, b_path = bundle
                node["body_links_raw"] = extract_anchors(b_html)
                node["neighbors_raw"] = b_meta.get("sa_cty_neighbors", "")
                node["sources_raw"] = b_meta.get("sa_sources", "")
                node["province_id_meta"] = b_meta.get("sa_province_id")
                node["has_outbox_overlay"] = True
                node["outbox_file"] = str(b_path.relative_to(ROOT)) if b_path.is_relative_to(ROOT) else str(b_path)
                node["word_count"] = len(re.sub(r"<[^>]+>", " ", b_html).split())

        nodes[path] = node
        if wp_id:
            wp_id_to_path[wp_id] = path
        if ptype == "city":
            city_slug_to_path[slug] = path
        elif ptype == "province":
            prov_slug_to_path[slug] = path
        elif ptype == "attraction":
            cslug = relations.get("city")
            if cslug:
                attractions_by_city_slug[cslug].append(path)

    # Map counties.php registry slugs (e.g. tehran-city -> /city/tehran/)
    for c in counties_php:
        rslug = c["slug"]
        if rslug in city_slug_to_path:
            continue
        stripped = re.sub(r"-(city|county)$", "", rslug)
        if stripped in city_slug_to_path:
            city_slug_to_path[rslug] = city_slug_to_path[stripped]

    # Collect body links + template structural links
    body_out: dict[str, list[str]] = defaultdict(list)
    body_in: dict[str, list[str]] = defaultdict(list)
    struct_out: dict[str, list[str]] = defaultdict(list)
    struct_in: dict[str, list[str]] = defaultdict(list)
    external_domains: Counter[str] = Counter()
    node_external_count: Counter[str] = Counter()

    issues: dict[str, list[dict]] = {
        "broken_body_internal_links": [],
        "redirected_body_internal_links": [],
        "duplicate_body_destinations": [],
        "broken_neighbor_slugs": [],
        "wave_missing_province_body_link": [],
        "wave_missing_attraction_body_link": [],
    }

    node_body_targets: dict[str, dict] = {}

    for path, node in nodes.items():
        if path == "/":
            continue
        raw_links = node["body_links_raw"]
        seen_dests: Counter[str] = Counter()
        int_targets: list[str] = []
        ext_targets: list[str] = []

        if raw_links is not None:
            for href, anchor in raw_links:
                is_int, target, domain = normalize_internal_path(href)
                if not target:
                    continue
                if is_int:
                    int_targets.append(target)
                    seen_dests[target] += 1
                    if target in nodes:
                        body_out[path].append(target)
                        body_in[target].append(path)
                    elif target in redirects_php:
                        issues["redirected_body_internal_links"].append(
                            {
                                "source": path,
                                "target": target,
                                "redirect_to": redirects_php[target],
                                "anchor": anchor,
                                "wave_id": node.get("wave_id"),
                            }
                        )
                    else:
                        issues["broken_body_internal_links"].append(
                            {
                                "source": path,
                                "target": target,
                                "anchor": anchor,
                                "post_type": node["post_type"],
                                "wave_id": node.get("wave_id"),
                            }
                        )
                else:
                    ext_targets.append(target)
                    external_domains[domain] += 1
                    node_external_count[path] += 1
        else:
            # Fallback to registry precomputed internal_links when raw HTML is absent
            for target in node["precomputed_internal_links"]:
                is_int, norm_t, _ = normalize_internal_path(target)
                if not is_int:
                    continue
                int_targets.append(norm_t)
                seen_dests[norm_t] += 1
                if norm_t in nodes:
                    body_out[path].append(norm_t)
                    body_in[norm_t].append(path)
                elif norm_t in redirects_php:
                    issues["redirected_body_internal_links"].append(
                        {"source": path, "target": norm_t, "redirect_to": redirects_php[norm_t], "anchor": "", "wave_id": node.get("wave_id")}
                    )
                else:
                    issues["broken_body_internal_links"].append(
                        {"source": path, "target": norm_t, "anchor": "", "post_type": node["post_type"], "wave_id": node.get("wave_id")}
                    )
            node_external_count[path] = int(node.get("external_link_count_corpus") or 0)

        for dest, cnt in seen_dests.items():
            if cnt > 1 and node.get("has_outbox_overlay"):
                issues["duplicate_body_destinations"].append(
                    {"source": path, "target": dest, "count": cnt, "wave_id": node.get("wave_id")}
                )

        node_body_targets[path] = {
            "internal_targets": sorted(set(int_targets)),
            "external_count": node_external_count[path],
        }

        # Also count external citations stored in sa_sources meta (e.g. county template sources)
        sources_raw = node.get("sources_raw")
        if sources_raw:
            seen_source_urls: set[str] = set()
            items = sources_raw if isinstance(sources_raw, list) else str(sources_raw).splitlines()
            for item in items:
                text_item = item.get("url", "") if isinstance(item, dict) else str(item)
                for m_url in re.findall(r"https?://[^\s|\]>\"']+", text_item):
                    if m_url not in seen_source_urls:
                        seen_source_urls.add(m_url)
                        dom = urlparse(m_url).netloc.lower().removeprefix("www.")
                        if dom and dom != SITE_HOST:
                            external_domains[dom] += 1
                            if raw_links is not None and not ext_targets:
                                node_external_count[path] += 1
            node_body_targets[path]["external_count"] = node_external_count[path]

        # Check wave county requirements: link to own province + every published attraction of this county
        if node["post_type"] == "city" and node.get("has_outbox_overlay"):
            prov_slug = (node.get("relations") or {}).get("province") or wave_by_slug.get(node["slug"], {}).get("province")
            if prov_slug and prov_slug in prov_slug_to_path:
                expected_prov_path = prov_slug_to_path[prov_slug]
                if expected_prov_path not in seen_dests:
                    issues["wave_missing_province_body_link"].append(
                        {"source": path, "expected_province": expected_prov_path, "wave_id": node.get("wave_id")}
                    )
            for attr_path in attractions_by_city_slug.get(node["slug"], []):
                if attr_path not in seen_dests:
                    issues["wave_missing_attraction_body_link"].append(
                        {"source": path, "expected_attraction": attr_path, "wave_id": node.get("wave_id")}
                    )

    # Structural template edges (theme templates: header provinces, province->cities, city->province/neighbors, attraction->city/province, home->recent10)
    def add_struct(src: str, dst: str) -> None:
        if src in nodes and dst in nodes and src != dst:
            struct_out[src].append(dst)
            struct_in[dst].append(src)

    for p in provinces_php:
        ppath = prov_slug_to_path.get(p["slug"])
        if ppath:
            add_struct("/", ppath)
    for arch_path in ("/city/", "/province/", "/attraction/", "/travel-guide/", "/tarin-ha/"):
        if arch_path in nodes:
            add_struct("/", arch_path)

    recent_candidates = [
        n for n in nodes.values() if n["post_type"] in RECENT_POST_TYPES and n["status"] == "publish"
    ]
    recent_candidates.sort(key=lambda x: (parse_modified_ts(x.get("modified_gmt")), x["wp_id"]), reverse=True)
    recent_10 = recent_candidates[:10]
    for r in recent_10:
        add_struct("/", r["path"])

    prov_counties_map: dict[str, list[str]] = defaultdict(list)
    for c in counties_php:
        cpath = city_slug_to_path.get(c["slug"])
        if cpath:
            prov_counties_map[c["province"]].append(cpath)

    for pslug, ppath in prov_slug_to_path.items():
        for cpath in prov_counties_map.get(pslug, []):
            add_struct(ppath, cpath)

    for path, node in nodes.items():
        if node["post_type"] == "city":
            prov_slug = (node.get("relations") or {}).get("province") or wave_by_slug.get(node["slug"], {}).get("province")
            if prov_slug and prov_slug in prov_slug_to_path:
                add_struct(path, prov_slug_to_path[prov_slug])
            elif node.get("province_id_meta"):
                pid = int(node["province_id_meta"])
                if pid in wp_id_to_path:
                    add_struct(path, wp_id_to_path[pid])
            for nslug in parse_neighbor_slugs(node.get("neighbors_raw")):
                if nslug in city_slug_to_path:
                    add_struct(path, city_slug_to_path[nslug])
                else:
                    issues["broken_neighbor_slugs"].append(
                        {
                            "source": path,
                            "neighbor_slug": nslug,
                            "wave_id": node.get("wave_id"),
                            "has_outbox_overlay": bool(node.get("has_outbox_overlay")),
                        }
                    )
        elif node["post_type"] == "attraction":
            rel = node.get("relations") or {}
            cslug = rel.get("city")
            pslug = rel.get("province")
            if cslug and cslug in city_slug_to_path:
                add_struct(path, city_slug_to_path[cslug])
            if pslug and pslug in prov_slug_to_path:
                add_struct(path, prov_slug_to_path[pslug])

    all_node_ids = sorted(nodes.keys())
    combined_out: dict[str, list[str]] = {}
    for u in all_node_ids:
        combined_out[u] = list(dict.fromkeys(body_out.get(u, []) + struct_out.get(u, [])))

    body_depth = compute_bfs_depth(["/"] + sorted(prov_slug_to_path.values()), body_out)
    site_depth = compute_bfs_depth(["/"], combined_out)
    pr_body = compute_pagerank(all_node_ids, body_out)
    pr_site = compute_pagerank(all_node_ids, combined_out)

    node_records: dict[str, dict] = {}
    orphan_body: list[str] = []
    orphan_site: list[str] = []
    dead_end_body: list[str] = []

    for path in all_node_ids:
        n = nodes[path]
        b_in = len(set(body_in.get(path, [])))
        b_out = len(set(body_out.get(path, [])))
        s_in = len(set(body_in.get(path, [])) | set(struct_in.get(path, [])))
        s_out = len(combined_out.get(path, []))
        if path != "/" and b_in == 0:
            orphan_body.append(path)
        if path != "/" and s_in == 0:
            orphan_site.append(path)
        if path != "/" and b_out == 0:
            dead_end_body.append(path)

        node_records[path] = {
            "path": path,
            "wp_id": n["wp_id"],
            "post_type": n["post_type"],
            "slug": n["slug"],
            "title": n["title"],
            "modified_gmt": n["modified_gmt"],
            "word_count": n.get("word_count", 0),
            "wave_id": n.get("wave_id"),
            "wave_rank": n.get("wave_rank"),
            "wave_published": n.get("wave_published", False),
            "has_outbox_overlay": n.get("has_outbox_overlay", False),
            "body_inlinks": b_in,
            "body_outlinks": b_out,
            "site_inlinks": s_in,
            "site_outlinks": s_out,
            "external_outlinks": node_external_count[path],
            "site_click_depth": site_depth.get(path),
            "body_click_depth": body_depth.get(path),
            "pagerank_body": round(pr_body.get(path, 0.0), 6),
            "pagerank_site": round(pr_site.get(path, 0.0), 6),
            "body_targets": node_body_targets.get(path, {}).get("internal_targets", []),
            "body_sources": sorted(set(body_in.get(path, []))),
        }

    # Wave summary
    wave_summaries = []
    for wid, slugs in wave_slugs_by_id.items():
        paths = []
        for s in slugs:
            reg_s = wave_by_slug.get(s, {}).get("registry_slug")
            p = city_slug_to_path.get(s) or (city_slug_to_path.get(reg_s) if reg_s else None)
            if p and p in node_records:
                paths.append(p)
        ov_count = sum(1 for p in paths if node_records[p]["has_outbox_overlay"])
        pub_count = sum(1 for p in paths if node_records[p]["wave_published"])
        if ov_count == 0 and pub_count == 0:
            continue
        avg_in = sum(node_records[p]["body_inlinks"] for p in paths) / max(len(paths), 1)
        avg_out = sum(node_records[p]["body_outlinks"] for p in paths) / max(len(paths), 1)
        avg_ext = sum(node_records[p]["external_outlinks"] for p in paths) / max(len(paths), 1)
        wave_summaries.append(
            {
                "wave_id": wid,
                "counties": len(paths),
                "wave_published": pub_count,
                "outbox_overlaid": ov_count,
                "avg_body_inlinks": round(avg_in, 2),
                "avg_body_outlinks": round(avg_out, 2),
                "avg_external_outlinks": round(avg_ext, 2),
                "zero_body_inlinks": [p for p in paths if node_records[p]["body_inlinks"] == 0],
            }
        )

    by_type = Counter(n["post_type"] for n in node_records.values() if n["post_type"] != "home")
    top_hubs = sorted(
        [n for n in node_records.values() if n["post_type"] != "home"],
        key=lambda x: (x["body_inlinks"], x["site_inlinks"]),
        reverse=True,
    )[:20]

    return {
        "tool": "build_link_graph.py",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corpus_source": str(corpus_file.relative_to(ROOT)) if corpus_file.is_relative_to(ROOT) else str(corpus_file),
        "corpus_kind": corpus_kind,
        "outbox_mode": outbox_mode,
        "preview_waves": preview_waves or [],
        "counts": {
            "total_nodes": len(node_records),
            "post_types": dict(sorted(by_type.items())),
            "total_body_internal_edges": sum(len(v) for v in body_out.values()),
            "total_struct_edges": sum(len(v) for v in struct_out.values()),
            "orphan_body_count": len(orphan_body),
            "orphan_site_count": len(orphan_site),
            "dead_end_body_count": len(dead_end_body),
            "broken_body_internal_links": len(issues["broken_body_internal_links"]),
            "redirected_body_internal_links": len(issues["redirected_body_internal_links"]),
            "duplicate_body_destinations": len(issues["duplicate_body_destinations"]),
            "broken_neighbor_slugs": len(issues["broken_neighbor_slugs"]),
            "wave_missing_province_body_link": len(issues["wave_missing_province_body_link"]),
            "wave_missing_attraction_body_link": len(issues["wave_missing_attraction_body_link"]),
        },
        "wave_summaries": wave_summaries,
        "recent_10_rail": [
            {
                "path": r["path"],
                "post_type": r["post_type"],
                "title": r["title"],
                "modified_gmt": r["modified_gmt"],
            }
            for r in recent_10
        ],
        "top_body_inlink_hubs": [
            {
                "path": h["path"],
                "post_type": h["post_type"],
                "title": h["title"],
                "body_inlinks": h["body_inlinks"],
                "site_inlinks": h["site_inlinks"],
                "pagerank_body": h["pagerank_body"],
            }
            for h in top_hubs
        ],
        "top_external_domains": external_domains.most_common(20),
        "orphans_site": orphan_site[:100],
        "orphans_body_sample": orphan_body[:100],
        "dead_ends_body_sample": dead_end_body[:100],
        "issues": issues,
        "nodes": node_records,
    }


def render_markdown(graph: dict) -> str:
    c = graph["counts"]
    lines = [
        "# گزارش گراف آفلاین پیوندهای داخلی و بیرونی سایت",
        "",
        f"- **زمان تولید (UTC):** `{graph['generated_at_utc']}`",
        f"- **منبع پایه:** `{graph['corpus_source']}` (`{graph['corpus_kind']}`)",
        f"- **حالت هم‌پوشانی خروجی‌ها (`outbox_mode`):** `{graph['outbox_mode']}`",
        "",
        "## ۱. خلاصهٔ کل سایت",
        "",
        "| شاخص | مقدار |",
        "|---|---:|",
        f"| کل گره‌های منتشرشده (+ صفحه اصلی) | {c['total_nodes']} |",
        f"| یال‌های پیوند درون‌متنی (`body`) | {c['total_body_internal_edges']} |",
        f"| یال‌های ساختاری قالب (`province/neighbor/recent`) | {c['total_struct_edges']} |",
        f"| صفحات بدون پیوند ورودی درون‌متنی (`orphan_body`) | {c['orphan_body_count']} |",
        f"| صفحات بدون پیوند ورودی در کل سایت (`orphan_site`) | {c['orphan_site_count']} |",
        f"| صفحات بدون پیوند خروجی درون‌متنی (`dead_end_body`) | {c['dead_end_body_count']} |",
        f"| پیوندهای داخلی شکسته در متن | {c['broken_body_internal_links']} |",
        f"| پیوند به مسیرهای ریدایرکت ۳۰۱ | {c['redirected_body_internal_links']} |",
        f"| تکرار مقصد در یک متن موج | {c['duplicate_body_destinations']} |",
        f"| اسلاگ همسایهٔ نامعتبر (`sa_cty_neighbors`) | {c['broken_neighbor_slugs']} |",
        f"| شهرستان موج بدون پیوند به استان در متن | {c['wave_missing_province_body_link']} |",
        f"| شهرستان موج بدون پیوند به جاذبهٔ زنده در متن | {c['wave_missing_attraction_body_link']} |",
        "",
        "### تفکیک نوع محتوا",
        "",
    ]
    for pt, cnt in c["post_types"].items():
        lines.append(f"- `{pt}`: **{cnt}**")

    lines.extend(["", "## ۲. وضعیت موج‌های منتشرشده (و پیش‌نمایش موج جاری)", "", "| موج | شهرستان‌ها | منتشرشده | خروجی بازنویسی‌شده | میانگین ورودی متنی | میانگین خروجی متنی | میانگین منبع بیرونی |", "|---|---:|---:|---:|---:|---:|---:|"])
    for w in graph["wave_summaries"]:
        lines.append(
            f"| `{w['wave_id']}` | {w['counties']} | {w['wave_published']} | {w['outbox_overlaid']} | "
            f"{w['avg_body_inlinks']} | {w['avg_body_outlinks']} | {w['avg_external_outlinks']} |"
        )

    lines.extend(["", "## ۳. ریل ۱۰ مطلب «جدیدترین‌ها» در صفحهٔ اصلی (مدل آفلاین از `modified_gmt`)", "", "| # | نوع | مسیر | تاریخ ویرایش |", "|---:|---|---|---|"])
    for idx, r in enumerate(graph["recent_10_rail"], 1):
        lines.append(f"| {idx} | `{r['post_type']}` | `{r['path']}` | `{r['modified_gmt']}` |")

    lines.extend(["", "## ۴. برترین صفحات از نظر پیوند ورودی درون‌متنی", "", "| مسیر | نوع | ورودی متنی | ورودی کل | PageRank متنی |", "|---|---|---:|---:|---:|"])
    for h in graph["top_body_inlink_hubs"][:15]:
        lines.append(f"| `{h['path']}` | `{h['post_type']}` | {h['body_inlinks']} | {h['site_inlinks']} | {h['pagerank_body']:.5f} |")

    lines.extend(["", "## ۵. دامنه‌های بیرونی پرتکرار در خروجی‌ها", ""])
    for dom, cnt in graph["top_external_domains"][:12]:
        lines.append(f"- `{dom}`: {cnt}")

    issues = graph["issues"]
    lines.extend(["", "## ۶. فهرست خطاهای نیازمند رسیدگی", ""])
    for key, label in [
        ("broken_body_internal_links", "پیوندهای داخلی شکسته"),
        ("broken_neighbor_slugs", "همسایه‌های نامعتبر"),
        ("wave_missing_province_body_link", "شهرستان موج بدون پیوند به استان"),
        ("wave_missing_attraction_body_link", "شهرستان موج بدون پیوند به جاذبه"),
        ("duplicate_body_destinations", "تکرار مقصد در متن موج"),
        ("redirected_body_internal_links", "پیوند به مسیر ریدایرکت ۳۰۱"),
    ]:
        items = issues.get(key, [])
        lines.append(f"### {label} ({len(items)})")
        if not items:
            lines.append("- موردی یافت نشد.")
        else:
            for item in items[:25]:
                lines.append(f"- `{json.dumps(item, ensure_ascii=False)}`")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build offline internal/external link graph for sarzaminaryan.ir")
    ap.add_argument("--corpus", type=Path, default=None, help="Path to live-articles JSON (defaults to latest google_drive or registry)")
    ap.add_argument("--outbox-mode", choices=["published", "all", "none"], default="published", help="Which outbox bundles to overlay onto the live corpus")
    ap.add_argument("--wave", action="append", default=[], help="Extra wave ID(s) (e.g. w07) whose outboxes should be overlaid for pre-publish audit")
    ap.add_argument("--slug", action="append", default=[], help="Extra county slug(s) whose outboxes should be overlaid")
    ap.add_argument("--out-json", type=Path, default=DEFAULT_OUT_JSON)
    ap.add_argument("--out-md", type=Path, default=DEFAULT_OUT_MD)
    ap.add_argument("--strict-waves", action="store_true", help="Exit non-zero if wave counties have broken links, broken neighbors, duplicates, or missing province/attraction links")
    args = ap.parse_args(argv)

    graph = build_graph(
        corpus_path=args.corpus,
        outbox_mode=args.outbox_mode,
        preview_waves=args.wave,
        preview_slugs=args.slug,
    )
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.out_md.write_text(render_markdown(graph), encoding="utf-8")

    c = graph["counts"]
    print(
        f"Link graph built: {c['total_nodes']} nodes | "
        f"{c['total_body_internal_edges']} body edges | "
        f"{c['total_struct_edges']} struct edges | "
        f"orphan_site={c['orphan_site_count']} | "
        f"broken_body={c['broken_body_internal_links']} | "
        f"broken_neighbors={c['broken_neighbor_slugs']} | "
        f"missing_prov={c['wave_missing_province_body_link']} | "
        f"missing_attr={c['wave_missing_attraction_body_link']} | "
        f"dup_wave_dest={c['duplicate_body_destinations']}"
    )

    if args.strict_waves:
        wave_broken = [x for x in graph["issues"]["broken_body_internal_links"] if nodes_has_overlay(graph, x["source"])]
        wave_broken_neighbors = [x for x in graph["issues"]["broken_neighbor_slugs"] if x.get("has_outbox_overlay")]
        bad = (
            len(wave_broken_neighbors)
            + c["duplicate_body_destinations"]
            + c["wave_missing_province_body_link"]
            + c["wave_missing_attraction_body_link"]
            + len(wave_broken)
        )
        if bad > 0:
            return 1
    return 0


def nodes_has_overlay(graph: dict, path: str) -> bool:
    return bool(graph.get("nodes", {}).get(path, {}).get("has_outbox_overlay"))


if __name__ == "__main__":
    raise SystemExit(main())
