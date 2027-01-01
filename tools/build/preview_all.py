import pathlib, sys
sys.path.insert(0, r"E:\real_croatia_overhaul\build")
from PIL import Image, ImageDraw, ImageFont
from make_brands import specs

src = pathlib.Path(r"E:\real_croatia_overhaul\build\brand_pngs")
outd = pathlib.Path(r"E:\real_croatia_overhaul\build\preview_brands")
outd.mkdir(exist_ok=True)
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 17)
cols, cw, ch, per = 4, 440, 260, 20
L = specs()
for pi in range(0, len(L), per):
    chunk = L[pi:pi + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (28, 28, 28))
    d = ImageDraw.Draw(sheet)
    for i, sp in enumerate(chunk):
        x, y = (i % cols) * cw, (i // cols) * ch
        im = Image.open(src / (sp["out"] + ".png")).convert("RGB")
        im.thumbnail((cw - 18, ch - 40), Image.LANCZOS)
        sheet.paste(im, (x + (cw - im.width) // 2, y + 8 + (ch - 36 - im.height) // 2))
        d.text((x + 8, y + ch - 26), f"{sp['out']}  ({sp['brand']})", fill=(255, 220, 0), font=font)
    o = outd / f"preview_{pi // per + 1}.png"
    sheet.save(o)
    print(o, sheet.size)
