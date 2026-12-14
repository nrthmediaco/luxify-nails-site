#!/usr/bin/env python3
"""Builds the Luxify Nails website into ./dist.

    python3 build.py            # build
    python3 build.py --serve    # build, then preview at http://localhost:8000

Edit site.config.json (booking links etc.) and the files in content/. No other setup needed.
"""
import html
import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


CFG = load("site.config.json")
LOCS = load("content/locations.json")
SERVICES = load("content/services.json")
GALLERY = load("content/gallery.json")["items"]
REVIEWS = load("content/reviews.json")
BY_SLUG = {l["slug"]: l for l in LOCS}
SITE = CFG["site_url"].rstrip("/")
VERSION = date.today().strftime("%Y%m%d")

e = html.escape


# ---------- helpers ----------
def book_url(slug):
    return e(CFG["booking"][slug])


def book_btn(slug, cls="btn", label=None):
    loc = BY_SLUG[slug]
    text = label or f"Book {loc['short']}"
    return (f'<a class="{cls}" href="{book_url(slug)}" data-salon="{slug}" rel="noopener">'
            f'{e(text)}</a>')


def tel(phone):
    return "+1" + "".join(c for c in phone if c.isdigit())


def t12(hhmm, short=False):
    h, m = map(int, hhmm.split(":"))
    suffix = "am" if h < 12 else "pm"
    h12 = h % 12 or 12
    core = f"{h12}" if m == 0 else f"{h12}:{m:02d}"
    return core if short else f"{core} {suffix}"


def hours_summary(loc):
    groups = []
    for day, o, c in loc["hours"]:
        if groups and groups[-1][1:] == (o, c):
            groups[-1][0].append(day)
        else:
            groups.append(([day], o, c))
    parts = []
    for days, o, c in groups:
        label = days[0][:3] if len(days) == 1 else f"{days[0][:3]}–{days[-1][:3]}"
        parts.append(f"{label} {t12(o, True)}–{t12(c, True)}")
    return " · ".join(parts)


def money(v):
    return "—" if v is None else f"${v}"


def rel(depth):
    return "../" * depth


# ---------- shared chrome ----------
def head(depth, path, title, desc, schema=None, image="assets/img/hero.svg"):
    p = rel(depth)
    canonical = f"{SITE}/{path}"
    blocks = ""
    for s in (schema or []):
        blocks += f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n'
    ga = ""
    if CFG.get("google_analytics_id"):
        gid = e(CFG["google_analytics_id"])
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>'
              f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}"
              f"gtag('js',new Date());gtag('config','{gid}');</script>")
    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="theme-color" content="#0c0b0a">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Luxify Nails">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{SITE}/{image}">
<link rel="icon" href="{p}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}assets/css/site.css?v={VERSION}">
{blocks}{ga}
</head>"""


NAV = [("Services", "services/"), ("Locations", "locations/"), ("Gallery", "gallery/"), ("About", "about/")]
MINOR = [("Franchise", "franchise/"), ("Gift Cards", "gift-cards/"), ("Group & Corporate", "group-bookings/"), ("Careers", "careers/"),
         ("Policies", "policies/")]


def header(depth, active, tone):
    p = rel(depth)
    links = "".join(
        f'<a href="{p}{href}"{" aria-current=page" if active == href else ""}>{name}</a>' for name, href in NAV)
    menu_links = "".join(f'<a href="{p}{href}">{name}</a>' for name, href in [("Home", "")] + NAV)
    menu_links += "".join(f'<a class="minor" href="{p}{href}">{name}</a>' for name, href in MINOR)
    menu_salons = "".join(book_btn(l["slug"], "btn btn--gold") for l in LOCS)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="header" data-tone="{tone}">
  <div class="wrap">
    <a class="logo" href="{p}" aria-label="Luxify Nails home">Luxify<span>Nails</span></a>
    <nav class="nav" aria-label="Main">{links}
      <a class="nav-book" href="{p}locations/" data-open-sheet>Book</a>
    </nav>
    <div class="header-mobile">
      <button type="button" class="menu-btn" data-open-menu aria-controls="menu">Menu</button>
    </div>
  </div>
</header>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Menu">
  <div class="menu-top"><a class="logo" href="{p}">Luxify<span>Nails</span></a>
    <button type="button" class="menu-btn" data-close-menu>Close</button></div>
  <nav aria-label="Menu">{menu_links}</nav>
  <div class="menu-salons">{menu_salons}</div>
</div>"""


def sheet():
    opts = ""
    for l in LOCS:
        opts += f"""<a class="salon-opt" href="{book_url(l['slug'])}" data-salon="{l['slug']}" rel="noopener">
  <span class="k">{l['number']}</span>
  <span class="n">{e(l['name'])}</span>
  <span class="a">{e(l['street'])}, {e(l['city'])}</span>
  <span class="go"><span>Book {e(l['short'])}</span><span aria-hidden="true">→</span></span>
</a>"""
    return f"""<dialog class="sheet" id="salon-sheet" aria-labelledby="sheet-title">
  <div class="sheet-inner">
    <div class="sheet-head"><h2 id="sheet-title">Choose a salon</h2>
      <button type="button" class="sheet-close" data-close-sheet>Close</button></div>
    {opts}
  </div>
</dialog>
<div class="bookbar"><button type="button" data-open-sheet>Choose a salon to book</button></div>"""


def footer(depth):
    p = rel(depth)
    cols = ""
    for l in LOCS:
        cols += f"""<div><h4>{e(l['short'])}</h4>
<address><a href="{p}{l['slug']}/">{e(l['street'])}<br>{e(l['city'])}, {l['region']}</a><br>
<a href="tel:{tel(l['phone'])}">{e(l['phone'])}</a><br>{e(hours_summary(l))}</address>
<p style="margin-top:18px">{book_btn(l['slug'], 'link')}</p></div>"""
    pages = "".join(f'<li><a href="{p}{h}">{n}</a></li>' for n, h in NAV + MINOR)
    return f"""<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div><p class="big">Two salons. One quiet standard.</p>
        <p class="muted" style="margin-top:22px"><a href="mailto:{e(CFG['email'])}">{e(CFG['email'])}</a><br>
        <a href="{e(CFG['instagram'])}" rel="noopener">Instagram</a></p></div>
      {cols}
      <div><h4>Explore</h4><ul>{pages}</ul></div>
    </div>
    <div class="footer-bottom"><span>© {date.today().year} Luxify Nails Inc.</span>
      <span>Etobicoke · North York · Toronto</span></div>
  </div>
</footer>"""


