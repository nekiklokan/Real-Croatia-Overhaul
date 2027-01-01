#!/usr/bin/env python3
"""Contact sheets of decoded RFO store_sign previews (RGB over grey + alpha thumbnail)."""
import csv, json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
SRC = ROOT / "build" / "preview_storefronts" / "rfo"
OUT = ROOT / "build" / "preview_storefronts"
rows = list(csv.DictReader(open(ROOT / "build" / "rfo_inventory.csv", encoding="utf-8")))
done = {"store_sign_1a8d6c95", "store_sign_2ceab36a", "store_sign_38c74ead", "store_sign_3cfc0e3a",
        "store_sign_4a309136", "store_sign_54224478", "store_sign_0e05ae92", "store_sign_6c085404",
        "store_sign_42d225cd", "store_sign_7501ca9a", "store_sign_841883fb", "store_sign_8e59a0c0"}
rem = [r for r in rows if r["name"].startswith("store_sign_") and r["name"] not in done]

font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 15)
small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12)

def checker(w, h):
    c = Image.new("RGB", (w, h), (110, 110, 110))
    d = ImageDraw.Draw(c)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if ((x // 16) + (y // 16)) % 2:
                d.rectangle([x, y, x + 15, y + 15], fill=(150, 150, 150))
    return c

cols, cw, ch, per = 4, 420, 300, 12
for pi in range(0, len(rem), per):
    chunk = rem[pi:pi + per]
    rws = math.ceil(len(chunk) / cols)
    sheet = Image.new("RGB", (cols * cw, rws * ch), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for k, r in enumerate(chunk):
        x, y = (k % cols) * cw, (k // cols) * ch
        im = Image.open(SRC / (r["name"] + ".png")).convert("RGBA")
        bg = checker(cw - 12, ch - 44)
        t = im.copy()
        t.thumbnail((cw - 16, ch - 48), Image.LANCZOS)
        bg.paste(t, ((bg.width - t.width) // 2, (bg.height - t.height) // 2), t)
        sheet.paste(bg, (x + 6, y + 4))
        d.text((x + 8, y + ch - 36), f"{r['name']}  {r['width']}x{r['height']} {r['format'].split('_')[0]}", fill=(255, 220, 0), font=font)
        d.text((x + 8, y + ch - 18), r["pool_rel"].split("\\")[-1] + "  " + r["key"], fill=(170, 170, 170), font=small)
    o = OUT / f"rfo_sheet_{pi // per + 1}.png"
    sheet.save(o)
    print(o, sheet.size)
