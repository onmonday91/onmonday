"""Builds the On Monday site into public/ from src/.

Run:  python3 build.py
Then upload the changed files in public/ (or the whole repository) to GitHub.
"""
import datetime, hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = "https://onmonday.net"

LOGO = (SRC / "partials/logo.svg").read_text().strip()
HEADER = (SRC / "partials/header.html").read_text().replace("{{LOGO}}", LOGO)
FOOTER = (SRC / "partials/footer.html").read_text().replace("{{LOGO}}", LOGO)

BOARD = """<div class="board" role="table" aria-label="Sample order board">
  <div class="board-top"><b>Orders this week</b><span>Updated 2 minutes ago</span></div>
  <table>
    <thead><tr><th>Job</th><th class="hide-xs">Customer</th><th class="hide-s">Stage</th><th>Due</th><th>Status</th></tr></thead>
    <tbody>
      <tr><td><span class="id">J-2041</span><br>Double steel gate</td><td class="hide-xs">Hartley Homes</td><td class="hide-s">Welding</td><td class="due">16 Dec</td><td><span class="tag tag-ok">On track</span></td></tr>
      <tr><td><span class="id">J-2042</span><br>Store fixtures, 24 units</td><td class="hide-xs">Brightway Retail</td><td class="hide-s">Finishing</td><td class="due">18 Dec</td><td><span class="tag tag-wait">Awaiting artwork</span></td></tr>
      <tr><td><span class="id">J-2043</span><br>Limestone surround</td><td class="hide-xs">Oakridge Build</td><td class="hide-s">Templating</td><td class="due">15 Dec</td><td><span class="tag tag-late">Late</span></td></tr>
      <tr><td><span class="id">Q-1187</span><br>Fence panels, 40 m</td><td class="hide-xs">Greenway Parks</td><td class="hide-s">Quote drafted</td><td class="due">Today</td><td><span class="tag tag-new">Check and send</span></td></tr>
    </tbody>
  </table>
  <div class="board-note">Sample data</div>
</div>"""


def ver(rel):
    return hashlib.md5((OUT / rel).read_bytes()).hexdigest()[:8]


def meta_of(text):
    m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    return (json.loads(m.group(1)), text[m.end():]) if m else ({}, text)


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(items)]}


