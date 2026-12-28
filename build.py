#!/usr/bin/env python3
"""Build the static site into docs/ (GitHub Pages serves that folder). Standard library only.

Usage: python3 build.py            build the preview
       python3 build.py --cutover  also write docs/CNAME (only when pointing the real domain here)
"""
from __future__ import annotations

import datetime
import json
import shutil
import sys
from urllib.parse import quote
from datetime import date
from html import escape
from pathlib import Path

from content import CONDITIONS, HOME_FAQ, SERVICES
import legacy

ROOT = Path(__file__).resolve().parent
LIVE = "--cutover" in sys.argv  # default builds are noindex previews; --cutover is the real, indexable site
OUT = ROOT / "docs"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
DOMAIN = SITE["domain"]
NAME = SITE["name"]
SHORT = SITE["short_name"]
SECTORS = SITE["sectors"]
TODAY = date.today().isoformat()

# Sectors the clinic told us it serves (from its old contact page).
SERVICE_AREAS = ["48", "49", "50", "51", "67", "68", "69", "70", "70A", "71", "72", "82", "83", "85", "86", "90", "91", "93", "95"]

# Old Google Sites URLs that change; each gets a redirect stub so links and rankings carry over.
LEGACY = {
    "/occupational-therapy-2/": "/occupational-therapy/",
    "/speech-therapy-2/": "/speech-therapy/",
    "/speech-and-language-therapy/": "/speech-therapy/",
    "/M-Square-is-a-Speech-and-Occupational-Therapy-clinic-in-Gurgaon/": "/",
    "/services/autism/": "/autism-spectrum-disorder/",
    "/request-callback/": "/contact/",
    "/add-a-review/": "/reviews/",
    "/home/": "/",
}

PAGES: list[dict] = []


def e(text: str) -> str:
    return escape(str(text), quote=True)


def trim(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    import re as _re
    # Prefer ending on a full sentence that fits and is long enough to be useful (>= 70 chars).
    ends = [m.end() for m in _re.finditer(r"[.!?](?=\s|$)", text[:limit])]
    ends = [i for i in ends if i >= 70]
    if ends:
        return text[: ends[-1]].strip()
    # Otherwise cut at a clause break, then at a word, never leaving a dangling "and/the/of".
    cut = text[: limit - 1]
    for sep in ("; ", ", ", " - "):
        if sep in cut[70:]:
            return cut[: cut.rindex(sep)].rstrip(",;:") + "."
    words = cut.rsplit(" ", 1)[0].split()
    while words and words[-1].lower().strip(",;:") in {"and", "the", "of", "to", "a", "an", "in", "with", "or", "for", "at", "on", "by", "as", "that", "from"}:
        words.pop()
    return " ".join(words).rstrip(",;:") + "."


def url(path: str) -> str:
    return DOMAIN + path


def sector_path(sector: str) -> str:
    return f"/{SECTORS[sector]['slug']}/"


def sector_service_path(sector: str, service: str) -> str:
    return f"/{SECTORS[sector]['slug']}/{service}/"


def link(path: str, text: str) -> str:
    return f'<a href="{e(path)}">{e(text)}</a>'


def add(path, title, desc, h1, body, crumbs=(), schema=(), index=True):
    PAGES.append(dict(path=path, title=title, desc=trim(desc, 158), h1=h1, body=body, crumbs=list(crumbs), schema=list(schema), index=index))


def faq_html(faqs):
    return "<section><h2>Frequently asked questions</h2>" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faqs) + "</section>"


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def org_ref():
    return {"@id": url("/#organization")}


def clinic_schema(sector: str) -> dict:
    s = SECTORS[sector]
    data = {
        "@type": "MedicalClinic",
        "@id": url(sector_path(sector)) + "#clinic",
        "name": f"{NAME} ({s['label']})",
        "url": url(sector_path(sector)),
        "telephone": SITE["phone_tel"],
        "email": SITE["email"],
        "medicalSpecialty": "Pediatric",
        "address": {"@type": "PostalAddress", "streetAddress": s["street"], "addressLocality": "Gurgaon", **({"postalCode": s["postal"]} if s.get("postal") else {}), "addressRegion": "Haryana", "addressCountry": "IN"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]} for h in SITE["hours"]],
        "parentOrganization": org_ref(),
        "areaServed": [{"@type": "City", "name": "Gurgaon"}] + [{"@type": "Place", "name": f"{n}, Gurgaon"} for n in s["nearby"]],
    }
    if s.get("map_url"):
        data["hasMap"] = s["map_url"]
    same = [v for v in (s.get("gbp_url"),) if v]
    if same:
        data["sameAs"] = same
    return data


def hours_html() -> str:
    return "<ul>" + "".join(f"<li>{e(h['label'])}</li>" for h in SITE["hours"]) + f"<li>{e(SITE['hours_note'])}</li></ul>"


def address_line(sector: str) -> str:
    d = SECTORS[sector]
    return f"{d['street']}, Gurgaon, Haryana" + (f" {d['postal']}" if d.get("postal") else "")


def other_sector_links(sector: str) -> str:
    items = [f"<li>{link(sector_path(o), 'Pediatric therapy in ' + SECTORS[o]['label'])}</li>" for o in SECTORS if o != sector]
    return "<h2>Our other Gurgaon centres</h2><ul>" + "".join(items) + "</ul>"


def book_html(sector: str | None = None) -> str:
    where = f" at {SECTORS[sector]['label']}" if sector else ""
    wa = "https://wa.me/" + SITE["phone_tel"].lstrip("+")
    return (f'<section class="cta"><h2>Book an appointment{e(where)}</h2><p>Talk to our team about your child. We reply on call and WhatsApp during clinic hours.</p>'
            f'<p><a class="btn p" href="tel:{SITE["phone_tel"]}">Call {e(SITE["phone_display"])}</a><a class="btn s" href="{wa}">WhatsApp us</a>'
            f'<a class="btn s" href="mailto:{e(SITE["email"])}">Email</a></p></section>')


def therapist_html(v: dict) -> str:
    t = v.get("therapist")
    if not t:
        return ""
    return f'<section><h2>{e(t[0])}</h2><p>{e(t[1])}</p><p>{link("/msquare-team/", "Meet our therapists in Gurgaon")}.</p></section>\n'


def load_reviews() -> dict:
    """Manual reviews (reviews.json) plus Google reviews synced weekly (google_reviews.json), minus hidden and duplicates.

    Hide a review: add its id to content_data/reviews_hidden.json (Google ones), or set "active": false (manual ones).
    """
    cd = ROOT / "content_data"
    manual = [r for r in json.loads((cd / "reviews.json").read_text(encoding="utf-8")) if r.get("active", True)]
    gpath = cd / "google_reviews.json"
    google = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {"overall": {}, "clinics": {}, "reviews": []}
    hpath = cd / "reviews_hidden.json"
    hidden = set(json.loads(hpath.read_text(encoding="utf-8"))) if hpath.exists() else set()
    shown = [r for r in google["reviews"] if r["id"] not in hidden]

    def key(text: str) -> str:
        return "".join(ch for ch in text.lower() if ch.isalnum())[:60]

    seen = {key(r["text"]) for r in shown}
    extra = [r for r in manual if key(r["text"]) not in seen]
    return {"google": shown, "manual": extra, "overall": google.get("overall", {}), "clinics": google.get("clinics", {})}


def review_footer(r: dict) -> str:
    bits = [r["name"]]
    if r.get("rating"):
        bits.append(f"{r['rating']} of 5 stars")
    if r.get("sector") in SECTORS:
        bits.append(SECTORS[r["sector"]]["label"])
    if r.get("date"):
        bits.append(datetime.date.fromisoformat(r["date"]).strftime("%b %Y"))
    return " · ".join(e(x) for x in bits)