def page(depth, path, title, desc, body, active="", tone="light", dark=False, schema=None, image=None):
    return (head(depth, path, title, desc, schema, **({"image": image} if image else {}))
            + f'\n<body class="{"is-dark" if dark else ""}">\n'
            + header(depth, active, tone)
            + f'\n<main id="main">\n{body}\n</main>\n'
            + footer(depth) + "\n" + sheet()
            + f'\n<script src="{rel(depth)}assets/js/site.js?v={VERSION}" defer></script>\n</body>\n</html>\n')


def write(path, content):
    out = DIST / path / "index.html" if path else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


# ---------- schema ----------
def business_schema(l):
    days = {"Monday": "Mo", "Tuesday": "Tu", "Wednesday": "We", "Thursday": "Th", "Friday": "Fr",
            "Saturday": "Sa", "Sunday": "Su"}
    addr = {"@type": "PostalAddress", "streetAddress": l["street"], "addressLocality": l["city"],
            "addressRegion": l["region"], "addressCountry": "CA"}
    if l.get("postal"):
        addr["postalCode"] = l["postal"]
    s = {
        "@context": "https://schema.org",
        "@type": ["NailSalon", "LocalBusiness"],
        "@id": f"{SITE}/{l['slug']}/#salon",
        "name": l["name"],
        "url": f"{SITE}/{l['slug']}/",
        "telephone": tel(l["phone"]),
        "image": f"{SITE}/assets/img/{l['slug']}.svg",
        "priceRange": "$$",
        "address": addr,
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": f"https://schema.org/{d}", "opens": o, "closes": c}
            for d, o, c in l["hours"]],
        "parentOrganization": {"@id": f"{SITE}/#org"},
        "potentialAction": {"@type": "ReserveAction",
                            "target": {"@type": "EntryPoint", "urlTemplate": CFG["booking"][l["slug"]]},
                            "result": {"@type": "Reservation", "name": f"Appointment at {l['name']}"}},
    }
    revs = REVIEWS.get(l["slug"], [])
    if revs:
        s["review"] = [{"@type": "Review", "author": {"@type": "Person", "name": r["name"]},
                        "reviewRating": {"@type": "Rating", "ratingValue": r.get("rating", 5), "bestRating": 5},
                        "reviewBody": r["text"]} for r in revs]
    return s


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org",
       "name": "Luxify Nails", "legalName": "Luxify Nails Inc.", "url": f"{SITE}/",
       "logo": f"{SITE}/assets/img/favicon.svg", "sameAs": [CFG["instagram"]],
       "subOrganization": [{"@id": f"{SITE}/{l['slug']}/#salon"} for l in LOCS]}


def crumbs(name, path):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{SITE}/{path}"}]}


# ---------- reusable blocks ----------
def salon_cards(depth, heading_level="h3"):
    p = rel(depth)
    out = ""
    for i, l in enumerate(LOCS):
        out += f"""<article class="salon">
  <a href="{p}{l['slug']}/" class="frame frame--tall" aria-label="{e(l['name'])}">
    <div class="pmedia" data-parallax="0.06"><img class="reveal-img" src="{p}assets/img/{l['slug']}.svg" alt="Inside {e(l['name'])}" loading="lazy"></div>
  </a>
  <span class="eyebrow reveal">{l['number']} — {e(l['short'])}</span>
  <{heading_level} class="reveal">{e(l['name'])}</{heading_level}>
  <address class="reveal">{e(l['street'])}, {e(l['city'])}</address>
  <div class="meta reveal"><span>{e(hours_summary(l))}</span>
    <a href="tel:{tel(l['phone'])}">{e(l['phone'])}</a></div>
  <div class="actions">{book_btn(l['slug'], 'btn btn--solid')}
    <a class="link" href="{p}{l['slug']}/">The salon</a></div>
</article>"""
    return f'<div class="salons">{out}</div>'


def all_items():
    for cat in SERVICES["categories"]:
        for it in cat["items"]:
            yield it


def page_hero(depth, eyebrow, title, line, img, buttons=None, extra=""):
    p = rel(depth)
    btns = buttons if buttons is not None else "".join(book_btn(l["slug"], "btn btn--gold") for l in LOCS)
    return f"""<section class="hero hero--page" data-tone="dark">
  <div class="hero-media" data-parallax="0.1"><img src="{p}assets/img/{img}" alt="" fetchpriority="high"></div>
  <div class="hero-light" aria-hidden="true"></div>
  <div class="hero-content"><div class="wrap">
    <span class="hero-kicker reveal">{eyebrow}</span>
    <h1 class="display reveal" style="--d:.2s">{title}</h1>
    <p class="hero-line reveal" style="--d:.5s;margin-top:22px;font-size:clamp(22px,3vw,34px)">{line}</p>
    {extra}
    <div class="btn-row">{btns}</div>
  </div></div>
</section>"""