def page(path, title, description, body, ld=None, og_type="website"):
    url = SITE + "/" + path
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (ld or []))
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="On Monday">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={ver('assets/css/site.css')}">
<script src="/assets/js/site.js?v={ver('assets/js/site.js')}" defer></script>
{lds}</head>
<body>
{HEADER}
<main id="main">
{body}
</main>
{FOOTER}
</body>
</html>
"""
    target = OUT / path / "index.html" if path else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)
    return url


urls = []

# Home
ICONS = json.loads((SRC / "partials" / "icons.json").read_text())
def icon(name):
    return f'<svg viewBox="0 0 48 48" aria-hidden="true">{ICONS[name]}</svg>'
def icons_in(text):
    return re.sub(r"\{\{ICON:([a-z]+)\}\}", lambda m: icon(m.group(1)), text)
ART_ICON = {"does-ai-save-time-and-money": ("t-sand", "aicost"), "monday-com-alongside-jobboss": ("t-blue", "link"),
            "schedule-production-without-an-erp": ("t-green", "schedule")}
def home_articles():
    ms = [meta_of(p.read_text())[0] for p in sorted((SRC / "articles").glob("*.html"))]
    ms.sort(key=lambda m: m["date"], reverse=True)
    lis = ""
    for m in ms[:3]:
        tint, ico = ART_ICON.get(m["slug"], ("t-peach", "quote"))
        lis += (f'<li><a class="art-card" href="/articles/{m["slug"]}/">'
                f'<b>{html.escape(m["title"])}</b><span class="art-meta">{m["read"]}</span></a></li>')
    return f'<ul class="art-row">{lis}</ul>'

home = "".join(p.read_text() for p in sorted((SRC / "home").glob("*.html"))).replace("{{BOARD}}", BOARD).replace("{{ARTICLES}}", home_articles())
home = icons_in(home)
faq = [{"@type": "Question", "name": html.unescape(re.sub("<.*?>", "", q)), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<.*?>", "", a))}}
       for q, a in re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", home)]
org = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "On Monday", "url": SITE + "/",
       "logo": SITE + "/favicon.svg", "image": SITE + "/og.png",
       "description": "Automation and AI for made-to-order manufacturers: enquiry intake, AI quoting and estimating, production scheduling and shop-floor updates, built on monday.com.",
       "founder": {"@type": "Person", "name": "Mike Basa", "jobTitle": "Founder and systems architect", "sameAs": ["https://www.linkedin.com/in/mikebasa/", "https://www.upwork.com/freelancers/~01625ba73fd435293d"]},
       "email": "mike@onmonday.net", "address": {"@type": "PostalAddress", "addressLocality": "Cape Town", "addressCountry": "ZA"}, "sameAs": ["https://www.linkedin.com/in/mikebasa/", "https://www.upwork.com/freelancers/~01625ba73fd435293d"]}
urls.append(page("", "On Monday | Automation and AI for made-to-order manufacturers",
                 "We take the repetitive admin off made-to-order manufacturers with AI quoting, production scheduling and shop-floor updates, in one system on monday.com.",
                 home, [org, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}]))

# Pages
SOLS = [("solutions/enquiry-intake/", "Enquiry intake", "intake", "t-sand"),
        ("solutions/quoting-and-estimating/", "AI quoting and estimating", "quote", "t-peach"),
        ("solutions/production-scheduling/", "Production scheduling", "schedule", "t-blue"),
        ("solutions/shop-floor-updates/", "Shop-floor updates", "floor", "t-green")]
CORE = "solutions/order-to-delivery-system/"
def other_solutions(path):
    if path == CORE:
        lis = "".join(f'<li><a href="/{p}"><span class="tile tile-s {c}" aria-hidden="true">{icon(i)}</span><b>{n}</b><span class="arr" aria-hidden="true"></span></a></li>' for p, n, i, c in SOLS)
        return f'<div class="others"><h3 class="addons-h">Solutions you can add to it</h3><ul class="addon-row four">{lis}</ul></div>'
    lis = "".join(f'<li><a href="/{p}"><span class="tile tile-s {c}" aria-hidden="true">{icon(i)}</span><b>{n}</b><span class="arr" aria-hidden="true"></span></a></li>'
                  for p, n, i, c in SOLS if p != path)
    return f'<div class="others"><h3 class="addons-h">Other solutions</h3><ul class="addon-row three">{lis}</ul></div>'
names = {"solutions/order-to-delivery-system/": "Order-to-delivery system", "case-studies/": "Case studies", "solutions/enquiry-intake/": "Enquiry intake", "solutions/quoting-and-estimating/": "AI quoting and estimating", "solutions/production-scheduling/": "Production scheduling",
         "solutions/shop-floor-updates/": "Shop-floor updates", "system-audit/": "System Audit", "about/": "About"}
for p in sorted((SRC / "pages").glob("*.html")):
    m, body = meta_of(p.read_text())
    path = m["path"]
    body = icons_in(body.replace("{{BOARD}}", BOARD))
    if path.startswith("solutions/"):
        anchor = '<p class="proof-line">' if '<p class="proof-line">' in body else '<div class="next">'
        body = body.replace(anchor, other_solutions(path) + anchor, 1)
    ld = []
    if path.startswith("solutions/"):
        ld.append(crumbs([("On Monday", "/"), ("Solutions", "/#solutions"), (names[path], "/" + path)]))
        ld.append({"@context": "https://schema.org", "@type": "Service", "name": names[path], "description": m["description"],
                   "provider": {"@type": "ProfessionalService", "name": "On Monday", "url": SITE + "/"}})
    else:
        ld.append(crumbs([("On Monday", "/"), (names[path], "/" + path)]))
        if path == "about/":
            ld.append({"@context": "https://schema.org", "@type": "Person", "name": "Mike Basa", "jobTitle": "Founder and systems architect",
                       "worksFor": {"@type": "ProfessionalService", "name": "On Monday", "url": SITE + "/"}})
        if path == "system-audit/":
            ld.append({"@context": "https://schema.org", "@type": "Service", "name": "System Audit", "description": m["description"],
                       "provider": {"@type": "ProfessionalService", "name": "On Monday"},
                       "offers": {"@type": "Offer", "price": "390", "priceCurrency": "USD"}})
    page_faq = [{"@type": "Question", "name": html.unescape(re.sub("<.*?>", "", q)), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<.*?>", "", a))}}
                for q, a in re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", body)]
    if page_faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": page_faq})
    urls.append(page(path, m["title"] + " | On Monday", m["description"], body, ld))

# Articles
ART_IMG = {
    "does-ai-save-time-and-money": "A welder joining the bars of a metal gate panel in a workshop",
    "monday-com-alongside-jobboss": "CNC machining centres in a bright machine shop",
    "schedule-production-without-an-erp": "Two people moving panels between machines in a joinery workshop",
}
def art_banner(slug):
    alt = ART_IMG.get(slug)
    if not alt: return ""
    b = f"/assets/img/art-{slug}"
    return (f'<figure class="art-banner"><img src="{b}-1600.webp" srcset="{b}-800.webp 800w, {b}-1600.webp 1600w" '
            f'sizes="(max-width: 1160px) 100vw, 1120px" width="1600" height="560" alt="{html.escape(alt)}" fetchpriority="high"></figure>')
arts = []
pending = []
for p in sorted((SRC / "articles").glob("*.html")):
    m, body = meta_of(p.read_text())
    d = datetime.date.fromisoformat(m["date"])
    nice = f"{d.day} {d.strftime('%B %Y')}"
    arts.append((m, nice))
    art = f"""<article class="article"><div class="wrap">
