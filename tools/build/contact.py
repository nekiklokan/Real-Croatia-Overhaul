import io, pathlib
from PIL import Image, ImageDraw, ImageFont
import resvg_py

ROOT = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")
items = [
    "trgovine/konzum_2.png", "trgovine/lidl_hrvatska.png", "trgovine/plodine.png", "trgovine/kaufland_hrvatska.svg",
    "trgovine/spar_hrvatska.png", "trgovine/studenac.svg", "trgovine/tisak.png", "trgovine/dm.png",
    "trgovine/nama.png", "trgovine/emmezeta.svg", "trgovine/harvey_norman.svg", "trgovine/lesnina.png",
    "trgovine/pepco.svg", "trgovine/hm.png", "trgovine/zara.png",
    "banke/zaba.png", "banke/pbz.png", "banke/erstebank.svg", "banke/otp_banka_2.png",
    "banke/raiffeisen.png", "banke/hpb.png", "banke/addiko_bank_2.png", "banke/agram_banka_2.png",
    "banke/imex_banka.png", "banke/ikb.svg", "banke/hnb.png", "banke/otp_banka.png",
    "gorivo/ina.png", "gorivo/petrol_hrvatska.png", "gorivo/lukoil_hrvatska.png", "gorivo/lukoil_hrvatska_2.png",
    "gorivo/tifon.jpg", "gorivo/shell_hrvatska.png",
    "hrana_pice/kras_2.png", "hrana_pice/podravka.svg", "hrana_pice/vegeta.png", "hrana_pice/jamnica.png",
    "hrana_pice/jana.png", "hrana_pice/cockta.svg", "hrana_pice/ozujsko.svg", "hrana_pice/karlovacko.png",
    "hrana_pice/cedevita.png", "hrana_pice/ledo_2.png", "hrana_pice/vindija.png", "hrana_pice/dukat.png",
    "hrana_pice/zvijezda.png", "hrana_pice/franck.png", "hrana_pice/badel_1862.svg", "hrana_pice/gavrilovic_boja_3.png",
    "hrana_pice/vupik.svg", "hrana_pice/belje.svg",
    "telekom_energija_posta/hep.svg", "telekom_energija_posta/hrvatska_posta.svg", "telekom_energija_posta/hrvatski_telekom.png",
    "telekom_energija_posta/a1_hrvatska.png", "telekom_energija_posta/croatia_airlines.png", "telekom_energija_posta/jadrolinija.svg",
    "telekom_energija_posta/zet_zagreb.png", "telekom_energija_posta/hz_putnicki_prijevoz.jpg", "telekom_energija_posta/hac.png",
    "telekom_energija_posta/hrvatske_ceste.png", "telekom_energija_posta/lucka_uprava_rijeka_2.png", "ostalo/htz.png",
    "ostalo/hrt_2.png", "auto/rimac_automobili.png", "ostalo/hrvatska_lutrija_2.png",
]


def load(p: pathlib.Path) -> Image.Image:
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1280)
        return Image.open(io.BytesIO(b)).convert("RGBA")
    return Image.open(p).convert("RGBA")


cols = 6
cw, ch = 300, 170
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * ch), (128, 128, 128))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
for i, it in enumerate(items):
    p = ROOT / it
    x, y = (i % cols) * cw, (i // cols) * ch
    try:
        im = load(p)
        # checker bg
        d.rectangle([x + 2, y + 2, x + cw - 4, y + ch - 24], fill=(90, 90, 90))
        im.thumbnail((cw - 16, ch - 40), Image.LANCZOS)
        sheet.paste(im, (x + (cw - im.width) // 2, y + 4 + (ch - 28 - im.height) // 2), im)
    except Exception as e:
        d.text((x + 6, y + 40), f"ERR {e}"[:40], fill=(255, 0, 0), font=font)
    d.text((x + 6, y + ch - 22), it.split("/")[-1], fill=(255, 255, 0), font=font)
out = pathlib.Path(r"E:\real_croatia_overhaul\build\contact_logos.png")
sheet.save(out)
print(out, sheet.size)