# ---------- pages ----------
def home():
    d = 0
    vid = ""
    if CFG.get("hero_video"):
        vid = (f'<video muted loop playsinline preload="none" poster="assets/img/hero.svg" '
               f'data-src="{e(CFG["hero_video"])}" aria-hidden="true"></video>')
    media = vid or '<img src="assets/img/hero.svg" alt="" fetchpriority="high">'
    hero_btns = "".join(book_btn(l["slug"], "btn btn--gold" if i == 0 else "btn") for i, l in enumerate(LOCS))
    featured = []
    names = SERVICES["featured"]
    for it in all_items():
        if it[0] in names and it[0] not in [f[0] for f in featured]:
            featured.append(it)
    featured.sort(key=lambda it: names.index(it[0]))
    rows = ""
    for name, desc, a, b in featured:
        lo = min(v for v in (a, b) if v is not None)
        rows += (f'<div class="svc-row"><span class="nm">{e(name)}</span>'
                 f'<span class="price"><span class="from">from</span>${lo}</span>'
                 f'<span class="ds">{e(desc)}</span></div>')
    strip = "".join(
        f'<a class="frame" href="gallery/"><img class="reveal-img" style="--d:{i * .25:.2f}s" '
        f'src="assets/img/gallery/{g["image"]}" alt="{e(g["service"])} by {e(g["technician"])}" loading="lazy"></a>'
        for i, g in enumerate(GALLERY[:4]))
    body = f"""<section class="hero" data-tone="dark">
  <div class="hero-media" data-parallax="0.18">{media}</div>
  <div class="hero-light" aria-hidden="true"></div>
  <div class="hero-content"><div class="wrap">
    <span class="hero-kicker reveal" style="--d:.3s">Etobicoke · North York</span>
    <h1 class="hero-line reveal" style="--d:.9s">Hands, quietly perfected.</h1>
    <div class="btn-row">{hero_btns}</div>
  </div></div>
  <span class="scroll-cue" aria-hidden="true">Scroll</span>
</section>

<section class="fade-band" data-tone="dark">
  <div class="wrap">
    <p class="lede reveal">A nail atelier for people who notice the details: the shape of a cuticle, the depth of a gloss, the calm of an appointment that never feels rushed.</p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap split split--wide">
    <div class="frame frame--tall"><div class="pmedia" data-parallax="0.08"><img class="reveal-img" src="assets/img/house.svg" alt="A Luxify manicure in soft light" loading="lazy"></div></div>
    <div class="stack">
      <span class="eyebrow reveal">The house</span>
      <h2 class="h2 reveal" style="--d:.15s">Clean lines. Considered colour. <span class="italic">Nothing rushed.</span></h2>
      <p class="measure muted reveal" style="--d:.3s">Every appointment starts with a consultation and ends with a finish built to last. Our artists work in gel, Gel-X, Bio Gel and BIAB, alongside lashes, brows and waxing, across two salons in Toronto's west and north.</p>
      <p class="reveal" style="--d:.45s"><a class="link" href="about/">Our story</a></p>
    </div>
  </div>
</section>

<section class="section soft" id="salons">
  <div class="wrap">
    <span class="eyebrow reveal">Two salons</span>
    <h2 class="h2 reveal" style="margin-bottom:clamp(56px,7vw,96px);max-width:12em">Choose the one closest to you.</h2>
    {salon_cards(d)}
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="stack">
      <span class="eyebrow reveal">The menu</span>
      <h2 class="h2 reveal">Signatures</h2>
      <p class="muted measure reveal">Prices are before tax and vary slightly by salon. The full menu lists both.</p>
      <p class="reveal"><a class="link" href="services/">Full menu &amp; pricing</a></p>
    </div>
    <div class="svc-list">{rows}</div>
  </div>
</section>

<section class="dark" data-tone="dark">
  <div class="strip">{strip}</div>
  <div class="wrap section--tight" style="display:flex;flex-wrap:wrap;gap:24px;justify-content:space-between;align-items:end">
    <div><span class="eyebrow reveal">Gallery</span><h2 class="h2 reveal">Recent work, up close.</h2></div>
    <a class="btn" href="gallery/">Enter the gallery</a>
  </div>
</section>

<section class="section dark" data-tone="dark" style="padding-top:0">
  <div class="wrap">
    <hr class="rule" style="margin-bottom:clamp(64px,8vw,110px)">
    <div class="promise">
      <div class="reveal"><h3>Award-winning artists</h3><p>A steady team that knows your shape, your shade and how you like it.</p></div>
      <div class="reveal" style="--d:.2s"><h3>Satisfaction, guaranteed</h3><p>If it isn't right, tell us before you leave and we'll make it right.</p></div>
      <div class="reveal" style="--d:.4s"><h3>Booked in a minute</h3><p>Choose your salon, your service and your time online, for up to four guests.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="cards">
      <a class="card" href="gift-cards/"><span class="eyebrow">Gift cards</span><h3>A quiet luxury, given.</h3><p>Redeemable at both salons. Buy online or at the front desk.</p></a>
      <a class="card" href="group-bookings/"><span class="eyebrow">Groups &amp; corporate</span><h3>Bring everyone.</h3><p>Bridal parties, birthdays and team days, side by side.</p></a>
      <a class="card" href="careers/"><span class="eyebrow">Careers</span><h3>Join the house.</h3><p>We're always glad to meet talented nail and lash artists.</p></a>
    </div>
  </div>
</section>"""
    return page(d, "", "Luxify Nails | Luxury Nail Salon in Etobicoke & North York, Toronto",
                "Luxify Nails is a luxury nail salon with two Toronto locations: 460 Renforth Dr, Etobicoke and 4823 Leslie St, North York. Gel, Gel-X, Bio Gel, pedicures, lashes and waxing. Book online.",
                body, tone="dark", schema=[ORG] + [business_schema(l) for l in LOCS])


def services():
    d = 1
    nav = "".join(f'<a href="#{c["id"]}">{e(c["name"])}</a>' for c in SERVICES["categories"])
    cats = ""
    for c in SERVICES["categories"]:
        rows = ""
        for name, desc, a, b in c["items"]:
            ds = f'<span class="ds">{e(desc)}</span>' if desc else ""
            rows += (f'<tr><td><span class="nm">{e(name)}</span>{ds}</td>'
                     f'<td class="price{" na" if a is None else ""}">{money(a)}</td>'
                     f'<td class="price{" na" if b is None else ""}">{money(b)}</td></tr>')
        note = f'<p class="small muted">{e(c["note"])}</p>' if c.get("note") else ""
        cats += f"""<section class="cat" id="{c['id']}">
  <div class="cat-head"><h2 class="h2 reveal">{e(c['name'])}</h2>{note}</div>
  <table class="ptable"><thead><tr><th scope="col">Service</th><th scope="col">Etobicoke</th><th scope="col">North York</th></tr></thead>
  <tbody>{rows}</tbody></table>
</section>"""
    btns = "".join(book_btn(l["slug"], "btn btn--solid") for l in LOCS)
    body = f"""<section class="page-head"><div class="wrap">
  <span class="eyebrow reveal">Services &amp; Pricing</span>
  <h1 class="display reveal" style="max-width:9em">The menu.</h1>
  <p class="lede muted reveal" style="max-width:26em;margin-top:28px">Manicures, pedicures, extensions, lashes and waxing at both salons. Prices are in Canadian dollars, before tax. A dash means the service isn't offered at that salon.</p>
  <div class="btn-row" style="margin-top:40px">{btns}</div>
</div></section>
<nav class="menu-nav" aria-label="Menu categories"><div class="wrap">{nav}</div></nav>
<div class="wrap" style="padding-bottom:clamp(96px,12vw,160px)">{cats}
  <p class="small muted" style="margin-top:56px">Menu as of October 2026. Final price may vary with length, shape and design; your artist will confirm before starting.</p>
  <div class="btn-row" style="margin-top:28px">{btns}</div>
</div>"""
    return page(d, "services/", "Services & Pricing | Luxify Nails Toronto",
                "Full nail, pedicure, Gel-X, Bio Gel, BIAB, lash and waxing menu with prices for Luxify Nails Etobicoke and North York.",
                body, active="services/", schema=[crumbs("Services & Pricing", "services/")])


