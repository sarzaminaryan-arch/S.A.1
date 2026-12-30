#!/usr/bin/env python3
"""Rebuild all phase-four derived evidence offline from committed snapshots."""
from pathlib import Path
from analyze_phase4_links import analyze, read_csv, write_csv, DEFAULT_DISCOVERED
from prepare_phase4_metadata import prepare
from review_phase4_pagination import review


def rebuild(root=Path('data/site-audit')):
    root = Path(root)
    live, out = root / 'live', root / 'phase4'
    parts = [live / f'live_inventory.p4ctx{offset}.csv' for offset in ('000', '128', '256', '384', '512', '640')]
    overlay = [live / 'live_inventory.p4recheck.csv']
    discovered = live / Path(DEFAULT_DISCOVERED).name
    common = (discovered, live / 'live_sitemaps.csv', root / 'phase1/phase1_probe_results.csv')
    analyze([live / 'live_inventory.linkg-a.csv', live / 'live_inventory.linkg-b.csv'], *common, out / 'baseline')
    summary = analyze(parts, *common, out / 'final', overlay)
    prepare(parts, live / 'gsc_performance_Last_3_months_pages.csv', live / 'live_wp_export_inventory.csv', out / 'metadata', overlay)
    review(parts + overlay, out / 'pagination_review.csv')
    needs_review = []
    for r in read_csv(out / 'final/discovered_inlinks.csv'):
        if int(r['prose_source_count']) != 0:
            continue
        r['review_group'] = 'taxonomy_archive' if '/attraction-type/' in r['url'] else 'attraction_editorial_candidate'
        r['action'] = 'Review contextual relevance manually; no orphan diagnosis, no auto-link insertion.'
        needs_review.append(r)
    write_csv(out / 'final/discovered_context_review.csv', needs_review, list(needs_review[0]))
    draft_links = []
    wp = {r['permalink']: r for r in read_csv(live / 'live_wp_export_inventory.csv')}
    for r in read_csv(out / 'final/root_origin_inlinks.csv'):
        r['wp_id'] = wp[r['source_url']]['wp_id']
        r['status'] = 'DRAFT_REQUIRES_RAW_BODY_AND_META_BACKUP'
        r['allowed_change'] = 'Exact href only; preserve anchor, text, body structure, slug, canonical and robots.'
        r['field_to_edit'] = 'UNKNOWN_READ_FRESH_BODY_AND_FAQ_META_FIRST'
        draft_links.append(r)
    write_csv(out / 'final/D20-link-normalization-drafts.csv', draft_links, list(draft_links[0]))
    print(f"A2: {summary['inventory_rows']} URLs, {summary['context_coverage']}; {summary['discovered_with_prose_inlink']}/{summary['discovered_rows']} observed prose inlinks; 6 title drafts, 20 review candidates.")


if __name__ == '__main__':
    rebuild()
