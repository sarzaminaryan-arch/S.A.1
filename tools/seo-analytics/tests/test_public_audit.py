import importlib.util
import pathlib
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('public_audit', pathlib.Path(__file__).parents[1]/'public_audit.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class AuditTests(unittest.TestCase):
    def test_origin_and_query_restrictions(self):
        for url in ['http://sarzaminaryan.ir/','https://sarzaminaryan.ir.evil.test/','https://localhost/',
                    'https://sarzaminaryan.ir/?token=secret','https://user@sarzaminaryan.ir/']:
            with self.assertRaises(ValueError): m.safe_url(url)
        self.assertEqual(m.safe_url(m.ORIGIN+'/city/andika/'),m.ORIGIN+'/city/andika/')
    def test_meta_attribute_order_and_duplicates(self):
        p=m.Head();p.feed('<meta content="noindex" name="Googlebot"><link href="/a" rel="canonical">'
                          '<link rel="canonical" href="/b"><title>A &amp; B</title>')
        self.assertEqual(p.robots,[{'agent':'googlebot','content':'noindex'}])
        self.assertEqual(p.canonicals,['/a','/b']);self.assertEqual(p.title,'A & B')
    def test_annotations_round_trip_and_ten_notice_cap(self):
        import io,json,base64,zlib
        from contextlib import redirect_stdout
        result={'robots_text':'do not include raw body','discovered_urls':[m.ORIGIN+'/'],
                'pages':[{'url':m.ORIGIN+'/','location':'%\n::error::not a command'}]}
        out=io.StringIO()
        with redirect_stdout(out):m.emit_annotations(result)
        lines=out.getvalue().splitlines()
        self.assertLessEqual(len(lines),10)
        payload=''.join(line.split('::',2)[2] for line in lines)
        restored=json.loads(zlib.decompress(base64.b64decode(payload)))
        self.assertEqual(restored['pages'],result['pages'])
        self.assertNotIn('robots_text',restored)
        self.assertEqual(restored['discovered_url_count'],1)

    def test_xml_namespace_and_type(self):
        kind, urls=m.parse_sitemap('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://sarzaminaryan.ir/</loc></url></urlset>')
        self.assertEqual(kind,'urlset');self.assertEqual(urls,[m.ORIGIN+'/'])
        with self.assertRaises(ValueError): m.parse_sitemap('<html/>')
    def test_bounded_audit_never_stores_html_or_proves_indexed(self):
        def fake(url,**kw):
            if url.endswith('/robots.txt'): return {'status':200,'content_type':'text/plain','url':url},'User-agent: *\nDisallow: /city/'
            if url.endswith('.xml'): return {'status':200,'truncated':False,'url':url},'<urlset><url><loc>https://sarzaminaryan.ir/city/andika/</loc><lastmod>0000-00-00</lastmod></url></urlset>'
            return {'status':200,'content_type':'text/html','url':url},'<title>Public</title><meta name="robots" content="noindex">'
        with patch.object(m,'fetch',fake),patch.object(m.time,'sleep'):
            r=m.audit(limit=2,budget=30)
        self.assertEqual(r['checked_pages'],2);self.assertEqual(r['site_writes'],0)
        self.assertFalse(r['pages'][1]['robots_txt_allow']['Googlebot'])
        self.assertNotIn('<title>',str(r));self.assertIn('NOT search-engine',r['scope'])
        self.assertEqual(r['sitemaps'][0]['invalid_lastmod_count'],1)
        self.assertEqual(r['sitemaps'][0]['lastmod_present'],1)
if __name__=='__main__': unittest.main()
