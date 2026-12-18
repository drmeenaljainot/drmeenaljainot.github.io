#!/usr/bin/env python3
"""Build the static site into docs/ (GitHub Pages serves that folder). Standard library only.

Usage: python3 build.py            build the preview
       python3 build.py --cutover  also write docs/CNAME (only when pointing the real domain here)
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import date
from html import escape
from pathlib import Path

from content import HOME_FAQ, SERVICES

ROOT = Path(__file__).resolve().parent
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
    "/M-Square-is-a-Speech-and-Occupational-Therapy-clinic-in-Gurgaon/": "/",
}

PAGES: list[dict] = []


def e(text: str) -> str:
    return escape(str(text), quote=True)


def trim(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "."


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
        "address": {"@type": "PostalAddress", "streetAddress": s["street"], "addressLocality": "Gurgaon", "addressRegion": "Haryana", "addressCountry": "IN"},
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
    return f"{SECTORS[sector]['street']}, Gurgaon, Haryana"


def other_sector_links(sector: str) -> str:
    items = [f"<li>{link(sector_path(o), 'Pediatric therapy in ' + SECTORS[o]['label'])}</li>" for o in SECTORS if o != sector]
    return "<h2>Our other Gurgaon centres</h2><ul>" + "".join(items) + "</ul>"


def book_html(sector: str | None = None) -> str:
    where = f" at {SECTORS[sector]['label']}" if sector else ""
    return f'<section class="cta"><h2>Book an appointment{e(where)}</h2><p>Call <a href="tel:{SITE["phone_tel"]}">{e(SITE["phone_display"])}</a> or email <a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>.</p></section>'


# ---------------------------------------------------------------- pages
def build_pages():
    # Home
    sectors_li = "".join(f"<li>{link(sector_path(s), 'Pediatric therapy in ' + SECTORS[s]['label'])}: {e(address_line(s))}</li>" for s in SECTORS)
    services_li = "".join(f"<li>{link('/' + k + '/', v['name'])}: {e(v['answer'].split('.')[0])}.</li>" for k, v in SERVICES.items())
    body = f"""<p class="answer">{e(NAME)} is a children's therapy centre in Gurgaon offering speech and language therapy, occupational therapy, special education and behaviour therapy (ABA). Founded in {SITE['founded']} by {e(SITE['founder'])}, it has centres in Sector 48, Sector 91 and Sector 46.</p>
<section><h2>Our Gurgaon centres</h2><ul>{sectors_li}</ul></section>
<section><h2>Therapies for children</h2><ul>{services_li}</ul></section>
<section><h2>Timings</h2>{hours_html()}</section>
{faq_html(HOME_FAQ)}{book_html()}"""
    org = {
        "@type": "Organization", "@id": url("/#organization"), "name": NAME, "alternateName": SHORT, "url": url("/"),
        "telephone": SITE["phone_tel"], "email": SITE["email"], "foundingDate": SITE["founded"],
        "founder": {"@type": "Person", "name": SITE["founder"]},
        "sameAs": [v for v in SITE["social"].values() if v],
    }
    site = {"@type": "WebSite", "@id": url("/#website"), "url": url("/"), "name": NAME, "publisher": org_ref()}
    add("/", "Pediatric Therapy in Gurgaon: Speech, OT, Special Ed | M SQUARE",
        f"Children's speech therapy, occupational therapy, special education and ABA in Gurgaon. Centres in Sector 48, 91 and 46. Call {SITE['phone_display']}.",
        "Pediatric Therapy in Gurgaon", body, [], [org, site, faq_schema(HOME_FAQ)] + [clinic_schema(s) for s in SECTORS])

    # Services hub
    svc = "".join(f"<section><h2>{link('/' + k + '/', v['name'])}</h2><p>{e(v['answer'])}</p><p>Available in: " + ", ".join(link(sector_service_path(s, k), SECTORS[s]['label']) for s in SECTORS) + "</p></section>" for k, v in SERVICES.items())
    add("/services/", "Children's Therapy Services in Gurgaon | M SQUARE",
        "Speech and language therapy, occupational therapy, special education and behaviour therapy for children at M SQUARE in Gurgaon.",
        "Children's Therapy Services in Gurgaon", f'<p class="answer">M SQUARE offers four main therapy services for children at its Gurgaon centres.</p>{svc}{book_html()}',
        [("Services", "/services/")])

    # Core service pages
    for k, v in SERVICES.items():
        faqs = v["faq"]
        locs = "".join(f"<li>{link(sector_service_path(s, k), v['short'] + ' in ' + SECTORS[s]['label'])}: {e(address_line(s))}</li>" for s in SECTORS)
        body = f"""<p class="answer">{e(v['answer'])}</p>
