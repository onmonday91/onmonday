"""Builds the On Monday site into public/ from src/.

Run:  python3 build.py
Then upload the contents of public/ (or the whole repository) to GitHub.
"""
import html, json, pathlib, re, datetime, hashlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = "https://onmonday.net"
def ver(rel):
    return hashlib.md5((OUT / rel).read_bytes()).hexdigest()[:8]



LOGO = (SRC / "partials/logo.svg").read_text().strip()
HEADER = (SRC / "partials/header.html").read_text().replace("{{LOGO}}", LOGO)
FOOTER = (SRC / "partials/footer.html").read_text().replace("{{LOGO}}", LOGO)


def img(name, alt, w, h, eager=False, sizes="(max-width: 900px) 100vw, 50vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'src="/assets/img/{name}-1400.webp" srcset="/assets/img/{name}-800.webp 800w, '
            f'/assets/img/{name}-1400.webp 1400w" sizes="{sizes}"')


IMG = {
    'src="{{IMG_HERO}}"': img("hero", "", 1400, 933, True),
    'src="{{IMG_LASER}}"': img("laser", "", 1400, 921),
    'src="{{IMG_FLOOR}}"': img("floor", "", 1400, 933),
}


def meta_of(text):
    m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    return (json.loads(m.group(1)), text[m.end():]) if m else ({}, text)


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
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={ver('assets/css/site.css')}">
<script src="/assets/js/site.js?v={ver('assets/js/site.js')}"></script>
{lds}</head>
<body>
{HEADER}
<main>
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


def fill(text):
    for k, v in IMG.items():
        text = text.replace(k, v)
    return re.sub(r"<!--(?!meta).*?-->\n?", "", text, flags=re.S)


urls = []

# Home
sections = [fill(p.read_text()) for p in sorted((SRC / "home").glob("*.html"))]
faq_src = (SRC / "home/09-faq.html").read_text()
faq = [{"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a)}}
       for q, a in re.findall(r"<summary>(.*?)<i></i></summary><p>(.*?)</p>", faq_src)]
org = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "On Monday", "url": SITE + "/",
       "logo": SITE + "/favicon.svg", "image": SITE + "/og.png",
       "description": "Order-to-delivery systems on monday.com for made-to-order manufacturers in the US and UK.",
       "areaServed": ["United States", "United Kingdom"],
       "founder": {"@type": "Person", "name": "Mike Basa", "jobTitle": "Founder and systems architect"}}
urls.append(page("", "On Monday | Order systems for made-to-order manufacturers",
                 "We set up monday.com so the office, the shop floor and your customers can see where every job stands, from quote to invoice. For US and UK made-to-order manufacturers.",
                 "".join(sections), [org, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}]))

# Pages
for p in sorted((SRC / "pages").glob("*.html")):
    m, body = meta_of(p.read_text())
    urls.append(page(m["path"], m["title"] + " | On Monday", m["description"], fill(body)))

# Articles
arts = []
for p in sorted((SRC / "articles").glob("*.html")):
    m, body = meta_of(p.read_text())
    d = datetime.date.fromisoformat(m["date"])
    nice = f"{d.day} {d.strftime('%B %Y')}"
    arts.append((m, nice))
    cta = ('<div class="om-card om-ap-cta om-noprint"><p>Want to see how this would work in your shop? Book a free 30-minute call with Mike. '
           'We go through how an order moves through your business today and tell you whether a Systems Review makes sense.</p>'
           '<div><a class="om-btn om-dark" href="/#om-book" data-om-go="om-book" data-book>Book a free 30-minute call</a>'
           '<a class="om-btn om-ghost" href="/systems-review/">About the Systems Review</a></div></div>')
    art_body = f"""<article class="om om-ap"><div class="om-in om-band om-ap-in">
<header class="om-ap-head"><p class="om-crumb"><a href="/">On Monday</a> / <a href="/articles/">Articles</a></p>
<h1>{html.escape(m['title'])}</h1><p class="om-ap-meta">By Mike Basa, {nice}. {m['read']}.</p></header>
<div class="om-ap-body">{body}</div>{cta}</div></article>"""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": m["title"], "description": m["description"],
          "datePublished": m["date"], "author": {"@type": "Person", "name": "Mike Basa"},
          "publisher": {"@type": "Organization", "name": "On Monday", "logo": {"@type": "ImageObject", "url": SITE + "/og.png"}},
          "mainEntityOfPage": f"{SITE}/articles/{m['slug']}/", "image": SITE + "/og.png"}
    urls.append(page(f"articles/{m['slug']}/", m["title"] + " | On Monday", m["description"], art_body, [ld], "article"))

arts.sort(key=lambda x: x[0]["date"], reverse=True)
cards = "".join(f'<a class="om-card om-al-c" href="/articles/{m["slug"]}/" data-r><h2>{html.escape(m["title"])}</h2>'
                f'<p>{html.escape(m["description"])}</p><span>{nice}. {m["read"]}.</span></a>' for m, nice in arts)
list_body = f"""<section class="om om-al"><div class="om-in om-band">
<div class="om-hg"><p class="om-crumb"><a href="/">On Monday</a> / Articles</p><h1 style="font-size:clamp(36px,4.6vw,56px)">Articles for made-to-order manufacturers</h1>
<p class="om-lead">We write about the practical side of running quotes, orders, production and deliveries in a small manufacturing business.</p></div>
<div class="om-al-g">{cards}</div></div></section>"""
urls.append(page("articles/", "Articles for made-to-order manufacturers | On Monday",
                 "Practical articles on quoting, scheduling, deliveries and invoicing for small made-to-order manufacturers.", list_body))

# 404
nf = """<section class="om"><div class="om-in om-band"><div class="om-hg"><h1 style="font-size:clamp(36px,4.6vw,56px)">This page could not be found</h1>
<p class="om-lead">The link may be out of date. You can go back to the home page or read the articles.</p>
<p><a class="om-btn om-dark" href="/">Go to the home page</a></p></div></div></section>"""
page("404-page/", "Page not found | On Monday", "This page could not be found.", nf)
(OUT / "404.html").write_text((OUT / "404-page/index.html").read_text().replace('<link rel="canonical" href="https://onmonday.net/404-page/">\n', ""))
for f in (OUT / "404-page").iterdir():
    f.unlink()
(OUT / "404-page").rmdir()

# sitemap and robots
today = datetime.date.today().isoformat()
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("built", len(urls), "pages")
