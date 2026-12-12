#!/usr/bin/env python3
"""
Arqomira SEO builder.
Turns your single-page index.html into a multi-page, SEO-ready static site for GitHub Pages.

Usage:
  python build_seo.py --src index.html --base https://USERNAME.github.io/REPO --out site
  (custom domain)  python build_seo.py --src index.html --base https://www.arqomira.com --out site --cname www.arqomira.com
"""
import re, sys, json, base64, argparse, shutil
from pathlib import Path
from html import escape

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="index.html")
ap.add_argument("--base", required=True, help="Public site URL, no trailing slash")
ap.add_argument("--out", default="site")
ap.add_argument("--cname", default="")
ap.add_argument("--gsc", default="", help="Google Search Console meta verification code (optional)")
ap.add_argument("--index-legal", action="store_true", help="Allow Google to index policy pages")
a = ap.parse_args()

BASE = a.base.rstrip("/")
src = Path(a.src).read_text(encoding="utf-8")
out = Path(a.out); (out / "images").mkdir(parents=True, exist_ok=True)
warn = []

def must(cond, msg):
    if not cond: warn.append(msg)

# ---------- 1. extract base64 images to real files ----------
NAMES = {"1": "fresh-oyster-mushrooms", "2": "dried-oyster-mushrooms", "3": "oyster-mushroom-powder",
         "4": "turmeric-powder", "5": "red-chilli-powder", "6": "coriander-powder",
         "7": "cumin-powder", "8": "garam-masala", "hero": "oyster-mushrooms-hero"}
found = {}
m = re.search(r"const IMG=\{.*?\};", src, re.S)
must(m, "Could not find 'const IMG={...};' - images not extracted")
if m:
    for k, ext, b64 in re.findall(r'"(\w+)":"data:image/(\w+);base64,([A-Za-z0-9+/=]+)"', m.group(0)):
        ext = "jpg" if ext == "jpeg" else ext
        fn = f"{NAMES.get(k, 'img-' + k)}.{ext}"
        (out / "images" / fn).write_bytes(base64.b64decode(b64))
        found[k] = fn
    newmap = "const IMG=" + json.dumps({k: "images/" + v for k, v in found.items()}) + ";"
    src = src.replace(m.group(0), newmap)
    custom_og = Path("assets/og-share.jpg")
    if custom_og.exists():
        shutil.copy2(custom_og, out / "images" / "og-share.jpg")
    elif "hero" in found:
        (out / "images" / "og-share.jpg").write_bytes((out / "images" / found["hero"]).read_bytes())

# ---------- 2. code changes ----------
def rep(old, new, label):
    global src
    must(old in src, f"Pattern not found: {label}")
    src = src.replace(old, new)

rep('const h=(location.hash.slice(1)||"home");const k=R[h]?h:"home";',
    'const k=document.body.dataset.page||"home";const h=k;', "routing line in render()")
rep('addEventListener("hashchange",render);', '', "hashchange listener")
rep('document.title=(k=="home"?"":k[0].toUpperCase()+k.slice(1)+" | ")+"Arqomira Pvt Ltd | Mushroom Products, Spices & Masalas"',
    'void 0', "document.title line")
rep('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>\n', '', "sync three.js tag")
rep('render();\n$("#bg").innerHTML=',
    'render();\naddEventListener("load",function(){var s=document.createElement("script");s.src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";s.async=true;s.onload=function(){upgrade()};document.body.appendChild(s)});\n$("#bg").innerHTML=',
    "render() call (lazy three.js)")
rep('<img src="${IMG[p.id]}" alt="${p.name}" loading="lazy" decoding="async">',
    '<img src="${IMG[p.id]}" alt="${p.name} by ${p.brand}" width="640" height="480" loading="lazy" decoding="async">', "card image tag")
rep('alt="Fresh oyster mushrooms from ANMushroom Hub" decoding="async"',
    'alt="Fresh oyster mushrooms from ANMushroom Hub" width="440" height="550" fetchpriority="high" decoding="async"', "hero image tag")