def review_quote(r: dict) -> str:
    return f"<blockquote><p>{e(r['text'])}</p><footer>{review_footer(r)}</footer></blockquote>"


def reviews_teaser() -> str:
    """Three recent written reviews for the home page, from different clinics where possible."""
    rv = load_reviews()
    pool = [r for r in rv["google"] if len(r["text"]) <= 320]
    picked, used = [], set()
    for r in pool:
        if r["sector"] not in used:
            picked.append(r)
            used.add(r["sector"])
    for r in pool:
        if len(picked) >= 3:
            break
        if r not in picked:
            picked.append(r)
    picked = picked[:3] or [r for r in rv["manual"] if len(r["text"]) <= 320][:3]
    if not picked:
        return ""
    o = rv["overall"]
    rating = f"<p>Rated {o['average']} out of 5 from {o['total']} reviews on Google.</p>" if o.get("total") else ""
    return f'<section><h2>What parents say</h2>{rating}{"".join(review_quote(r) for r in picked)}<p>{link("/reviews/", "Read all parent reviews")}.</p></section>\n'


def load_updates() -> list:
    path = ROOT / "content_data" / "updates.json"
    items = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    return sorted(items, key=lambda u: u["date"], reverse=True)


def updates_teaser() -> str:
    """Latest Google Business Profile updates on the home page: newest per clinic first, up to three."""
    items = load_updates()
    picked, used = [], set()
    for u in items:
        if u["sector"] not in used and u["sector"] in SECTORS:
            picked.append(u)
            used.add(u["sector"])
    picked = picked[:3]
    if not picked:
        return ""
    def short(text: str) -> str:
        return text if len(text) <= 190 else text[:190].rsplit(" ", 1)[0] + "..."
    cards = "".join(f'<article><h3>{e(u["title"])}</h3><p><time datetime="{e(u["date"])}">{e(u["date"])}</time> · {e(SECTORS[u["sector"]]["label"])}</p><p>{e(short(u["body"]))}</p></article>' for u in picked)
    return f'<section><h2>Latest from our centres</h2>{cards}<p>{link("/updates/", "See all updates")}.</p></section>\n'


