import pathlib, sys
from PIL import Image, ImageDraw
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
import make_storefronts as ms
tests = [
    ("trgovine/dm.png", False), ("trgovine/konzum.png", False), ("trgovine/hm.svg", False), ("trgovine/zara.svg", False),
    ("trgovine/spar_hrvatska.png", False), ("trgovine/kaufland_hrvatska.svg", "all"), ("trgovine/nama.png", False),
    ("trgovine/harvey_norman.svg", False), ("trgovine/emmezeta.svg", False), ("trgovine/studenac_2.svg", False),
    ("telekom_energija_posta/hrvatska_posta.svg", False), ("telekom_energija_posta/hep.svg", False), ("ostalo/hrt.png", False),
    ("ostalo/rtl_hrvatska.svg", False), ("telekom_energija_posta/telemach_hrvatska.svg", False), ("telekom_energija_posta/hrvatski_telekom.png", False),
    ("telekom_energija_posta/a1_hrvatska.png", False), ("banke/zaba.png", False), ("banke/pbz.png", False), ("banke/otp_banka_2.png", False),
    ("banke/raiffeisen.png", False), ("banke/hpb.png", False), ("banke/addiko_bank_2.png", False), ("odjeca_sport/nike.png", False),
    ("odjeca_sport/adidas.png", False), ("auto/audi.png", False), ("auto/rimac_automobili.png", False),
    ("telekom_energija_posta/jadrolinija.svg", False), ("telekom_energija_posta/croatia_airlines.png", False),
    ("odjeca_sport/hervis.svg", False), ("odjeca_sport/sport_vision.svg", False), ("trgovine/pepco_2.svg", None),
]
cw, ch, cols = 300, 120, 5
rows = (len(tests) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * ch), (60, 60, 60))
d = ImageDraw.Draw(sheet)
for i, (a, strip) in enumerate(tests):
    im = ms.logo_img(a, strip, "FFFFFF", True) if strip is not None else ms.logo_img(a, None, None, True)
    cov = (ms.np.asarray(im)[..., 3] > 8).mean()
    t = im.copy(); t.thumbnail((cw - 12, ch - 26), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(t, (x + (cw - t.width) // 2, y + 4 + (ch - 26 - t.height) // 2), t)
    d.text((x + 4, y + ch - 18), f"{a.split('/')[-1]} cov={cov:.2f}", fill=(255, 220, 0))
sheet.save(ROOT / "build" / "preview_storefronts" / "white_logo_check.png")
print("saved")
