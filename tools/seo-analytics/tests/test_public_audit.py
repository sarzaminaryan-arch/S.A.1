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
    def test_annotations_escape_workflow_commands(self):
        import io
        from contextlib import redirect_stdout
        result={'collected_utc':'now','origin':m.ORIGIN,'scope':'public','site_writes':0,
                'checked_pages':0,'http_status_counts':{},'elapsed_seconds':0,'budget_exhausted':False,
                'sitemap_discovery_complete':True,'robots_response':{'location':'%\n::error::not a command'},
                'sitemaps':[],'pages':[]}
        out=io.StringIO()
        with redirect_stdout(out):m.emit_annotations(result)
        self.assertEqual(len(out.getvalue().splitlines()),2)
        self.assertIn('%25',out.getvalue())

    def test_xml_namespace_and_type(self):
        kind, urls=m.parse_sitemap('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://sarzaminaryan.ir/</loc></url></urlset>')
        self.assertEqual(kind,'urlset');self.assertEqual(urls,[m.ORIGIN+'/'])
        with self.assertRaises(ValueError): m.parse_sitemap('<html/>')
    def test_bounded_audit_never_stores_html_or_proves_indexed(self):
        def fake(url,**kw):
            if url.endswith('/robots.txt'): return {'status':200,'content_type':'text/plain','url':url},'User-agent: *\nDisallow: /city/'
            if url.endswith('.xml'): return {'status':200,'truncated':False,'url':url},'<urlset><url><loc>https://sarzaminaryan.ir/city/andika/</loc></url></urlset>'
            return {'status':200,'content_type':'text/html','url':url},'<title>Public</title><meta name="robots" content="noindex">'
        with patch.object(m,'fetch',fake),patch.object(m.time,'sleep'):
            r=m.audit(limit=2,budget=30)
        self.assertEqual(r['checked_pages'],2);self.assertEqual(r['site_writes'],0)
        self.assertFalse(r['pages'][1]['robots_txt_allow']['Googlebot'])
        self.assertNotIn('<title>',str(r));self.assertIn('NOT search-engine',r['scope'])
if __name__=='__main__': unittest.main()
