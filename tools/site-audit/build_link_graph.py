#!/usr/bin/env python3
"""Full internal-link graph of the live site (Phase 1, collect only).

Inputs
  live_link_edges.<part>.csv  (one per crawl segment; from crawl_site.py)
  live_inventory.csv          (page universe: url, http_status, page_type)
  live_sitemaps.csv           (sitemap membership)

Outputs (data/site-audit/live/)
  live_link_edges.csv          merged, de-duplicated edges (latest collected_at wins per
                               source_url; one row per source/target/rel/region)
  live_link_graph_nodes.csv    one row per URL that is a crawled page or a link target:
                               in/out degree (all, body-only, follow-only), unique
                               referring pages, in_sitemap, crawled, http_status,
                               link_depth (BFS hops from home over follow links),
                               orphan flags (no inbound at all / no inbound from body)
  live_link_targets_unknown.txt targets that are NOT in the crawled universe — input
                               for a second `--urls-file` crawl pass (status only)
  live_link_graph_stats.csv    metric,value rows (counts only; no judgement)

Usage
  python3 tools/site-audit/build_link_graph.py --edges-glob 'data/site-audit/live/live_link_edges.*.csv'
"""
from __future__ import annotations

import argparse
import csv
import glob
import re
import urllib.parse
from collections import Counter, defaultdict, deque
from pathlib import Path

BASE = __import__("os").environ.get("SA_BASE", "https://sarzaminaryan.ir")
NAV_REGIONS = {"nav", "header", "footer", "aside"}


