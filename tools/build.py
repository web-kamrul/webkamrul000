#!/usr/bin/env python3
"""Builds every page of the site. Edit the text here, then run: python3 tools/build.py"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://web-kamrul.github.io/webkamrul000/"
MAIN = "https://webkamrul.com/"
CAL = "https://calendly.com/webkamrul000111/30-min-free-consultation"
WA = "https://wa.me/8801750300958"
MAIL = "contact@webkamrul.com"

# Contact form: same receiver as webkamrul.com (Google Apps Script, then Google Sheet and email).
# These three values are public by design. The Turnstile secret lives only in the Apps Script.
FORM_URL = "https://script.google.com/macros/s/AKfycbxQzr256wS1WDAzIaWy0maA1b3BMHkMG4LzyCg4-ojT6L29CxVlro_i67SFeXpWaMlbOw/exec"
FORM_TOKEN = "wk_9bwFzd8iT22lN8eLoHAqmTqr"
FORM_SITEKEY = "0x4AAAAAAGtdncGzjI-Wv3G5"

# ===================== Icons =====================
ICONS = {
    "arrow": '<path d="M7 17 17 7M8 7h9v9"/>',
    "down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5"/>',
    "menu": '<path d="M4 9h16M4 15h16"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3.5 6 3.5 9S15 18 12 21c-3-3-3.5-6-3.5-9S9 6 12 3Z"/>',
    "cart": '<path d="M3 4h2.5l2.2 11h10L20 7.5H6.3"/><circle cx="9" cy="19.5" r="1.3"/><circle cx="16.5" cy="19.5" r="1.3"/>',
    "chat": '<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4.2A8 8 0 1 1 20 12Z"/><path d="M9 12h.01M12 12h.01M15 12h.01"/>',
    "flow": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.5 6H15a3 3 0 0 1 0 6H9a3 3 0 0 0 0 6h6.5"/>',
    "pin": '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21Z"/><circle cx="12" cy="9.500" r="2.500"/>',
    "shield": '<path d="M12 3 5 6v5.500c0 4.500 3 7.800 7 9.500 4-1.700 7-5 7-9.500V6l-7-3Z"/><path d="m9 12 2.200 2.200L15.200 10"/>',
    "mail": '<rect x="3.500" y="5.500" width="17" height="13" rx="2.500"/><path d="m4.500 7.500 7.500 5.500 7.500-5.500"/>',
    "phone": '<path d="M6 3.500h3l1.500 4-2 1.500a11 11 0 0 0 5 5l1.500-2 4 1.500v3a2 2 0 0 1-2 2A15 15 0 0 1 4 5.500a2 2 0 0 1 2-2Z"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.500 20a7.500 7.500 0 0 1 15 0"/>',
    "doc": '<path d="M6 3.500h8l4 4v13H6z"/><path d="M9 12h6M9 16h6"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 8-8M16 7l3 3"/>',
    "clock": '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3 2"/>',
}


def ic(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def circ(name="arrow"):
    return f'<span class="ic">{ic(name)}</span>'


def btn(text, href, cls="", icon="arrow"):
    ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="btn {cls}" href="{href}"{ext}>{text}{circ(icon) if icon else ""}</a>'


def cap(n, text):
    return f'<p class="cap"><i>({n:02d})</i>{text}</p>'


def pic(root, name, alt="", eager=False, w=1800, h=1200):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<div class="photo"><img src="{root}assets/img/{name}.webp" alt="{alt}" width="{w}" height="{h}" {load}></div><div class="shade"></div>'


def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{ic('check')}{i}</li>" for i in items) + "</ul>"


def head(n, label, title, lead="", extra=""):
    right = f'<p class="lead" data-up>{lead}</p>' if lead else extra
    return f'<div class="head"><div>{cap(n, label)}<h2 data-words>{title}</h2></div>{right}</div>'


# ===================== Content =====================
NAV = [("Services", "services/"), ("Work", "work/"), ("About", "about/"),
       ("Approach", "approach/"), ("Insights", "insights/"), ("Contact", "contact/")]

WORK = [
    ("Apex Roof Coatings", "work-apex-commercial", "Trades", "Melbourne, Australia", "https://apexcommercialroofing.com.au/", "Commercial roofing website with a before and after slider, featured projects and a free quote form."),
    ("Four Star Medical Center", "work-four-star", "Healthcare", "Ajman, UAE", "https://fourstarmedicalcenter.com/", "Medical centre website with online appointment booking, WhatsApp chat and doctor pages."),
    ("DCG Plumbing", "work-dcg-plumbing", "Trades", "Mornington Peninsula, Australia", "https://dcgplumbing.com.au/", "Local plumber website with a suburbs section, click-to-call and Google reviews."),
    ("SK Metal Works Ltd", "work-sk-metal", "Engineering", "Christchurch, New Zealand", "https://skmetalworksltd.com/", "Welding and fabrication website with a quote request page and project gallery."),
    ("Falconpilot Media", "work-falconpilot-media", "Agency", "Dubai, UAE", "https://falconpilotmedia.com/", "Marketing agency website with a lead request form, portfolio and filtered blog."),
    ("S&amp;S Carpentry", "work-sons-carpent", "Trades", "Melbourne, Australia", "https://ssonscarpentry.com.au/", "Family carpentry business with a photo gallery, job videos and free quote form."),
    ("Young Construct", "work-young-construct", "Trades", "Melbourne, Australia", "https://youngconstruct.com.au/", "Renovation builder with service area pages for local search and a project gallery."),
    ("Elite Plumbing &amp; Drains", "work-elite-plumbing", "Trades", "Melbourne, Australia", "https://eliteplumbingdrains.com.au/", "24/7 plumber website with emergency call buttons and a service area map."),
    ("Rapid Line Boring", "work-rapid-line", "Engineering", "Victoria, Australia", "https://rapidlineboring.com.au/", "Mobile machining website with a detailed quote form and recent work photos."),
    ("C.H. Building", "work-ch-building", "Trades", "Bayside Melbourne, Australia", "https://chbuilding.com.au/", "Building company website with a consultation form and downloadable portfolio."),
    ("Grassroots Media", "work-grassroots-media", "Agency", "Kingston, Jamaica", "https://grassrootsmediaonline.com/", "Video production studio with work shown as reels and a budget based quote form."),
    ("A4H Outsourcing", "work-a4h-outsourcing", "Business", "Chattogram, Bangladesh", "https://a4hgroup.com/", "Outsourcing company website with eleven services, clearly organised."),
]

POSTS = [
    ("small-business-website-cost", "How much does a small business website cost in 2027?", "Web design", "small-business-website-cost-guide", "What a small business website really costs: price ranges, yearly costs and where it is safe to save."),
    ("wordpress-vs-wix-vs-squarespace", "WordPress vs Wix vs Squarespace for local businesses", "Web design", "wordpress-vs-wix-vs-squarespace", "An honest comparison of cost, ease of use, SEO, flexibility and who really owns your site."),
    ("ai-chatbot-for-hvac-companies", "Does your HVAC company need an AI chatbot?", "AI and automation", "ai-chatbot-for-hvac-companies", "7 ways an AI chatbot books more HVAC jobs, and how to tell if your company needs one."),
    ("google-business-profile-optimization-checklist", "Google Business Profile optimization checklist", "Local SEO", "google-business-profile-optimization-checklist", "12 steps for local businesses: categories, services, photos, reviews and more."),
    ("missed-call-text-back-for-plumbers", "How missed-call text-back saves plumbing jobs", "AI and automation", "missed-call-text-back-for-plumbers", "Text callers back within seconds and keep the lead with you, even when you are on a job."),
    ("wordpress-maintenance-checklist", "WordPress maintenance checklist: what to do monthly", "Website care", "wordpress-maintenance-checklist", "A simple monthly routine: backups, updates, security, form tests, speed and more."),
]
POST_DATE = "Dec 20, 2026"


def post_body(slug):
    s = (ROOT / "tools/posts" / f"{slug}.html").read_text()
    for p in POSTS:
        s = s.replace(f'href="{MAIN}{p[0]}/"', f'href="../{p[0]}/"')
    return s


def mins(slug):
    return max(1, round(len(re.sub(r"<[^>]+>", " ", post_body(slug)).split()) / 200))


def work_card(root, w, i=0):
    return (f'<a class="post" href="{w[4]}" target="_blank" rel="noopener" data-up style="--i:{i}"><div class="pic">'
            f'<img src="{root}assets/img/{w[1]}.webp" alt="{w[0]} website homepage" width="1024" height="576" loading="lazy"><span class="tag">{w[2]}</span></div>'
            f'<div class="post-b"><p class="meta sm"><span>{w[3]}</span></p><h3>{w[0]}</h3><p class="txt">{w[5]}</p></div></a>')


def post_card(root, p, i=0):
    return (f'<a class="post" href="{root}insights/{p[0]}/" data-up style="--i:{i}"><div class="pic">'
            f'<img src="{root}assets/img/blog-{p[3]}.webp" alt="" width="1200" height="800" loading="lazy"><span class="tag">{p[2]}</span></div>'
            f'<div class="post-b"><p class="meta sm"><span>{POST_DATE}</span><span>{mins(p[0])} min read</span></p><h3>{p[1]}</h3><p class="txt">{p[4]}</p></div></a>')


# ===================== Page Shell =====================
def footer(root, solo=False):
    links = lambda items: "".join(f'<a href="{h}"' + (' target="_blank" rel="noopener"' if h.startswith("http") else "") + f">{t}</a>" for t, h in items)
    return f'''<footer class="foot{' solo' if solo else ''}">
<div class="foot-t sm"><span>© 2026 WebKamrul</span><span>All rights reserved</span></div>
<div class="foot-g">
<div><p class="h4">Websites and automation for businesses that do real work.</p><p class="txt">Sylhet, Bangladesh. Working with the US, UK and Australia.</p></div>
<div><p class="cap">Explore</p>{links([("Work", root + "work/"), ("About", root + "about/"), ("Approach", root + "approach/"), ("Insights", root + "insights/")])}</div>
<div><p class="cap">Services</p>{links([("Websites", root + "services/#websites"), ("AI chatbots", root + "services/#automation"), ("SEO and care", root + "services/#growth"), ("webkamrul.com", MAIN)])}</div>
<div><p class="cap">Connect</p>{links([("LinkedIn", "https://www.linkedin.com/in/web-kamrul/"), ("Fiverr", "https://www.fiverr.com/webexpertkamrul"), ("Facebook", "https://www.facebook.com/webkamrul000"), ("GitHub", "https://github.com/web-kamrul")])}</div>
</div>
<svg class="word" viewBox="0 0 1304 232" role="img" aria-label="WebKamrul"><text x="-8" y="222" textLength="1318" lengthAdjust="spacingAndGlyphs" font-family="Inter, sans-serif" font-size="286" font-weight="500" letter-spacing="-14">WebKamrul</text></svg>
</footer>'''


def cta(root):
    return f'''<section class="panel cta">{pic(root, "cta")}
<p class="pill glass" data-up><span class="dot pulse"></span>Available for new projects</p>
<h2 class="h2-xl" data-words>Ready for a website that <em>works for you?</em></h2>
<p class="lead" data-up>Book a free 30-minute call. I will look at your business and tell you what will bring the most new customers first.</p>
<div class="acts" data-up>{btn("Book a free call", CAL, "lime")}{btn(MAIL, "mailto:" + MAIL, "glass", None)}</div>
{footer(root)}</section>'''


def page(path, title, desc, body, canonical=None, end=None, kind="website", root=None, extra=""):
    depth = path.count("/")
    root = "../" * depth if root is None else root
    section = path.split("/")[0] + "/" if depth else ""
    nav = "".join(f'<a href="{root}{h}"{" aria-current=page" if h == section else ""}>{t}</a>' for t, h in NAV)
    out = f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical or SITE + path}">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE + path}">
<meta property="og:image" content="{SITE}assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1f3d2e">
<link rel="icon" href="{root}assets/img/favicon.png">
<link rel="preload" href="{root}assets/fonts/inter-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/style.css">
<script>(function(d){{d.classList.add('js');try{{var t=localStorage.getItem('wk-theme');if(t)d.dataset.theme=t}}catch(e){{}}}})(document.documentElement)</script>
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="bar">
<a class="logo" href="{root or './'}"><img src="{root}assets/img/kamrul-96.webp" alt="" width="28" height="28">WebKamrul</a>
<nav class="links" id="menu" aria-label="Main">{nav}</nav>
<div class="tools">
<button class="rnd" type="button" data-theme-toggle aria-label="Switch between light and dark mode">{ic("moon", "moon")}{ic("sun", "sun")}</button>
{btn("Book a call", CAL)}
<button class="rnd burger" type="button" aria-label="Menu" aria-controls="menu" aria-expanded="false">{ic("menu")}</button>
</div></div></header>
<main id="main">
{body}
</main>
{cta(root) if end is None else end}
<script src="{root}assets/js/main.js" defer></script>
</body>
</html>
'''
    f = ROOT / path / "index.html" if not path.endswith(".html") else ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)


# ===================== Home =====================
def home():
    r = ""
    strip = "".join(f"<span>{w[0]}</span>" for w in WORK)
    svc = [
        ("", "globe", "Websites and stores", "Fast WordPress websites and WooCommerce stores that turn visitors into calls, bookings and orders.", ["WordPress", "Elementor", "WooCommerce"], "websites"),
        ("green", "flow", "AI and automation", "Chatbots that answer day and night, instant replies, and bookings that land in your calendar.", ["AI chatbot", "n8n", "Booking"], "automation"),
        ("deep", "pin", "Local SEO and care", "Get found on Google Maps, then keep your site fast, safe and up to date every month.", ["Google Maps", "Speed", "Maintenance"], "growth"),
    ]
    cards = "".join(
        f'<a class="svc {c}" href="services/#{a}" data-up style="--i:{i}"><div class="svc-top"><span class="ic">{ic(k)}</span><span class="cap">{i + 1:02d}.</span></div><h3>{t}</h3><p class="txt">{d}</p><div class="tags">{"".join(f"<span>{x}</span>" for x in g)}</div></a>'
        for i, (c, k, t, d, g, a) in enumerate(svc))
    stairs = [("Talk", "Free call", "We talk about your business, your customers and your goals. No pressure."),
              ("Plan", "Fixed quote", "You get a clear plan, a price and a launch date before any work starts."),
              ("Build", "Design and build", "I design and build the site and connect the automation. You review every step."),
              ("Launch", "Launch and grow", "Your site goes live ready for Google, and I stay on to look after it.")]
    body = f'''<section class="panel hero">{pic(r, "hero", eager=True)}
<div class="hero-row"><div>
<p class="pill glass" data-up><span class="dot pulse"></span>Web designer and AI automation expert</p>
<h1 data-words>Websites that <em>win work</em> while you sleep.</h1>
<p class="lead" data-up>I’m Kamrul. I build fast WordPress websites, AI chatbots and booking automations for small businesses in the US, UK and Australia.</p>
<div class="acts" data-up>{btn("Book a free call", CAL, "lime")}{btn("See my work", "work/", "glass", None)}</div>
</div>
<div class="avail" data-up style="--i:3"><div class="avail-top"><img src="assets/img/kamrul-96.webp" alt="Kamrul" width="44" height="44"><span class="cap">Open</span></div>
<h2 class="h4">Available for new projects</h2><p>Tell me what you need and get a clear reply within 24 hours.</p>
<a class="go" href="contact/">Start a conversation{circ()}</a></div></div>
</section>
<section class="strip"><p class="sm">Businesses I have built websites for</p><div class="mq"><div>{strip}<span hidden></span>{strip.replace("<span>", '<span aria-hidden="true">')}</div></div></section>
<section class="sec"><div class="wrap split topline">{cap(1, "Who I am")}<div>
<h2 class="say" data-ink>For 6 years I have helped small businesses get websites that load fast, rank on Google and bring in enquiries. You work with me directly, from the first call to launch day and after.</h2>
<div class="stats"><div data-up><div class="num">6+</div><p>Years building WordPress websites</p></div><div data-up style="--i:1"><div class="num">500+</div><p>Projects delivered: websites, stores and automations</p></div><div data-up style="--i:2"><div class="num">179</div><p>Five-star reviews from real Fiverr clients</p></div></div>
</div></div></section>
<section class="sec"><div class="wrap">{head(2, "Services", "Everything you need to <em>win</em> customers.", "Three areas, one person. Pick one service or combine them, and grow when you are ready.")}<div class="g3">{cards}</div></div></section>
<section class="panel impact">{pic(r, "impact")}{cap(3, "Results")}
<h2 data-words>Every project is built to bring in <em>calls, bookings</em> and sales.</h2>
<div class="impact-row"><p class="sm">Review count is from my Fiverr seller profile. The 12 websites are on the work page.</p>
<ul class="bars"><li data-up><div class="num">5.0</div><p class="sm">Average rating on Fiverr, from 179 reviews</p></li><li data-up style="--i:1"><div class="num">12</div><p class="sm">Live client websites you can open today</p></li><li data-up style="--i:2"><div class="num">7</div><p class="sm">Days to launch for most business websites</p></li></ul></div></section>
<section class="panel green glow steps">{head(4, "Approach", "From call to launch in a <em>week.</em>", "A clear path from first conversation to live website, so you always know what happens next.")}
<ol class="stairs">{"".join(f'<li data-up style="--i:{i}"><p class="cap"><span class="dot"></span>{i + 1:02d} · {a}</p><h3>{b}</h3><p class="txt">{c}</p></li>' for i, (a, b, c) in enumerate(stairs))}</ol></section>
<section class="sec"><div class="wrap">{head(5, "Selected work", "Real sites for <em>real</em> businesses.", extra=btn("All projects", "work/", "line"))}<div class="g3">{"".join(work_card(r, w, i) for i, w in enumerate(WORK[:3]))}</div></div></section>
<section class="sec"><div class="wrap"><div class="half"><div>{cap(6, "Principles")}<h2 data-words>How I work</h2></div><p class="say" data-ink>A website should work as hard as you do. Mine bring in enquiries and handle the busywork.</p></div>
<div class="row" data-up><span class="n sm">01</span><div><p class="sm">No middlemen</p><h3>The person you talk to is the person building your site.</h3></div></div>
<div class="row on" data-up><div><span class="n sm">02</span><div class="mini"><div class="num">5.0</div><div><b>Average client rating</b><p class="sm">Across 179 Fiverr reviews</p></div></div></div>
<div><p class="sm">Clear price and timeline</p><h3>You know the cost and the launch date before we start.</h3><div class="big"><strong>7 days</strong><span class="cap">Typical launch</span></div><div class="row-end"><p class="txt">Most business websites go live within one week, and you review everything before it is published.</p>{btn("My approach", "approach/")}</div></div></div>
<div class="row" data-up><span class="n sm">03</span><div><p class="sm">You own everything</p><h3>Your domain, website, content and logins stay yours.</h3></div></div>
</div></section>
<section class="sec"><div class="wrap">{head(7, "Insights", "Notes from the <em>workbench.</em>", extra=btn("All insights", "insights/", "line"))}<div class="g3">{"".join(post_card(r, p, i) for i, p in enumerate(POSTS[:3]))}</div></div></section>'''
    ld = {"@context": "https://schema.org", "@type": "Person", "name": "Kamrul Islam", "alternateName": "WebKamrul", "jobTitle": "WordPress Web Designer and AI Automation Expert", "url": MAIN, "image": SITE + "assets/img/kamrul.webp", "sameAs": ["https://www.linkedin.com/in/web-kamrul/", "https://www.fiverr.com/webexpertkamrul", "https://github.com/web-kamrul", "https://www.facebook.com/webkamrul000", "https://www.instagram.com/webkamrul/"]}
    page("", "Kamrul Islam | Web Designer and AI Automation Expert", "Portfolio of Kamrul Islam (WebKamrul). Fast WordPress websites, AI chatbots and booking automations for small businesses in the US, UK and Australia.", body, extra=f'<script type="application/ld+json">{json.dumps(ld)}</script>\n')


# ===================== Services =====================
def services():
    r = "../"
    prac = [
        ("websites", "globe", "Websites and <em>stores</em>", "A modern site that explains what you do in seconds and makes it easy to call, book, buy or ask for a quote.",
         ["WordPress website design", "WooCommerce online stores", "Landing pages", "Redesigns and migration"], ["Mobile-first", "SEO-ready", "Easy to edit"], "svc-website", "Web designer working on a website layout", "7 days", "Typical launch time for a business website"),
        ("automation", "chat", "AI and <em>automation</em>", "Every form, call and chat gets an instant reply and a booked slot on your calendar, built with n8n and the tools you already use.",
         ["AI chatbot trained on your business", "Lead and booking automation", "Missed-call text back", "Google review requests"], ["No lead goes cold", "Less admin", "Always on"], "svc-chatbot", "Person typing a message to a business on a phone", "24/7", "Your chatbot answers, even when you are asleep"),
        ("growth", "pin", "Local SEO and <em>care</em>", "Show up when nearby customers search for what you do, then keep the site fast, safe and backed up every month.",
         ["Google Business Profile", "Local keyword pages", "Speed optimization", "Updates, backups and security"], ["Found on Maps", "More reviews", "Monthly report"], "svc-seo", "Customer looking at a local map on a phone", "Daily", "Off-site backups with every care plan"),
    ]
    blocks = ""
    for i, (a, k, t, d, inc, out, im, alt, st, sl) in enumerate(prac):
        txt = f'''<div><p class="cap"><span class="ic">{ic(k)}</span><i>({i + 2:02d})</i>Service {i + 1:02d}</p><h2 data-words>{t}</h2><p class="lead" data-up>{d}</p>
<ul class="inc">{"".join(f"<li data-up><span class='cap'>{n + 1:02d}</span>{x}{ic('check')}</li>" for n, x in enumerate(inc))}</ul>
<p class="cap">What you get</p><div class="tags">{"".join(f"<span>{x}</span>" for x in out)}</div><div class="acts" style="margin-top:36px">{btn("Discuss your project", "../contact/", "lime" if i == 1 else "")}</div></div>'''
        im = f'<div class="prac-pic" data-up><div class="photo"><img src="../assets/img/{im}.webp" alt="{alt}" loading="lazy" width="900" height="600"></div><div class="stat"><div class="num">{st}</div><p class="sm">{sl}</p></div></div>'
        blocks += (f'<section class="panel green prac-panel" id="{a}"><div class="prac flip">{txt}{im}</div></section>' if i == 1
                   else f'<section class="sec" id="{a}"><div class="wrap prac">{txt}{im}</div></section>')
    plans = [("", "clock", "One-off", "Website launch", "A complete website, designed, built and handed over so you can run it yourself.", ["Custom design, no template look", "Mobile-first and fast loading", "On-page SEO and Google setup", "Contact forms and click-to-call"], "Get a website quote", ""),
             ("deep", "flow", "Site plus automation", "Website and automation", "A new site that also answers questions, books appointments and follows up for you.", ["Everything in the website launch", "AI chatbot trained on your business", "Calendar booking and reminders", "Leads saved to a sheet or CRM"], "Plan my setup", "lime"),
             ("", "shield", "Monthly", "Website care", "Updates, backups and quick fixes, with a short report showing what was done.", ["Plugin, theme and core updates", "Daily off-site backups", "Malware and uptime monitoring", "Small content edits each month"], "Look after my site", "")]
    cards = "".join(f'<div class="plan {c}" data-up style="--i:{i}"><div class="plan-top"><span class="pill">{ic(k)}{w}</span>{"<span class=" + chr(34) + "cap new" + chr(34) + ">Full setup</span>" if c else ""}</div><h3>{t}</h3><p class="txt">{d}</p>{ticks(l)}{btn(b, "../contact/", "wide " + bc)}</div>' for i, (c, k, w, t, d, l, b, bc) in enumerate(plans))
    faq = [("How much does a website cost?", "There is no fixed price, because every project is different. It depends on the number of pages, the features you want and any automation. After a free call I send you a clear quote before any work starts."),
           ("How long does it take?", "Most websites go live within one week. I keep you updated along the way so you can review everything before it is published."),
           ("Can I hire you for just one service?", "Yes. You can book a single service, like an AI chatbot for your current website or monthly maintenance, and add more later."),
           ("Will I be able to update my website myself?", "Yes. I build with WordPress and Elementor and show you how to edit text, images and prices. You fully own the website and all its content."),
           ("Do you work with clients in other countries?", "Yes. I work with businesses in the US, UK, Australia and more. I plan calls around your time zone and keep you updated by WhatsApp, email or video call.")]
    qs = "".join(f'<details{" open" if i == 0 else ""}><summary><h3 style="font-size:20px;letter-spacing:-.015em">{q}</h3><span class="ic">{ic("plus")}</span></summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq))
    jump = "".join(f'<a class="glass" href="#{a}"><span class="cap">{i + 1:02d}</span>{t}<span class="ic">{ic("down")}</span></a>' for i, (a, t) in enumerate([("websites", "Websites and stores"), ("automation", "AI and automation"), ("growth", "Local SEO and care")]))
    body = f'''<section class="panel phero">{pic(r, "services", eager=True)}<nav class="crumb glass" aria-label="Breadcrumb"><a href="../">Home</a>/<b>Services</b></nav>
<div class="phero-row"><h1 data-words>Services that <em>move</em> your business.</h1><div class="jump" data-up><p class="lead">Pick one service or combine them. Everything is mobile-first, SEO-ready and yours to keep.</p>{jump}</div></div></section>
<section class="sec"><div class="wrap split topline">{cap(1, "Overview")}<div><h2 class="say" data-ink>Every project has one job: turn visitors into calls, bookings and sales. What changes is where we start, a new website, a smarter one, or one that finally shows up on Google.</h2>
<div class="stats"><div data-up><div class="num">3</div><p>Areas, handled by one person</p></div><div data-up style="--i:1"><div class="num">500+</div><p>Projects delivered so far</p></div><div data-up style="--i:2"><div class="num">24h</div><p>Usual reply time to a message</p></div></div></div></div></section>
{blocks}
<section class="sec"><div class="wrap">{head(5, "Ways to start", "Ways to work <em>together.</em>", "Start small and add more later, or get the full setup from day one. You always see the price first.")}<div class="g3">{cards}</div></div></section>
<section class="sec"><div class="wrap faq"><div class="faq-l">{cap(6, "FAQ")}<h2 data-words>Questions, <em>answered.</em></h2><p class="lead">Can’t find what you’re looking for? Write to me and I will reply personally.</p>{btn(MAIL, "mailto:" + MAIL, "line")}</div><div>{qs}</div></div></section>'''
    page("services/", "Services | WebKamrul", "WordPress websites, WooCommerce stores, AI chatbots, booking automation, local SEO and website care by Kamrul Islam.", body)


# ===================== Work =====================
def work():
    r, f = "../", WORK[0]
    body = f'''<section class="plain"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>/<b>Work</b></nav>
<div class="plain-row"><h1 data-words>Websites you can open and <em>try.</em></h1><p class="lead" data-up>Twelve live client websites for trades, engineering firms, a medical centre and agencies, across five countries.</p></div>
<a class="feat" href="{f[4]}" target="_blank" rel="noopener" data-up><div class="pic"><img src="../assets/img/{f[1]}.webp" alt="{f[0]} website homepage" width="1536" height="861"><span class="tag">{f[2]}</span></div><div class="feat-b"><p class="meta sm"><b class="cap new">Featured</b><span>{f[3]}</span></p><h2>{f[0]}</h2><p class="lead">{f[5]}</p><span class="btn">Visit website{circ()}</span></div></a>
<h2 class="more">More client websites</h2><div class="g3">{"".join(work_card(r, w, i % 3) for i, w in enumerate(WORK[1:]))}<a class="svc deep" href="../contact/" data-up><div class="svc-top"><span class="ic">{ic("arrow")}</span></div><h3>Your website could be next.</h3><p class="txt">Tell me your industry and I will share the closest examples I have.</p></a></div></div></section>'''
    page("work/", "Work | WebKamrul", "Twelve live client websites designed and built by Kamrul Islam for businesses in Australia, New Zealand, the UAE, Jamaica and Bangladesh.", body)


# ===================== About =====================
def about():
    r = "../"
    line = [("6+", "Years", "Building WordPress websites as a freelancer."), ("500+", "Projects", "For plumbers, cleaners, coaches, stores, farms and musicians."), ("179", "Reviews", "Five stars each, from Fiverr clients."), ("24/7", "Automation", "Chatbots and follow-ups added to what I do."), ("Now", "Taking projects", "Available for new websites and automations.")]
    revs = [("Kamrul is the best web developer on Fiverr. Extremely knowledgeable and professional. Always a pleasure working with him.", "nauriceedwards"),
            ("His design instincts are sharp, his turnaround was impressive, and the final product exceeded expectations.", "jcmentor"),
            ("He was always available to answer my questions and provided practical support even after the site went live.", "marcomtb"),
            ("The final result looks modern, works great, and reflects my business very well.", "marzena911")]
    places = [("green", "Home base", "Asia/Dhaka", "Sylhet", "Bangladesh, GMT+6<br>Where every project is built"), ("", "Clients", "Europe/London", "UK", "London time shown<br>Calls in your morning or afternoon"), ("", "Clients", "Australia/Sydney", "Australia", "Sydney time shown<br>Calls in your afternoon")]
    body = f'''<section class="intro"><div class="intro-l"><nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>/<b>About</b></nav><h1 class="h1-s" data-words>Hi, I’m <em>Kamrul.</em></h1><p class="lead" data-up>WordPress web designer and AI automation expert. No account managers and no middlemen, just one person who builds your site and stays around after.</p>
<div class="facts"><div><p class="h4">6+</p><p class="sm">Years of experience</p></div><div><p class="h4">500+</p><p class="sm">Projects delivered</p></div><div><p class="h4">1:1</p><p class="sm">Direct work with me</p></div></div></div>
<div class="panel intro-r">{pic(r, "about", eager=True, w=1300, h=1600)}<img class="face" src="../assets/img/kamrul-cut.webp" alt="Portrait of Kamrul Islam" width="600" height="600"><p class="pill glass" style="background:rgba(6,18,12,.55)"><span class="dot pulse"></span>Available for new projects</p></div></section>
<section class="sec"><div class="wrap"><div class="split topline">{cap(1, "My story")}<h2 class="say" data-ink>I kept seeing the same problem. A business pays for a nice website, but calls go unanswered and forms sit in an inbox. So I started building websites that also answer, book and follow up.</h2></div>
<ol class="line5">{"".join(f'<li data-up style="--i:{i}"><div class="num">{a}</div><h3>{b}</h3><p class="txt">{c}</p></li>' for i, (a, b, c) in enumerate(line))}</ol></div></section>
<section class="sec"><div class="wrap">{head(2, "Reviews", "What clients say <em>after</em> delivery.", "Every review comes from a client who paid for an order on Fiverr. All 179 of them are five stars.")}
<div class="g4">{"".join(f'<figure class="quote-c" data-up style="--i:{i}"><span class="stars" role="img" aria-label="Five stars">★★★★★</span><p>“{q}”</p><figcaption class="sm">{n}, on Fiverr</figcaption></figure>' for i, (q, n) in enumerate(revs))}</div>
<div class="acts" style="margin-top:32px">{btn("Read all reviews", MAIN + "reviews/", "line")}</div></div></section>
<section class="sec"><div class="wrap">{head(3, "Time zones", "One desk, <em>many</em> time zones.", "I plan calls around your day and keep you updated by WhatsApp, email or video.")}
<div class="g3">{"".join(f'<div class="place {c}" data-up style="--i:{i}"><div class="place-t"><span class="pill" style="padding:0"><span class="dot"></span>{k}</span><span class="cap" data-tz="{z}"></span></div><h3>{t}</h3><p class="txt">{d}</p></div>' for i, (c, k, z, t, d) in enumerate(places))}</div></div></section>
<section class="panel band"><div>{cap(4, "Client work")}<h2 data-words>See the work for <em>yourself.</em></h2><p class="lead">Twelve live websites you can open and try, from roofing in Melbourne to a medical centre in the UAE.</p><div class="acts">{btn("See my work", "../work/", "lime")}</div></div><img class="band-pic" src="../assets/img/mist.webp" alt="" width="1300" height="868" loading="lazy"></section>'''
    page("about/", "About Kamrul | WebKamrul", "Kamrul Islam is a WordPress web designer and AI automation expert from Sylhet, Bangladesh, with 500+ projects and 179 five-star Fiverr reviews.", body)


# ===================== Approach =====================
def approach():
    r = "../"
    vals = [("green", "user", "You work with me", "No account managers. The person you talk to is the person building your website."), ("", "doc", "Clear price first", "You know the cost and the launch date before we start."), ("", "phone", "Built for enquiries", "Every page has one job: turn visitors into calls, bookings and sales."), ("", "key", "You own everything", "Your domain, website, content and logins stay yours.")]
    ph = [("Free call", "30 minutes", "We talk about your business, your customers and your goals. I look at your current site and point out easy wins.", ["A quick review of your site", "Honest answers", "No obligation"]),
          ("Plan and quote", "Before we start", "You get a clear plan: website, AI chatbot or automation, with a fixed price and a launch date.", ["Page and feature list", "Fixed price", "Launch date"]),
          ("Design and build", "About 7 days", "I design and build the site, connect the chatbot and the booking tools, and share progress so you can review every step.", ["Mobile-first design", "On-page SEO", "Tested forms and speed"]),
          ("Launch and grow", "After launch", "I run the final checks, confirm Google can index the site and show you how to edit it. I stay available for updates.", ["Your own logins", "Simple training", "Optional monthly care"])]
    roles = [("svc-website", "Design and build", "Designer", "Layout, copy structure and every page, built in WordPress and Elementor.", "Web designer at a computer"), ("svc-automation", "Connects the tools", "Automation builder", "Chatbots, forms, calendars and follow-ups that run on their own.", "Contractor checking a new job message"), ("svc-care", "Looks after it", "Support", "Updates, backups, speed and quick fixes once the site is live.", "Website report on a laptop")]
    body = f'''<section class="panel phero mid">{pic(r, "approach", eager=True)}<nav class="crumb glass" aria-label="Breadcrumb"><a href="../">Home</a>/<b>Approach</b></nav>
<div class="mid-in"><h1 data-words>A simple path to <em>launch.</em></h1><p class="lead" data-up>Four steps, one person and a plan you can follow, from the first call to a site that keeps working.</p><ul class="chips" data-up>{"".join(f'<li class="pill glass"><b>{i + 1}</b>{t}</li>' for i, t in enumerate(["Talk", "Plan", "Build", "Launch"]))}</ul></div></section>
<section class="sec"><div class="wrap">{head(1, "Principles", "What you can expect <em>from me.</em>", "Four promises that shape how I work with you and what you keep at the end.")}
<div class="g4">{"".join(f'<div class="val {c}" data-up style="--i:{i}"><div class="val-t"><span class="ic">{ic(k)}</span><span class="cap">{i + 1:02d}.</span></div><h3>{t}</h3><p class="txt">{d}</p></div>' for i, (c, k, t, d) in enumerate(vals))}</div></div></section>
<section class="panel green glow method">{head(2, "The method", "Four steps, <em>no</em> surprises.", "Each step ends with something you can see and approve before we move on.")}
{"".join(f'<section class="phase" data-up><div><div class="num">{i + 1:02d}</div><p class="pill"><span class="dot"></span>{w}</p></div><div><h3>{t}</h3><p class="txt">{d}</p></div><div><p class="cap">You get</p>{ticks(l)}</div></section>' for i, (t, w, d, l) in enumerate(ph))}</section>
<section class="sec"><div class="wrap">{head(3, "Your team", "One person, <em>three</em> jobs.", "You explain your business once. The same person designs, connects and supports your site.")}
<div class="g3">{"".join(f'<div class="post role" data-up style="--i:{i}"><div class="pic"><img src="../assets/img/{im}.webp" alt="{alt}" width="600" height="400" loading="lazy" style="object-position:center"></div><div class="post-b"><p class="cap">{a}</p><h3>{t}</h3><p class="txt">{d}</p></div></div>' for i, (im, a, t, d, alt) in enumerate(roles))}</div></div></section>
<section class="panel voice">{pic(r, "quote")}<figure><span class="stars" role="img" aria-label="Five stars">★★★★★</span><blockquote style="margin:0"><p class="say" data-words>“He went above and beyond at every turn, a true professional with real integrity.”</p></blockquote><figcaption>jcmentor, five-star review on Fiverr</figcaption></figure></section>'''
    page("approach/", "Approach | WebKamrul", "How a website project with Kamrul works: a free call, a fixed quote, design and build in about 7 days, then launch and support.", body)


# ===================== Insights =====================
def insights():
    r, f = "../", POSTS[0]
    body = f'''<section class="plain"><div class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>/<b>Insights</b></nav>
<div class="plain-row"><h1 data-words>Notes from the <em>workbench.</em></h1><p class="lead" data-up>Plain guides on websites, AI automation and local SEO for small business owners.</p></div>
<a class="feat" href="{f[0]}/" data-up><div class="pic"><img src="../assets/img/blog-{f[3]}.webp" alt="" width="1200" height="800" style="object-position:center"><span class="tag">{f[2]}</span></div><div class="feat-b"><p class="meta sm"><b class="cap new">Latest</b><span>{POST_DATE}</span></p><h2>{f[1]}</h2><p class="lead">{f[4]}</p><span class="btn">Read article{circ()}</span></div></a>
<h2 class="more">More guides</h2><div class="g3">{"".join(post_card(r, p, i % 3) for i, p in enumerate(POSTS[1:]))}<a class="svc deep" href="{MAIN}blog/" target="_blank" rel="noopener" data-up><div class="svc-top"><span class="ic">{ic("arrow")}</span></div><h3>More on webkamrul.com</h3><p class="txt">New guides are published on my main website first.</p></a></div></div></section>
<section class="panel green glow ask"><div><p class="cap">Ask me anything</p><h2 data-words>Got a question about <em>your</em> website?</h2><p class="lead">Type it here and it opens in WhatsApp, ready to send. I read every message myself.</p></div>
<form><label class="sm" for="q">Your question</label><div class="ask-f"><input id="q" name="q" required placeholder="How do I get more calls?"><button class="btn lime" type="submit">Ask{circ()}</button></div><p class="sm txt">No sign-up. You press send in WhatsApp.</p></form></section>'''
    page("insights/", "Insights | WebKamrul", "Plain guides on website costs, WordPress, AI chatbots, automation and local SEO for small business owners.", body)
    for i, p in enumerate(POSTS):
        n, root = POSTS[(i + 1) % len(POSTS)], "../../"
        b = f'''<article><header class="art-h"><nav class="crumb" aria-label="Breadcrumb"><a href="../">Insights</a>/<b>{p[2]}</b></nav><h1 data-words>{p[1]}</h1><p class="lead">{p[4]}</p><p class="by"><img src="{root}assets/img/kamrul-96.webp" alt="" width="32" height="32"><b>Kamrul Islam</b><span class="meta sm"><span>{POST_DATE}</span><span>{mins(p[0])} min read</span></span></p></header>
<div class="art-pic"><img src="{root}assets/img/blog-{p[3]}.webp" alt="" width="1200" height="800"></div>
<div class="art"><aside class="side"><a class="back" href="../"><span class="ic">{ic("left")}</span>All insights</a><div class="author"><p class="cap">Written by</p><div><img src="{root}assets/img/kamrul-96.webp" alt="" width="40" height="40"><p><b>Kamrul Islam</b><br><span class="sm txt">Web and automation</span></p></div></div></aside><div class="prose">
{post_body(p[0])}</div></div>
<a class="nextp" href="../{n[0]}/"><p class="cap" style="margin:0">Next article</p><p class="h4">{n[1]}</p></a></article>'''
        page(f"insights/{p[0]}/", f"{p[1]} | WebKamrul", p[4], b, canonical=f"{MAIN}{p[0]}/", kind="article")


# ===================== Contact =====================
def contact():
    r = "../"
    steps = [("mail", "Within 24 hours", "I reply myself", "I read your message and come back with a few questions or a time to talk."), ("phone", "Free, 30 minutes", "We have a call", "We talk about your business, what is not working today and what would help first."), ("doc", "Before any work", "You get a clear quote", "Pages, features, price and launch date, written in plain words.")]
    opts = "".join(f"<option>{o}</option>" for o in ["New website", "Online store", "AI chatbot", "Lead and booking automation", "Local SEO", "Website maintenance", "Not sure yet"])
    body = f'''<section class="contact"><div><nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>/<b>Contact</b></nav><h1 class="h1-s" data-words>Let’s talk about your <em>website.</em></h1><p class="lead" data-up>Tell me what you need. You will always talk to me directly, never a call centre.</p>
<ul class="ways"><li>{circ("mail")}<div><p class="cap">Email</p><a href="mailto:{MAIL}">{MAIL}</a></div></li><li>{circ("chat")}<div><p class="cap">WhatsApp and phone</p><a href="{WA}" target="_blank" rel="noopener">+880 1750-300958</a></div></li><li>{circ("pin")}<div><p class="cap">Based in</p><b>Sylhet, Bangladesh (GMT+6)</b></div></li></ul>
<div class="note"><img src="../assets/img/kamrul-96.webp" alt="" width="44" height="44"><div><b>You will hear from Kamrul</b><p class="sm">Usual reply time: within 24 hours</p></div></div></div>
<form class="form" data-endpoint="{FORM_URL}" data-token="{FORM_TOKEN}" data-sitekey="{FORM_SITEKEY}"><h2 class="h4">Start a conversation</h2><p class="txt">Fill this in and it comes straight to me. I usually reply within 24 hours.</p><div class="fields">
<div><label for="name">Full name</label><input id="name" name="name" autocomplete="name" required placeholder="Alex Morgan"></div>
<div><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required placeholder="alex@company.com"></div>
<div><label for="company">Business name</label><input id="company" name="company" autocomplete="organization" placeholder="Optional"></div>
<div><label for="website">Current website</label><input id="website" name="website" placeholder="Optional"></div>
<div class="full"><label for="topic">What can I help with?</label><select id="topic" name="topic">{opts}</select></div>
<div class="full"><label for="message">Tell me a little more</label><textarea id="message" name="message" required placeholder="What does your business do, and what should the website bring you?"></textarea></div>
<div class="trap" aria-hidden="true"><label for="company_url">Leave this empty</label><input id="company_url" name="company_url" tabindex="-1" autocomplete="off"></div></div>
<div class="ts"></div><p class="msg" role="status" aria-live="polite"></p>
<div class="send"><button class="btn lime" type="submit" value="send"><span class="lbl">Send message</span>{circ()}</button><button class="btn line" style="background:var(--sand)" type="submit" value="whatsapp">Use WhatsApp{circ("chat")}</button><p class="sm">Your details are only used to reply to you. See the <a href="{MAIN}privacy-policy/" target="_blank" rel="noopener" style="text-decoration:underline">privacy policy</a>.</p></div></form></section>
<section class="panel green glow next"><div class="head"><h2 data-words style="margin:0">What happens <em>next.</em></h2><p class="lead">No pressure and no sales pitch. Just a clear path from your message to a plan you can say yes or no to.</p></div>
<ol class="g3">{"".join(f'<li data-up style="--i:{i}"><p class="cap">{circ(k)}{i + 1:02d} · {w}</p><h3>{t}</h3><p class="txt">{d}</p></li>' for i, (k, w, t, d) in enumerate(steps))}</ol></section>'''
    end = f'<section class="panel cta" style="padding-top:136px">{pic(r, "cta")}{footer(r, True)}</section>'
    page("contact/", "Contact | WebKamrul", "Contact Kamrul Islam by email, WhatsApp or a free 30-minute call about your website, chatbot or automation.", body, end=end)


def extras():
    page("404.html", "Page not found | WebKamrul", "This page does not exist.", '<section class="art-h" style="min-height:52vh"><h1>This page took a different <em>path.</em></h1><p class="lead">The link may be old. Start again from the home page.</p><p style="margin-top:24px">' + btn("Back to home", "/webkamrul000/") + "</p></section>", root="/webkamrul000/", extra='<meta name="robots" content="noindex">\n')
    urls = [""] + [h for _, h in NAV]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / ".nojekyll").write_text("")


if __name__ == "__main__":
    for build in (home, services, work, about, approach, insights, contact, extras):
        build()
    print("Built", len(list(ROOT.glob("**/*.html"))) - len(POSTS), "pages")
