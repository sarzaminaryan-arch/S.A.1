"""Offline regression tests for the read-only phase-four link audit."""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crawl_site
from context_links import ContextLinkParser


def contexts(html):
    p = ContextLinkParser()
    p.feed(html)
    p.close()
    return p


def test_regions_exclude_navigation_inside_prose_and_restore_after_void_tags():
    p = contexts('''<header><a href="/h">header</a></header><main><a href="/m">card</a>
    <div class="sa-2026-prose"><br><img src="x"><a href="/p">prose</a>
    <nav><a href="/n">nav</a></nav><a href="/p2">after nav</a></div>
    <aside><a href="/s">sidebar</a></aside></main><footer><a href="/f">footer</a></footer>''')
    assert [x['scope'] for x in p.links] == ['navigation', 'main', 'prose', 'navigation', 'prose', 'navigation', 'navigation']
    assert p.prose_regions == p.main_regions == 1


def test_image_anchor_title_nofollow_hidden_and_self_closing_wrappers():
    p = contexts('''<main><div class="entry-content"><span/><a href="/a" rel="UGC nofollow"><img alt="نام عکس"/></a>
    <a href="/b" title="fallback"></a><div hidden><a href="/c">hidden</a></div>
    <a href="/d">visible<span aria-hidden="true">not part of text</span></a></div></main>''')
    assert p.links[0]['anchor'] == 'نام عکس'
    assert p.links[0]['rel'] == 'nofollow ugc'
    assert p.links[1]['anchor'] == 'fallback'
    assert p.links[2]['hidden']
    assert p.links[3]['anchor'] == 'visible'
    assert not p.links[3]['hidden']


def test_heading_and_document_title_survive_svg_titles():
    p = crawl_site.MetaParser()
    p.feed('<head><title>عنوان سند</title></head><body><svg><title>نقشه</title></svg><h1>سرفصل</h1></body>')
    assert p.title == 'عنوان سند'
    assert p.headings[1] == ['سرفصل']


def test_make_row_relative_links_resolve_from_final_url(monkeypatch):
    html = '''<title>Test</title><link rel="canonical" href="./"><main><div class="entry-content">
    <a href="../target/">هدف</a><a href="../target/">هدف</a><a href="#here">self fragment</a>
    <a href="https://other.example/x">external</a></div></main>'''
    monkeypatch.setattr(crawl_site, 'fetch', lambda url, timeout: (200, 'https://sarzaminaryan.ir/city/example/', 'text/html', html))
    row, children, error = crawl_site.make_row('https://sarzaminaryan.ir/city/example/', 0, '', 'test',
        base='https://sarzaminaryan.ir', timeout=1, no_follow=True, collected_at='2026-12-30T00:00:00Z', data_date='2026-12-30')
    assert children == ['https://sarzaminaryan.ir/city/target/']
    assert row['canonical_self'] == 'yes'
    assert len(json.loads(row['context_links'])) == 1
    assert row['context_schema'] == 'dom-regions/1'
    assert error is None


def test_failed_fetch_never_claims_empty_context_coverage(monkeypatch):
    monkeypatch.setattr(crawl_site, 'fetch', lambda url, timeout: (0, url, '', '__ERROR__ timeout'))
    row, _, error = crawl_site.make_row('https://sarzaminaryan.ir/city/x/', 0, '', 'test',
        base='https://sarzaminaryan.ir', timeout=1, no_follow=True, collected_at='now', data_date='today')
    assert 'context_links' not in row
    assert error


def test_graph_counts_sources_not_occurrences_and_never_self_links():
    from analyze_phase4_links import build_graph
    target = 'https://sarzaminaryan.ir/city/target/'
    src = 'https://sarzaminaryan.ir/province/source/'
    links = [{'target': target, 'scope': 'prose', 'anchor': 'نام', 'hidden': False, 'rel': ''},
             {'target': target, 'scope': 'prose', 'anchor': 'نام دیگر', 'hidden': False, 'rel': ''},
             {'target': src, 'scope': 'prose', 'anchor': 'self', 'hidden': False, 'rel': ''},
             {'target': target, 'scope': 'navigation', 'anchor': 'nav', 'hidden': True, 'rel': ''},
             {'target': target, 'scope': 'main', 'anchor': 'nofollow', 'hidden': False, 'rel': 'nofollow'}]
    rows = {src: {'http_status': '200', 'final_url': src, 'link_targets': f'{src} | {target} | {target}',
                  'context_schema': 'dom-regions/1', 'context_links': json.dumps(links)},
            target: {'http_status': '0', 'link_targets': target}}
    incoming, anchors, measured = build_graph(rows)
    assert incoming['all'][target] == incoming['prose'][target] == {src}
    assert not incoming['all'][src]
    assert not incoming['main'][target]
    assert not incoming['navigation'][target]
    assert measured == {src}
    assert len(anchors[target]) == 2