def locations_page():
    d = 1
    body = f"""<section class="page-head"><div class="wrap">
  <span class="eyebrow reveal">Locations</span>
  <h1 class="display reveal" style="max-width:9em">Two salons.</h1>
  <p class="lede muted reveal" style="max-width:24em;margin-top:28px">One in Etobicoke, one in North York. Same artistry, same standard. Choose the one closest to you.</p>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">{salon_cards(d, "h2")}</div></section>"""
    return page(d, "locations/", "Locations | Luxify Nails Etobicoke & North York",
                "Find Luxify Nails at 460 Renforth Dr, Etobicoke and 4823 Leslie St, North York. Hours, phone numbers and online booking for each salon.",
                body, active="locations/", schema=[crumbs("Locations", "locations/")])


def location(l):
    d = 1
    slug = l["slug"]
    other = [o for o in LOCS if o["slug"] != slug][0]
    hours = "".join(f'<tr data-day="{day}"><td>{day}</td><td>{t12(o)} – {t12(c)}</td></tr>'
                    for day, o, c in l["hours"])
    parking = "".join(f"<li>{e(x)}</li>" for x in l["parking"])
    team = "".join(f"<span>{e(n)}</span>" for n in l["team"])
    faqs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in l["faqs"])
    revs = REVIEWS.get(slug, [])
    if revs:
        rv = "".join(
            f'<figure class="review reveal" style="--d:{i * .15:.2f}s"><span class="stars" aria-label="{r.get("rating", 5)} out of 5">'
            f'{"★" * int(r.get("rating", 5))}</span><blockquote>{e(r["text"])}</blockquote>'
            f'<cite>{e(r["name"])}{" · " + e(r["date"]) if r.get("date") else ""}</cite></figure>'
            for i, r in enumerate(revs[:6]))
        reviews = f'<div class="reviews">{rv}</div>'
    else:
        reviews = f'<p class="lede muted" style="max-width:22em">Read what clients say about {e(l["name"])}.</p>'
    map_src = "https://www.google.com/maps?q=" + l["map_query"].replace(" ", "+").replace(",", "%2C") + "&output=embed"
    map_link = "https://www.google.com/maps/search/?api=1&query=" + l["map_query"].replace(" ", "+").replace(",", "%2C")
    extra = f'<p class="muted reveal" style="--d:.7s;margin:-8px 0 30px">{e(l["street"])}, {e(l["city"])} · <a href="tel:{tel(l["phone"])}" style="border-bottom:1px solid var(--gold)">{e(l["phone"])}</a></p>'
    body = page_hero(d, f"{l['number']} — Luxify Nails", e(l["short"]),
                     "Nails, lashes &amp; waxing",
                     f"{slug}.svg", buttons=book_btn(slug, "btn btn--gold") + f'<a class="btn" href="tel:{tel(l["phone"])}">Call {e(l["phone"])}</a>',
                     extra=extra)
    body += f"""
<section class="fade-band" data-tone="dark" style="padding-bottom:clamp(140px,24vh,260px)">
  <div class="wrap"><p class="lede reveal">{e(l['intro'])}</p></div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap info-grid">
    <div>
      <span class="eyebrow">Hours</span>
      <table class="hours"><tbody>{hours}</tbody></table>
    </div>
    <div>
      <span class="eyebrow">Visit</span>
      <address style="font-style:normal" class="h3">{e(l['street'])}<br>{e(l['city'])}, {l['region']}</address>
      <p class="muted small" style="margin-top:18px">{e(l['landmarks'])}</p>
      <p style="margin-top:22px"><a class="link" href="{map_link}" rel="noopener">Directions</a></p>
    </div>
    <div>
      <span class="eyebrow">Call</span>
      <a class="tel" href="tel:{tel(l['phone'])}">{e(l['phone'])}</a>
      <span class="eyebrow" style="margin-top:44px">Parking</span>
      <ul class="small muted" style="padding-left:1.1em;margin:0">{parking}</ul>
    </div>
  </div>
</section>

<section aria-label="Map"><iframe class="map" src="{e(map_src)}" title="Map to {e(l['name'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></section>

<section class="section">
  <div class="wrap split">
    <div class="stack">
      <span class="eyebrow reveal">The team</span>
      <h2 class="h2 reveal">Your artists at {e(l['short'])}.</h2>
      <p class="muted reveal">{e(l['only_here'])}</p>
      <p class="reveal"><a class="link" href="../services/">Services &amp; pricing</a></p>
    </div>
    <div class="team reveal">{team}</div>
  </div>
</section>

<section class="section soft">
  <div class="wrap">
    <span class="eyebrow reveal">Reviews · {e(l['short'])}</span>
    <h2 class="h2 reveal" style="margin-bottom:48px">From our {e(l['short'])} clients.</h2>
    {reviews}
    <p style="margin-top:44px"><a class="link" href="{e(CFG['google_reviews'][slug])}" rel="noopener">{e(l['short'])} reviews on Google</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap split" style="align-items:start">
    <div><span class="eyebrow reveal">Questions</span><h2 class="h2 reveal">{e(l['short'])}, answered.</h2></div>
    <div class="faq">{faqs}</div>
  </div>
</section>

<section class="section--tight dark" data-tone="dark">
  <div class="wrap" style="display:flex;flex-wrap:wrap;gap:28px;justify-content:space-between;align-items:center">
    <h2 class="h2" style="max-width:12em">Ready when you are.</h2>
    <div class="btn-row">{book_btn(slug, 'btn btn--gold')}</div>
  </div>
  <div class="wrap" style="margin-top:36px"><p class="small muted">Closer to {e(other['city'])}? <a class="link" href="../{other['slug']}/">Visit {e(other['short'])}</a></p></div>
</section>"""
    title = f"Nail Salon in {l['city']} | {l['name']} — {l['street'].split(',')[0]}"
    desc = (f"{l['name']} at {l['street']}, {l['city']}. Manicures, pedicures, Gel-X, Bio Gel, lashes and waxing. "
            f"Hours, parking, reviews and online booking. Call {l['phone']}.")
    return page(d, f"{slug}/", title, desc, body, active="locations/", tone="dark",
                schema=[business_schema(l), faq_schema(l["faqs"]), crumbs(l["name"], f"{slug}/")])


