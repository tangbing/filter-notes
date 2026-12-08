"""Generate portable static HTML using the Python standard library."""
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json, os, re, shutil, sys

ROOT = Path(__file__).resolve().parent
PAGES = {
    'fit': ('Fit guide', 'Which AeroPress Filter Size Fits My Brewer: Standard or XL?', 'Match your model name to the right filter. Go Plus takes Standard, while Original XL and Clear XL take XL.'),
    'compare': ('Material guide', 'AeroPress Paper vs. Stainless Steel: Which Standard Filter Should You Buy?', 'Compare two Standard filters by cup texture, cleanup and the supplies you need for your next brew.'),
    'skip': ('Buying advice', 'Do You Need an AeroPress Metal Filter? Three Reasons to Skip It', 'Keep your paper, skip an unwanted chore, or catch a size mismatch before checkout.'),
}
NAMES = {'fit':'Which size fits?', 'compare':'Paper or steel?', 'skip':'Should I skip it?'}
DISC = 'As an Amazon Associate I earn from qualifying purchases.'
FAQ = 'https://aeropress.com/pages/faq'
KEYS = {'standard-paper','xl-paper','standard-steel'}

def verified(p, tag):
    url, asin = p['amazon_url'], p['verified_asin']
    if not url or not re.fullmatch(r'[a-zA-Z0-9_-]+-20', tag) or not re.fullmatch(r'[A-Z0-9]{10}', asin):
        return False
    try:
        u = urlsplit(url)
        day = date.fromisoformat(p['verified_on'])
        return (u.scheme == 'https' and u.netloc in ('www.amazon.com','amazon.com') and
                bool(re.fullmatch(r'(?:/[A-Za-z0-9_-]+)?/dp/' + asin + r'(?:/ref=[A-Za-z0-9_-]+)?/?', u.path)) and parse_qs(u.query).get('tag') == [tag] and
                not u.fragment and day <= date.today())
    except ValueError:
        return False