<p class="crumb"><a href="/">On Monday</a> / <a href="/articles/">Articles</a></p>
<h1 class="h1" style="margin-top:14px">{html.escape(m['title'])}</h1>
<p class="meta">By Mike Basa, {nice}. {m['read']}.</p>
{art_banner(m['slug'])}
<div class="article-body">{icons_in(body)}</div>
{{{{RELATED:{m['slug']}}}}}
<div class="next no-print"><p>Want to see how this would work in your shop? Book a free 30-minute call with Mike. We go through how an order moves through your business today and tell you whether a System Audit makes sense.</p>
<div class="actions"><a class="btn btn-primary" href="/#book" data-book>Book a free 30-minute call</a><a class="text-link" href="/system-audit/">About the System Audit</a></div></div>
</div></article>"""
    ld = [crumbs([("On Monday", "/"), ("Articles", "/articles/"), (m["title"], f"/articles/{m['slug']}/")]),
          {"@context": "https://schema.org", "@type": "Article", "headline": m["title"], "description": m["description"],
           "datePublished": m["date"], "author": {"@type": "Person", "name": "Mike Basa", "url": SITE + "/about/"},
           "publisher": {"@type": "Organization", "name": "On Monday", "logo": {"@type": "ImageObject", "url": SITE + "/og.png"}},
           "mainEntityOfPage": f"{SITE}/articles/{m['slug']}/", "image": SITE + (f"/assets/img/art-{m['slug']}-1600.webp" if m['slug'] in ART_IMG else "/og.png")}]
    pending.append((m, art, ld))

arts.sort(key=lambda x: x[0]["date"], reverse=True)
def art_card(m, nice=None, desc=False):
    tint, ico = ART_ICON.get(m["slug"], ("t-peach", "quote"))
    d = f'<p>{html.escape(m["description"])}</p>' if desc else ""
    meta = f'{nice}. {m["read"]}' if nice else m["read"]
    return (f'<li><a class="art-card" href="/articles/{m["slug"]}/">'
            f'<b>{html.escape(m["title"])}</b>{d}<span class="art-meta">{meta}</span></a></li>')
for m, art, ld in pending:
    rel = "".join(art_card(o) for o, _ in arts if o["slug"] != m["slug"])
    art = art.replace("{{RELATED:" + m["slug"] + "}}", f'<div class="related no-print"><h2 class="addons-h">More articles</h2><ul class="art-row two">{rel}</ul></div>')
    urls.append(page(f"articles/{m['slug']}/", m["title"] + " | On Monday", m["description"], art, ld, "article"))
cards = "".join(art_card(m, nice, True) for m, nice in arts)
listing = f"""<section class="page-head"><div class="wrap"><p class="crumb"><a href="/">On Monday</a> / Articles</p>
<h1 class="h1">Articles for <span class="nw">made-to-order</span> manufacturers</h1>
<p class="lead">Practical notes on quoting, scheduling, deliveries and invoicing in a small manufacturing business.</p>
<figure class="art-banner"><img src="/assets/img/art-index-1400.webp" srcset="/assets/img/art-index-800.webp 800w, /assets/img/art-index-1400.webp 1400w" sizes="(max-width: 1160px) 100vw, 1120px" width="1400" height="490" alt="A laser cutter cutting a steel sheet" fetchpriority="high"></figure></div></section>
<section class="section alt"><div class="wrap"><ul class="art-row list">{cards}</ul></div></section>"""
urls.append(page("articles/", "Articles for made-to-order manufacturers | On Monday",
                 "Practical articles on quoting, scheduling, deliveries and invoicing for small made-to-order manufacturers.", listing,
                 [crumbs([("On Monday", "/"), ("Articles", "/articles/")])]))

# 404
nf = """<section class="page-head"><div class="wrap"><h1 class="h1">This page could not be found</h1>
<p class="lead">The link may be out of date. You can go back to the home page or read the articles.</p>
<div class="actions"><a class="btn btn-primary" href="/">Go to the home page</a><a class="text-link" href="/articles/">Read the articles</a></div></div></section>"""
page("404-page/", "Page not found | On Monday", "This page could not be found.", nf)
(OUT / "404.html").write_text((OUT / "404-page/index.html").read_text().replace(f'<link rel="canonical" href="{SITE}/404-page/">\n', ""))
for f in (OUT / "404-page").iterdir():
    f.unlink()
(OUT / "404-page").rmdir()

today = datetime.date.today().isoformat()
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("built", len(urls), "pages")
