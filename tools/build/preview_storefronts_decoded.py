import json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools" / "vise_stream")); sys.path.insert(0, str(ROOT / "build"))
import dgtex_preview
import make_storefronts as ms
OUT = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "storefronts"
PNG = ROOT / "build" / "pngs_storefronts"
DEC = ROOT / "build" / "preview_storefronts" / "decoded"; DEC.mkdir(parents=True, exist_ok=True)
specs = ms.specs()
errs = []
for sp in specs:
    name = sp["out"]
    dec = dgtex_preview.decode_dgtex(OUT / (name + ".dgtex")).convert("RGBA")
    dec.save(DEC / (name + ".png"))
    src = Image.open(PNG / (name + ".png")).convert("RGBA")
    a = np.asarray(dec, dtype=np.float32); b = np.asarray(src, dtype=np.float32)
    mae = float(np.abs(a - b).mean())
    errs.append((round(mae, 2), name, dec.size, round(float((a[..., 3] > 128).mean()), 3), round(float((b[..., 3] > 128).mean()), 3)))
errs.sort(reverse=True)
print("worst MAE (decoded vs composed PNG):")
for e in errs[:12]: print(e)
print("median MAE:", sorted(e[0] for e in errs)[len(errs) // 2])

font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 14)
small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12)
def checker(w, h):
    c = Image.new("RGB", (w, h), (95, 95, 95)); d = ImageDraw.Draw(c)
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if ((x // 16) + (y // 16)) % 2: d.rectangle([x, y, x + 15, y + 15], fill=(135, 135, 135))
    return c
cols, cw, ch, per = 4, 430, 310, 12
for pi in range(0, len(specs), per):
    chunk = specs[pi:pi + per]; rws = math.ceil(len(chunk) / cols)
    sheet = Image.new("RGB", (cols * cw, rws * ch), (24, 24, 24)); d = ImageDraw.Draw(sheet)
    for k, sp in enumerate(chunk):
        x, y = (k % cols) * cw, (k // cols) * ch
        im = Image.open(DEC / (sp["out"] + ".png")).convert("RGBA")
        bg = checker(cw - 12, ch - 46)
        t = im.copy(); t.thumbnail((cw - 18, ch - 52), Image.LANCZOS)
        bg.paste(t, ((bg.width - t.width) // 2, (bg.height - t.height) // 2), t)
        sheet.paste(bg, (x + 6, y + 4))
        d.text((x + 8, y + ch - 38), f"{sp['out']}  {im.width}x{im.height}", fill=(255, 220, 0), font=font)
        d.text((x + 8, y + ch - 21), f"{sp['brand']}  [{sp['style']}]", fill=(200, 200, 200), font=small)
    o = ROOT / "build" / "preview_storefronts" / f"decoded_sheet_{pi // per + 1}.png"
    sheet.save(o); print(o.name, sheet.size)