def test_url_normalisation_preserves_encoded_slashes_queries_and_case():
    from analyze_phase4_links import normalise
    assert normalise('https://sarzaminaryan.ir/شهر/#toc') == 'https://sarzaminaryan.ir/%D8%B4%D9%87%D8%B1/'
    assert normalise('https://sarzaminaryan.ir/A%2fb/?x=1') == 'https://sarzaminaryan.ir/A%2Fb/?x=1'
    assert normalise('https://sarzaminaryan.ir/A/') != normalise('https://sarzaminaryan.ir/a/')
    assert normalise('https://sarzaminaryan.ir/a/?x=1') != normalise('https://sarzaminaryan.ir/a/')


def test_analysis_marks_failures_and_outside_inventory_unknown(tmp_path):
    from analyze_phase4_links import analyze, write_csv
    src, bad, outside = ['https://sarzaminaryan.ir/' + p for p in ('', 'bad/', 'outside/')]
    part, gsc, sm, probe = [tmp_path / (name + '.csv') for name in ('part', 'gsc', 'sm', 'probe')]
    write_csv(part, [{'url': src, 'http_status': '200', 'link_targets': f'{src} | {bad}'},
                     {'url': bad, 'http_status': '0', 'link_targets': ''}], ['url', 'http_status', 'link_targets'])
    write_csv(gsc, [{'url': bad, 'last_crawled': '1970-01-01'}, {'url': outside, 'last_crawled': ''}], ['url', 'last_crawled'])
    write_csv(sm, [{'url': src}, {'url': bad}], ['url'])
    write_csv(probe, [], ['url', 'final_status', 'redirect_hops', 'final_url'])
    summary = analyze([part], gsc, sm, probe, tmp_path / 'results')
    result = list(csv.DictReader((tmp_path / 'results/discovered_inlinks.csv').open(encoding='utf-8-sig')))
    assert result[0]['finding'] == 'fetch_failed_unknown'
    assert result[1]['finding'] == 'outside_inventory_unknown'
    assert result[0]['gsc_last_crawled_known'] == 'no'
    assert result[0]['gsc_bucket_is_current'] == 'not_verified'
    assert summary['context_coverage'] == 'observed_lower_bound_incomplete_snapshot'


def test_duplicate_parts_are_rejected_not_silently_merged(tmp_path):
    import pytest
    from analyze_phase4_links import load_inventory, write_csv
    path = tmp_path / 'part.csv'
    write_csv(path, [{'url': 'https://sarzaminaryan.ir/'}], ['url'])
    with pytest.raises(ValueError, match='Duplicate source'):
        load_inventory([path, path])


def test_public_testlist_rejects_offsite_admin_query_and_credentials(tmp_path):
    import pytest
    from analyze_phase4_links import write_csv
    path = tmp_path / 'urls.csv'
    for url in ('https://evil.example/x/', 'http://sarzaminaryan.ir/x/',
                'https://sarzaminaryan.ir/wp-admin/', 'https://sarzaminaryan.ir/wp-login.php',
                'https://sarzaminaryan.ir/x/?token=not-a-real-token',
                'https://name@sarzaminaryan.ir/x/', 'https://sarzaminaryan.ir/x/#f'):
        write_csv(path, [{'url': url}], ['url'])
        with pytest.raises(ValueError):
            crawl_site.selected_urls(str(path), 'https://sarzaminaryan.ir')
    write_csv(path, [{'url': 'https://sarzaminaryan.ir/city/bukan/'}] * 2, ['url'])
    assert crawl_site.selected_urls(str(path), 'https://sarzaminaryan.ir') == ['https://sarzaminaryan.ir/city/bukan/']


def test_newer_overlay_is_explicit_and_does_not_hide_a_new_failure(tmp_path):
    from analyze_phase4_links import write_csv, load_inventory
    url = 'https://sarzaminaryan.ir/'
    primary, overlay = tmp_path / 'primary.csv', tmp_path / 'retry.csv'
    fields = ['url', 'http_status', 'collected_at']
    write_csv(primary, [{'url': url, 'http_status': '200', 'collected_at': '2026-12-30T20:00:00Z'}], fields)
    write_csv(overlay, [{'url': url, 'http_status': '0', 'collected_at': '2026-12-30T21:00:00Z'},
                        {'url': url + 'attraction/page/2/', 'http_status': '200', 'collected_at': '2026-12-30T21:00:00Z'}], fields)
    rows, provenance = load_inventory([primary], [overlay])
    assert rows[url]['http_status'] == '0'
    assert len(rows) == 1
    assert provenance[-1]['extra_probes_reviewed_separately'] == 1


