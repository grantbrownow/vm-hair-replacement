#!/usr/bin/env python3
"""Builds the static site into ./site from ./src.

Edit page content in src/pages/*.html and shared pieces (business info,
header, footer, consultation form) in this file, then run:

    python3 build.py

Each page file starts with a JSON block between <!--meta and -->.
"""
import json, re, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src" / "pages"
OUT = ROOT / "site"
DOMAIN = "https://ocalahairreplacement.com"

BIZ = {
    "name": "Vernon Martin Salon",
    "brand": "Vernon Martin",
    "phone_display": "(352) 895-4353",
    "phone_tel": "+13528954353",
    "street": "20799 West Pennsylvania Avenue",
    "city": "Dunnellon",
    "region": "FL",
    "zip": "34431",
    "maps": "https://www.google.com/maps/search/?api=1&query=Vernon+Martin+Salon+20799+W+Pennsylvania+Ave+Dunnellon+FL+34431",
    "facebook": "https://www.facebook.com/VernonMartinSalon/",
    "salon_site": "https://vernonmartinsalonfl.com",
}

NAV = [
    ("/", "Home"),
    ("/womens-hair-loss", "Women"),
    ("/mens-hair-replacement", "Men"),
    ("/custom-hair-toppers", "Custom Toppers"),
    ("/results", "Results"),
    ("/pricing", "Pricing"),
    ("/about", "About Vernon"),
]

PHONE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'


def business_schema():
    return {
        "@context": "https://schema.org",
        "@type": "HairSalon",
        "@id": DOMAIN + "/#business",
        "name": BIZ["name"],
        "alternateName": "Ocala Hair Replacement by Vernon Martin",
        "description": "Custom, non-surgical hair replacement for men and women: custom hair systems and European hair toppers, measured, color matched, cut and styled in a private one on one appointment. Serving Ocala and Marion County from Dunnellon, FL.",
        "url": DOMAIN + "/",
        "telephone": BIZ["phone_tel"],
        "image": DOMAIN + "/img/og.jpg",
        "logo": DOMAIN + "/img/vm-logo.png",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": BIZ["street"],
            "addressLocality": BIZ["city"],
            "addressRegion": BIZ["region"],
            "postalCode": BIZ["zip"],
            "addressCountry": "US",
        },
        "hasMap": BIZ["maps"],
        "areaServed": [
            {"@type": "City", "name": "Ocala, FL"},
            {"@type": "AdministrativeArea", "name": "Marion County, FL"},
            {"@type": "City", "name": "Dunnellon, FL"},
            {"@type": "AdministrativeArea", "name": "Citrus County, FL"},
            {"@type": "City", "name": "Belleview, FL"},
            {"@type": "City", "name": "Inverness, FL"},
            {"@type": "City", "name": "Crystal River, FL"},
        ],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "15:00"},
        ],
        "paymentAccepted": "Cash, Check, Visa, MasterCard, American Express, Discover, CareCredit, Venmo, PayPal, Zelle",
        "founder": {"@type": "Person", "name": "Vernon Martin"},
        "sameAs": [BIZ["facebook"], BIZ["salon_site"]],
        "knowsAbout": ["Non-surgical hair replacement", "Hair systems", "Hair toppers", "Hair loss in women", "Hair loss in men", "Alopecia", "Hair loss after chemotherapy"],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Free private hair loss consultation"}, "price": "0", "priceCurrency": "USD"},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Custom hair toppers for women"}},
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Men's non-surgical hair replacement systems"}},
        ],
    }


def breadcrumb(path, label):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": label, "item": DOMAIN + path},
        ],
    }


def faq_schema(html):
    qs = re.findall(r'<details>\s*<summary>(.*?)</summary>\s*<div>(.*?)</div>\s*</details>', html, re.S)
    if not qs:
        return None
    strip = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
            for q, a in qs
        ],
    }


def head(meta, body):
    path = meta["path"]
    canonical = DOMAIN + (path if path != "/" else "/")
    schemas = [business_schema()]
    if path != "/":
        schemas.append(breadcrumb(path, meta["crumb"]))
    if meta.get("service"):
        schemas.append({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": meta["service"],
            "serviceType": "Non-surgical hair replacement",
            "provider": {"@id": DOMAIN + "/#business"},
            "areaServed": {"@type": "City", "name": "Ocala, FL"},
            "url": canonical,
        })
    fq = faq_schema(body)
    if fq:
        schemas.append(fq)
    ld = "\n".join(
        '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>" for s in schemas
    )
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else '<meta name="robots" content="index, follow, max-image-preview:large">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{meta['title']}</title>
<meta name="description" content="{meta['description']}">
{robots}
<link rel="canonical" href="{canonical}">
<meta name="geo.region" content="US-FL">
<meta name="geo.placename" content="Ocala">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vernon Martin Salon | Ocala Hair Replacement">
<meta property="og:title" content="{meta['title']}">
<meta property="og:description" content="{meta['description']}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#04829a">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@600&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css?v={VERSION}">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(path):
    cur = ' aria-current="page"'
    links = "".join(
        '<a href="%s"%s>%s</a>' % (h, cur if h == path else "", t) for h, t in NAV
    )
    mlinks = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV) + '<a href="/#consult">Book a free consultation</a>'
    return f"""<div class="topline"><div class="wrap"><span>Mention the website and get $100 toward your hair replacement</span><span>Call or text <a href="tel:{BIZ['phone_tel']}">{BIZ['phone_display']}</a></span></div></div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Vernon Martin Salon, hair replacement home"><img src="/img/vm-logo.png" alt="Vernon Martin Salon" width="340" height="116"></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <a class="btn btn--primary btn--sm header-call" href="tel:{BIZ['phone_tel']}">{PHONE_SVG}{BIZ['phone_display']}</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="mobile-nav">Menu</button>
  </div>
  <nav class="mobile-nav" id="mobile-nav" aria-label="Mobile">{mlinks}</nav>
</header>
<main id="main">
"""