# ---------------------------------------------------------------- pages
def build_pages():
    # Home
    wa = "https://wa.me/" + SITE["phone_tel"].lstrip("+")
    sector_cards = "".join(f'<li><a class="card" href="{sector_path(sc)}"><strong>Pediatric therapy in {e(SECTORS[sc]["label"])}</strong><span>{e(address_line(sc))}</span><em>View centre and timings</em></a></li>' for sc in SECTORS)
    service_cards = "".join(f'<li><a class="card" href="/{k}/"><strong>{e(v["name"])}</strong><span>{e(v["answer"].split(". ")[0].rstrip("."))}.</span><em>Learn more</em></a></li>' for k, v in SERVICES.items())
    hero = f"""<section class="hband"><div class="wrap hgrid"><div class="htext"><p class="eyebrow">Children's therapy centre in Gurgaon</p><h1>Pediatric Therapy in Gurgaon</h1>
<p class="lead">{e(NAME)} offers speech and language therapy, occupational therapy, special education, child physiotherapy and behaviour therapy (ABA). Founded in {SITE['founded']} by {e(SITE['founder'])}, with centres in Sector 48, Sector 91 and Sector 46.</p>
<p class="btns"><a class="btn p" href="tel:{SITE['phone_tel']}">Call {e(SITE['phone_display'])}</a><a class="btn wo" href="{wa}">WhatsApp us</a><a class="btn ghost" href="#centres">Find a centre</a></p>
<ul class="htrust"><li>Since {SITE['founded']}</li><li>3 Gurgaon centres</li><li>Led by {e(SITE['founder'])}</li></ul></div><!--HERO_IMG--></div></section>"""
    body = f"""<section><h2>Therapies for children</h2><ul class="cards">{service_cards}</ul></section>
<section><h2>How we work with your child</h2><ol class="steps"><li><strong>Assessment</strong><br>We observe your child, talk with you and check speech, movement, play and learning.</li><li><strong>Personal plan</strong><br>Clear goals set with you, using play-based sessions with the right therapists together.</li><li><strong>Parents involved</strong><br>You learn simple activities to practise at home so progress continues between sessions.</li></ol></section>
<section id="centres"><h2>Our Gurgaon centres</h2><ul class="cards">{sector_cards}</ul></section>
<section><h2>Timings</h2>{hours_html()}</section>
{reviews_teaser()}{updates_teaser()}{faq_html(HOME_FAQ)}{book_html()}"""
    org = {
        "@type": "Organization", "@id": url("/#organization"), "name": NAME, "alternateName": SHORT, "url": url("/"),
        "telephone": SITE["phone_tel"], "email": SITE["email"], "foundingDate": SITE["founded"], "logo": url("/logo-512.png"),
        "founder": {"@type": "Person", "name": SITE["founder"]},
        "sameAs": [v for v in SITE["social"].values() if v],
    }
    site = {"@type": "WebSite", "@id": url("/#website"), "url": url("/"), "name": NAME, "publisher": org_ref()}
    add("/", "Pediatric Therapy in Gurgaon: Speech, OT, Special Ed | M SQUARE",
        f"Children's speech therapy, occupational therapy, special education and ABA in Gurgaon. Centres in Sector 48, 91 and 46. Call {SITE['phone_display']}.",
        "Pediatric Therapy in Gurgaon", body, [], [org, site, faq_schema(HOME_FAQ)] + [clinic_schema(s) for s in SECTORS])
    PAGES[-1]["hero"] = hero

    # Services hub
    svc = "".join(f"<section><h2>{link('/' + k + '/', v['name'])}</h2><p>{e(v['answer'])}</p><p>Available in: " + ", ".join(link(sector_service_path(s, k), SECTORS[s]['label']) for s in SECTORS) + "</p></section>" for k, v in SERVICES.items())
    add("/services/", "Children's Therapy Services in Gurgaon | M SQUARE",
        "Speech and language therapy, occupational therapy, special education and behaviour therapy for children at M SQUARE in Gurgaon.",
        "Children's Therapy Services in Gurgaon", f'<p class="answer">M SQUARE offers {len(SERVICES)} therapy services for children at its Gurgaon centres: speech and language therapy, occupational therapy, special education, behaviour therapy and child physiotherapy.</p>{svc}{book_html()}',
        [("Services", "/services/")])

    # Core service pages
    for k, v in SERVICES.items():
        faqs = v["faq"]
        locs = "".join(f"<li>{link(sector_service_path(s, k), v['short'] + ' in ' + SECTORS[s]['label'])}: {e(address_line(s))}</li>" for s in SECTORS)
        body = f"""<p class="answer">{e(v['answer'])}</p>
<section><h2>What {e(v['short'].lower())} includes</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['includes'])}</ul></section>
<section><h2>Signs a child may benefit</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['signs'])}</ul><p>These are common signs, not a diagnosis. An assessment is the way to find out.</p></section>
<section><h2>How we work</h2><p>{e(v['approach'])}</p></section>
{therapist_html(v)}<section><h2>Where to find us in Gurgaon</h2><ul>{locs}</ul></section>
{faq_html(faqs)}{book_html()}"""
        add(f"/{k}/", v.get("seo_title") or f"{v['name']} for Children in Gurgaon | M SQUARE",
            f"{v['name']} for children at M SQUARE's Gurgaon centres in Sector 48, Sector 91 and Sector 46. Call {SITE['phone_display']} to book an assessment.", v["h1"] + " in Gurgaon", body,
            [("Services", "/services/"), (v["name"], f"/{k}/")], [faq_schema(faqs)])

    # Sector hubs and sector-service pages
    for s, d in SECTORS.items():
        label = d["label"]
        svc_li = "".join(f"<li>{link(sector_service_path(s, k), v['name'] + ' in ' + label)}</li>" for k, v in SERVICES.items())
        near = ""
        if d["nearby"]:
            near = f"<section><h2>Areas near {e(label)}</h2><p>Families visit this centre from nearby areas including {e(', '.join(d['nearby']))}.</p></section>"
        faqs = [
            (f"Where is the M SQUARE centre in {label}?", f"{address_line(s)}."),
            (f"What are the timings at the {label} centre?", "; ".join(h["label"] for h in SITE["hours"]) + f". {SITE['hours_note']}"),
            (f"How do I book a session in {label}?", f"Call {SITE['phone_display']} or email {SITE['email']}."),
        ]
        body = f"""<p class="answer">{e(NAME)} runs a children's therapy centre in {e(label)}, at {e(d['street'])}. It offers speech and language therapy, occupational therapy, special education, child physiotherapy and behaviour therapy (ABA).</p>
<section><h2>Address and timings</h2><address>{e(NAME)}, {e(address_line(s))}<br>Phone: <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a></address>{hours_html()}</section>
<section><h2>Therapies at this centre</h2><ul>{svc_li}</ul></section>{near}
{faq_html(faqs)}{other_sector_links(s)}{book_html(s)}"""
        add(sector_path(s), f"Pediatric Therapy in {label} | M SQUARE",
            f"Speech therapy, occupational therapy, special education and ABA for children at M SQUARE, {d.get('street_short', d['street'])}, Gurgaon. Call {SITE['phone_display']}.",
            f"Pediatric Therapy in {label}", body, [(label, sector_path(s))], [clinic_schema(s), faq_schema(faqs)])

        for k, v in SERVICES.items():
            faqs = v["faq"] + [(f"Where can my child have {v['short'].lower()} in {label}?", f"At M SQUARE, {address_line(s)}. Call {SITE['phone_display']} to book.")]
            others = "".join(f"<li>{link(sector_service_path(s, o), ov['name'] + ' in ' + label)}</li>" for o, ov in SERVICES.items() if o != k)
            elsewhere = "".join(f"<li>{link(sector_service_path(o, k), v['short'] + ' in ' + SECTORS[o]['label'])}</li>" for o in SECTORS if o != s)
            near_p = f"<p>Families come to this centre from {e(', '.join(d['nearby']))} and surrounding areas.</p>" if d["nearby"] else ""
            body = f"""<p class="answer">{e(v['answer'])} Available at our {e(label)} centre.</p>
<section><h2>What {e(v['short'].lower())} includes</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['includes'])}</ul></section>
<section><h2>Signs a child may benefit</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['signs'])}</ul><p>These are common signs, not a diagnosis. An assessment is the way to find out.</p></section>
<section><h2>How we work</h2><p>{e(v['approach'])}</p></section>
<section><h2>Visit us in {e(label)}</h2><address>{e(NAME)}, {e(address_line(s))}<br>Phone: <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a></address>{near_p}{hours_html()}</section>
{faq_html(faqs)}
<section><h2>More at our {e(label)} centre</h2><ul><li>{link(sector_path(s), 'All therapy services in ' + label)}</li>{others}</ul>
<h2>{e(v['short'])} at our other Gurgaon centres</h2><ul>{elsewhere}</ul></section>{book_html(s)}"""
            add(sector_service_path(s, k), f"{v['name']} in {label} | M SQUARE",
                f"{v['name']} for children in {label} at M SQUARE, {d.get('street_short', d['street'])}, Gurgaon. Call {SITE['phone_display']} to book an assessment.", f"{v['name']} in {label}", body,
                [(label, sector_path(s)), (v["name"], sector_service_path(s, k))], [clinic_schema(s), faq_schema(faqs)])

    # About, founder, contact
    add("/about-us/", "About M SQUARE: Children's Therapy Centre in Gurgaon",
        f"M SQUARE: Mind and Mobility was founded in {SITE['founded']} by {SITE['founder']} to give children personalised therapy in Gurgaon.",
        "About M SQUARE: Mind and Mobility",
        f"""<p class="answer">{e(NAME)} is a children's therapy centre in Gurgaon, established in {SITE['founded']} by {e(SITE['founder'])}, who has over a decade of experience in pediatric therapy.</p>
<section><h2>Our mission</h2><p>To give each child specialised therapy that supports their growth and development, with a personalised plan for every child and a team that works together with the family.</p></section>
<section><h2>Why families choose us</h2><ul><li>Over a decade of pediatric therapy experience with {e(SITE['founder'])}</li><li>A collaborative team of therapists and educators</li><li>Customised therapy plans for each child</li><li>Centres in Sector 48, Sector 91 and Sector 46, Gurgaon</li></ul></section>
<p>Meet {link('/about-us/dr-meenal-jain/', SITE['founder'])}, or see our {link('/services/', 'therapy services in Gurgaon')}.</p>{book_html()}""",
        [("About us", "/about-us/")])
    person = {"@type": "Person", "name": SITE["founder"], "jobTitle": "Founder and Director", "worksFor": org_ref()}
    add("/about-us/dr-meenal-jain/", f"{SITE['founder']}: Founder of M SQUARE, Gurgaon",
        f"{SITE['founder']} is the founder and director of M SQUARE: Mind and Mobility, a children's therapy centre in Gurgaon.", SITE["founder"],
        f"""<p class="answer">{e(SITE['founder'])} is the founder and director of {e(NAME)}, with over a decade of experience in pediatric therapy.</p>
<p>Read more {link('/about-us/', 'about M SQUARE')} or {link('/contact/', 'contact our Gurgaon centres')}.</p>{book_html()}""",
        [("About us", "/about-us/"), (SITE["founder"], "/about-us/dr-meenal-jain/")], [person])
    contacts = "".join(f"<section><h2>{link(sector_path(s), SHORT + ' ' + SECTORS[s]['label'])}</h2><address>{e(address_line(s))}</address></section>" for s in SECTORS)
    areas = ", ".join(f"Sector {a}" for a in SERVICE_AREAS)
    add("/contact/", "Contact M SQUARE: Pediatric Therapy in Gurgaon",
        f"Call {SITE['phone_display']} or email {SITE['email']}. M SQUARE centres in Sector 48, Sector 91 and Sector 46, Gurgaon.", "Contact M SQUARE",
        f"""<p class="answer">Call <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a> or email <a href="mailto:{e(SITE['email'])}">{e(SITE['email'])}</a> to book an appointment at any of our three Gurgaon centres.</p>
{contacts}<section><h2>Timings</h2>{hours_html()}</section>
<section><h2>Areas we serve</h2><p>Families visit our centres from {e(areas)} and nearby areas of Gurgaon.</p></section>""",
        [("Contact", "/contact/")])

    # Privacy: must match what analytics_html() and the site really do
    mail = f'<a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>'
    add("/privacy/", "Privacy Policy | M SQUARE",
        "What the M SQUARE website collects, the cookies it uses, and how to contact us about your information.", "Privacy Policy",
        f"""<p class="answer">This page explains what information is collected when you use this website, run by {e(NAME)}, Gurgaon.</p>
<section><h2>What we collect on this website</h2><p>The website has no sign-up or enquiry forms. We use Google Analytics and Google Ads measurement to learn which pages are visited, roughly where visitors are, what device they use, whether they arrived from one of our advertisements, and whether they tapped Call or WhatsApp. These services use cookies and similar identifiers.</p></section>
<section><h2>Advertising</h2><p>We set this website not to use your visit for personalised advertising, and we do not build advertising audiences from the therapy or condition pages you read.</p></section>
<section><h2>When you contact us</h2><p>If you call, message us on WhatsApp or email us, we receive what you choose to share, such as your name, number and details about your child. We use it to reply to you and arrange services. We do not sell it. WhatsApp and email providers handle messages under their own privacy policies.</p></section>
<section><h2>Other services</h2><p>The website is hosted on GitHub Pages, which may record technical details such as your IP address. Videos load from YouTube when you play them, and links to maps and social media open services with their own privacy policies.</p></section>
<section><h2>Your choices</h2><p>You can block or delete cookies in your browser, or use <a href="https://tools.google.com/dlpage/gaoptout">Google's Analytics opt-out add-on</a>. To ask what information we hold about you or your child, or to have it corrected or deleted, email {mail}.</p></section>""",
        [("Privacy", "/privacy/")])


