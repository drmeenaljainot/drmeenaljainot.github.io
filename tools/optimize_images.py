#!/usr/bin/env python3
"""assets_src/*.bin -> docs/img/<id>-480.webp and -960.webp, plus content_data/img_meta.json (sizes)."""
import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img"
OUT.mkdir(parents=True, exist_ok=True)
meta, before, after = {}, 0, 0
for f in sorted((ROOT / "assets_src").glob("*.bin")):
    try:
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    except Exception as ex:
        print("skip", f.name, ex); continue
    before += f.stat().st_size
    meta[f.stem] = {}
    for w in (480, 960):
        if im.width < w and w != 480:
            continue
        h = round(im.height * min(w, im.width) / im.width)
        r = im.resize((min(w, im.width), h), Image.LANCZOS)
        dst = OUT / f"{f.stem}-{w}.webp"
        r.save(dst, "WEBP", quality=72, method=6)
        after += dst.stat().st_size
        meta[f.stem][w] = [r.width, r.height]
(ROOT / "content_data" / "img_meta.json").write_text(json.dumps(meta, indent=1))
print(f"{len(meta)} images | original {before/1e6:.1f} MB -> served {after/1e6:.1f} MB (both sizes)")
# contact sheet for choosing alt text
ids = list(meta)
cols, tw = 7, 170
rows = (len(ids) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (tw + 16)), "white")
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for i, k in enumerate(ids):
    t = Image.open(OUT / f"{k}-480.webp"); t.thumbnail((tw - 4, tw - 4))
    x, y = (i % cols) * tw, (i // cols) * (tw + 16)
    sheet.paste(t, (x + 2, y)); d.text((x + 4, y + tw), f"{i}", fill="black")
sheet.save("/private/tmp/claude-501/s/880821655617/scratchpad/sheet.jpg", quality=80)
Path("/private/tmp/claude-501/s/880821655617/scratchpad/sheet_ids.json").write_text(json.dumps(ids))