CONSULT = f"""<section class="section section--ink" id="consult" aria-labelledby="consult-h">
  <div class="wrap consult">
    <div>
            <h2 id="consult-h">Book your free private consultation</h2>
      <p class="lead">Your first visit is a relaxed, one on one conversation with Vernon. You can see and feel the hair options in person, ask anything you like, and you'll leave knowing exactly what it would cost. There's no pressure to decide that day.</p>
      <ul class="contact-list">
        <li><small>Call or text</small><a href="tel:{BIZ['phone_tel']}">{BIZ['phone_display']}</a></li>
        <li><small>Visit</small><a href="{BIZ['maps']}" target="_blank" rel="noopener">{BIZ['street']}<br>{BIZ['city']}, {BIZ['region']} {BIZ['zip']}</a></li>
        <li><small>Hours</small>
          <table class="hours"><tbody>
            <tr><td>Tuesday to Friday</td><td>9 am to 6 pm</td></tr>
            <tr><td>Saturday</td><td>9 am to 3 pm</td></tr>
            <tr><td>Sunday and Monday</td><td>Closed</td></tr>
          </tbody></table>
        </li>
      </ul>
      <p class="offer"><strong>$100 toward your hair replacement.</strong> Mention the website when you book and Vernon will take $100 off your hair replacement.</p>
      <p style="margin-top:22px;color:#cfe6ea">The salon is in Dunnellon, about a 30 minute drive west of Ocala, and we accept CareCredit if you would like to spread out the cost.</p>
    </div>
    <div class="form">
      <h3 style="margin-bottom:6px">Request a call back</h3>
      <p style="font-size:1rem;color:var(--soft);margin-bottom:8px">Leave your name and number and Vernon will give you a call. Anything you share here stays between you and him.</p>
      <iframe data-tally-src="https://tally.so/embed/dbAAQD?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1" loading="lazy" width="100%" height="620" frameborder="0" marginheight="0" marginwidth="0" title="Free private consultation request"></iframe>
      <p class="form-fine">If you would rather talk now, call or text <a href="tel:{BIZ['phone_tel']}">{BIZ['phone_display']}</a>.</p>
    </div>
  </div>
</section>
"""


def footer():
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV[1:] + [("/contact", "Contact")])
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <a class="footer-logo" href="/"><img src="/img/vm-logo.png" alt="Vernon Martin Salon" width="340" height="116" loading="lazy"></a>
        <p>Custom, non-surgical hair replacement for men and women at Vernon Martin Salon in Dunnellon, serving clients from Ocala, Marion County and Citrus County.</p>
        <p><a href="tel:{BIZ['phone_tel']}">{BIZ['phone_display']}</a><br>
        <a href="{BIZ['maps']}" target="_blank" rel="noopener">{BIZ['street']}, {BIZ['city']}, {BIZ['region']} {BIZ['zip']}</a></p>
      </div>
      <div><h4>Hair replacement</h4><ul>{links}</ul></div>
      <div><h4>Vernon Martin Salon</h4><ul>
        <li><a href="{BIZ['salon_site']}" target="_blank" rel="noopener">Full salon services</a></li>
        <li><a href="{BIZ['facebook']}" target="_blank" rel="noopener">Facebook</a></li>
        <li><a href="/#consult">Free consultation</a></li>
      </ul></div>
    </div>
    <div class="footer-base">
      <span>&copy; <span id="year">{datetime.date.today().year}</span> Vernon Martin Salon. All rights reserved.</span>
      <span>Non-surgical hair replacement is a cosmetic service, not a medical treatment.</span>
    </div>
  </div>
</footer>
<div class="action-bar">
  <a class="btn btn--ghost" href="tel:{BIZ['phone_tel']}">{PHONE_SVG}Call</a>
  <a class="btn btn--primary" href="#consult">Free consultation</a>
</div>
<script src="/js/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")


def build():
    pages = []
    for f in sorted(SRC.glob("*.html")):
        raw = f.read_text()
        m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        body = raw[m.end():]
        body = body.replace("{{CONSULT}}", CONSULT)
        for k, v in BIZ.items():
            body = body.replace("{{" + k + "}}", v)
        html = head(meta, body) + header(meta["path"]) + body + footer()
        out = OUT / meta.get("file", f.name)
        out.write_text(html)
        if not meta.get("noindex"):
            pages.append((meta["path"], meta.get("priority", "0.8")))
    today = datetime.date.today().isoformat()
    urls = "".join(
        f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for p, pr in pages
    )
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    print("built", len(pages), "pages")


if __name__ == "__main__":
    build()