# ---------------------------------------------------------------- phase B: imported and condition pages
def merge_imported_faqs():
    """Add the clinic's own FAQ answers from its old speech and OT landing pages to the service pages."""
    for key, service in (("speech", "speech-therapy"), ("ot", "occupational-therapy")):
        have = {q for q, _ in SERVICES[service]["faq"]}
        for q, a in legacy.faq_pairs(legacy.blocks_of(key))[:6]:
            if q not in have:
                SERVICES[service]["faq"].append((q, a))


def imported_page(key, path, title, h1, crumbs, extra_schema=(), desc=None, tail=""):
    blocks = legacy.blocks_of(key)
    faqs = legacy.faq_pairs(blocks)
    lead, rest = legacy.split_lead(blocks)
    body = f'<p class="answer">{e(lead)}</p>' + legacy.render(rest, h1, e) + tail + book_html()
    schema = list(extra_schema) + ([faq_schema(faqs)] if faqs else [])
    add(path, title, desc or legacy.first_paragraph(blocks, 158), h1, body, crumbs, schema)


def build_phase_b():
    SVC_LINK = link("/services/", "children's therapy services in Gurgaon")
    loc_links = "<h2>Visit us in Gurgaon</h2><ul>" + "".join(f"<li>{link(sector_path(s), 'Pediatric therapy in ' + SECTORS[s]['label'])}</li>" for s in SECTORS) + "</ul>"
    imported_page("autism", "/autism-spectrum-disorder/", "Autism Therapy in Gurgaon: Early Intervention | M SQUARE",
                  "Autism Therapy and Early Intervention in Gurgaon", [("Autism therapy", "/autism-spectrum-disorder/")], tail=loc_links)
    imported_page("eeip", "/eeip/", "Early Intervention Program (EEIP) in Gurgaon | M SQUARE",
                  "Extended Early Intervention Program (EEIP) in Gurgaon", [("EEIP", "/eeip/")],
                  desc="M SQUARE's Extended Early Intervention Program prepares children aged 3 to 5 for school, Monday to Friday, 9:30 AM to 1 PM, in Gurgaon.", tail=loc_links)
    imported_page("school", "/school-collaboration-gurgaon/", "School Partnerships and Screening in Gurgaon | M SQUARE",
                  "School Collaboration in Gurgaon", [("School collaboration", "/school-collaboration-gurgaon/")],
                  desc="M SQUARE partners with Gurgaon schools on developmental screening, teacher training and in-school therapy support.",
                  tail='<h2>School workshops</h2><ul><li>' + link("/school-collaboration-gurgaon/our-montessori-house/", "Workshop at Our Montessori House, Gurgaon") + "</li><li>" + link("/school-collaboration-gurgaon/sproutling-kids/", "Workshop at Sproutling Kids, Gurgaon") + "</li></ul>")
    imported_page("montessori", "/school-collaboration-gurgaon/our-montessori-house/", "Preschool Workshop at Our Montessori House, Gurgaon | M SQUARE",
                  "Workshop at Our Montessori House, Gurgaon", [("School collaboration in Gurgaon", "/school-collaboration-gurgaon/"), ("Our Montessori House", "/school-collaboration-gurgaon/our-montessori-house/")],
                  desc="Dr. Meenal Jain of M SQUARE led a preschool workshop at Our Montessori House, Gurgaon, on early signs of developmental concerns in children aged 2 to 6.")
    imported_page("sproutling", "/school-collaboration-gurgaon/sproutling-kids/", "Therapy Workshop at Sproutling Kids, Gurgaon | M SQUARE",
                  "Workshop at Sproutling Kids, Gurgaon", [("School collaboration in Gurgaon", "/school-collaboration-gurgaon/"), ("Sproutling Kids", "/school-collaboration-gurgaon/sproutling-kids/")])

    # Conditions
    for k, c in CONDITIONS.items():
        svc = "".join(f"<li>{link('/' + sk + '/', SERVICES[sk]['name'] + ' in Gurgaon')}</li>" for sk in c["services"])
        body = f"""<p class="answer">{e(c['answer'])}</p>
<section><h2>Common signs</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in c['signs'])}</ul><p>These are common signs, not a diagnosis.</p></section>
<section><h2>How therapy can help</h2><p>{e(c['help'])}</p></section>
<section><h2>Therapies we offer</h2><ul>{svc}</ul></section>{loc_links}{book_html()}"""
        add(f"/{k}/", f"{c['name']} Therapy and Support in Gurgaon | M SQUARE",
            f"{c['answer'].split('. ')[0]}. Support at M SQUARE in Sector 48, 91 and 46, Gurgaon.", c["h1"], body, [(c["name"], f"/{k}/")])

    # Team: content_data/team.json. Set "active": false to hide someone, or use tools/team.py.
    team = [m for m in json.loads((ROOT / "content_data" / "team.json").read_text(encoding="utf-8")) if m.get("active", True)]
    def headshot(m):
        if not m.get("photo"):
            return ""
        role = m["lines"][0] if m["lines"] else "Therapist"
        return f'<img src="{e(m["photo"])}" width="400" height="400" alt="{e(m["name"])}, {e(role)} at M SQUARE, Gurgaon" loading="lazy" decoding="async">'
    cards = "".join(f'<article class="person">{headshot(m)}<h3>{e(m["name"])}</h3>' + "".join(f"<p>{e(x)}</p>" for x in m["lines"]) + "</article>" for m in team)
    persons = []
    for m in team:
        node = {"@type": "Person", "name": m["name"], "jobTitle": m["lines"][0] if m["lines"] else "Therapist", "worksFor": org_ref()}
        if m.get("photo"):
            node["image"] = DOMAIN + m["photo"]
        if len(m["lines"]) > 1:
            node["description"] = " | ".join(m["lines"][1:])
        persons.append(node)
    add("/msquare-team/", "Meet Our Therapists and Experts | M SQUARE Gurgaon",
        "Meet the occupational therapists, speech and language therapists and special educators at M SQUARE in Gurgaon.", "Meet Our Experts",
        '<p class="answer">The M SQUARE team includes occupational therapists, speech and language therapists, special educators and a counselling psychologist, led by founder and clinical director Dr. Meenal Jain.</p>'
        + f'<div class="people">{cards}</div>' + book_html(), [("Team", "/msquare-team/")], persons)

    # Reviews: Google reviews synced weekly into content_data/google_reviews.json, plus manual ones in reviews.json
    rv = load_reviews()
    o = rv["overall"]
    google_links = ", ".join(
        f'<a href="{e(SECTORS[sec]["gbp_url"])}" rel="noopener">{e(SECTORS[sec]["label"])} ({c["total"]})</a>'
        for sec, c in rv["clinics"].items() if sec in SECTORS and c.get("total") and SECTORS[sec].get("gbp_url"))
    summary = (f'<section><h2>Rated {o["average"]} out of 5 on Google</h2><p>Based on {o["total"]} Google reviews across our centres. '
               f'Read them on Google: {google_links}.</p></section>') if o.get("total") else ""
    groups = ""
    for sec in SECTORS:
        items = [r for r in rv["google"] if r["sector"] == sec]
        if items:
            groups += f'<section><h2>Parent reviews: {e(SECTORS[sec]["label"])}</h2>{"".join(review_quote(r) for r in items)}</section>'
    more = ""
    if rv["manual"]:
        more = f'<section><h2>More parent reviews</h2>{"".join(review_quote(r) for r in rv["manual"])}</section>'
    add("/reviews/", "Parent Reviews of M SQUARE, Gurgaon",
        "Read what parents say about speech therapy, occupational therapy and special education at M SQUARE, Gurgaon.", "Parent Reviews",
        f'<p class="answer">Parents share their experience of therapy at M SQUARE.</p>{summary}{groups}{more}<p>See our {link("/services/", "therapy services in Gurgaon")} or {link("/contact/", "book an appointment")}.</p>',
        [("Reviews", "/reviews/")])

    # Videos: click-to-load so the page stays light
    ids = legacy.DATA["videos"]["youtube"]
    vids = "".join(f'<button class="vid" data-id="{i}" aria-label="Play M SQUARE video {n + 1}" style="background-image:url(https://i.ytimg.com/vi/{i}/mqdefault.jpg)"><span>Play</span></button>' for n, i in enumerate(ids))
    script = "<script>document.addEventListener('click',function(e){var b=e.target.closest('.vid');if(!b)return;var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1';f.allow='autoplay; encrypted-media';f.allowFullscreen=true;f.title=b.getAttribute('aria-label');f.className='vid';b.replaceWith(f)})</script>"
    add("/videos/", "Therapy Videos and Events | M SQUARE Gurgaon",
        "Watch occupational therapy, speech therapy, special education, yoga and group sessions at M SQUARE in Gurgaon.", "Videos",
        f'<p class="answer">Short videos from therapy sessions, group classes and events at M SQUARE. Select a video to play it.</p><div class="vids">{vids}</div>{script}<p>Also see our {SVC_LINK}.</p>',
        [("Videos", "/videos/")])

    # Blogs: one JSON file per post in content_data/blogs/ (newest dated first). New posts only need a new file.
    posts = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "content_data" / "blogs").glob("*.json"))]
    posts.sort(key=lambda d: (d.get("date") or "0000", d["title"]), reverse=True)
    cards = []
    for d in posts:
        blocks = [tuple(b) for b in d["blocks"]]
        lead, rest = legacy.split_lead(blocks)
        post = f'<p class="answer">{e(lead or d["description"])}</p>' + legacy.render(rest, d["title"], e) + f'<p>Related: {SVC_LINK}.</p>' + book_html()
        art = {"@type": "Article", "headline": d["title"], "author": org_ref(), "publisher": org_ref(), "mainEntityOfPage": url(d["path"]), "inLanguage": "en-IN"}
        if d.get("date"):
            art["datePublished"] = d["date"]
        add(d["path"], d.get("seo_title") or d["title"], d["description"], d["title"], post, [("Blog", "/blogs/"), (d["title"], d["path"])], [art])
        cards.append(f"<li>{link(d['path'], d['title'])}<br>{e(d['description'])}</li>")
    add("/blogs/", "Child Development Blog: Therapy Tips for Parents | M SQUARE",
        "Articles from M SQUARE therapists on speech, motor skills, screen time, behaviour and development for children in Gurgaon.", "Child Development Blog",
        f'<p class="answer">Practical articles for parents from the therapists at M SQUARE, Gurgaon.</p><ul class="posts">{"".join(cards)}</ul>', [("Blog", "/blogs/")])

    # Updates feed: content_data/updates.json, filled by the Google post automation. Page exists once there is one.
    updates = load_updates()
    if updates:
        items = "".join(f'<article><h2>{e(u["title"])}</h2><p><time datetime="{e(u["date"])}">{e(u["date"])}</time> · {link(sector_path(u["sector"]), SECTORS[u["sector"]]["label"])}</p><p>{e(u["body"])}</p></article>' for u in updates[:60])
        add("/updates/", "Latest Updates from M SQUARE Gurgaon",
            "Recent updates and tips from M SQUARE's Gurgaon centres in Sector 48, Sector 91 and Sector 46, also shared on Google Business Profile.", "Latest Updates",
            f'<p class="answer">Recent updates from our three Gurgaon centres, also posted on Google.</p>{items}', [("Updates", "/updates/")])

    # Services hub gets the conditions list
    for pg in PAGES:
        if pg["path"] == "/services/":
            pg["body"] = pg["body"].replace(book_html(), "<h2>Conditions we support</h2><ul>" + "".join(f"<li>{link('/' + k + '/', c['name'] + ' support in Gurgaon')}</li>" for k, c in CONDITIONS.items()) + f"<li>{link('/autism-spectrum-disorder/', 'Autism therapy and early intervention in Gurgaon')}</li><li>{link('/eeip/', 'Extended early intervention program (EEIP) in Gurgaon')}</li></ul>" + book_html())


