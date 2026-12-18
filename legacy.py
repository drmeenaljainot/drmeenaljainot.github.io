"""Turn the clinic's imported text (content_data/legacy.json) into pages. Uses the clinic's own wording."""
from __future__ import annotations

import json
import re
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "content_data" / "legacy.json").read_text(encoding="utf-8"))

EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2600-\u27BF\u2B00-\u2BFF\u2190-\u21FF\u2300-\u23FF\uFE0F\u200d\u2705\u2714\u2B50]+")
DROP = re.compile(r"^(call now|whatsapp us|request callback|back to home page|book an? .*assessment.*|.*call now.*whatsapp.*|sector 4[68][, ].*|sector 91 dlf.*|sector 48, sohna.*|google sites.*)$", re.I)


def clean(text: str) -> str:
    return " ".join(EMOJI.sub("", text).split()).strip(" |")


def blocks_of(key: str) -> list[tuple[str, str]]:
    out = []
    for tag, text in DATA[key]["blocks"]:
        text = clean(text)
        if not text or DROP.match(text) or text in ("[", "]"):
            continue
        out.append((tag, text))
    return out


def is_chip(text: str) -> bool:
    return len(text) <= 52 and not text.endswith((".", "?", ":", "!"))


def faq_pairs(blocks) -> list[tuple[str, str]]:
    pairs = []
    for i, (tag, text) in enumerate(blocks[:-1]):
        if tag in ("h2", "h3") and re.match(r"^\d+\.\s", text) and text.endswith("?") and blocks[i + 1][0] == "p":
            pairs.append((re.sub(r"^\d+\.\s*", "", text), blocks[i + 1][1]))
    return pairs


def render(blocks, h1: str, esc) -> str:
    """Blocks to HTML. Headings become h2/h3, runs of short lines become bullet lists, FAQ numbering is dropped."""
    html, i, seen_h1 = [], 0, False
    while i < len(blocks):
        tag, text = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else ("", "")
        if tag in ("h1", "h2", "h3") and not seen_h1 and (text.lower() in h1.lower() or h1.lower() in text.lower()):
            seen_h1 = True; i += 1; continue
        if tag in ("h2", "h3"):
            text = re.sub(r"^\d+\.\s*", "", text) if text.endswith("?") else text
            html.append(f"<{'h2' if tag == 'h2' else 'h3'}>{esc(text)}</{'h2' if tag == 'h2' else 'h3'}>"); i += 1; continue
        if tag == "p" and is_chip(text) and nxt[0] == "p" and is_chip(nxt[1]):
            items = []
            while i < len(blocks) and blocks[i][0] == "p" and is_chip(blocks[i][1]):
                items.append(blocks[i][1]); i += 1
            html.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"); continue
        if tag == "p" and is_chip(text) and len(text) <= 70 and nxt[0] == "p" and len(nxt[1]) > 90:
            heading = re.sub(r"^\d+\.\s*", "", text)
            html.append(f"<h3>{esc(heading)}</h3>"); i += 1; continue
        if tag == "p" or tag == "li":
            html.append(f"<p>{esc(text)}</p>")
        i += 1
    return "".join(html)


def first_paragraph(blocks, limit=150) -> str:
    for tag, text in blocks:
        if tag == "p" and len(text) > 80:
            return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "."
    return ""


BLOGS = {
    "blog_screen": ("/blogs/effect-of-screen-time/", "The Effect of High Screen Time on Kids"),
    "blog_screen_early": ("/blogs/the-effects-of-high-screen-time-on-kids-at-an-early-age-what-every-parent/", "High Screen Time in Young Children: What Parents Should Know"),
    "blog_fine_motor": ("/blogs/improve-fine-motor-skills-via-play/", "How to Improve Fine Motor Skills Through Play"),
    "blog_speech_wait": ("/blogs/shall-we-go-for-speech-therapy-or-wait/", "Speech Therapy or Wait? What Parents Should Know"),
    "blog_aggression": ("/blogs/Understanding-Aggression-in-Toddlers/", "Understanding Aggression in Toddlers"),
    "blog_picnic": ("/blogs/kids-therapy-picnic-gurgaon/", "Kids Therapy Picnic in Gurgaon"),
    "blog_equilibrium": ("/blogs/equilibrium-and-righting-reactions-in-children/", "Equilibrium and Righting Reactions in Children"),
    "blog_gut": ("/blogs/Gut-Health-and-Child-Development/", "Gut Health and Child Development: Why the Gut-Brain Axis Matters"),
}


def split_lead(blocks, max_chars=420):
    """Return (lead paragraph, remaining blocks). The lead becomes the highlighted answer box, so it must not repeat in the body."""
    for i, (tag, text) in enumerate(blocks):
        if tag == "p" and len(text) > 80:
            if len(text) <= max_chars:
                return text, blocks[:i] + blocks[i + 1:]
            return first_paragraph(blocks, 260), blocks
    return "", blocks
