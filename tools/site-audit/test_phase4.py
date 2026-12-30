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