# ---------------------------------------------------------------- images: small WebP, lazy-loaded, sized to avoid layout shift
IMG_META = json.loads((ROOT / "content_data" / "img_meta.json").read_text()) if (ROOT / "content_data" / "img_meta.json").exists() else {}


def pic(img_id: str, alt: str, eager: bool = False, sizes: str = "(max-width: 700px) 100vw, 700px") -> str:
    m = IMG_META[img_id]
    sizes_avail = sorted(int(k) for k in m)
    w, h = m[str(sizes_avail[0])]
    big = str(sizes_avail[-1])
    ref_w, ref_h = m[big]
    srcset = ", ".join(f"/img/{img_id}-{k}.webp {m[str(k)][0]}w" for k in sizes_avail)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="/img/{img_id}-{big}.webp" srcset="{srcset}" sizes="{sizes}" width="{ref_w}" height="{ref_h}" alt="{e(alt)}" {load}>'


# Which photo goes where, plus alt text written from what each photo shows: content_data/photos.json
PHOTOS = json.loads((ROOT / "content_data" / "photos.json").read_text()) if (ROOT / "content_data" / "photos.json").exists() else {}


def inject(path: str, html: str):
    """Put html right after the opening answer paragraph of a page."""
    for pg in PAGES:
        if pg["path"] == path:
            marker = pg["body"].find("</p>", pg["body"].find('class="answer"'))
            pg["body"] = pg["body"][: marker + 4] + html + pg["body"][marker + 4:]
            return
    raise KeyError(path)