def norm_key(url: str) -> str:
    parts = urllib.parse.urlsplit((url or "").strip())
    path = re.sub(r"/{2,}", "/", parts.path or "/")
    if len(path) > 1:
        path = path.rstrip("/")
    key = f"{parts.scheme}://{parts.netloc.lower()}{path}"
    return f"{key}?{parts.query}" if parts.query else key


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge link-edge parts and build the internal link graph")
    ap.add_argument("--edges-glob", action="append", default=None,
                    help="glob of edge part files (repeatable); default live_link_edges.*.csv minus the merged file")
    ap.add_argument("--inventory", default="data/site-audit/live/live_inventory.csv")
    ap.add_argument("--sitemaps", default="data/site-audit/live/live_sitemaps.csv")
    ap.add_argument("--out-dir", default="data/site-audit/live")
    ap.add_argument("--extra-status", action="append", default=[],
                    help="inventory CSV from a second pass over unknown targets (status for non-universe URLs)")
    args = ap.parse_args()
    out = Path(args.out_dir)

    # ---- merge edge parts: latest collected_at per source page wins --------
    per_source: dict[str, tuple[str, list[dict]]] = {}
    globs = args.edges_glob or ["data/site-audit/live/live_link_edges.*.csv"]
    part_files = sorted({p for g in globs for p in glob.glob(g) if not p.endswith("live_link_edges.csv")})
    for pf in part_files:
        groups: dict[str, list[dict]] = defaultdict(list)
        for r in read_csv(Path(pf)):
            groups[r["source_url"]].append(r)
        for src, rows in groups.items():
            ts = max(r.get("collected_at", "") for r in rows)
            prev = per_source.get(src)
            if prev is None or ts >= prev[0]:
                per_source[src] = (ts, rows)
    edges: list[dict] = []
    for src in sorted(per_source):
        edges.extend(per_source[src][1])
    edge_fields = ["source_url", "target_url", "rel", "region", "anchor_text", "count", "self_link",
                   "data_epoch", "source_system", "collected_at", "data_date"]
    write_csv(out / "live_link_edges.csv", edge_fields, edges)

    # ---- universe ----------------------------------------------------------
    inventory = read_csv(Path(args.inventory))
    inv_by_key = {norm_key(r["url"]): r for r in inventory}
    sitemap_keys = {norm_key(r["url"]) for r in read_csv(Path(args.sitemaps))}
    sitemap_keys.add(norm_key(f"{BASE}/"))
    extra_status: dict[str, dict] = {}
    for es in args.extra_status:
        for r in read_csv(Path(es)):
            extra_status[norm_key(r["url"])] = r

    # ---- degrees -----------------------------------------------------------
    out_all = Counter(); out_body = Counter(); out_follow = Counter()
    in_all = Counter(); in_body = Counter(); in_follow = Counter()
    in_pages: dict[str, set] = defaultdict(set)
    in_body_pages: dict[str, set] = defaultdict(set)
    adj_follow: dict[str, set] = defaultdict(set)
    anchors: dict[str, Counter] = defaultdict(Counter)
    targets_seen: set[str] = set()
    target_original: dict[str, str] = {}
    self_links = 0
    for e in edges:
        s, t = norm_key(e["source_url"]), norm_key(e["target_url"])
        n = int(e.get("count") or 1)
        is_self = s == t
        if is_self:
            self_links += n
        nofollow = "nofollow" in (e.get("rel") or "")
        body = (e.get("region") or "body") not in NAV_REGIONS
        targets_seen.add(t)
        target_original.setdefault(t, e["target_url"])
        out_all[s] += n
        if body:
            out_body[s] += n
        if not nofollow:
            out_follow[s] += n
        if is_self:
            continue
        in_all[t] += n
        in_pages[t].add(s)
        if body:
            in_body[t] += n
            in_body_pages[t].add(s)
        if not nofollow:
            in_follow[t] += n
            adj_follow[s].add(t)
        if e.get("anchor_text"):
            anchors[t][e["anchor_text"]] += n

    # ---- BFS link depth from home over follow links -----------------------
    home = norm_key(f"{BASE}/")
    depth = {home: 0}
    dq = deque([home])
    while dq:
        u = dq.popleft()
        for v in adj_follow.get(u, ()):
            if v not in depth:
                depth[v] = depth[u] + 1
                dq.append(v)

    # ---- nodes -------------------------------------------------------------
    all_keys = sorted(set(inv_by_key) | targets_seen)
    nodes: list[dict] = []
    for k in all_keys:
        inv = inv_by_key.get(k)
        ext = extra_status.get(k)
        status = (inv or ext or {}).get("http_status", "")
        final = (inv or ext or {}).get("final_url", "")
        top_anchor = anchors[k].most_common(1)[0][0] if anchors.get(k) else ""
        nodes.append({
            "url": (inv or ext or {}).get("url") or target_original.get(k, k),
            "crawled": "yes" if inv else ("second_pass" if ext else "no"),
            "in_sitemap": "yes" if k in sitemap_keys else "no",
            "http_status": status,
            "final_url": final,
            "page_type": (inv or {}).get("page_type", ""),
            "out_links_total": out_all.get(k, 0),
            "out_links_body": out_body.get(k, 0),
            "out_links_follow": out_follow.get(k, 0),
            "out_unique_targets": len(adj_follow.get(k, ())),
            "in_links_total": in_all.get(k, 0),
            "in_links_body": in_body.get(k, 0),
            "in_links_follow": in_follow.get(k, 0),
            "in_unique_pages": len(in_pages.get(k, ())),
            "in_unique_pages_body": len(in_body_pages.get(k, ())),
            "link_depth_from_home": depth.get(k, ""),
            "no_inbound": "yes" if in_all.get(k, 0) == 0 else "no",
            "no_inbound_body": "yes" if in_body.get(k, 0) == 0 else "no",
            "top_anchor_text": top_anchor,
            "distinct_anchor_texts": len(anchors.get(k, ())),
            "data_epoch": "live",
            "source_system": "build_link_graph.py (merged crawl link edges)",
        })
    node_fields = list(nodes[0].keys()) if nodes else []
    write_csv(out / "live_link_graph_nodes.csv", node_fields, nodes)

    unknown = sorted(k for k in targets_seen if k not in inv_by_key and k not in extra_status)
    (out / "live_link_targets_unknown.txt").write_text(
        "# link targets found in crawled HTML that are not in the seed+sitemap universe\n"
        + "\n".join(target_original.get(k, k) for k in unknown) + ("\n" if unknown else ""), encoding="utf-8")

    # ---- stats -------------------------------------------------------------
    inv_keys = set(inv_by_key)
    uni_nodes = [n for n in nodes if n["crawled"] == "yes"]
    st: dict[str, object] = {
        "edge_parts_merged": len(part_files),
        "edge_rows": len(edges),
        "edge_link_instances": sum(int(e.get("count") or 1) for e in edges),
        "edge_self_link_instances": self_links,
        "source_pages_with_edges": len(per_source),
        "universe_pages": len(inv_keys),
        "universe_pages_without_edges": len(inv_keys - {norm_key(s) for s in per_source}),
        "distinct_targets": len(targets_seen),
        "targets_in_universe": len(targets_seen & inv_keys),
        "targets_outside_universe": len(unknown) + len([k for k in targets_seen if k in extra_status]),
        "targets_outside_universe_unresolved": len(unknown),
        "universe_pages_no_inbound": sum(1 for n in uni_nodes if n["no_inbound"] == "yes"),
        "universe_pages_no_inbound_body": sum(1 for n in uni_nodes if n["no_inbound_body"] == "yes"),
        "universe_pages_unreachable_from_home_follow": sum(1 for n in uni_nodes if n["link_depth_from_home"] == ""),
        "edge_rows_nofollow": sum(1 for e in edges if "nofollow" in (e.get("rel") or "")),
    }
    for region, n in sorted(Counter(e.get("region") or "body" for e in edges).items()):
        st[f"edge_rows_region_{region}"] = n
    for d, n in sorted(Counter(n["link_depth_from_home"] for n in uni_nodes).items(), key=lambda x: (str(x[0]) == "", x[0])):
        st[f"universe_pages_link_depth_{d if d != '' else 'unreachable'}"] = n
    vals = sorted(n["in_links_body"] for n in uni_nodes)
    if vals:
        st["in_links_body_min"] = vals[0]
        st["in_links_body_median"] = vals[len(vals) // 2]
        st["in_links_body_max"] = vals[-1]
    for st_code, n in sorted(Counter(extra_status[k].get("http_status", "") for k in extra_status).items()):
        st[f"second_pass_http_{st_code or 'blank'}"] = n
    write_csv(out / "live_link_graph_stats.csv", ["metric", "value"], [{"metric": k, "value": v} for k, v in st.items()])
    for k, v in st.items():
        print(f"{k}={v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
