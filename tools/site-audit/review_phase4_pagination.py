#!/usr/bin/env python3
"""Read-only B evidence. Never infer that a /page/N/ URL needs noindex."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from analyze_phase4_links import normalise, read_csv, write_csv


def article_targets(row):
    return {normalise(link['target']) for link in json.loads(row.get('context_links') or '[]')
            if link['scope'] in ('main', 'prose') and not link.get('hidden')
            and re.fullmatch(r'/attraction/[^/]+/', urlsplit(link['target']).path)}


def review(parts, out):
    measured = {}
    for path in parts:
        for row in read_csv(path):
            url = normalise(row['url'])
            if '/attraction-type/' not in url and not re.fullmatch(r'/attraction/(?:page/\d+/)?', urlsplit(url).path):
                continue
            if url not in measured or row.get('collected_at', '') >= measured[url].get('collected_at', ''):
                measured[url] = row
    result = []
    for url, row in sorted(measured.items()):
        path = urlsplit(url).path
        paged = re.search(r'/page/(\d+)/$', path)
        base_url = re.sub(r'page/\d+/$', '', url) if paged else url
        base_row = measured.get(base_url)
        targets = article_targets(row) if row['http_status'] == '200' else set()
        base_targets = article_targets(base_row) if base_row and base_row['http_status'] == '200' else set()
        direct = normalise(row.get('final_url', '')) == url
        if row['http_status'] == '404':
            decision = 'MISSING_PAGE_404_NO_NOINDEX_CHANGE'
        elif row['http_status'] != '200':
            decision = 'UNKNOWN_MEASUREMENT_OR_HTTP_ERROR'
        elif not direct:
            decision = 'REDIRECT_MEASURED_REVIEW_DESTINATION'
        elif paged and row.get('canonical_self') != 'yes':
            decision = 'REVIEW_CANONICAL_NOT_BLANKET_NOINDEX'
        elif paged and targets - base_targets:
            decision = 'DISTINCT_LISTING_KEEP_SELF_CANONICAL_AND_LINKS'
        elif paged:
            decision = 'REVIEW_LIST_CONTENT_NO_AUTOMATIC_NOINDEX'
        else:
            decision = 'BASE_LISTING_NO_CHANGE'
        links = set(row.get('link_targets', '').split(' | '))
        result.append({'url': url, 'http_status': row['http_status'], 'final_url': row.get('final_url', ''),
                       'canonical': row.get('canonical', ''), 'canonical_self': row.get('canonical_self', ''),
                       'robots_meta': row.get('robots_meta', ''), 'article_targets_in_main': len(targets),
                       'new_article_targets_vs_page1': len(targets - base_targets) if paged and base_row else '',
                       'links_to_page1': 'yes' if base_url in links else 'no',
                       'pagination_targets': ' | '.join(sorted(x for x in links if '/page/' in x)),
                       'decision': decision, 'collected_at': row.get('collected_at', '')})
    if not result:
        raise ValueError('No pagination review rows')
    write_csv(out, result, list(result[0]))
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--part', action='append', required=True)
    ap.add_argument('--out', default='data/site-audit/phase4/pagination_review.csv')
    args = ap.parse_args()
    rows = review(args.part, args.out)
    print(json.dumps({'rows': len(rows), 'site_writes': False, 'theme_delta_created': False}, indent=2))


if __name__ == '__main__':
    main()
