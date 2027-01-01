import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
src = pathlib.Path(r"E:\real_croatia_overhaul\build\brand_pngs")
outp = pathlib.Path(sys.argv[1])
cols, cw, ch, per = 4, 420, 250, 20
names = sys.argv[2:]
files = [src / (n + ".png") for n in names]
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
for pi in range(0, len(files), per):
    chunk = files[pi:pi + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        x, y = (i % cols) * cw, (i // cols) * ch
        try:
            im = Image.open(f).convert("RGB")
            im.thumbnail((cw - 16, ch - 36), Image.LANCZOS)
            sheet.paste(im, (x + (cw - im.width) // 2, y + 6 + (ch - 32 - im.height) // 2))
        except Exception as e:
            d.text((x + 8, y + 40), f"ERR {e}"[:40], fill=(255, 0, 0), font=font)
        d.text((x + 6, y + ch - 24), f.stem, fill=(255, 255, 0), font=font)
    o = outp.with_name(outp.stem + f"_{pi // per + 1}.png")
    sheet.save(o)
    print(o, sheet.size)