def gallery():
    d = 1
    items = ""
    for g in GALLERY:
        loc = BY_SLUG[g["location"]]
        items += f"""<figure class="g-item" data-loc="{g['location']}" tabindex="0">
  <img class="reveal-img" src="../assets/img/gallery/{e(g['image'])}" alt="{e(g['service'])} by {e(g['technician'])}, Luxify Nails {e(loc['short'])}" loading="lazy">
  <figcaption><span class="s">{e(g['service'])}</span><span class="t">{e(g['technician'])} · {e(loc['short'])}</span></figcaption>
</figure>"""
    filters = '<button type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" data-filter="{l["slug"]}" aria-pressed="false">{e(l["short"])}</button>' for l in LOCS)
    body = f"""<section class="g-intro"><div class="wrap">
  <span class="eyebrow reveal">Gallery</span>
  <h1 class="display reveal" style="max-width:9em">Up close.</h1>
  <p class="lede muted reveal" style="max-width:24em;margin-top:24px">Recent work from both salons. Hover, or tap, to see the service and the artist behind it.</p>
  <div class="g-filter" role="group" aria-label="Filter by salon">{filters}</div>
</div></section>
<div class="g-grid">{items}</div>
<section class="section--tight"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:24px;justify-content:space-between;align-items:center">
  <h2 class="h2">See something you love?</h2>
  <div class="btn-row">{"".join(book_btn(l['slug'], 'btn btn--gold' if i == 0 else 'btn') for i, l in enumerate(LOCS))}</div>
</div></section>"""
    return page(d, "gallery/", "Gallery | Luxify Nails Toronto",
                "Nail art, Gel-X, Bio Gel, pedicures and lashes by the artists at Luxify Nails Etobicoke and North York.",
                body, active="gallery/", tone="dark", dark=True, schema=[crumbs("Gallery", "gallery/")])


def simple(path, crumb, title, desc, eyebrow, h1, lede, content, active=""):
    d = 1
    body = f"""<section class="page-head"><div class="wrap">
  <span class="eyebrow reveal">{eyebrow}</span>
  <h1 class="display reveal" style="max-width:10em">{h1}</h1>
  <p class="lede muted reveal" style="max-width:25em;margin-top:28px">{lede}</p>
</div></section>
{content}"""
    return page(d, path, title, desc, body, active=active, schema=[crumbs(crumb, path)])


def about():
    btns = "".join(book_btn(l["slug"], "btn btn--solid") for l in LOCS)
    content = f"""<section class="section" style="padding-top:0"><div class="wrap split split--wide">
  <div class="frame frame--tall"><div class="pmedia" data-parallax="0.08"><img class="reveal-img" src="../assets/img/house.svg" alt="" loading="lazy"></div></div>
  <div class="prose">
    <h2 class="reveal">Where it started</h2>
    <p class="reveal">Luxify Nails opened on Renforth Drive in Etobicoke in 2024 with a simple idea: a nail salon should feel as considered as the work it produces. Clean, calm, unhurried, and precise to the last detail.</p>
    <h2 class="reveal">Two salons, one standard</h2>
    <p class="reveal">Our second salon followed at Leslie Street in North York, near Bayview Village: twelve manicure stations, eight pedicure chairs, a private room for lashes and waxing, filtered air and quiet sound. Both salons share the same menu, the same training and the same promise.</p>
    <h2 class="reveal">The promise</h2>
    <p class="reveal">Award-winning artists, a consultation before every service, and a 100% satisfaction guarantee. If something isn't right, tell us before you leave and we'll make it right.</p>
    <div class="btn-row" style="margin-top:40px">{btns}</div>
  </div>
</div></section>"""
    return simple("about/", "About", "About Luxify Nails | Luxury Nail Salons in Toronto",
                  "The story behind Luxify Nails, a luxury nail salon brand with salons in Etobicoke and North York.",
                  "About", "Quietly exacting.",
                  "A Toronto nail house built on clean technique, calm rooms and finishes that last.", content, "about/")