# remove placeholder founder message (looks bad to search engines)
src, n = re.subn(r'<div class="note rv" style="margin-top:22px">.*?</div>', '', src, count=1, flags=re.S)
must(n, "Founder placeholder not found (already removed?)")

# hash links -> real page links
LINKS = {"home": "./", "about": "about.html", "mushrooms": "mushrooms.html", "spices": "spices.html",
         "contact": "contact.html", "faq": "faq.html", "privacy": "privacy.html", "terms": "terms.html",
         "shipping": "shipping.html", "refund": "refund.html"}
for k, v in LINKS.items():
    src = src.replace(f'href="#{k}"', f'href="{v}"')

# ---------- 3. page data ----------
PRODUCTS = [
 ("m", "1", "Fresh Oyster Mushrooms", "Fresh oyster mushrooms suitable for everyday cooking, home kitchens, restaurants and commercial food preparation.", "200 g, 250 g, 500 g, 1 kg"),
 ("m", "2", "Dried Oyster Mushrooms", "Dried oyster mushrooms designed for convenient storage and use in different culinary preparations.", "25 g, 50 g, 100 g, 250 g"),
 ("m", "3", "Oyster Mushroom Powder", "Finely powdered oyster mushrooms for convenient use in recipes and food preparations.", "50 g, 100 g, 200 g, 500 g"),
 ("s", "4", "Turmeric Powder", "A versatile powdered spice for everyday cooking and traditional Indian recipes.", "50 g to 1 kg"),
 ("s", "5", "Red Chilli Powder", "A versatile chilli powder for adding colour and flavour to everyday dishes.", "50 g to 1 kg"),
 ("s", "6", "Coriander Powder", "A popular kitchen spice suitable for curries, gravies and everyday cooking.", "50 g to 1 kg"),
 ("s", "7", "Cumin Powder", "A convenient powdered spice for a variety of traditional and modern recipes.", "50 g to 1 kg"),
 ("s", "8", "Garam Masala", "A traditional blended spice mix for adding depth and aroma to Indian cooking.", "50 g to 500 g"),
]
FAQ = [("What products does Arqomira offer?", "Arqomira offers oyster mushroom products under ANMushroom Hub, plus powdered spices and masalas."),
 ("What is ANMushroom Hub?", "ANMushroom Hub is our dedicated mushroom product brand."),
 ("Do you sell dried mushrooms and mushroom powder?", "Yes, both are part of our ANMushroom Hub range. Contact us for current availability."),
 ("What spices and masalas do you offer?", "Turmeric, red chilli, coriander and cumin powders, garam masala, with more blends planned."),
 ("Do you accept bulk orders?", "Yes. Use the wholesale enquiry option and tell us your requirements."),
 ("How can I request product prices?", "Use Enquire Now or WhatsApp on any product and we will share current pricing."),
 ("Can I become a distributor?", "Send a Distributor Enquiry from the Contact page and our team will get back to you.")]

