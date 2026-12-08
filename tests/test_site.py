import json, re, tempfile, unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from datetime import date
from xml.etree.ElementTree import parse
from build import build, ROOT, DISC

class Doc(HTMLParser):
    def __init__(self,s):
        super().__init__(); self.nodes=[]; self.feed(s)
    def handle_starttag(self,tag,attrs): self.nodes.append((tag,dict(attrs)))

class Site(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.out=Path(tmp.name); self.c=json.loads((ROOT/'config/products.json').read_text())
        # Isolate fixtures from the operator's eventual live catalog.
        self.c['amazon_tracking_id']=''
        for p in self.c['products'].values():
            p.update(amazon_url='',verified_asin='',verified_on='')
    def html(self,name): return (self.out/(name+'.html')).read_text()
    def enable(self,k):
        self.c['amazon_tracking_id']='example-20'
        self.c['products'][k].update(amazon_url='https://www.amazon.com/test/dp/B000000001/ref=abc?tag=example-20',verified_asin='B000000001',verified_on=date.today().isoformat())
    def test_links_assets_fragments_off(self):
        self.assertEqual(build(self.out,self.c),set())
        pages=list(self.out.glob('*.html')); self.assertEqual(len(pages),5)
        for p in pages:
            html=p.read_text()
            self.assertNotIn('amazon.com',html); self.assertNotIn(DISC,html); self.assertNotIn('{{',html)
            nodes=Doc(html).nodes
            self.assertEqual(sum(t=='h1' for t,a in nodes),1)
            for _,a in nodes:
                u=urlsplit(a.get('href',a.get('src','')))
                if u.scheme: continue
                dest=self.out/u.path if u.path else p
                self.assertTrue(dest.is_file(), str(dest))
                if u.fragment: self.assertIn('id="'+u.fragment+'"',dest.read_text())
    def test_buyer_routes(self):
        build(self.out,self.c)
        fit=self.html('fit')
        self.assertRegex(fit,r'Go · Go Plus</td><td><a href="#standard">Standard')
        self.assertRegex(fit,r'Original XL · Clear XL</td><td><a href="#xl">XL')
        self.assertNotIn('standard-paper',fit.split('id="xl"')[1])
        self.assertIn('xl-paper',fit.split('id="xl"')[1])
        self.assertNotIn('data-product=',self.html('skip'))
        self.assertIn('fit.html#xl',self.html('skip'))
    def test_partial_activation_and_rollback(self):
        self.enable('standard-steel')
        self.assertEqual(build(self.out,self.c),{'standard-steel'})
        self.assertEqual(self.html('compare').count('rel="sponsored"'),1)
        self.assertIn('(paid link)',self.html('compare')); self.assertIn(DISC,self.html('editorial'))
        self.assertNotIn('rel="sponsored"',self.html('skip'))
        self.c['products']['standard-steel']['amazon_url']=''
        self.assertFalse(build(self.out,self.c))
        self.assertNotIn(DISC,self.html('editorial'))
    def test_bad_config_falls_back_per_product(self):
        self.enable('standard-paper'); self.enable('xl-paper')
        p=self.c['products']['xl-paper']
        for key,value in [('amazon_url','https://example.org/dp/B000000001?tag=example-20'),('verified_asin','B000000002'),('verified_on','2099-12-31'),('amazon_url','https://www.amazon.com/dp/B000000001?tag=other-20')]:
            with self.subTest(key=key,value=value):
                orig=p[key];p[key]=value
                self.assertEqual(build(self.out,self.c),{'standard-paper'})
                self.assertIn('Check fit on AeroPress: XL paper filters',self.html('fit'))
                p[key]=orig
    def test_production_seo_and_preview_rebuild(self):
        build(self.out,self.c,'https://example.org','test-token')
        self.assertEqual(len(parse(self.out/'sitemap.xml').getroot()),5)
        self.assertIn('https://example.org/sitemap.xml',(self.out/'robots.txt').read_text())
        self.assertIn('google-site-verification',self.html('index'))
        build(self.out,self.c)
        self.assertFalse((self.out/'sitemap.xml').exists()); self.assertNotIn('test-token',self.html('index'))

if __name__=='__main__': unittest.main()