def policies():
    content = """<section class="section" style="padding-top:0"><div class="wrap prose">
  <h2>Booking</h2>
  <p>Book online for the salon you'll be visiting: each booking button names its salon, and your confirmation shows the address. Online booking opens up to 60 days ahead and takes up to four guests per booking.</p>
  <h2>Arriving</h2>
  <p>Please arrive a few minutes early. We hold your appointment for 10 minutes; after that we may need to shorten your service or move you to the next available time so the clients after you aren't kept waiting.</p>
  <h2>Changes &amp; cancellations</h2>
  <p>Plans change. Please let us know as early as you can, ideally 24 hours ahead, so we can offer your time to someone on our waitlist. You can call either salon directly.</p>
  <h2>Our guarantee</h2>
  <p>We stand behind every service with a 100% satisfaction guarantee. If something isn't right, tell us before you leave and we'll make it right. If you notice an issue after your visit, call the salon you visited and we'll take care of you.</p>
  <h2>Hygiene</h2>
  <p>Stations and tools are cleaned and disinfected between every client, following Toronto Public Health guidance. Please let your artist know about any allergies, sensitivities or skin concerns before your service begins.</p>
  <h2>Little ones</h2>
  <p>Our kids' menu is for children 6 and under. Children must be accompanied by an adult throughout their visit.</p>
  <h2>Gift cards</h2>
  <p>Gift cards are redeemable at both salons and cannot be exchanged for cash.</p>
  <h2>Privacy</h2>
  <p>We use your contact details only to manage your appointments and, if you opt in, to send you offers. We never sell your information.</p>
</div></section>"""
    return simple("policies/", "Policies", "Policies | Luxify Nails",
                  "Booking, arrival, cancellation, guarantee and hygiene policies for Luxify Nails Etobicoke and North York.",
                  "Policies", "The fine print.", "Simple, fair and the same at both salons.", content)


def careers():
    mail = e(CFG["careers_email"])
    roles = [("Nail Artists", "Gel, Gel-X, Bio Gel, BIAB, acrylic and hand-painted art. Experience preferred; we train for our standard."),
             ("Lash Artists", "Classic, hybrid and volume sets, lifts and tints, in a private treatment room."),
             ("Front Desk", "The first and last impression of every visit. Warm, organised and calm on a busy Saturday.")]
    cards = "".join(f'<div class="card"><h3>{n}</h3><p>{t}</p></div>' for n, t in roles)
    content = f"""<section class="section" style="padding-top:0"><div class="wrap">
  <div class="cards">{cards}</div>
  <div class="split" style="margin-top:clamp(64px,8vw,110px);align-items:start">
    <div class="prose"><h2>Why Luxify</h2>
      <ul><li>Commission-based pay and a full, steady book</li><li>Two salons: Etobicoke and North York</li>
      <li>Ongoing training in new techniques and products</li><li>A calm, respectful, team-first room</li></ul>
      <p class="muted" lang="vi">Luxify Nails đang tuyển thợ nail và thợ nối mi. Vui lòng gửi email hoặc gọi cho tiệm.</p></div>
    <div class="prose"><h2>Apply</h2>
      <p>Send a few photos of your work, your experience and which salon you'd prefer to <a class="link" href="mailto:{mail}?subject=Application%20%E2%80%94%20Luxify%20Nails">{mail}</a>, or drop by either salon.</p></div>
  </div>
</div></section>"""
    return simple("careers/", "Careers", "Careers | Join Luxify Nails Toronto",
                  "Nail artist, lash artist and front desk jobs at Luxify Nails in Etobicoke and North York, Toronto.",
                  "Careers", "Join the house.", "We're always glad to meet talented, detail-minded artists.", content)


def gift_cards():
    content = f"""<section class="section" style="padding-top:0"><div class="wrap split">
  <div class="frame frame--wide"><div class="pmedia" data-parallax="0.06"><img class="reveal-img" src="../assets/img/gift.svg" alt="" loading="lazy"></div></div>
  <div class="stack">
    <p class="muted measure">Choose any amount and send it straight to their inbox, or pick up a card at either front desk. Luxify gift cards are redeemable for any service at both salons.</p>
    <div class="btn-row"><a class="btn btn--solid" href="{e(CFG['gift_cards_url'])}" rel="noopener">Buy a gift card online</a></div>
    <p class="small muted">Prefer to buy in person? Visit <a class="link" href="../etobicoke/">Etobicoke</a> or <a class="link" href="../north-york/">North York</a>.</p>
  </div>
</div></section>"""
    return simple("gift-cards/", "Gift Cards", "Gift Cards | Luxify Nails Toronto",
                  "Luxify Nails gift cards, redeemable at Etobicoke and North York. Buy online or in salon.",
                  "Gift Cards", "A quiet luxury, given.", "For birthdays, thank-yous and just because.", content)


def groups():
    mail = e(CFG["email"])
    subj = "?subject=Group%20booking%20enquiry%20%E2%80%94%20Luxify%20Nails"
    btns = "".join(book_btn(l["slug"], "btn btn--solid", f"Book up to 4 at {l['short']}") for l in LOCS)
    content = f"""<section class="section" style="padding-top:0"><div class="wrap">
  <div class="cards">
    <div class="card"><h3>Up to four guests</h3><p>Book online in one go: choose each guest's service and we'll seat you side by side.</p></div>
    <div class="card"><h3>Parties &amp; bridal</h3><p>Five or more? We'll plan the timing, the menu and the chairs with you.</p></div>
    <div class="card"><h3>Corporate</h3><p>Team days, client gifting and staff appreciation, in salon or with gift cards.</p></div>
  </div>
  <div class="split" style="margin-top:clamp(64px,8vw,110px);align-items:start">
    <div class="stack"><h2 class="h2">Small groups</h2><div class="btn-row">{btns}</div></div>
    <div class="stack"><h2 class="h2">Larger groups</h2>
      <p class="muted">Tell us the date, the number of guests, the services and your preferred salon.</p>
      <div class="btn-row"><a class="btn" href="mailto:{mail}{subj}">Email us</a>
        {"".join(f'<a class="btn" href="tel:{tel(l["phone"])}">Call {e(l["short"])}</a>' for l in LOCS)}</div></div>
  </div>
</div></section>"""
    return simple("group-bookings/", "Group & Corporate Bookings",
                  "Group & Corporate Bookings | Luxify Nails Toronto",
                  "Book manicures and pedicures for groups, bridal parties and corporate events at Luxify Nails Etobicoke or North York.",
                  "Group &amp; Corporate", "Bring everyone.", "Birthdays, bridal parties and team days, seated side by side.", content)