def build_images():
    if not PHOTOS:
        return
    alt = PHOTOS["alt"]
    svc_link = link("/services/", "children's therapy services in Gurgaon")
    for pg in PAGES:
        if pg["path"] == "/":
            pg["hero"] = pg["hero"].replace("<!--HERO_IMG-->", f'<figure>{pic(PHOTOS["home"], alt[PHOTOS["home"]], eager=True, sizes="(max-width: 759px) 100vw, 460px")}</figure>')
    inject("/msquare-team/", f'<figure>{pic(PHOTOS["team"], alt[PHOTOS["team"]], eager=True)}</figure>')
    inject("/blogs/kids-therapy-picnic-gurgaon/", f'<figure>{pic(PHOTOS["picnic"], alt[PHOTOS["picnic"]])}</figure>')
    inject("/autism-spectrum-disorder/", f'<figure>{pic(PHOTOS["autism"], alt[PHOTOS["autism"]])}</figure>')
    inject("/school-collaboration-gurgaon/", f'<figure>{pic(PHOTOS["school"], alt[PHOTOS["school"]])}</figure>')
    tiles = "".join(f'<li>{pic(i, alt[i], sizes="(max-width: 600px) 50vw, 230px")}</li>' for i in PHOTOS["gallery"])
    add("/photos/", "Photos of Therapy Sessions and Events | M SQUARE Gurgaon",
        "Photos from occupational therapy, physiotherapy, group sessions and events at M SQUARE's children's therapy centres in Gurgaon.", "Photos",
        f'<p class="answer">A look at therapy sessions, group activities and events at our centres in Gurgaon.</p><ul class="gallery">{tiles}</ul><p>See our {svc_link} or {link("/videos/", "therapy videos")}.</p>',
        [("Photos", "/photos/")])
    # internal link to the gallery from the services hub
    for pg in PAGES:
        if pg["path"] == "/services/":
            pg["body"] += f'<p>{link("/photos/", "Photos from our Gurgaon centres")}</p>'


# ---------------------------------------------------------------- layout
def nav() -> str:
    items = [("/", "Home"), ("/services/", "Services"), ("/msquare-team/", "Team"), ("/blogs/", "Blog"), ("/reviews/", "Reviews"), ("/contact/", "Contact")]
    return "<nav aria-label='Main'>" + "".join(link(p, t) for p, t in items) + "</nav>"


def updates_link() -> str:
    return '<a href="/updates/">Latest updates</a> · ' if load_updates() else ""


def footer() -> str:
    cols = "".join(f"<div><strong>{link(sector_path(s), SECTORS[s]['label'])}</strong><br>{e(address_line(s))}</div>" for s in SECTORS)
    svc = " · ".join(link('/' + k + '/', v['name']) for k, v in SERVICES.items())
    return f"""<footer><div class="cols">{cols}</div><p>{svc}</p>
<p>{updates_link()}<a href="/reviews/">Parent reviews</a> · <a href="/privacy/">Privacy</a></p>
<p>{e(NAME)} · <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a> · <a href="mailto:{e(SITE['email'])}">{e(SITE['email'])}</a></p>
<p>{e(SITE['hours'][0]['label'])}; {e(SITE['hours'][1]['label'])}. {e(SITE['hours_note'])}</p>{social_html()}</footer>"""


