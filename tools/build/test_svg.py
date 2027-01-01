import io, pathlib, sys
from PIL import Image
import resvg_py

root = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")
tests = ["trgovine/studenac.svg", "trgovine/kaufland_hrvatska.svg", "hrana_pice/ozujsko.svg", "hrana_pice/badel_1862.svg", "telekom_energija_posta/hrvatska_posta.svg", "telekom_energija_posta/hep.svg", "hrana_pice/cockta.svg", "banke/erstebank.svg", "telekom_energija_posta/jadrolinija.svg", "hrana_pice/podravka.svg"]
out = pathlib.Path(r"E:\real_croatia_overhaul\build\svgtest")
out.mkdir(exist_ok=True)
for t in tests:
    p = root / t
    try:
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1200)
        im = Image.open(io.BytesIO(b))
        print(t, im.mode, im.size, im.getpixel((0, 0)), len(b))
        im.save(out / (p.stem + ".png"))
    except Exception as e:
        print(t, "ERROR", e)
