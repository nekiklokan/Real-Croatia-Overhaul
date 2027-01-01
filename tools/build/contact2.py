import io, pathlib, sys
from PIL import Image, ImageDraw, ImageFont
import resvg_py

ROOT = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")
items = sys.argv[2:]
outp = sys.argv[1]
def load(p):
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1280)
        return Image.open(io.BytesIO(b)).convert("RGBA")
    return Image.open(p).convert("RGBA")
cols = 3
cw, ch = 600, 300
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
for i, it in enumerate(items):
    p = ROOT / it
    x, y = (i % cols) * cw, (i // cols) * ch
    bg = (255, 255, 255)
    if "|" in it:
        it, col = it.split("|")
        p = ROOT / it
        bg = tuple(int(col[j:j+2], 16) for j in (0, 2, 4))
    d.rectangle([x + 2, y + 2, x + cw - 4, y + ch - 28], fill=bg)
    try:
        im = load(p)
        im.thumbnail((cw - 30, ch - 50), Image.LANCZOS)
        sheet.paste(im, (x + (cw - im.width) // 2, y + 4 + (ch - 32 - im.height) // 2), im)
    except Exception as e:
        d.text((x + 6, y + 40), f"ERR {e}"[:60], fill=(255, 0, 0), font=font)
    d.text((x + 6, y + ch - 24), it.split("/")[-1], fill=(0, 0, 0), font=font)
sheet.save(outp)
print(outp, sheet.size)
