#!/usr/bin/env python3
"""Contact sheets of newly composed storefront PNGs (alpha over checker)."""
import json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
import make_storefronts as ms

PNG = ROOT / "build" / "pngs_storefronts"
OUT = ROOT / "build" / "preview_storefronts"
OUT.mkdir(parents=True, exist_ok=True)
specs = ms.specs()
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 14)
small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12)

def checker(w, h):
    c = Image.new("RGB", (w, h), (95, 95, 95))
    d = ImageDraw.Draw(c)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if ((x // 16) + (y // 16)) % 2:
                d.rectangle([x, y, x + 15, y + 15], fill=(135, 135, 135))
    return c

only = sys.argv[1:] or None
if only:
    specs = [s for s in specs if any(o in s["out"] for o in only)]
cols, cw, ch, per = 4, 430, 310, 12
for pi in range(0, len(specs), per):
    chunk = specs[pi:pi + per]
    rws = math.ceil(len(chunk) / cols)
    sheet = Image.new("RGB", (cols * cw, rws * ch), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for k, sp in enumerate(chunk):
        x, y = (k % cols) * cw, (k // cols) * ch
        im = Image.open(PNG / (sp["out"] + ".png")).convert("RGBA")
        bg = checker(cw - 12, ch - 46)
        t = im.copy()
        t.thumbnail((cw - 18, ch - 52), Image.LANCZOS)
        bg.paste(t, ((bg.width - t.width) // 2, (bg.height - t.height) // 2), t)
        sheet.paste(bg, (x + 6, y + 4))
        d.text((x + 8, y + ch - 38), f"{sp['out']}  {im.width}x{im.height}", fill=(255, 220, 0), font=font)
        d.text((x + 8, y + ch - 21), f"{sp['brand']}  [{sp['style']}]", fill=(200, 200, 200), font=small)
    o = OUT / f"new_sheet_{pi // per + 1}.png"
    sheet.save(o)
    print(o, sheet.size)
