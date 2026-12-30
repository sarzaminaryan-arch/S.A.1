#!/usr/bin/env python3
"""Reproducible A2 inventory join; no network, live edits or causal SEO claims.

Sources are counted once per destination, excluding self-links. HTTP failures
are unknown, never evidence of an orphan. Prose/main are DOM regions, not a
claim of topical relevance. Query strings and meaningful path distinctions stay
intact. Historical GSC bucket membership is not a fresh indexing verdict.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

BASE = 'https://sarzaminaryan.ir'
DEFAULT_DISCOVERED = 'data/site-audit/live/gsc_indexing_drilldown_discovered_currently_not_indexed_all_known_pages_table.csv'


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with Path(path).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def normalise(url):
    p = urlsplit(url.strip())
    if p.scheme not in ('https', 'http') or not p.netloc:
        return ''
    path = quote(p.path or '/', safe="/%:@!$&'()*+,;=-._~")
    path = re.sub(r'%[0-9a-fA-F]{2}', lambda m: m[0].upper(), path)
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), path, p.query, ''))


def load_inventory(paths, overlays=()):
    rows = {}
    provenance = []
    for path in paths:
        path = Path(path)
        batch = read_csv(path)
        provenance.append({'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'rows': len(batch)})
        for row in batch:
            url = normalise(row['url'])
            if not url:
                raise ValueError('Invalid inventory URL')
            if url in rows:
                raise ValueError(f'Duplicate source URL across parts: {url}')
            rows[url] = row
    for path in overlays:
        path = Path(path)
        batch = read_csv(path)
        applied = 0
        for row in batch:
            url = normalise(row['url'])
            if url not in rows:
                continue  # Additional pagination probes are reviewed separately, not part of the sitemap graph.
            if row.get('collected_at', '') < rows[url].get('collected_at', ''):
                raise ValueError(f'Recheck is older than primary measurement: {url}')
            rows[url] = row  # Even a new error replaces an old success; never hide a failed recheck.
            applied += 1
        provenance.append({'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                           'rows': len(batch), 'applied_rechecks': applied, 'extra_probes_reviewed_separately': len(batch) - applied})
    return rows, provenance


def build_graph(rows):
    incoming = {scope: defaultdict(set) for scope in ('all', 'prose', 'main', 'navigation', 'other')}
    anchor_evidence = defaultdict(set)
    context_sources = set()
    for url, row in rows.items():
        if row['http_status'] != '200' or row.get('notes', '').startswith('parser_error'):
            continue
        source = normalise(row.get('final_url') or url)
        for raw in row.get('link_targets', '').split(' | '):
            target = normalise(raw)
            if target and target != source:
                incoming['all'][target].add(source)
        if row.get('context_schema') != 'dom-regions/1':
            continue
        context_sources.add(source)
        for link in json.loads(row['context_links']):
            target = normalise(link['target'])
            scope = link['scope']
            if scope not in incoming or scope == 'all':
                raise ValueError(f'Unknown context scope: {scope}')
            if not target or source == target or link.get('hidden'):
                continue
            # Record only ordinary links as contextual discovery evidence.
            # nofollow/ugc/sponsored are hints, not a claim that Google ignores them.
            if set(link.get('rel', '').split()) & {'nofollow', 'ugc', 'sponsored'}:
                continue
            incoming[scope][target].add(source)
            if scope in ('prose', 'main'):
                anchor_evidence[target].add((source, scope, link.get('anchor', '')))
    return incoming, anchor_evidence, context_sources


def analyze(parts, discovered, sitemaps, probe, out, overlays=()):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, provenance = load_inventory(parts, overlays)
    incoming, anchors, context_sources = build_graph(rows)
    universe = {normalise(BASE + '/')} | {normalise(r['url']) for r in read_csv(sitemaps)}
    missing = sorted(universe - rows.keys())
    errors = [u for u, r in rows.items() if r['http_status'] != '200']
    context_complete = not missing and not errors and len(context_sources) == len(universe)
    coverage = 'complete_dom_snapshot' if context_complete else 'observed_lower_bound_incomplete_snapshot'

    def facts(url):
        row = rows.get(url, {})
        status = row.get('http_status', 'not_in_inventory')
        count = len(incoming['all'][url])
        if not row:
            finding = 'outside_inventory_unknown'
        elif status != '200':
            finding = 'fetch_failed_unknown'
        elif count:
            finding = 'has_observed_inlinks'
        elif not missing and not errors:
            finding = 'no_inlinks_observed_in_snapshot'
        else:
            finding = 'no_inlinks_observed_incomplete_snapshot'
        return {'url': url, 'http_status': status, 'page_type': row.get('page_type', ''),
                'all_source_count': count, 'prose_source_count': len(incoming['prose'][url]),
                'main_source_count': len(incoming['main'][url]),
                'navigation_source_count': len(incoming['navigation'][url]),
                'other_source_count': len(incoming['other'][url]),
                'finding': finding, 'context_coverage': coverage,
                'sample_sources': ' | '.join(sorted(incoming['all'][url])[:5]),
                'sample_prose_sources': ' | '.join(sorted(incoming['prose'][url])[:5]),
                'crawl_collected_at': row.get('collected_at', '')}

    fields = list(facts(BASE + '/'))
    graph_rows = [facts(u) for u in sorted(rows)]
    write_csv(out / 'internal_link_graph_stats.csv', graph_rows, fields)
    gsc_rows = read_csv(discovered)
    discovered_rows = []
    for gsc in gsc_rows:
        u = normalise(gsc['url'])
        r = facts(u)
        r.update({'gsc_last_crawled_raw': gsc.get('last_crawled', ''),
                  'gsc_last_crawled_known': 'no' if gsc.get('last_crawled', '') in ('', '1970-01-01') else 'yes',
                  'gsc_data_date': gsc.get('data_date', 'unknown'),
                  'gsc_collected_at': gsc.get('collected_at', ''),
                  'gsc_bucket_is_current': 'not_verified',
                  'prose_review': 'observed_not_topically_verified' if r['prose_source_count'] else 'not_observed_not_proof_of_absence'})
        discovered_rows.append(r)
    gsc_fields = fields + ['gsc_last_crawled_raw', 'gsc_last_crawled_known', 'gsc_data_date', 'gsc_collected_at', 'gsc_bucket_is_current', 'prose_review']
    write_csv(out / 'discovered_inlinks.csv', discovered_rows, gsc_fields)
    evidence_rows = [{'target_url': u, 'source_url': source, 'region': scope, 'anchor': anchor}
                     for u in sorted({r['url'] for r in discovered_rows})
                     for source, scope, anchor in sorted(anchors[u])]
    write_csv(out / 'discovered_anchor_evidence.csv', evidence_rows, ['target_url', 'source_url', 'region', 'anchor'])
    recheck_measurements = {normalise(r['url']): r for p in overlays for r in read_csv(p)}
    redirect_rows = []
    for old in read_csv(probe):
        if old.get('final_status') != '200' or not old.get('redirect_hops', '').isdigit() or int(old['redirect_hops']) == 0:
            continue
        source, dest = normalise(old['url']), normalise(old['final_url'])
        if source == dest:
            continue
        check = recheck_measurements.get(source, {})
        verified = check.get('http_status') == '200' and normalise(check.get('final_url', '')) == dest and check.get('redirected') == 'yes'
        for origin in sorted(incoming['all'][source]):
            scopes = [scope for scope in ('prose', 'main', 'navigation', 'other') if origin in incoming[scope][source]]
            redirect_rows.append({'source_url': origin, 'redirect_origin': source, 'final_destination': dest,
                                  'observed_regions': '|'.join(scopes) or 'unknown',
                                  'historical_redirect_hops': old['redirect_hops'],
                                  'redirect_collected_at': old.get('collected_at', ''),
                                  'current_redirect_verified': 'yes' if verified else 'no',
                                  'redirect_verified_at': check.get('collected_at', '') if verified else ''})
    write_csv(out / 'root_origin_inlinks.csv', redirect_rows,
              ['source_url', 'redirect_origin', 'final_destination', 'observed_regions', 'historical_redirect_hops', 'redirect_collected_at', 'current_redirect_verified', 'redirect_verified_at'])
    # Five historical fetch failures are explicitly checked against this snapshot.
    checks = ('/province/chaharmahal-bakhtiari/', '/city/bukan/', '/city/dezful/', '/city/ghorveh/', '/city/qasr-e-qand/')
    rechecks = [facts(BASE + p) for p in checks]
    write_csv(out / 'fetch_rechecks.csv', rechecks, fields)
    dates = [r['collected_at'] for r in rows.values() if r.get('collected_at')]
    summary = {'snapshot_collected_at_min': min(dates) if dates else '',
               'snapshot_collected_at_max': max(dates) if dates else '', 'inventory_rows': len(rows), 'sitemap_universe': len(universe), 'missing_urls': missing,
               'unexpected_urls': sorted(rows.keys() - universe), 'fetch_status_counts': dict(Counter(r['http_status'] for r in rows.values())),
               'failed_fetch_urls': errors, 'context_sources_measured': len(context_sources), 'context_coverage': coverage,
               'healthy_urls_without_observed_inlinks': sum(r['http_status'] == '200' and r['all_source_count'] == 0 for r in graph_rows),
               'discovered_rows': len(gsc_rows), 'discovered_unique_urls': len({r['url'] for r in discovered_rows}),
               'discovered_status_counts': dict(Counter(r['http_status'] for r in discovered_rows)),
               'discovered_with_any_inlink': sum(r['all_source_count'] > 0 for r in discovered_rows),
               'discovered_with_prose_inlink': sum(r['prose_source_count'] > 0 for r in discovered_rows),
               'discovered_with_main_inlink': sum(r['main_source_count'] > 0 for r in discovered_rows),
               'observed_links_to_historical_redirect_origins': len(redirect_rows),
               'inputs': provenance + [{'path': str(p), 'sha256': hashlib.sha256(Path(p).read_bytes()).hexdigest()} for p in (discovered, sitemaps, probe)],
               'limitations': ['GSC bucket date is not a current indexing verdict.', '1970-01-01 is unknown, not a real crawl date.',
                              'Source counts exclude self-links; all counts are observed, not Googlebot crawl evidence.',
                              'DOM prose/main classification is not editorial or topical relevance.',
                              'HTML response parsing does not execute JavaScript or prove computed CSS visibility.',
                              'Navigation includes header/footer/aside/breadcrumbs/TOC. Ordinary region counts exclude hidden and nofollow/ugc/sponsored links.',
                              'Historical redirect hops are not re-counted; final destinations are verified only when an explicit recheck matches.']}
    (out / 'link_audit_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--part', action='append', required=True)
    ap.add_argument('--overlay', action='append', default=[], help='Explicit newer recheck; non-sitemap probes are reviewed separately')
    ap.add_argument('--discovered', default=DEFAULT_DISCOVERED)
    ap.add_argument('--sitemaps', default='data/site-audit/live/live_sitemaps.csv')
    ap.add_argument('--probe', default='data/site-audit/phase1/phase1_probe_results.csv')
    ap.add_argument('--out', default='data/site-audit/phase4')
    a = ap.parse_args()
    print(json.dumps(analyze(a.part, a.discovered, a.sitemaps, a.probe, a.out, a.overlay), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