def test_six_title_drafts_obey_project_budget_not_google_limit():
    from prepare_phase4_metadata import TITLES
    assert len(TITLES) == len(set(TITLES.values())) == 6
    assert all(0 < len(t) <= 72 for t in TITLES.values())
    assert all('ساعت' not in t for t in TITLES.values())
    assert 'فیروزکوه' not in TITLES['veresk-bridge']


def test_metadata_batch_is_review_only_and_does_not_invent_query_joins(tmp_path):
    from analyze_phase4_links import write_csv
    from prepare_phase4_metadata import prepare, TITLES
    urls = ['https://sarzaminaryan.ir/attraction/' + slug + '/' for slug in TITLES]
    urls += ['https://sarzaminaryan.ir/city/c' + str(i) + '/' for i in range(20)]
    inv_rows = [{'url': u, 'http_status': '200', 'page_type': 'city' if '/city/' in u else 'attraction',
                 'title': 'عنوان فعلی', 'meta_description': 'توضیح فعلی', 'collected_at': '2026-12-30T20:00:00Z'} for u in urls]
    wp_rows = [{'permalink': u, 'wp_id': i + 1, 'title': 'صفحه ' + str(i)} for i, u in enumerate(urls)]
    pages = [{'top_pages': u, 'clicks': 1, 'impressions': 100 + i, 'position': '8', 'ctr': '1%',
              'source_file': 'pages.csv', 'data_date': 'Last 3 months'} for i, u in enumerate(urls[6:])]
    inv, wp, gsc = [tmp_path / (name + '.csv') for name in ('inventory', 'wp', 'gsc')]
    for path, rows in ((inv, inv_rows), (wp, wp_rows), (gsc, pages)):
        write_csv(path, rows, list(rows[0]))
    manifest = prepare([inv], gsc, wp, tmp_path / 'draft')
    assert manifest['executable'] is False
    assert manifest['site_writes_performed'] is False
    assert manifest['query_page_join_performed'] is False
    assert manifest['title_drafts'] == 6
    assert manifest['potential_review_rows'] == 20
    rows = list(csv.DictReader((tmp_path / 'draft/potential-20-review.csv').open(encoding='utf-8-sig')))
    assert all(r['title_action'] == 'KEEP_PENDING_QUERY_PAGE_EVIDENCE' for r in rows)
    assert all(r['query_page_evidence'] == 'NOT_AVAILABLE' for r in rows)


def test_pagination_review_preserves_distinct_pages_and_records_missing_pages(tmp_path):
    from analyze_phase4_links import write_csv
    from review_phase4_pagination import review
    base = 'https://sarzaminaryan.ir/attraction/'
    rows = []
    for i, article in ((1, 'first'), (2, 'second')):
        url = base if i == 1 else base + 'page/2/'
        rows.append({'url': url, 'http_status': '200', 'final_url': url, 'canonical_self': 'yes',
                     'link_targets': base + ' | ' + base + 'page/2/', 'robots_meta': 'index,follow',
                     'context_links': json.dumps([{'target': base + article + '/', 'scope': 'main', 'hidden': False}])})
    missing = 'https://sarzaminaryan.ir/attraction-type/nature/page/2/'
    rows.append({'url': missing, 'http_status': '404', 'final_url': missing})
    path = tmp_path / 'probe.csv'
    fields = sorted({k for r in rows for k in r})
    write_csv(path, rows, fields)
    result = review([path], tmp_path / 'review.csv')
    by_url = {r['url']: r for r in result}
    assert by_url[base + 'page/2/']['decision'] == 'DISTINCT_LISTING_KEEP_SELF_CANONICAL_AND_LINKS'
    assert by_url[base + 'page/2/']['new_article_targets_vs_page1'] == 1
    assert by_url[missing]['decision'] == 'MISSING_PAGE_404_NO_NOINDEX_CHANGE'


def test_public_probe_does_not_disable_certificate_or_hostname_checks():
    import ssl
    import urllib.request
    from phase1_probe import make_opener
    opener = make_opener()
    https = next(h for h in opener.handlers if isinstance(h, urllib.request.HTTPSHandler))
    assert https._context.check_hostname is True
    assert https._context.verify_mode == ssl.CERT_REQUIRED