<section><h2>What {e(v['short'].lower())} includes</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['includes'])}</ul></section>
<section><h2>Signs a child may benefit</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['signs'])}</ul><p>These are common signs, not a diagnosis. An assessment is the way to find out.</p></section>
<section><h2>How we work</h2><p>{e(v['approach'])}</p></section>
<section><h2>Where to find us in Gurgaon</h2><ul>{locs}</ul></section>
{faq_html(faqs)}{book_html()}"""
        add(f"/{k}/", f"{v['name']} for Children in Gurgaon | M SQUARE",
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
        body = f"""<p class="answer">{e(NAME)} runs a children's therapy centre in {e(label)}, at {e(d['street'])}. It offers speech and language therapy, occupational therapy, special education and behaviour therapy (ABA).</p>
<section><h2>Address and timings</h2><address>{e(NAME)}, {e(address_line(s))}<br>Phone: <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a></address>{hours_html()}</section>
<section><h2>Therapies at this centre</h2><ul>{svc_li}</ul></section>{near}
{faq_html(faqs)}{other_sector_links(s)}{book_html(s)}"""
        add(sector_path(s), f"Pediatric Therapy in {label} | M SQUARE",
            f"Speech therapy, occupational therapy, special education and ABA for children at M SQUARE, {d['street']}, Gurgaon. Call {SITE['phone_display']}.",
            f"Pediatric Therapy in {label}", body, [(label, sector_path(s))], [clinic_schema(s), faq_schema(faqs)])

        for k, v in SERVICES.items():
            faqs = v["faq"] + [(f"Where can my child have {v['short'].lower()} in {label}?", f"At M SQUARE, {address_line(s)}. Call {SITE['phone_display']} to book.")]
            others = "".join(f"<li>{link(sector_service_path(s, o), ov['name'] + ' in ' + label)}</li>" for o, ov in SERVICES.items() if o != k)
            elsewhere = "".join(f"<li>{link(sector_service_path(o, k), v['short'] + ' in ' + SECTORS[o]['label'])}</li>" for o in SECTORS if o != s)
            near_p = f"<p>Families come to this centre from {e(', '.join(d['nearby']))} and surrounding areas.</p>" if d["nearby"] else ""
            body = f"""<p class="answer">{e(v['answer'])} At our {e(label)} centre, this is offered at {e(d['street'])}.</p>
<section><h2>What {e(v['short'].lower())} includes</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['includes'])}</ul></section>
<section><h2>Signs a child may benefit</h2><ul>{''.join(f'<li>{e(i)}</li>' for i in v['signs'])}</ul><p>These are common signs, not a diagnosis. An assessment is the way to find out.</p></section>
<section><h2>How we work</h2><p>{e(v['approach'])}</p></section>
<section><h2>Visit us in {e(label)}</h2><address>{e(NAME)}, {e(address_line(s))}<br>Phone: <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a></address>{near_p}{hours_html()}</section>
{faq_html(faqs)}
<section><h2>More at our {e(label)} centre</h2><ul><li>{link(sector_path(s), 'All therapy services in ' + label)}</li>{others}</ul>
<h2>{e(v['short'])} at our other Gurgaon centres</h2><ul>{elsewhere}</ul></section>{book_html(s)}"""
            add(sector_service_path(s, k), f"{v['name']} in {label} | M SQUARE",
                f"{v['name']} for children in {label} at M SQUARE, {d['street']}, Gurgaon. Call {SITE['phone_display']} to book an assessment.", f"{v['name']} in {label}", body,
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


# ---------------------------------------------------------------- layout
def nav() -> str:
    items = [("/", "Home"), ("/services/", "Services"), ("/about-us/", "About"), ("/contact/", "Contact")]
    return "<nav aria-label='Main'>" + "".join(link(p, t) for p, t in items) + "</nav>"


def footer() -> str:
    cols = "".join(f"<div><strong>{link(sector_path(s), SECTORS[s]['label'])}</strong><br>{e(address_line(s))}</div>" for s in SECTORS)
    svc = " · ".join(link('/' + k + '/', v['name']) for k, v in SERVICES.items())
    return f"""<footer><div class="cols">{cols}</div><p>{svc}</p>
