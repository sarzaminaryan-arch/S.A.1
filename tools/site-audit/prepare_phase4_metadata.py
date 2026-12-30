#!/usr/bin/env python3
"""Prepare, never apply, six title edits and a 20-page evidence review queue."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from analyze_phase4_links import load_inventory, normalise, read_csv, write_csv

TITLES = {
    'afjeh-carrot-plain': 'روستای افجه و دشت هویج لواسان؛ مسیر پیاده‌روی، آبشار و فصل سفر',
    'chitgar-lake': 'دریاچه چیتگر تهران؛ بام‌لند، دوچرخه‌سواری و مسیر مترو',
    'tabiat-bridge': 'پل طبیعت و پارک آب و آتش تهران؛ دسترسی با مترو و بخش‌ها',
    'tangeh-vashi': 'تنگه واشی فیروزکوه؛ مسیر آب‌پیمایی، کتیبه قاجاری و تجهیزات',
    'varamin-jameh-mosque': 'مسجد جامع ورامین؛ معماری ایلخانی، گچ‌بری و مسیر دسترسی',
    'veresk-bridge': 'پل ورسک؛ تاریخچهٔ مهندسی، موقعیت و مسیر دسترسی',
}


def prepare(parts, gsc, wp, out, overlays=()):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    inventory, provenance = load_inventory(parts, overlays)
    wp_rows = {normalise(r['permalink']): r for r in read_csv(wp)}
    drafts = []
    for slug, title in TITLES.items():
        url = 'https://sarzaminaryan.ir/attraction/' + slug + '/'
        old, entry = inventory[url], wp_rows[url]
        if old['http_status'] != '200':
            raise ValueError(f'Need successful current measurement before preparing title: {url}')
        if not 0 < len(title) <= 72:
            raise ValueError('Title exceeds project editorial budget (not a Google limit)')
        drafts.append({'url': url, 'wp_id': entry['wp_id'], 'field': 'sa_seo_title',
                       'observed_rendered_title': old['title'], 'observed_length': len(old['title']),
                       'observed_at': old['collected_at'], 'proposed_title': title, 'proposed_length': len(title),
                       'body_change': 'no', 'slug_change': 'no', 'description_action': 'KEEP',
                       'status': 'DRAFT_REQUIRES_FRESH_META_BACKUP_AND_REVIEW',
                       'reason': 'Shorten current topics; remove unverified opening hours and over-specific location wording.'})
    write_csv(out / 'D18-six-title-drafts.csv', drafts, list(drafts[0]))
    candidates = []
    for page in read_csv(gsc):
        url = normalise(page['top_pages'])
        old = inventory.get(url, {})
        if old.get('page_type') != 'city' or old.get('http_status') != '200':
            continue
        if not 4 <= float(page['position']) <= 30:
            continue
        candidates.append((int(page['impressions']), url, page, old))
    candidates.sort(key=lambda t: (-t[0], t[1]))
    queue = []
    for _, url, page, old in candidates[:20]:
        queue.append({'url': url, 'wp_id': wp_rows[url]['wp_id'], 'page_title': wp_rows[url]['title'],
                      'current_rendered_title': old['title'], 'current_description': old['meta_description'],
                      'clicks': page['clicks'], 'impressions': page['impressions'],
                      'ctr': page['ctr'], 'position': page['position'],
                      'gsc_source_file': page['source_file'], 'gsc_period': page['data_date'],
                      'crawl_collected_at': old['collected_at'], 'query_page_evidence': 'NOT_AVAILABLE',
                      'title_action': 'KEEP_PENDING_QUERY_PAGE_EVIDENCE',
                      'description_action': 'KEEP_PENDING_QUERY_PAGE_EVIDENCE',
                      'status': 'REVIEW_QUEUE_NOT_APPLY_READY'})
    if len(queue) != 20:
        raise ValueError(f'Expected 20 qualified review candidates; found {len(queue)}')
    write_csv(out / 'potential-20-review.csv', queue, list(queue[0]))
    manifest = {'executable': False, 'site_writes_performed': False, 'title_drafts': len(drafts),
                'potential_review_rows': len(queue), 'project_title_budget': 72, 'google_hard_character_limit': False,
                'query_page_join_performed': False, 'metadata_snapshot_available': False,
                'prerequisites_to_apply': ['Re-read exact sa_seo_title/sa_seo_description meta (rendered title is not raw meta).',
                    'Review each draft against current article content; no new opening-hours claims.',
                    'Create verified metadata/body backup and a rollback record preserving absent versus empty meta.',
                    'Bind preview to fresh old-meta and body hashes; abort on concurrent change.',
                    'Only then create an apply job under the established owner-approved workflow.',
                    'After apply: verify canonical/robots/slug/body unchanged, clear cache, and measure without ranking promises.'],
                'inputs': provenance + [{'path': str(p), 'sha256': hashlib.sha256(Path(p).read_bytes()).hexdigest()} for p in (gsc, wp)]}
    (out / 'metadata-draft-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--part', action='append', required=True)
    ap.add_argument('--overlay', action='append', default=[])
    ap.add_argument('--gsc', default='data/site-audit/live/gsc_performance_Last_3_months_pages.csv')
    ap.add_argument('--wp', default='data/site-audit/live/live_wp_export_inventory.csv')
    ap.add_argument('--out', default='data/site-audit/phase4/metadata')
    a = ap.parse_args()
    print(json.dumps(prepare(a.part, a.gsc, a.wp, a.out, a.overlay), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
