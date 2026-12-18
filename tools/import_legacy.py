#!/usr/bin/env python3
"""One-off: copy the clinic's own text from the old Google Sites pages into content_data/legacy.json.
Re-run only to refresh; the build reads the JSON, never the live site."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from extract import get

PAGES = {
    "autism": "/autism-spectrum-disorder", "ot": "/occupational-therapy-2", "speech": "/speech-therapy-2",
    "reviews": "/reviews", "team": "/msquare-team", "videos": "/videos", "eeip": "/eeip", "school": "/school-collaboration-gurgaon",
    "montessori": "/school-collaboration-gurgaon/our-montessori-house", "sproutling": "/school-collaboration-gurgaon/sproutling-kids",
    "blog_gut": "/blogs/Gut-Health-and-Child-Development", "blog_aggression": "/blogs/Understanding-Aggression-in-Toddlers",
    "blog_screen": "/blogs/effect-of-screen-time", "blog_equilibrium": "/blogs/equilibrium-and-righting-reactions-in-children",
    "blog_fine_motor": "/blogs/improve-fine-motor-skills-via-play", "blog_picnic": "/blogs/kids-therapy-picnic-gurgaon",
    "blog_speech_wait": "/blogs/shall-we-go-for-speech-therapy-or-wait",
    "blog_screen_early": "/blogs/the-effects-of-high-screen-time-on-kids-at-an-early-age-what-every-parent",
}
data = {}
for key, path in PAGES.items():
    out, raw = get(path)
    blocks = [list(x[:2]) for x in out if x[0] != "img"]
    yt = sorted(set(re.findall(r"youtube\.com/embed/([\w-]+)", raw)))
    data[key] = {"old_path": path, "blocks": blocks, "youtube": yt}
    print(f"{key:20s} {len(blocks):4d} blocks  yt={len(yt)}")
Path(__file__).parent.parent.joinpath("content_data", "legacy.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
