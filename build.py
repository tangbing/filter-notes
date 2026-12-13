"""Generate portable static HTML using the Python standard library."""
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json, os, re, shutil, sys

ROOT = Path(__file__).resolve().parent
PAGES = {
    'fit': (
        'Size chart', 'AeroPress Filter Sizes: Original, Go, Go Plus & XL',
        'Which AeroPress filter size do I need?',
        'Original, Go and Go Plus use Standard filters. Check the full AeroPress size chart for Clear, Premium, Steel, XL models and the Flow Control cap.',
        'Can you use the same filters in a Go Plus and an Original? Look up eight models and two filter sizes.',
    ),
    'compare': (
        'Taste & cleanup', 'AeroPress Paper vs. Metal Filters: Taste, Grit & Cleanup',
        'AeroPress paper vs. metal filters: what changes in the cup?',
        'Compare paper and stainless steel AeroPress filters for sediment, coffee oils, drip speed and cleanup. Try a two-cup taste test with the filters you own.',
        'What makes the last sip gritty? Compare the two materials and try a simple two-cup test.',
    ),
    'skip': (
        'Cost calculator', 'Is an AeroPress Metal Filter Worth It? Cost Calculator',
        'Is an AeroPress metal filter worth it?',
        'Enter your paper pack price, metal disc cost and weekly brews to see when a reusable AeroPress filter breaks even and when to keep using paper.',
        'How many brews before steel pays for itself? Calculate with your prices and the sheets you have left.',
    ),
    'aeropress-dripping': (
        'Troubleshooting', 'AeroPress Dripping Too Fast? How to Slow the Flow',
        'Why is my AeroPress dripping before I press?',
        'A few drops can be normal. See how much to expect in the mug and how to slow early AeroPress drip-through with a paper or metal filter.',
        'Is a teaspoon of early drip normal? Check the pour, grind and filter before replacing anything.',
    ),
}
NAMES = {
    'fit': 'Standard or XL?',
    'compare': 'Paper or metal?',
    'skip': 'Is steel worth it?',
    'aeropress-dripping': 'Dripping too fast?',
}
MODELS = {
    'Original':'standard', 'Go':'standard', 'Go Plus':'standard', 'Clear':'standard',
    'Premium':'standard', 'Steel':'standard', 'Original XL':'xl', 'Clear XL':'xl',
}
CHECKED = '2026-12-13'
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

    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT/'assets', out/'assets', dirs_exist_ok=True)
    # Keep the ownership file out of the sitemap and off unrelated hosts.
    proof = ROOT/'config/google6e8ff49423274063.html'
    if base == 'https://tangbing.github.io/filter-notes':
        shutil.copyfile(proof, out/proof.name)
    else:
        (out/proof.name).unlink(missing_ok=True)
    paths = {key: '/' + key + suffix for key in (*PAGES, 'editorial')}
    paths['index'] = '/'

    def page(slug, title, desc, body):
        url = base + paths[slug]
        canonical = f'<link rel="canonical" href="{esc(url)}">' if base else ''
        verification = f'<meta name="google-site-verification" content="{esc(verify,quote=True)}">' if verify and slug == 'index' else ''
        statement = '<p>' + DISC + '</p>' if active else ''
        script = '<script defer src="assets/guide.js"></script>' if slug in ('index','skip') else ''
        metadata = ''
        if base and slug in PAGES:
            data = {
                '@context': 'https://schema.org', '@type': 'Article',
                'headline': PAGES[slug][2], 'description': desc,
                'mainEntityOfPage': url, 'inLanguage': 'en-US',
                'author': {'@type':'Organization','name':'Filter Notes','url':base+paths['editorial']},
                'dateModified': CHECKED,
            }
            metadata = '<script type="application/ld+json">' + json.dumps(data) + '</script>'
        nav = ''
        for key,label in [('fit','Size chart'),('compare','Paper vs. metal'),('skip','Calculator'),('aeropress-dripping','Drip fixes')]:
            current = ' aria-current="page"' if key == slug else ''
            target = 'skip.html#calculator' if key == 'skip' else key + '.html'
            nav += f'<a href="{target}"{current}>{label}</a>'
        (out/(slug+'.html')).write_text(f'''<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Filter Notes</title>
<meta name="description" content="{esc(desc)}">
{canonical}{verification}{metadata}
<link rel="stylesheet" href="assets/style.css">
{script}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header>
  <nav class="wrap" aria-label="Primary">
    <a class="brand" href="index.html"><span class="mark" aria-hidden="true"></span>Filter Notes</a>
    <div class="links">{nav}</div>
  </nav>
</header>
{body}
<footer><div class="wrap"><p>Filter Notes · Independent coffee guides</p>
<a href="editorial.html">Our method &amp; disclosure</a>{statement}</div></footer>
</body>
</html>''',encoding='utf-8')

    cards = ''.join(
        f'<a class="card" href="{k}.html"><small>{v[0]}</small><b>{NAMES[k]}</b><p>{v[4]}</p></a>'
        for k,v in PAGES.items()
    )
    models = ''.join(f'<option value="{size}">{name}</option>' for name,size in MODELS.items())
    index = (ROOT/'content/index.html').read_text().replace('{{cards}}', cards).replace('{{models}}', models)
    page('index','AeroPress Filter Finder & Brewing Guides',
         'Find your AeroPress filter size by model, compare paper and metal, calculate the cost per brew and troubleshoot early drips.', index)

    for k,(category,title,heading,desc,_) in PAGES.items():
        content = re.sub(r'\{\{([\w-]+)\}\}',product,(ROOT/'content'/(k+'.html')).read_text())
        links = ''.join(f'<a href="{n}.html">{PAGES[n][2]}</a>' for n in PAGES if n != k)
        page(k,title,desc,f'''<main id="main" class="article">
  <article>
    <div class="kicker"><a href="index.html#guides">All guides</a><span>{category}</span></div>
    <h1>{heading}</h1>
    <div class="meta"><a href="editorial.html">Filter Notes</a> · Checked <time datetime="{CHECKED}">{date.fromisoformat(CHECKED):%b %d, %Y}</time></div>
    {content}
  </article>
  <aside class="related"><h2>More AeroPress guides</h2>{links}</aside>
</main>''')
    disclosure = (DISC + ' Paid links are marked next to the relevant product.' if active else 'There are currently no paid links on this site. Product links go to the manufacturer to check fit. We earn no commission on them.')
    page('editorial','Editorial policy and disclosure',
         'How Filter Notes checks brewer fit, calculates costs and separates recommendations from product facts.',
         f'''<main id="main" class="article">
  <span class="tag">Our method</span>
  <h1>How we write our guides</h1>
  <p>Filter Notes is an independent guide for US coffee brewers. We are not AeroPress and we do not sell filters.</p>
  <h2>What we verify</h2>
  <p>We use questions from coffee drinkers to decide what to cover. For fit and brewing advice we check the <a href="{FAQ}">AeroPress FAQ</a>, product pages and manufacturer support articles. A date on a guide marks its last editorial check, not a live inventory check.</p>
  <h2>Advice, not a lab test</h2>
  <p>We distinguish manufacturer descriptions from our suggestions. The two-cup comparison is a test you can try yourself, not a claim that we sampled the products. If we cannot match a model to a size, we suggest checking with the manufacturer first.</p>
  <h2>Where the numbers come from</h2>
  <p>The <a href="skip.html#calculator">break-even calculator</a> starts with illustrative prices, not retail quotes. It shows both paper consumed and whole packs bought. The <a href="aeropress-dripping.html#normal">drip table</a> converts a manufacturer guideline into approximate amounts, not measured test results.</p>
  <p>The size finder and calculator run in your browser. We do not send your model or price inputs to a server.</p>
  <h2>How links work</h2><p>{disclosure}</p>
</main>''')

    (out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+base+'/sitemap.xml\n' if base else ''))
    sm = out/'sitemap.xml'
    if base:
        urls = []
        for key,path in paths.items():
            modified = f'<lastmod>{CHECKED}</lastmod>' if key in PAGES else ''
            urls.append(f'<url><loc>{esc(base+path)}</loc>{modified}</url>')
        sm.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(urls)+'\n</urlset>\n')
    elif sm.exists():
        sm.unlink()
    return active

if __name__ == '__main__':
    active = build(ROOT/'dist', json.loads((ROOT/'config/products.json').read_text()),os.getenv('SITE_ORIGIN',''),os.getenv('GSC_VERIFICATION',''))
    print(f'Built {len(PAGES)+2} pages in {ROOT/"dist"}; {len(active)} verified affiliate products.')
