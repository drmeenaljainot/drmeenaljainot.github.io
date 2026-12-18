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
    "/M-Square-is-a-Speech-and-Occupational-Therapy-clinic-in-Gurgaon/": "/",
    "/services/autism/": "/autism-spectrum-disorder/",
    "/request-callback/": "/contact/",
    "/add-a-review/": "/reviews/",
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
                  "Workshop at Our Montessori House, Gurgaon", [("School collaboration in Gurgaon", "/school-collaboration-gurgaon/"), ("Our Montessori House", "/school-collaboration-gurgaon/our-montessori-house/")])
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
    cards = "".join(f'<article class="person"><h3>{e(m["name"])}</h3>' + "".join(f"<p>{e(x)}</p>" for x in m["lines"]) + "</article>" for m in team)
    persons = []
    for m in team:
        node = {"@type": "Person", "name": m["name"], "jobTitle": m["lines"][0] if m["lines"] else "Therapist", "worksFor": org_ref()}
        if len(m["lines"]) > 1:
            node["description"] = " | ".join(m["lines"][1:])
        persons.append(node)
    add("/msquare-team/", "Meet Our Therapists and Experts | M SQUARE Gurgaon",
        "Meet the occupational therapists, speech and language therapists and special educators at M SQUARE in Gurgaon.", "Meet Our Experts",
        '<p class="answer">The M SQUARE team includes occupational therapists, speech and language therapists, special educators and a counselling psychologist, led by founder and clinical director Dr. Meenal Jain.</p>'
        + f'<div class="people">{cards}</div>' + book_html(), [("Team", "/msquare-team/")], persons)

    # Reviews: content_data/reviews.json (the automation will append Google reviews here)
    reviews = json.loads((ROOT / "content_data" / "reviews.json").read_text(encoding="utf-8"))
    quotes = "".join(f"<blockquote><p>{e(r['text'])}</p><footer>{e(r['name'])}{(' · ' + str(r['rating']) + ' of 5 stars') if r.get('rating') else ''}</footer></blockquote>" for r in reviews)
    add("/reviews/", "Parent Reviews of M SQUARE, Gurgaon",
        "Read what parents say about speech therapy, occupational therapy and special education at M SQUARE, Gurgaon.", "Parent Reviews",
        f'<p class="answer">Parents share their experience of therapy at M SQUARE.</p>{quotes}<p>See our {link("/services/", "therapy services in Gurgaon")} or {link("/contact/", "book an appointment")}.</p>',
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
        add(d["path"], d["title"], d["description"], d["title"], post, [("Blog", "/blogs/"), (d["title"], d["path"])], [art])
        cards.append(f"<li>{link(d['path'], d['title'])}<br>{e(d['description'])}</li>")
    add("/blogs/", "Child Development Blog: Therapy Tips for Parents | M SQUARE",
        "Articles from M SQUARE therapists on speech, motor skills, screen time, behaviour and development for children in Gurgaon.", "Child Development Blog",
        f'<p class="answer">Practical articles for parents from the therapists at M SQUARE, Gurgaon.</p><ul class="posts">{"".join(cards)}</ul>', [("Blog", "/blogs/")])

    # Updates feed: content_data/updates.json, filled by the Google post automation. Page exists once there is one.
    updates = json.loads((ROOT / "content_data" / "updates.json").read_text(encoding="utf-8"))
    updates.sort(key=lambda u: u["date"], reverse=True)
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
    inject("/", f'<figure class="hero">{pic(PHOTOS["home"], alt[PHOTOS["home"]], eager=True)}</figure>')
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


def footer() -> str:
    cols = "".join(f"<div><strong>{link(sector_path(s), SECTORS[s]['label'])}</strong><br>{e(address_line(s))}</div>" for s in SECTORS)
    svc = " · ".join(link('/' + k + '/', v['name']) for k, v in SERVICES.items())
    return f"""<footer><div class="cols">{cols}</div><p>{svc}</p>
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
    ld = json.dumps({"@context": "https://schema.org", "@graph": schema}, ensure_ascii=False) if schema else ""
    robots = "" if (p["index"] and LIVE) else '<meta name="robots" content="noindex,follow">'
    return f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title><meta name="description" content="{e(p['desc'])}"><link rel="canonical" href="{e(canon)}">{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(NAME)}"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(p['desc'])}"><meta property="og:url" content="{e(canon)}">
{og_image}<meta name="twitter:card" content="summary_large_image"><style>{CSS}</style>
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="/">{e(NAME)}</a>{nav()}</header>
<main id="main">{bc_html}<h1>{e(p['h1'])}</h1>{p['body']}</main>{footer()}</body></html>
"""


def social_html() -> str:
    """Footer links to every social profile that has a URL in site.json, plus WhatsApp."""
    items = [(k.replace("TODO_", "").title(), v) for k, v in SITE["social"].items() if v]
    items.append(("WhatsApp", "https://wa.me/" + SITE["phone_tel"].lstrip("+")))
    return "<p>Follow and message us: " + " · ".join(f'<a rel="me noopener" href="{e(v)}">{e(n)}</a>' for n, v in items) + "</p>"


CSS = """:root{--c:#1d5c63;--bg:#fbfaf7;--t:#1f2a2c}*{box-sizing:border-box}body{margin:0;font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--t);background:var(--bg)}
header,footer,main{max-width:860px;margin:0 auto;padding:16px 20px}header{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center;border-bottom:1px solid #ddd}
.brand{font-weight:700;color:var(--c);text-decoration:none;font-size:1.15rem}nav{display:flex;flex-wrap:wrap;gap:0 4px}nav a{color:var(--c);display:inline-block;padding:12px 10px;min-height:44px;text-decoration:none;font-weight:500}nav a:hover{text-decoration:underline}a{color:var(--c)}h1{font-size:1.9rem;line-height:1.25;margin:.6em 0}h2{font-size:1.3rem;margin:1.6em 0 .4em}h3{font-size:1.05rem;margin:1.1em 0 .2em}
.answer{font-size:1.1rem;background:#eef5f4;border-left:4px solid var(--c);padding:12px 16px;border-radius:4px}.crumbs ol{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px;font-size:.9rem}.crumbs li+li:before{content:"›";margin-right:6px;color:#888}
.cta{background:var(--c);color:#fff;padding:8px 20px 14px;border-radius:8px;margin-top:2em}.cta a{color:#fff}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}footer{border-top:1px solid #ddd;font-size:.92rem;margin-top:2em}
blockquote{margin:1em 0;padding:4px 16px;border-left:4px solid #cfe0de;background:#fff}blockquote footer{font-size:.9rem;color:#555}blockquote footer:before{content:"— "}.vids{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.vid{aspect-ratio:16/9;width:100%;border:0;border-radius:8px;background:#222 center/cover;color:#fff;cursor:pointer}.posts li{margin-bottom:1em}img{max-width:100%;height:auto;display:block}figure{margin:1em 0}figure img{border-radius:8px;width:100%}.gallery{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}.gallery li{margin:0}.gallery img{border-radius:6px;aspect-ratio:4/3;object-fit:cover;width:100%}.people{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}.person{background:#fff;border:1px solid #e3e3e3;border-radius:8px;padding:4px 16px 8px}.person h3{margin:.6em 0 .2em}.person p{margin:.2em 0;font-size:.95rem}address{font-style:normal}li a,footer a{display:inline-block;padding:6px 0}.cta a{padding:8px 0}body{overflow-wrap:break-word}@media(max-width:600px){body{font-size:16px}h1{font-size:1.55rem}header{padding:8px 14px}main,footer{padding:12px 16px}}.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:6px}"""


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
    lines = [f"# {NAME}", "", f"> {NAME} is a children's therapy centre in Gurgaon, India, founded in {SITE['founded']} by {SITE['founder']}. It offers speech and language therapy, occupational therapy, special education and behaviour therapy (ABA).", "", "## Centres"]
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
