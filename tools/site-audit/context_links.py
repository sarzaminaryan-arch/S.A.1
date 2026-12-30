"""DOM-region link facts; no content mutation, ranking score or index diagnosis.

prose = an explicit content wrapper; main = main landmark outside prose;
navigation = nav/header/footer/aside, breadcrumbs and TOC (even inside prose).
These are structural regions, not a claim of editorial relevance or visibility.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

VOID_TAGS = frozenset('area base br col embed hr img input link meta param source track wbr'.split())
PROSE_CLASSES = frozenset(('sa-2026-prose', 'entry-content', 'sa-guide__body', 'sa-guide__content'))
NAV_CLASSES = frozenset(('sa-toc', 'sa-breadcrumbs', 'breadcrumbs', 'breadcrumb', 'menu', 'widget'))


class ContextLinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.links = []
        self.anchor = None
        self.prose_regions = 0
        self.main_regions = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get('class') or '').split())
        parent_scope, parent_hidden = self.stack[-1][1:] if self.stack else ('other', False)
        scope = parent_scope
        role = (a.get('role') or '').lower()
        hidden = parent_hidden or 'hidden' in a or 'inert' in a or (a.get('aria-hidden') or '').lower() == 'true'
        hidden = hidden or tag in ('script', 'style', 'template', 'noscript')
        if parent_scope == 'navigation' or tag in ('nav', 'header', 'footer', 'aside') or role == 'navigation' or classes & NAV_CLASSES:
            scope = 'navigation'
        elif classes & PROSE_CLASSES:
            scope = 'prose'
            self.prose_regions += 1
        elif tag == 'main' or role == 'main':
            scope = 'main'
            self.main_regions += 1
        if tag == 'a':
            self._finish_anchor()
            if (a.get('href') or '').strip():
                self.anchor = {'href': a['href'].strip(), 'scope': scope,
                               'hidden': bool(hidden), 'rel': ' '.join(sorted(set((a.get('rel') or '').lower().split()))),
                               '_text': [], '_title': a.get('title') or ''}
        if tag == 'img' and self.anchor and not hidden:
            self.anchor['_text'].append(a.get('alt') or '')
        if tag not in VOID_TAGS:
            self.stack.append((tag, scope, bool(hidden)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'a':
            self._finish_anchor()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.anchor and not (self.stack and self.stack[-1][2]):
            self.anchor['_text'].append(data)

    def _finish_anchor(self):
        if self.anchor is not None:
            a = self.anchor
            text = re.sub(r'\s+', ' ', ' '.join(a.pop('_text'))).strip()
            title = a.pop('_title')
            a['anchor'] = (text or title).strip()[:200]
            self.links.append(a)
            self.anchor = None

    def close(self):
        super().close()
        self._finish_anchor()
