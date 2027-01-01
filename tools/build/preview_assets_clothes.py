#!/usr/bin/env python3
"""Contact sheet of Croatian logo assets (renders SVG via rco_tex.load_logo)."""
import pathlib
import sys

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
import rco_tex  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

out = pathlib.Path(sys.argv[1])
cols = int(sys.argv[2])
tw = int(sys.argv[3])
rels = sys.argv[4:]
thumbs = []
for rel in rels:
    try:
        p = pathlib.Path(rel)
        rel_n = rel.replace("\\", "/")
        if rel_n.startswith("flags_symbols/") or rel_n.startswith("assets_raw/"):
            import io
            import resvg_py
            fp = (ROOT / "assets_raw" / rel_n[len("assets_raw/"):]) if rel_n.startswith("assets_raw/") else (ROOT / "assets_raw" / rel_n)
            if fp.suffix.lower() == ".svg":
                im = Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_path=str(fp), width=1200))).convert("RGBA")
            else:
                im = Image.open(fp).convert("RGBA")
            a = im.getchannel("A")
            if a.getextrema()[0] == 0:
                bb = a.point(lambda v: 255 if v > 8 else 0).getbbox()
                if bb:
                    im = im.crop(bb)
        elif p.is_absolute():
            im = Image.open(p).convert("RGBA")
            if max(im.size) > 1200:
                im.thumbnail((1200, 1200), Image.LANCZOS)
        else:
            im = rco_tex.load_logo(rel)
    except Exception as e:  # noqa: BLE001
        print("ERR", rel, e)
        continue
    th = max(16, round(tw * im.height / im.width))
    th = min(th, int(tw * 1.1))
    im = im.resize((tw, th), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (110, 110, 110, 255))
    bg.alpha_composite(im)
    canvas = Image.new("RGB", (tw, th + 16), (30, 30, 30))
    canvas.paste(bg.convert("RGB"), (0, 16))
    ImageDraw.Draw(canvas).text((2, 1), pathlib.Path(rel).stem[:40], fill=(255, 255, 0))
    thumbs.append(canvas)
rows = (len(thumbs) + cols - 1) // cols
ch = max(t.height for t in thumbs)
sheet = Image.new("RGB", (cols * tw, rows * ch), (10, 10, 10))
for i, t in enumerate(thumbs):
    sheet.paste(t, ((i % cols) * tw, (i // cols) * ch))
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
print("wrote", out, sheet.size, len(thumbs))
