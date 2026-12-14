#!/usr/bin/env python3
"""Bounded owner-authorized GET audit. Public responses only; never submits indexing requests."""
from __future__ import annotations
import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ORIGIN = 'https://sarzaminaryan.ir'
MAX_BYTES = 1500000
SEEDS = ['/', '/city/andika/', '/city/baharestan/', '/city/andimeshk/', '/city/karun/',
         '/city/qayenat/', '/trash-bag-emergency-raincoat/', '/travel-guide/trash-bag-emergency-raincoat/',
         '/city/savojbolagh/', '/attraction/vank-cathedral/', '/attraction/shah-cheragh/',
         '/editorial-policy/', '/season/spring/page/26/', '/city/harand/W_HAR', '/robots.txt']

def safe_url(value):
    p = urllib.parse.urlsplit(value)
    if p.scheme != 'https' or p.netloc != 'sarzaminaryan.ir' or p.username or p.password:
        raise ValueError('Only the authorized HTTPS origin is allowed')
    if p.query or p.fragment:
        raise ValueError('No query strings or fragments in automated crawl')
    return value

class Head(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.robots = []; self.canonicals = []; self.title = ''; self.in_title = False
    def handle_starttag(self, tag, attrs):
        a = {str(k).lower():v or '' for k,v in attrs}
        if tag == 'meta' and a.get('name','').lower() in ('robots','googlebot','bingbot'):
            self.robots.append({'agent':a['name'].lower(), 'content':a.get('content','')})
        if tag == 'link' and 'canonical' in a.get('rel','').lower().split():
            self.canonicals.append(a.get('href',''))
        if tag == 'title': self.in_title = True
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): return None

def fetch(url, timeout=7):
    safe_url(url)
    req = urllib.request.Request(url, headers={'User-Agent':'SarzaminOwnerAudit/1.0 (+read-only; bounded)'})
    opener = urllib.request.build_opener(NoRedirect())  # TLS verification stays enabled.
    started = time.monotonic()
    try:
        try: response = opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as exc: response = exc
        with response:
            raw = response.read(MAX_BYTES + 1)
            body = raw[:MAX_BYTES].decode('utf-8','replace')
            return {'url':url, 'status':response.code, 'location':response.headers.get('Location',''),
                    'content_type':response.headers.get('Content-Type',''),
                    'x_robots_tag':response.headers.get('X-Robots-Tag',''),
                    'truncated':len(raw)>MAX_BYTES, 'duration_ms':round((time.monotonic()-started)*1000)}, body
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {'url':url, 'status':None, 'error':type(exc).__name__, 'truncated':False}, ''

def parse_sitemap(body):
    root = ET.fromstring(body)
    kind = root.tag.split('}')[-1]
    if kind not in ('sitemapindex','urlset'): raise ValueError('Not a sitemap')
    return kind, [e.text.strip() for e in root.iter() if e.tag.split('}')[-1]=='loc' and e.text]