def render(p: dict) -> str:
    canon = url(p["path"])
    # Share image: the page's own first photo if it has one, else the home photo. 960 px WebP, ~20-60 KB.
    import re as _re
    m = _re.search(r'src="(/img/[^"]+)"', p["body"])
    share = m.group(1) if m else (f"/img/{PHOTOS['home']}-960.webp" if PHOTOS else "")
    og_image = f'<meta property="og:image" content="{e(DOMAIN + share)}">' if share else ""
    crumbs = [("Home", "/")] + p["crumbs"]
    bc_html = ""
    schema = list(p["schema"])
    if p["crumbs"]:
        bc_html = "<nav aria-label='Breadcrumb' class='crumbs'><ol>" + "".join(f"<li>{link(pt, t) if i < len(crumbs) - 1 else e(t)}</li>" for i, (t, pt) in enumerate((c[0], c[1]) for c in crumbs)) + "</ol></nav>"
        schema.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "item": url(pt)} for i, (t, pt) in enumerate(crumbs)]})
    if p.get("hero"):
        banner, main_html = p["hero"], p["body"]
    else:
        lm = _re.match(r'\s*<p class="answer">(.*?)</p>', p["body"], _re.S)
        lead = f'<p class="lead">{lm.group(1)}</p>' if lm else ""
        main_html = p["body"][lm.end():] if lm else p["body"]
        banner = f'<section class="pband"><div class="wrap">{bc_html}<h1>{e(p["h1"])}</h1>{lead}</div></section>'
    ld = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False) if schema else ""
    robots = "" if (p["index"] and LIVE) else '<meta name="robots" content="noindex,follow">'
    page = f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title><meta name="description" content="{e(p['desc'])}"><link rel="canonical" href="{e(canon)}">{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(NAME)}"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(p['desc'])}"><meta property="og:url" content="{e(canon)}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">{og_image}<meta name="twitter:card" content="summary_large_image"><style>{CSS}</style>{analytics_html()}
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}</head>
<body><a class="skip" href="#main">Skip to content</a>
{topbar()}<header><div class="bar"><a class="brand" href="/"><img class="logo" src="/logo-96.webp" width="40" height="40" alt="M SQUARE logo"><span>{e(NAME)}</span></a>{nav()}<a class="hcall" href="tel:{SITE['phone_tel']}">Call {e(SITE['phone_display'])}</a></div></header>
{banner}<main id="main" class="{'home' if p.get('hero') else 'card'}">{main_html}</main>{footer()}
<div class="sticky"><a class="btn p" href="tel:{SITE['phone_tel']}">Call now</a><a class="btn w" href="https://wa.me/{SITE['phone_tel'].lstrip('+')}">WhatsApp</a></div></body></html>
"""
    wa = "https://wa.me/" + SITE["phone_tel"].lstrip("+")
    about = p["h1"] if "Gurgaon" in p["h1"] and not p["path"].startswith("/blogs/") else "therapy for my child"
    return page.replace(f'href="{wa}"', f'href="{wa}?text={quote("Hello M SQUARE, I would like to know about " + about + ".")}"')


def analytics_html() -> str:
    """GA4 loaded after the page is fully loaded and the browser is idle, so it never delays first paint. Live builds only.

    Ad personalisation stays off: this is a children's therapy site, and Google Ads does not allow audiences built on health.
    Call and WhatsApp taps are sent as phone_click and whatsapp_click events, to be marked as conversions in Google."""
    gid = SITE.get("analytics_id")
    if not (LIVE and gid):
        return ""
    return ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
            "gtag('consent','default',{ad_personalization:'denied'});"
            "gtag('set','allow_google_signals',false);gtag('set','allow_ad_personalization_signals',false);"
            "gtag('js',new Date());gtag('config','" + gid + "');"
            "document.addEventListener('click',function(e){var a=e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href');"
            "var n=h.indexOf('tel:')===0?'phone_click':h.indexOf('https://wa.me/')===0?'whatsapp_click':'';if(n)gtag('event',n,{transport_type:'beacon'})});"
            "addEventListener('load',function(){(window.requestIdleCallback||setTimeout)(function(){var s=document.createElement('script');s.async=1;"
            "s.src='https://www.googletagmanager.com/gtag/js?id=" + gid + "';document.head.appendChild(s)},{timeout:3000})})</script>")


def topbar() -> str:
    hrs = " · ".join(h["label"] for h in SITE["hours"][:2])
    items = [(k.replace("TODO_", "").title().replace("Youtube", "YouTube"), v) for k, v in SITE["social"].items() if v] + [("WhatsApp", "https://wa.me/" + SITE["phone_tel"].lstrip("+"))]
    soc = " ".join(f'<a rel="me noopener" href="{e(v)}">{e(n)}</a>' for n, v in items)
    return f'<div class="top"><div class="bar"><span>Call <a href="tel:{SITE["phone_tel"]}">{e(SITE["phone_display"])}</a> <i>·</i> {e(hrs)}</span><span class="soc">{soc}</span></div></div>'


def social_html() -> str:
    """Footer links to every social profile that has a URL in site.json, plus WhatsApp."""
    items = [(k.replace("TODO_", "").title().replace("Youtube", "YouTube"), v) for k, v in SITE["social"].items() if v]
    items.append(("WhatsApp", "https://wa.me/" + SITE["phone_tel"].lstrip("+")))
    return "<p>Follow and message us: " + " · ".join(f'<a rel="me noopener" href="{e(v)}">{e(n)}</a>' for n, v in items) + "</p>"


THEMES = {
    "brand": {"c": "#1f4ba5", "c2": "#163a85", "acc": "#f5b83d", "accT": "#2a2108", "tint": "#e9effa", "bg": "#fbfcff", "dark": "#0f2a5c", "line": "#dde3f0"},
    # c = brand colour, c2 = darker shade for text on tint, acc = accent (buttons), tint = soft background, bg = page, dark = footer
    "sunny": {"c": "#0f766e", "c2": "#0b5a54", "acc": "#f5b83d", "accT": "#2a2108", "tint": "#e8f4f2", "bg": "#fffdf8", "dark": "#0b3b38", "line": "#e6e2d6"},
    "clinical": {"c": "#1e4e8c", "c2": "#173b6b", "acc": "#38bdf8", "accT": "#06263a", "tint": "#e8f1fb", "bg": "#ffffff", "dark": "#10284a", "line": "#dbe3ee"},
    "plum": {"c": "#6d3f9e", "c2": "#522f78", "acc": "#ffb38a", "accT": "#3a1a08", "tint": "#f1eaf8", "bg": "#fffbfa", "dark": "#3b2358", "line": "#eadfe6"},
}
THEME = THEMES.get(SITE.get("theme", "brand"), THEMES["brand"])

CSS = ":root{" + "".join(f"--{k}:{v};" for k, v in THEME.items()) + "--t:#1f2a2c;--w:1040px}" + """
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--t);background:var(--bg);overflow-wrap:break-word}
a{color:var(--c)}a:focus-visible,button:focus-visible{outline:3px solid var(--acc);outline-offset:2px}img{max-width:100%;height:auto;display:block}
h1{font-size:2.1rem;line-height:1.2;margin:.5em 0 .5em;letter-spacing:-.01em;color:var(--c2)}h2{font-size:1.5rem;line-height:1.3;margin:2em 0 .5em;color:var(--c2)}h2:after{content:"";display:block;width:44px;height:4px;border-radius:2px;background:var(--acc);margin-top:6px}h3{font-size:1.1rem;margin:1.2em 0 .2em}
main{max-width:var(--w);margin:0 auto;padding:8px 20px 40px}main p,main li{max-width:72ch}
body>header{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}.bar{max-width:var(--w);margin:0 auto;padding:6px 20px;display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;color:var(--c2);text-decoration:none;font-size:1.05rem;padding:6px 0}.logo{width:40px;height:40px;border-radius:9px;flex:none}
nav{display:flex;flex-wrap:wrap;gap:0 2px}nav a{color:var(--t);display:inline-block;padding:10px 10px;min-height:44px;text-decoration:none;font-weight:600;font-size:.95rem;border-radius:8px}nav a:hover{background:var(--tint);color:var(--c2)}
.hcall{background:var(--c);color:#fff;text-decoration:none;font-weight:700;padding:10px 16px;border-radius:999px;min-height:44px;display:inline-flex;align-items:center}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 22px;border-radius:999px;font-weight:700;text-decoration:none;border:2px solid transparent;font-size:1rem;margin:4px 8px 4px 0}.btn.p{background:var(--acc);color:var(--accT)}.btn.s{background:#fff;color:var(--c2);border-color:var(--c)}.btn.w{background:#1a9e55;color:#fff}.btn:hover{filter:brightness(.95)}
.answer{font-size:1.1rem;background:var(--tint);border-left:5px solid var(--c);padding:14px 18px;border-radius:0 12px 12px 0;color:#16302d}
.crumbs ol{list-style:none;padding:0;margin:8px 0;display:flex;flex-wrap:wrap;gap:6px;font-size:.9rem;color:#666}.crumbs li+li:before{content:"›";margin-right:6px;color:#999}.crumbs a{padding:6px 0;display:inline-block}
.hero{display:grid;gap:20px;align-items:center;margin:8px 0 8px}.hero .answer{margin:0 0 12px}.hero figure{margin:0}.hero img{border-radius:20px;width:100%;box-shadow:0 10px 30px rgba(0,0,0,.12)}
.trust{list-style:none;display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:18px 0}.trust li{background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-size:.92rem;font-weight:600;color:var(--c2)}
.cards{list-style:none;padding:0;margin:12px 0;display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}.cards li{max-width:none}
.card{display:block;height:100%;background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;text-decoration:none;color:var(--t);transition:transform .15s,box-shadow .15s}.card:hover{transform:translateY(-3px);box-shadow:0 8px 22px rgba(0,0,0,.09);border-color:var(--c)}.card strong{display:block;color:var(--c2);font-size:1.08rem;margin-bottom:4px}.card span{font-size:.95rem;color:#475055}.card em{display:block;margin-top:8px;font-style:normal;font-weight:700;color:var(--c);font-size:.92rem}
.steps{counter-reset:s;list-style:none;padding:0;display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}.steps li{counter-increment:s;background:var(--tint);border-radius:16px;padding:16px 18px;max-width:none}.steps li:before{content:counter(s);display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;font-weight:800;margin-bottom:6px}
.cta{background:linear-gradient(135deg,var(--c),var(--c2));color:#fff;padding:22px 24px 26px;border-radius:20px;margin-top:2.2em}.cta h2{color:#fff;margin-top:.2em}.cta h2:after{background:var(--acc)}.cta a:not(.btn){color:#fff}.cta p{max-width:none}
main li a,main section>ul a{display:inline-block;padding:5px 0}
blockquote{margin:1em 0;padding:8px 18px;border-left:5px solid var(--acc);background:#fff;border-radius:0 12px 12px 0;box-shadow:0 1px 0 var(--line)}blockquote footer{font-size:.9rem;color:#555;margin:0;padding:0;border:0;background:none;max-width:none}blockquote footer:before{content:"— "}
.vids{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.vid{aspect-ratio:16/9;width:100%;border:0;border-radius:12px;background:#222 center/cover;color:#fff;cursor:pointer;font-weight:700}.posts li{margin-bottom:1em}
figure{margin:1em 0}figure img{border-radius:16px;width:100%}.gallery{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}.gallery li{margin:0;max-width:none}.gallery img{border-radius:12px;aspect-ratio:4/3;object-fit:cover;width:100%}
.people{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}.person{background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px 14px 12px}.person img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:12px}.person h3{margin:.6em 0 .2em;color:var(--c2)}.person p{margin:.2em 0;font-size:.95rem}address{font-style:normal}
body>footer{background:var(--dark);color:#dcebe9;margin-top:3em;padding:32px 20px 96px;font-size:.93rem}body>footer>*{max-width:var(--w);margin-left:auto;margin-right:auto}body>footer a{color:#fff;display:inline-block;padding:5px 0}body>footer strong a{color:var(--acc)}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:8px;z-index:50}
.sticky{display:none}
@media(min-width:760px){.hero{grid-template-columns:1.1fr .9fr}h1{font-size:2.6rem}body>footer{padding-bottom:36px}}
@media(max-width:759px){body>header{position:static}body{font-size:16px}h1{font-size:1.65rem}.bar{padding:4px 14px}.hcall{display:none}main{padding:6px 16px 30px}nav a{padding:8px 9px;font-size:.92rem}
.sticky{display:grid;grid-template-columns:1fr 1fr;gap:8px;position:fixed;left:0;right:0;bottom:0;z-index:30;padding:8px 12px calc(8px + env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--line);box-shadow:0 -4px 16px rgba(0,0,0,.08)}.sticky .btn{margin:0}
nav{flex-wrap:nowrap;overflow-x:auto;width:100%;justify-content:space-between}nav a{white-space:nowrap;padding:9px 4px}.pband .crumbs li:last-child:not(:first-child){display:none}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
.top{background:var(--dark);color:#cfe0f5;font-size:.84rem}.top .bar{padding:6px 20px}.top a{color:#fff;text-decoration:none;font-weight:600;padding:4px 0}.top i{opacity:.5;font-style:normal;margin:0 4px}.soc{display:flex;gap:16px}.top a:hover{text-decoration:underline}
body>header{box-shadow:0 2px 14px rgba(15,42,92,.07)}.bar{min-height:64px}
.wrap{max-width:var(--w);margin:0 auto;padding:0 20px}
.hband{background:radial-gradient(900px 420px at 85% -10%,rgba(245,184,61,.22),transparent 60%),linear-gradient(135deg,var(--c) 0%,var(--c2) 100%);color:#fff;padding:44px 0 64px;border-radius:0 0 36px 36px;margin-bottom:8px}
.hgrid{display:grid;gap:28px;align-items:center}.hband h1{color:#fff;font-size:2.15rem;line-height:1.12;margin:.15em 0 .45em}.eyebrow{display:inline-block;margin:0;background:rgba(255,255,255,.14);color:#fff;padding:5px 14px;border-radius:999px;font-size:.85rem;font-weight:600;letter-spacing:.02em}
.lead{font-size:1.1rem;line-height:1.6;color:#e6eefb;max-width:60ch;margin:0 0 14px}.btns{margin:18px 0 8px}.btn.wo{background:#fff;color:var(--c2)}.btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.6)}.btn.ghost:hover{background:rgba(255,255,255,.12)}
.htrust{list-style:none;display:flex;flex-wrap:wrap;gap:8px 18px;padding:0;margin:16px 0 0;font-size:.92rem;color:#dbe7fb}.htrust li{max-width:none;padding-left:22px;position:relative}.htrust li:before{content:"";position:absolute;left:0;top:.45em;width:12px;height:12px;border-radius:50%;background:var(--acc)}
.hband figure{margin:0}.hband img{border-radius:26px;border:6px solid rgba(255,255,255,.9);box-shadow:0 18px 44px rgba(5,20,60,.35);width:100%}
.pband{background:radial-gradient(700px 300px at 90% -20%,rgba(245,184,61,.18),transparent 60%),linear-gradient(135deg,var(--c),var(--c2));color:#fff;padding:22px 0 64px;border-radius:0 0 28px 28px}
.pband h1{color:#fff;font-size:2rem;margin:.2em 0 .3em}.pband .lead{margin-bottom:0}.pband .crumbs ol{color:#c9d8f3;margin:0 0 6px;align-items:center;line-height:1.4;font-size:.92rem}.pband .crumbs li{display:flex;align-items:center}.pband .crumbs a{padding:0;font-weight:600}.pband .crumbs a{color:#fff}.pband .crumbs li+li:before{color:#9fb6e0}
main.card{background:#fff;border:1px solid var(--line);border-radius:22px;box-shadow:0 12px 36px rgba(15,42,92,.09);margin:-40px auto 0;position:relative;padding:12px 32px 36px;max-width:calc(var(--w) - 40px)}
main.home{padding-top:10px}main.card>section:first-child>h2:first-child,main.card>h2:first-child{margin-top:1em}
main li>a{font-weight:600;text-decoration:none}main li>a:hover{text-decoration:underline}main.card ul:not(.cards):not(.gallery):not(.posts):not(.steps){padding-left:1.2em}
.cta{margin-bottom:0}.cta .btn.s{background:transparent;color:#fff;border-color:rgba(255,255,255,.7)}
@media(min-width:760px){.hgrid{grid-template-columns:1.15fr .85fr}.hband h1{font-size:3rem}.hband{padding:56px 0 84px}.pband h1{font-size:2.6rem}.pband{padding-bottom:76px}}
@media(max-width:759px){.top{display:none}.hband{padding:28px 0 40px;border-radius:0 0 26px 26px}.hband h1{font-size:1.9rem}main.card{margin:-28px 12px 0;padding:6px 18px 28px;border-radius:18px}.pband{padding:14px 0 48px}.pband h1{font-size:1.6rem}.wrap{padding:0 16px}.hgrid{gap:22px}}
"""


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    cutover = "--cutover" in sys.argv
    if OUT.exists():
        shutil.rmtree(OUT)
    merge_imported_faqs()
    build_pages()
    build_phase_b()
    build_images()
    for p in PAGES:
        write(OUT / p["path"].lstrip("/") / "index.html", render(p))
    for old, new in LEGACY.items():
        write(OUT / old.lstrip("/") / "index.html", f'<!DOCTYPE html><html lang="en-IN"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{url(new)}"><meta http-equiv="refresh" content="0; url={new}"></head><body><p>This page has moved to <a href="{new}">{e(new)}</a>.</p></body></html>')
    write(OUT / "404.html", render(dict(path="/404.html", title="Page not found | M SQUARE", desc="This page could not be found.", h1="Page not found", body=f"<p>Try the {link('/', 'home page')} or our {link('/services/', 'therapy services in Gurgaon')}.</p>", crumbs=[], schema=[], index=False)))
    urls = "".join(f"<url><loc>{url(p['path'])}</loc><lastmod>{TODAY}</lastmod></url>" for p in PAGES if p["index"])
    write(OUT / "sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Google-Extended", "Bingbot", "Googlebot"]
    if LIVE:
        robots_txt = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {DOMAIN}/sitemap.xml\n"
    else:
        robots_txt = "User-agent: *\nDisallow: /\n\n# Preview build, not indexable. For the real site run: python3 build.py --cutover\n"
    write(OUT / "robots.txt", robots_txt)
    lines = [f"# {NAME}", "", f"> {NAME} is a children's therapy centre in Gurgaon, India, founded in {SITE['founded']} by {SITE['founder']}. It offers speech and language therapy, occupational therapy, special education, behaviour therapy (ABA) and child physiotherapy.", "", "## Centres"]
    lines += [f"- [{SECTORS[s]['label']}]({url(sector_path(s))}): {address_line(s)}" for s in SECTORS]
    lines += ["", "## Services"] + [f"- [{v['name']}]({url('/' + k + '/')}): {v['answer']}" for k, v in SERVICES.items()]
    lines += ["", "## Contact", f"- Phone: {SITE['phone_display']}", f"- Email: {SITE['email']}", f"- Hours: {'; '.join(h['label'] for h in SITE['hours'])}. {SITE['hours_note']}", ""]
    write(OUT / "llms.txt", "\n".join(lines))
    if (ROOT / "static").exists():
        shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
    if cutover:
        write(OUT / "CNAME", DOMAIN.replace("https://", "") + "\n")
    print(f"Built {len(PAGES)} pages + {len(LEGACY)} redirect stubs into {OUT}" + (" (with CNAME)" if cutover else ""))


if __name__ == "__main__":
    main()
