#!/usr/bin/env python3
"""Download the photos used on the old Google Sites pages into assets_src/ (not committed) and write a manifest."""
import hashlib, json, re, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0"}
PAGES = ["/", "/about-us", "/about-us/dr-meenal-jain", "/msquare-team", "/photos", "/autism-spectrum-disorder", "/occupational-therapy-2", "/speech-therapy-2", "/eeip", "/school-collaboration-gurgaon",
         "/blogs/effect-of-screen-time", "/blogs/improve-fine-motor-skills-via-play", "/blogs/kids-therapy-picnic-gurgaon", "/blogs/Gut-Health-and-Child-Development",
         "/blogs/Understanding-Aggression-in-Toddlers", "/blogs/equilibrium-and-righting-reactions-in-children", "/blogs/shall-we-go-for-speech-therapy-or-wait",
         "/blogs/the-effects-of-high-screen-time-on-kids-at-an-early-age-what-every-parent", "/contact", "/adhd", "/services"]
def fetch(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
per_page = {}
for p in PAGES:
    try:
        html = fetch("https://www.msquareclinic.com" + p).decode("utf-8", "ignore")
    except Exception as ex:
        print("skip page", p, ex); continue
    seen = []
    for u in re.findall(r'<img[^>]+src=["\']([^"\']+)', html):
        if "googleusercontent" in u and u not in seen: seen.append(u)
    per_page[p] = seen
count = {}
for urls in per_page.values():
    for u in set(urls): count[u] = count.get(u, 0) + 1
chrome = {u for u, n in count.items() if n >= 8}  # on most pages: logo, icons, menu art
manifest, total = {}, 0
for p, urls in per_page.items():
    for u in urls:
        if u in chrome: continue
        h = hashlib.sha1(u.split("=")[0].encode()).hexdigest()[:10]
        f = ROOT / "assets_src" / f"{h}.bin"
        if not f.exists():
            try:
                f.write_bytes(fetch(u.split("=")[0] + "=w1600"))
            except Exception as ex:
                print("skip", p, ex); continue
        total += f.stat().st_size
        manifest.setdefault(p, []).append({"id": h, "src": u.split("=")[0]})
(ROOT / "content_data" / "image_sources.json").write_text(json.dumps(manifest, indent=1))
print("chrome images skipped:", len(chrome))
for p, items in manifest.items(): print(f"{len(items):3d}  {p}")
print("unique photos:", len({i['id'] for v in manifest.values() for i in v}), "| downloaded MB (unique, at w1600):", round(sum(f.stat().st_size for f in (ROOT/'assets_src').glob('*.bin'))/1e6, 1))