PAGES = {  # key: (file, title, description, h1, indexable)
 "home": ("index.html", "Arqomira | Oyster Mushrooms, Spices & Masalas",
  "Explore oyster mushrooms, mushroom powder, turmeric, chilli, coriander, cumin and garam masala from Arqomira. Retail and wholesale enquiries welcome.",
  "From Nature to Your Kitchen, Quality You Can Trust.", True),
 "about": ("about.html", "About Arqomira | Mushroom Cultivation & Spice Products",
  "Learn about Arqomira Pvt Ltd, ANMushroom Hub and our spices and masalas range: our mission, vision and approach.", "About Arqomira Pvt Ltd", True),
 "mushrooms": ("mushrooms.html", "Oyster Mushrooms: Fresh, Dried & Powder | ANMushroom Hub",
  "Fresh oyster mushrooms, dried oyster mushrooms and oyster mushroom powder from ANMushroom Hub. Multiple pack sizes, bulk and wholesale enquiries.",
  "Oyster Mushrooms by ANMushroom Hub", True),
 "spices": ("spices.html", "Spices & Masalas | Turmeric, Chilli & Garam Masala",
  "Powdered turmeric, red chilli, coriander, cumin and garam masala for everyday cooking. Multiple pack sizes; retail and wholesale.",
  "Spices & Masalas by Arqomira", True),
 "contact": ("contact.html", "Contact Arqomira | Bulk Orders & Product Enquiries",
  "Call or WhatsApp Arqomira for pricing, bulk orders, retail partnerships and distributor enquiries.", "Contact Arqomira", True),
 "faq": ("faq.html", "FAQ | Arqomira Mushroom Products & Spices", "Answers about Arqomira mushroom products, spices, pack sizes, bulk orders and delivery enquiries.", "Frequently Asked Questions", True),
 "privacy": ("privacy.html", "Privacy Policy | Arqomira Pvt Ltd", "Privacy policy of Arqomira Pvt Ltd.", "Privacy Policy", a.index_legal),
 "terms": ("terms.html", "Terms & Conditions | Arqomira Pvt Ltd", "Terms and conditions of Arqomira Pvt Ltd.", "Terms & Conditions", a.index_legal),
 "shipping": ("shipping.html", "Shipping & Delivery | Arqomira Pvt Ltd", "Shipping and delivery information for Arqomira Pvt Ltd.", "Shipping & Delivery Policy", a.index_legal),
 "refund": ("refund.html", "Return & Refund Policy | Arqomira Pvt Ltd", "Return and refund policy of Arqomira Pvt Ltd.", "Return & Refund Policy", a.index_legal),
}

def url_of(k): return BASE + "/" if k == "home" else f"{BASE}/{PAGES[k][0]}"
def imgurl(pid): return f"{BASE}/images/{found[pid]}" if pid in found else None
ORG = {"@type": "Organization", "@id": BASE + "/#org", "name": "Arqomira Pvt Ltd",
       "alternateName": ["ANMushroom Hub", "Spices & Masalas by Arqomira"], "url": BASE + "/",
       "logo": BASE + "/images/icon.svg", "telephone": "+91-6291086190", "areaServed": "IN",
       "sameAs": ["https://www.facebook.com/profile.php?id=61593596482456"],
       "contactPoint": {"@type": "ContactPoint", "telephone": "+91-6291086190", "contactType": "sales", "areaServed": "IN"}}

