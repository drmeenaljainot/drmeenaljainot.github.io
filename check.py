#!/usr/bin/env python3
"""Audit docs/ for SEO and link rules. Exit code 1 if any error. Standard library only."""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

DOCS = Path(__file__).resolve().parent / "docs"
SITE = json.loads((Path(__file__).resolve().parent / "site.json").read_text(encoding="utf-8"))
DOMAIN = SITE["domain"]
BAD_ANCHORS = {"click here", "here", "read more", "learn more", "more", "link", "this page"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""; self.meta = {}; self.canonical = ""; self.h1 = 0; self.links = []; self.imgs = []
        self.ld = []; self._tag = None; self._buf = ""; self._href = None; self._ld = False; self.robots = ""; self.refresh = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self._tag = "title"
        elif tag == "meta":
            if a.get("name"): self.meta[a["name"]] = a.get("content", "")
            if a.get("http-equiv") == "refresh": self.refresh = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical": self.canonical = a.get("href", "")
        elif tag == "h1": self.h1 += 1
        elif tag == "a": self._href = a.get("href", ""); self._buf = ""
        elif tag == "img": self.imgs.append(a)
        elif tag == "script" and a.get("type") == "application/ld+json": self._ld = True; self._buf = ""

    def handle_data(self, data):
        if self._tag == "title": self.title += data
        if self._href is not None or self._ld: self._buf += data

    def handle_endtag(self, tag):
        if tag == "title": self._tag = None
        elif tag == "a" and self._href is not None:
            self.links.append((self._href, " ".join(self._buf.split()))); self._href = None
        elif tag == "script" and self._ld: self.ld.append(self._buf); self._ld = False


def main() -> int:
    errors, warns = [], []
    pages = {}
    for f in sorted(DOCS.rglob("index.html")):
        route = "/" + str(f.parent.relative_to(DOCS)).replace("\\", "/") + "/"
        route = "/" if route == "/./" else route
        p = Page(); p.feed(f.read_text(encoding="utf-8")); pages[route] = p
    pages["/404.html"] = None
    titles, descs = {}, {}
    for route, p in pages.items():
        if p is None or p.refresh: continue
        if p.meta.get("robots", "").startswith("noindex"): continue
        t = p.title.strip(); d = p.meta.get("description", "")
        if not t: errors.append(f"{route}: missing <title>")
        if len(t) > 65: warns.append(f"{route}: title {len(t)} chars (aim <= 65)")
        if t in titles: errors.append(f"{route}: duplicate title with {titles[t]}")
        titles[t] = route
        if not 70 <= len(d) <= 160: warns.append(f"{route}: meta description {len(d)} chars (aim 70-160)")
        if d in descs: errors.append(f"{route}: duplicate description with {descs[d]}")
        descs[d] = route
        if p.h1 != 1: errors.append(f"{route}: has {p.h1} H1 (needs exactly 1)")
        if p.canonical != DOMAIN + route: errors.append(f"{route}: canonical is '{p.canonical}'")
        for raw in p.ld:
            try: json.loads(raw)
            except ValueError: errors.append(f"{route}: invalid JSON-LD")
        for img in p.imgs:
            if not img.get("alt"): errors.append(f"{route}: image without alt text")
        for href, text in p.links:
            if text.lower() in BAD_ANCHORS: errors.append(f"{route}: non-descriptive anchor text '{text}'")
            if not text: errors.append(f"{route}: empty anchor text for {href}")
            if href.startswith("#"): continue  # in-page anchor such as the skip link
            u = urlparse(href)
            if u.scheme in ("tel", "mailto"): continue
            if u.scheme in ("http", "https"):
                if u.netloc and u.netloc != urlparse(DOMAIN).netloc: continue
                errors.append(f"{route}: absolute internal link {href} (use a root-relative path)")
                continue
            target = u.path
            if target not in pages and not (DOCS / target.lstrip("/")).exists():
                errors.append(f"{route}: broken link {href}")
            elif target.endswith("/") is False and "." not in target.rsplit("/", 1)[-1]:
                errors.append(f"{route}: link {href} is missing the trailing slash")
            # Location pages must be linked with descriptive, local anchor text.
            if "gurgaon" in target and "Gurgaon" not in text and not text.startswith("M SQUARE Sector"):
                warns.append(f"{route}: location link '{text}' -> {href} has no 'Gurgaon' in its anchor")
    sitemap = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>([^<]+)</loc>", sitemap):
        route = loc.replace(DOMAIN, "")
        if route not in pages: errors.append(f"sitemap lists missing page {route}")
    todo = [k for k, v in SITE["social"].items() if k.startswith("TODO") or not v]
    for k in todo: warns.append(f"site.json: social link '{k}' is empty (add the URL so it appears in schema sameAs)")
    for s, d in SITE["sectors"].items():
        for key in ("map_url", "gbp_url"):
            if not d.get(key): warns.append(f"site.json: sector {s} has no {key}")
        if not d["nearby"]: warns.append(f"site.json: sector {s} has no nearby areas list")
    print(f"Checked {len([p for p in pages.values() if p])} pages")
    for w in warns: print("WARN ", w)
    for x in errors: print("ERROR", x)
    print(f"{len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