def franchise():
    """Franchise with Luxify (Dec 2026): the opportunity, the LuxifyOS edge, support, investment at a glance, formats,
    the path to opening, FAQ and an inquiry form. Numbers live in site.config.json ("franchise"); the form opens a
    pre-filled email. Not an offer to sell: in Ontario a franchise is offered only with a disclosure document."""
    F = CFG["franchise"]
    mail = e(F["email"])
    stats = "".join(f'<div class="fr-stat"><span class="fr-num">{e(n)}</span><span class="fr-lbl">{e(t)}</span></div>' for n, t in F["stats"])
    edge = [("Luna", "An AI receptionist that answers, books and moves appointments by phone, day and night."),
            ("LuxMembers", "Tiered loyalty and a client app that bring clients back every few weeks."),
            ("Front desk", "Booking, checkout, gift cards, deposits, the client-facing bill display and review requests."),
            ("Owner view", "Live sales by salon and technician, commissions and payroll, built in.")]
    edge_html = "".join(f'<div class="fr-edge"><span class="eyebrow">{n}</span><p>{t}</p></div>' for n, t in edge)
    support = [("Site and build-out", "Location scouting, lease review and the Luxify design package."),
               ("Training", "Owner, front desk and technician training to the Luxify standard, at our salons."),
               ("Hiring", "Our technician recruiting pipeline, interview guides and commission pay system."),
               ("Grand opening", "Launch campaign, Google profile and social set-up, opening offers."),
               ("Supplies", "Brand-standard products and tools at group pricing."),
               ("Ongoing coaching", "A monthly review of your numbers with our team, and new playbooks as we learn.")]
    support_html = "".join(f'<div class="card"><h3>{n}</h3><p>{t}</p></div>' for n, t in support)
    invest = [("Franchise fee", F["fee"]), ("Total investment", F["investment"]), ("Royalty", F["royalty"]),
              ("Brand fund", F["brand_fund"]), ("Liquid capital", F["liquid"]), ("Net worth", F["net_worth"])]
    invest_html = "".join(f'<div class="fr-inv"><span class="fr-lbl">{e(k)}</span><span class="fr-val">{e(v)}</span></div>' for k, v in invest)
    formats = [("New studio", "A new Luxify of 6 to 10 stations in a plaza, mall or main street."),
               ("Conversion", "Already own a nail salon? Bring it under the Luxify name, systems and software."),
               ("Multi-unit", "Develop three or more salons across an Ontario region on a set schedule.")]
    formats_html = "".join(f'<div class="card"><h3>{n}</h3><p>{t}</p></div>' for n, t in formats)
    steps = ["Send an inquiry", "Discovery call", "Review the disclosure document", "Visit a Luxify salon",
             "Sign and choose a site", "Train and open"]
    steps_html = "".join(f'<li><span class="fr-step">{i + 1}</span>{e(t)}</li>' for i, t in enumerate(steps))
    faqs = F["faqs"]
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    capital = "".join(f"<option>{e(o)}</option>" for o in ["Under $100k", "$100k to $250k", "$250k to $500k", "$500k+"])
    timeline = "".join(f"<option>{e(o)}</option>" for o in ["Within 6 months", "6 to 12 months", "12+ months", "Just exploring"])
    fmt_opts = "".join(f"<option>{e(o)}</option>" for o, _ in formats)
    content = f"""<section class="section--tight dark" data-tone="dark"><div class="wrap fr-stats">{stats}</div></section>

<section class="section"><div class="wrap split split--wide">
  <div class="frame frame--tall"><div class="pmedia" data-parallax="0.06"><img class="reveal-img" src="../assets/img/franchise/nails.jpg" alt="A fresh nude gel manicure with a fine gold line" loading="lazy"></div></div>
  <div class="stack"><span class="eyebrow">Why nails, why now</span><h2 class="h2">A visit every few weeks, by design.</h2><p class="muted">Gel and acrylic sets need refills, so good clients come back on a schedule. Studios fit a small footprint, and the market is still mostly independent salons with few premium brands.</p>
    <p class="muted">Luxify grew from one salon to three in the GTA, with the brand, systems and team to keep each one consistent.</p></div>
</div></section>

<section class="section dark" data-tone="dark"><div class="wrap">
  <div class="split split--wide">
    <div class="stack"><span class="eyebrow">The Luxify advantage</span>
      <h2 class="h2" style="max-width:12em">Every Luxify runs on LuxifyOS, our own software.</h2>
      <p class="muted measure" style="margin-top:20px">Most salons stitch together a booking app, a phone line and a spreadsheet. Ours is one system, built by an owner who runs it every day.</p></div>
    <div class="frame frame--tall"><div class="pmedia" data-parallax="0.06"><img class="reveal-img" src="../assets/img/franchise/front-desk.jpg" alt="A Luxify front desk with the booking calendar on a tablet" loading="lazy"></div></div>
  </div>
  <div class="fr-edges">{edge_html}</div>
</div></section>

<section class="section"><div class="wrap">
  <span class="eyebrow">Support, start to finish</span><h2 class="h2">You won't open alone.</h2>
  <div class="fr-band" style="margin-top:40px"><div class="frame frame--wide"><div class="pmedia" data-parallax="0.05"><img class="reveal-img" src="../assets/img/franchise/training.jpg" alt="Hands-on technician training at a Luxify salon" loading="lazy"></div></div></div>
  <div class="cards" style="margin-top:24px">{support_html}</div>
</div></section>

<section class="section--tight" id="investment" style="background:var(--soft,#f7f4ee)"><div class="wrap">
  <span class="eyebrow">Investment at a glance</span><h2 class="h2">Clear numbers, up front.</h2>
  <div class="fr-invs">{invest_html}</div>
  <p class="small muted" style="margin-top:18px">{e(F["investment_note"])}</p>
</div></section>

<section class="section"><div class="wrap">
  <div class="split split--wide" style="align-items:center">
    <div class="stack"><span class="eyebrow">Ways to own</span><h2 class="h2">Start new, convert, or grow a region.</h2>
      <p class="muted">Your Luxify, in your community: the same look, standard and system as ours.</p></div>
    <div class="frame frame--wide"><div class="pmedia" data-parallax="0.06"><img class="reveal-img" src="../assets/img/franchise/storefront.jpg" alt="A Luxify salon storefront glowing at night" loading="lazy"></div></div>
  </div>
  <div class="cards" style="margin-top:40px">{formats_html}</div>
  <p class="muted" style="margin-top:28px">Territories are available across Ontario.</p>
</div></section>

<section class="section--tight dark" data-tone="dark"><div class="wrap">
  <span class="eyebrow">Your path to opening</span><h2 class="h2">Six steps, about six to nine months.</h2>
  <ol class="fr-steps">{steps_html}</ol>
</div></section>

<section class="section"><div class="wrap split" style="align-items:start">
  <div class="stack"><span class="eyebrow">Who we're looking for</span><h2 class="h2">Hospitality first.</h2>
    <ul class="fr-list"><li>Owner-operators, or investors with a strong salon manager</li><li>Salon owners ready to convert to a premium brand</li><li>People who care about service, cleanliness and their team</li><li>Nail experience helps, but isn't required</li></ul></div>
  <div class="stack"><span class="eyebrow">Questions</span><div class="faq">{faq_html}</div></div>
</div></section>

<section class="section dark" data-tone="dark" id="inquire"><div class="wrap split" style="align-items:start">
  <div class="stack"><span class="eyebrow">Inquire</span><h2 class="h2">Get the franchise details.</h2>
    <p class="muted">Tell us a little about you. We'll reply with the franchise overview and book a discovery call.</p>
    <p class="small muted">Prefer email? <a class="link" href="mailto:{mail}?subject=Franchise%20inquiry%20%E2%80%94%20Luxify%20Nails">{mail}</a></p></div>
  <form class="fr-form" data-franchise-form data-to="{mail}" novalidate>
    <label>Full name<input name="Name" autocomplete="name" required></label>
    <label>Email<input name="Email" type="email" autocomplete="email" required></label>
    <label>Phone<input name="Phone" type="tel" autocomplete="tel" required></label>
    <label>City or area of interest<input name="Area" placeholder="Ottawa, Hamilton, Barrie…" required></label>
    <label>Way to own<select name="Format">{fmt_opts}</select></label>
    <label>Liquid capital<select name="Liquid capital">{capital}</select></label>
    <label>Timeline<select name="Timeline">{timeline}</select></label>
    <label>Do you own a salon today?<select name="Owns a salon"><option>No</option><option>Yes</option></select></label>
    <label class="fr-wide">Anything else<textarea name="Notes" rows="3"></textarea></label>
    <p class="fr-error small" role="alert" hidden>Please fill in your name, email, phone and area.</p>
    <button class="btn btn--gold fr-wide" type="submit">Send my inquiry</button>
    <p class="small muted fr-wide">This opens your email app with your answers filled in, ready to send.</p>
  </form>
</div></section>

<section class="section--tight"><div class="wrap"><p class="small muted measure">This page is not an offer to sell a franchise. An offer can only be made by delivering a franchise disclosure document, as required by Ontario's Arthur Wishart Act (Franchise Disclosure), 2000. Figures are estimates and will be confirmed in the disclosure document.</p></div></section>
<script>
document.querySelectorAll('[data-franchise-form]').forEach(function (f) {{
  f.addEventListener('submit', function (ev) {{
    ev.preventDefault();
    var err = f.querySelector('.fr-error'), ok = true;
    f.querySelectorAll('[required]').forEach(function (i) {{ if (!i.value.trim() || (i.type === 'email' && !/^\\S+@\\S+\\.\\S+$/.test(i.value))) ok = false; }});
    err.hidden = ok; if (!ok) return;
    var lines = []; new FormData(f).forEach(function (v, k) {{ if (String(v).trim()) lines.push(k + ': ' + v); }});
    var name = (f.elements['Name'].value || '').trim();
    location.href = 'mailto:' + f.dataset.to + '?subject=' + encodeURIComponent('Franchise inquiry — ' + name + ' (' + f.elements['Area'].value.trim() + ')') + '&body=' + encodeURIComponent(lines.join('\\n'));
  }});
  f.addEventListener('input', function () {{ f.querySelector('.fr-error').hidden = true; }});
}});
</script>"""
    hero = page_hero(1, "Franchise with Luxify", "Own a Luxify.",
                     "The modern nail salon, built to scale.", "franchise/hero.jpg",
                     buttons='<a class="btn btn--gold" href="#inquire">Get the franchise details</a>'
                             '<a class="btn" href="#investment">See the investment</a>',
                     extra='<p class="hero-line reveal" style="--d:.7s;margin-top:14px;max-width:34em;font-size:17px;opacity:.85">'
                           'A premium brand, our own software and AI front desk, and a team that has opened three salons.</p>')
    return page(1, "franchise/", "Franchise with Luxify Nails | Own a premium nail salon in Ontario",
                "Own a Luxify Nails salon in Ontario: a premium nail brand with its own booking software and AI receptionist. "
                "New studios, salon conversions and multi-unit territories. Franchise fee, investment and support.",
                hero + content, active="franchise/", tone="dark", schema=[crumbs("Franchise", "franchise/")],
                image="assets/img/franchise/hero.jpg")