def build(out, config, base='', verify=''):
    products, tag = config['products'], config['amazon_tracking_id']
    if set(products) != KEYS:
        raise ValueError('Expected exactly the three catalog entries')
    base = base.rstrip('/')
    if base and not re.fullmatch(r'https://[a-zA-Z0-9.-]+(?:/[a-zA-Z0-9_-]+)*', base):
        raise ValueError('SITE_ORIGIN must be an HTTPS site URL')
    suffix = '.html' if urlsplit(base).hostname and urlsplit(base).hostname.endswith('.github.io') else ''
    active = {k for k,v in products.items() if verified(v,tag)}
    for k, v in products.items():
        if v['amazon_url'] and k not in active:
            print('Manufacturer fallback: verify ' + k, file=sys.stderr)

    def product(m):
        k = m.group(1)
        p = products[k]
        name = esc(p['label'])
        if k in active:
            return f'<div class="product" data-product="{k}"><p class="disclose">We may earn a commission on qualifying purchases through this link.</p><a rel="sponsored" href="{esc(p["amazon_url"],quote=True)}">View {name} on Amazon (paid link)</a></div>'
        return f'<p class="product" data-product="{k}"><a href="{esc(p["manufacturer"],quote=True)}">Check fit on AeroPress: {name}</a></p>'

    out.mkdir(parents=True,exist_ok=True)
    shutil.copytree(ROOT/'assets',out/'assets',dirs_exist_ok=True)
    def page(slug,title,desc,body):
        path = '/' if slug == 'index' else '/'+slug+suffix
        canonical = f'<link rel="canonical" href="{esc(base+path)}">' if base else ''
        verification = f'<meta name="google-site-verification" content="{esc(verify,quote=True)}">' if verify and slug == 'index' else ''
        statement = '<p>'+DISC+'</p>' if active else ''
        (out/(slug+'.html')).write_text(f'''<!doctype html>
<html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Filter Notes</title><meta name="description" content="{esc(desc,quote=True)}">{canonical}{verification}<link rel="stylesheet" href="assets/style.css"></head><body>
<a class="skip" href="#main">Skip to content</a><header><nav class="wrap" aria-label="Primary"><a class="brand" href="index.html"><span class="mark" aria-hidden="true"></span>Filter Notes</a><div class="links"><a href="index.html#guides">Guides</a><a href="editorial.html">Our method</a></div></nav></header>
{body}<footer><div class="wrap"><p>Filter Notes · Independent coffee gear guides</p><a href="editorial.html">Editorial policy &amp; disclosure</a>{statement}</div></footer></body></html>''',encoding='utf-8')

    cards = ''.join(f'<a class="card" href="{k}.html"><small>{v[0]}</small><b>{NAMES[k]}</b><p>{v[2]}</p></a>' for k,v in PAGES.items())
    page('index','AeroPress filter field guide','Independent fit and material guides for AeroPress owners. Find the right size, compare paper and steel, or keep what you have.',f'''
<main id="main" class="wrap"><section class="hero"><div><span class="tag">Coffee gear field guide</span><h1>A better fit for<br>your daily brew.</h1><p>Before buying AeroPress filters, check your brewer size. Then decide what you want in the cup — or whether you need to buy anything at all.</p><a class="action" href="fit.html">Find my filter size</a></div><figure class="plate"><img src="assets/filter-study.svg" width="440" height="254" style="width:100%;height:auto;display:block" alt="Illustration comparing a paper filter’s fibers and a steel filter’s perforated surface"><figcaption>Material study · Paper &amp; stainless steel · Not to scale</figcaption></figure></section><section class="guides" id="guides"><h2>What are you deciding?</h2><div class="cards">{cards}</div></section></main>''')
    for k,(category,title,desc) in PAGES.items():
        content = re.sub(r'\{\{([\w-]+)\}\}',product,(ROOT/'content'/(k+'.html')).read_text())
        links = ''.join(f'<a href="{n}.html">{NAMES[n]}</a>' for n in PAGES if n != k)
        page(k,title,desc,f'<main id="main" class="article"><a class="crumb" href="index.html#guides">All guides</a><article><span class="tag">{category}</span><h1>{title}</h1><span class="meta">Manufacturer sources checked · December 8, 2026</span>{content}</article><aside class="related"><strong>Related decisions</strong>{links}</aside></main>')
    disclosure = (DISC + ' Paid links are marked next to the relevant product.' if active else 'There are currently no paid links on this site. Product links go to the manufacturer to check fit. We earn no commission on them.')
    page('editorial','Editorial policy and disclosure','How Filter Notes checks fit, separates recommendations from product facts and labels paid links.',f'''<main id="main" class="article"><span class="tag">Our method</span><h1>Editorial policy &amp; disclosure</h1><p>Filter Notes is an independent guide for US readers. We are not AeroPress and we do not sell filters.</p><h2>How we check a claim</h2><p>We match model names and sizes against the <a href="{FAQ}">AeroPress filter FAQ</a> and the manufacturer’s product pages. Each guide shows its last source check. Where a listing or a model name is ambiguous, our recommendation is to confirm the model before buying.</p><h2>Advice, not a taste test</h2><p>Material and fit claims come from the manufacturer. The trade-offs about cleanup and whether to buy are our editorial judgments, not results from hands-on testing. We do not publish live prices or promise savings.</p><h2>How links work</h2><p>{disclosure}</p><p>Whether a product earns commission does not change its size or our recommendation to keep equipment that already suits you.</p></main>''')
    paths = ['/'] + ['/'+k+suffix for k in (*PAGES, 'editorial')]
    (out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+base+'/sitemap.xml\n' if base else ''))
    sm = out/'sitemap.xml'
    if base:
        sm.write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+p+'</loc></url>' for p in paths)+'</urlset>')
    elif sm.exists():
        sm.unlink()
    return active

if __name__ == '__main__':
    active = build(ROOT/'dist', json.loads((ROOT/'config/products.json').read_text()),os.getenv('SITE_ORIGIN',''),os.getenv('GSC_VERIFICATION',''))
    print(f'Built 5 pages in {ROOT/"dist"}; {len(active)} verified affiliate products.')
