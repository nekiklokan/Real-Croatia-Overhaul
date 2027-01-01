import json, math, pathlib
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(r"E:\real_croatia_overhaul\build\preview_storefronts\logos")
inv = [x for x in json.load(open(D / "logo_inv.json")) if "error" not in x]
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12)
cols, cw, ch, per = 6, 280, 130, 36
for pi in range(0, len(inv), per):
    chunk = inv[pi:pi + per]
    rws = math.ceil(len(chunk) / cols)
    sheet = Image.new("RGB", (cols * cw, rws * ch), (90, 90, 90))
    d = ImageDraw.Draw(sheet)
    for k, r in enumerate(chunk):
        x, y = (k % cols) * cw, (k // cols) * ch
        p = D / (r["rel"].replace("/", "_").rsplit(".", 1)[0] + ".png")
        im = Image.open(p).convert("RGBA")
        im.thumbnail((cw - 12, ch - 28), Image.LANCZOS)
        sheet.paste(im, (x + (cw - im.width) // 2, y + 4 + (ch - 28 - im.height) // 2), im)
        d.text((x + 4, y + ch - 22), r["rel"].replace("trgovine/", "tg/").replace("odjeca_sport/", "os/").replace("hrana_pice/", "hp/").replace("telekom_energija_posta/", "tp/").replace("ostalo/", "os2/").replace("osiguranje/", "osi/").replace("banke/", "bk/").replace("gorivo/", "go/"), fill=(255, 230, 0), font=font)
        d.text((x + 4, y + ch - 10), f"{r['w']}x{r['h']} trans={r['trans']}", fill=(200, 200, 200), font=font)
    o = D.parent / f"logo_sheet_{pi // per + 1}.png"
    sheet.save(o)
    print(o, sheet.size)