def not_found():
    body = f"""<section class="page-head" style="min-height:70vh"><div class="wrap">
  <span class="eyebrow">404</span><h1 class="display">Not here.</h1>
  <p class="lede muted" style="margin-top:28px">The page you're looking for has moved. Try the <a class="link" href="/">home page</a>.</p>
  <div class="btn-row" style="margin-top:36px">{"".join(book_btn(l['slug'], 'btn btn--solid') for l in LOCS)}</div>
</div></section>"""
    return page(0, "404.html", "Page not found | Luxify Nails", "Page not found.", body)


# ---------- build ----------
def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "assets", DIST / "assets")
    pages = {
        "": home(), "services": services(), "locations": locations_page(), "gallery": gallery(),
        "about": about(), "policies": policies(), "careers": careers(), "gift-cards": gift_cards(),
        "group-bookings": groups(), "franchise": franchise(),
    }
    for l in LOCS:
        pages[l["slug"]] = location(l)
    for path, content in pages.items():
        write(path, content)
    (DIST / "404.html").write_text(not_found(), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}/{p + '/' if p else ''}</loc><lastmod>{date.today()}</lastmod></url>"
                   for p in pages)
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (DIST / ".nojekyll").write_text("")
    print(f"Built {len(pages) + 1} pages into {DIST}")


if __name__ == "__main__":
    main()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
        print("Preview at http://localhost:8000")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