def audit(limit=35, budget=130):
    start=time.monotonic(); deadline=start+budget
    result={'collected_utc':datetime.now(timezone.utc).isoformat(), 'origin':ORIGIN,
            'scope':'public HTTP snapshot, NOT search-engine index coverage or crawl logs',
            'site_writes':0, 'sitemaps':[], 'pages':[], 'discovered_urls':[], 'budget_exhausted':False}
    robot, robot_text=fetch(ORIGIN+'/robots.txt', timeout=min(7,max(1,budget)))
    result['robots_response']=robot
    # robots.txt is a public control file and can be retained. No HTML bodies are stored.
    result['robots_text']=robot_text if robot.get('status')==200 else ''
    rp=urllib.robotparser.RobotFileParser(); rp.parse(robot_text.splitlines())
    robot_known=robot.get('status')==200 and 'html' not in robot.get('content_type','').lower()
    queue=[ORIGIN+'/wp-sitemap.xml',ORIGIN+'/sitemap_index.xml']
    for line in robot_text.splitlines():
        if line.lower().startswith('sitemap:'): queue.append(line.split(':',1)[1].strip())
    seen=set(); discovered=[]
    while queue and len(seen)<10 and time.monotonic()<deadline-8:
        url=queue.pop(0)
        try: safe_url(url)
        except ValueError: continue
        if url in seen: continue
        seen.add(url); item,body=fetch(url); result['sitemaps'].append(item)
        if item.get('location'):
            queue.append(urllib.parse.urljoin(url,item['location']))
        if item.get('status')!=200 or item['truncated']: continue
        try: kind,urls=parse_sitemap(body)
        except (ET.ParseError, ValueError): item['parse_status']='invalid_xml'; continue
        item.update(kind=kind, loc_count=len(urls))
        if kind=='urlset':
            import re
            invalid=[]; present=0
            for entry in ET.fromstring(body):
                tags={child.tag.split('}')[-1]:(child.text or '').strip() for child in entry}
                if 'lastmod' not in tags: continue
                present+=1; value=tags['lastmod']
                try:
                    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)?',value):
                        raise ValueError('invalid W3C date shape')
                    datetime.fromisoformat(value.replace('Z','+00:00'))
                except ValueError: invalid.append({'url':tags.get('loc',''), 'lastmod':value})
            item.update(lastmod_present=present,invalid_lastmod_count=len(invalid),invalid_lastmod_examples=invalid[:20])
        for loc in urls:
            try: safe_url(loc)
            except ValueError: continue
            if kind=='sitemapindex': queue.append(loc)
            else: discovered.append(loc)
    result['sitemap_discovery_complete']=not queue
    result['discovered_urls']=list(dict.fromkeys(discovered))
    targets=list(dict.fromkeys([ORIGIN+p for p in SEEDS if p!='/robots.txt']+discovered))[:limit]
    for url in targets:
        if time.monotonic()>=deadline-8: result['budget_exhausted']=True; break
        item,body=fetch(url); head=Head()
        if 'html' in item.get('content_type','').lower(): head.feed(body)
        item.update(title=head.title.strip()[:180], robots_meta=head.robots, canonicals=head.canonicals,
                    listed_in_discovered_sitemaps=url in result['discovered_urls'],
                    robots_txt_allow={agent:rp.can_fetch(agent,url) if robot_known else None
                                      for agent in ('Googlebot','bingbot','*')})
        # Record redirect without following it: no unexpected remote host or unlimited chain.
        item['indexability_note']='HTTP/meta signals only; does not prove indexed or excluded by Google/Bing'
        result['pages'].append(item)
        time.sleep(.15)
    result['requested_page_limit']=limit; result['checked_pages']=len(result['pages'])
    result['http_status_counts']=dict(Counter(str(p['status']) for p in result['pages']))
    result['elapsed_seconds']=round(time.monotonic()-start,2)
    return result

def emit_annotations(result):
    """At most ten notices/step; compressed public metadata survives blocked blob downloads."""
    import base64
    import zlib
    public={k:v for k,v in result.items() if k not in ('robots_text','discovered_urls')}
    public['discovered_url_count']=len(result['discovered_urls'])
    # No raw HTML, mailbox data, dashboard identifiers, or credentials enter this path.
    encoded=base64.b64encode(zlib.compress(json.dumps(public,ensure_ascii=False).encode())).decode()
    chunks=[encoded[i:i+3000] for i in range(0,len(encoded),3000)]
    if len(chunks)>10: raise ValueError('Evidence exceeds annotation cap; use artifact')
    for index,chunk in enumerate(chunks):
        print(f'::notice title=SEO-evidence-{index+1}-of-{len(chunks)}::{chunk}')


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',required=True)
    ap.add_argument('--limit',type=int,default=35); ap.add_argument('--budget',type=int,default=130)
    ap.add_argument('--annotations',action='store_true')
    args=ap.parse_args()
    if not 1<=args.limit<=80 or not 15<=args.budget<=150: ap.error('limit 1..80; budget 15..150 seconds')
    result=audit(args.limit,args.budget)
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    if args.annotations: emit_annotations(result)
    print(json.dumps({k:result[k] for k in ('checked_pages','http_status_counts','elapsed_seconds','budget_exhausted')}))
    return 0
if __name__=='__main__': raise SystemExit(main())