def jsonld(k):
    g = [ORG]
    if k == "home":
        g.append({"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "Arqomira Pvt Ltd", "publisher": {"@id": BASE + "/#org"}})
    else:
        g.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": PAGES[k][3], "item": url_of(k)}]})
    if k in ("home", "mushrooms", "spices"):
        want = {"home": "ms", "mushrooms": "m", "spices": "s"}[k]
        items = []
        for i, (t, pid, n, d, _) in enumerate([p for p in PRODUCTS if p[0] in want]):
            item = {"@type": "Thing", "name": n, "description": d,
                    "brand": {"@type": "Brand", "name": "ANMushroom Hub" if t == "m" else "Arqomira"}}
            image_url = imgurl(pid)
            if image_url:
                item["image"] = image_url
            items.append({"@type": "ListItem", "position": i + 1, "item": item})
        g.append({"@type": "ItemList", "name": "Arqomira product range", "itemListElement": items})
    if k == "faq":
        g.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)

def head(k):
    f, title, desc, h1, idx = PAGES[k]
    u = url_of(k); t = escape(title); d = escape(desc)
    robots = "index, follow, max-image-preview:large" if idx else "noindex, follow"
    pre = f'<link rel="preload" as="image" href="images/{found["hero"]}" fetchpriority="high">\n' if k in ("home", "mushrooms") and "hero" in found else ""
    gsc = f'<meta name="google-site-verification" content="{escape(a.gsc)}">\n' if a.gsc else ""
    return f'''<title>{t}</title>
<meta name="description" content="{d}">
<meta name="author" content="Arqomira Pvt Ltd">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#214E34">
{gsc}<link rel="canonical" href="{u}">
<link rel="icon" type="image/svg+xml" href="images/icon.svg">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Arqomira Pvt Ltd">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{BASE}/images/og-share.jpg">
<meta property="og:image:alt" content="Arqomira Pvt Ltd food products and brand imagery">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{BASE}/images/og-share.jpg">
<meta name="twitter:image:alt" content="Arqomira Pvt Ltd food products and brand imagery">
{pre}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{jsonld(k)}</script>'''

def plist(types):
    rows = []
    for t, pid, n, d, packs in PRODUCTS:
        if t in types:
            rows.append(f'<li><h3>{escape(n)}</h3><p>{escape(d)} Pack sizes: {escape(packs)}.</p></li>')
    return "<ul>" + "".join(rows) + "</ul>"

def body(k):  # static HTML that crawlers see before JavaScript runs
    h1 = escape(PAGES[k][3])
    if k == "home":
        return f'''<h1>{h1}</h1><p>Arqomira Pvt Ltd brings together mushroom cultivation, mushroom-based food products and powdered spices and masalas under two brands: ANMushroom Hub and Spices &amp; Masalas by Arqomira.</p>
<h2>ANMushroom Hub: oyster mushrooms</h2>{plist("m")}<h2>Spices &amp; Masalas by Arqomira</h2>{plist("s")}
<p>Retail and wholesale enquiries: <a href="tel:+916291086190">+91 6291086190</a> or WhatsApp.</p>'''
    if k == "about":
        return f'''<h1>{h1}</h1><p>Arqomira Pvt Ltd is a food products business focused on mushroom cultivation, mushroom-based products and powdered spices and masalas.</p>
<h2>Our Mission</h2><p>To develop and offer thoughtfully presented food products that serve everyday households and business customers.</p>
<h2>Our Vision</h2><p>To build a trusted food products company with a growing portfolio of mushroom products, spices and other food categories.</p>'''
    if k == "mushrooms":
        return f'<h1>{h1}</h1><p>Fresh, dried and powdered oyster mushrooms. Contact us to confirm availability and pricing.</p>{plist("m")}'
    if k == "spices":
        return f'<h1>{h1}</h1><p>Turmeric, red chilli, coriander, cumin and garam masala for everyday cooking.</p>{plist("s")}'
    if k == "contact":
        return f'<h1>{h1}</h1><p>Questions, pricing, bulk orders or partnerships. Call <a href="tel:+916291086190">+91 6291086190</a> or WhatsApp us.</p>'
    if k == "faq":
        return f'<h1>{h1}</h1>' + "".join(f"<h2>{escape(q)}</h2><p>{escape(ans)}</p>" for q, ans in FAQ)
    return f'<h1>{h1}</h1><p>This policy is being finalised by Arqomira Pvt Ltd.</p>'

# ---------- 4. write pages ----------
hm = re.search(r'<title>.*?<link href="https://fonts\.googleapis\.com[^>]*>', src, re.S)
must(hm, "Could not locate <head> metadata block")
must('<main id="app"></main>' in src, "<main id=\"app\"></main> not found")
for k in PAGES:
    html = src
    if hm:
        html = html.replace(hm.group(0), head(k), 1)
    html = html.replace("<body>", f'<body data-page="{k}">', 1)
    html = html.replace('<main id="app"></main>', f'<main id="app">{body(k)}</main>', 1)
    (out / PAGES[k][0]).write_text(html, encoding="utf-8")

# ---------- 5. support files ----------
(out / "images" / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="#214E34"/><path d="M20 31C12 28 10 18 20 8c10 10 8 20 0 23z" fill="#80A96B"/><path d="M20 12v19" stroke="#F8F5EC" stroke-width="1.6"/></svg>')
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
urls = "".join(f"  <url><loc>{url_of(k)}</loc></url>\n" for k, v in PAGES.items() if v[4])
(out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
(out / ".nojekyll").write_text("")
(out / "404.html").write_text('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Page not found | Arqomira</title><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font-family:system-ui,sans-serif;text-align:center;padding:15vh 20px;background:#F8F5EC;color:#292D29}a{color:#214E34;font-weight:600}</style></head><body><h1>Page not found</h1><p><a href="' + BASE + '/">Go to the Arqomira home page</a></p></body></html>')
if a.cname: (out / "CNAME").write_text(a.cname.strip() + "\n")

print(f"Built {len(PAGES)} pages in ./{out}/  |  images extracted: {len(found)}")
for w in warn: print("WARNING:", w)