<p>{e(NAME)} · <a href="tel:{SITE['phone_tel']}">{e(SITE['phone_display'])}</a> · <a href="mailto:{e(SITE['email'])}">{e(SITE['email'])}</a></p>
<p>{e(SITE['hours'][0]['label'])}; {e(SITE['hours'][1]['label'])}. {e(SITE['hours_note'])}</p></footer>"""


def render(p: dict) -> str:
    canon = url(p["path"])
    crumbs = [("Home", "/")] + p["crumbs"]
    bc_html = ""
    schema = list(p["schema"])
    if p["crumbs"]:
        bc_html = "<nav aria-label='Breadcrumb' class='crumbs'><ol>" + "".join(f"<li>{link(pt, t) if i < len(crumbs) - 1 else e(t)}</li>" for i, (t, pt) in enumerate((c[0], c[1]) for c in crumbs)) + "</ol></nav>"
        schema.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "item": url(pt)} for i, (t, pt) in enumerate(crumbs)]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False) if schema else ""
    robots = "" if p["index"] else '<meta name="robots" content="noindex,follow">'
    return f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title><meta name="description" content="{e(p['desc'])}"><link rel="canonical" href="{e(canon)}">{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(NAME)}"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(p['desc'])}"><meta property="og:url" content="{e(canon)}">
<meta name="twitter:card" content="summary"><link rel="stylesheet" href="/assets/style.css">
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="/">{e(NAME)}</a>{nav()}</header>
<main id="main">{bc_html}<h1>{e(p['h1'])}</h1>{p['body']}</main>{footer()}</body></html>
"""


CSS = """:root{--c:#1d5c63;--bg:#fbfaf7;--t:#1f2a2c}*{box-sizing:border-box}body{margin:0;font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--t);background:var(--bg)}
header,footer,main{max-width:860px;margin:0 auto;padding:16px 20px}header{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center;border-bottom:1px solid #ddd}
.brand{font-weight:700;color:var(--c);text-decoration:none;font-size:1.15rem}nav a{margin-right:14px;color:var(--c)}a{color:var(--c)}h1{font-size:1.9rem;line-height:1.25;margin:.6em 0}h2{font-size:1.3rem;margin:1.6em 0 .4em}h3{font-size:1.05rem;margin:1.1em 0 .2em}
.answer{font-size:1.1rem;background:#eef5f4;border-left:4px solid var(--c);padding:12px 16px;border-radius:4px}.crumbs ol{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px;font-size:.9rem}.crumbs li+li:before{content:"›";margin-right:6px;color:#888}
.cta{background:var(--c);color:#fff;padding:8px 20px 14px;border-radius:8px;margin-top:2em}.cta a{color:#fff}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}footer{border-top:1px solid #ddd;font-size:.92rem;margin-top:2em}
address{font-style:normal}.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:6px}"""


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    cutover = "--cutover" in sys.argv
    if OUT.exists():
        shutil.rmtree(OUT)
    build_pages()
    for p in PAGES:
        write(OUT / p["path"].lstrip("/") / "index.html", render(p))
    for old, new in LEGACY.items():
        write(OUT / old.lstrip("/") / "index.html", f'<!DOCTYPE html><html lang="en-IN"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{url(new)}"><meta http-equiv="refresh" content="0; url={new}"></head><body><p>This page has moved to <a href="{new}">{e(new)}</a>.</p></body></html>')
    write(OUT / "assets" / "style.css", CSS)
    write(OUT / "404.html", render(dict(path="/404.html", title="Page not found | M SQUARE", desc="This page could not be found.", h1="Page not found", body=f"<p>Try the {link('/', 'home page')} or our {link('/services/', 'therapy services in Gurgaon')}.</p>", crumbs=[], schema=[], index=False)))
    urls = "".join(f"<url><loc>{url(p['path'])}</loc><lastmod>{TODAY}</lastmod></url>" for p in PAGES if p["index"])
    write(OUT / "sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Google-Extended", "Bingbot", "Googlebot"]
    write(OUT / "robots.txt", "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {DOMAIN}/sitemap.xml\n")
    lines = [f"# {NAME}", "", f"> {NAME} is a children's therapy centre in Gurgaon, India, founded in {SITE['founded']} by {SITE['founder']}. It offers speech and language therapy, occupational therapy, special education and behaviour therapy (ABA).", "", "## Centres"]
    lines += [f"- [{SECTORS[s]['label']}]({url(sector_path(s))}): {address_line(s)}" for s in SECTORS]
    lines += ["", "## Services"] + [f"- [{v['name']}]({url('/' + k + '/')}): {v['answer']}" for k, v in SERVICES.items()]
    lines += ["", "## Contact", f"- Phone: {SITE['phone_display']}", f"- Email: {SITE['email']}", f"- Hours: {'; '.join(h['label'] for h in SITE['hours'])}. {SITE['hours_note']}", ""]
    write(OUT / "llms.txt", "\n".join(lines))
    if cutover:
        write(OUT / "CNAME", DOMAIN.replace("https://", "") + "\n")
    print(f"Built {len(PAGES)} pages + {len(LEGACY)} redirect stubs into {OUT}" + (" (with CNAME)" if cutover else ""))


if __name__ == "__main__":
    main()
