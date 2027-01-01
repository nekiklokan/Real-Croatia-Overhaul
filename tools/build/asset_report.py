import pathlib, sys
from PIL import Image
root = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")
for p in sorted(root.rglob("*")):
    if p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".svg"):
        continue
    if p.suffix.lower() == ".svg":
        txt = p.read_text(encoding="utf-8", errors="ignore")
        vb = ""
        i = txt.find("viewBox=")
        if i >= 0:
            vb = txt[i + 8: txt.find('"', i + 9)]
        print(f"{p.relative_to(root).as_posix():<58} SVG viewBox=({vb}) {p.stat().st_size//1024}KB")
        continue
    try:
        im = Image.open(p)
        im.load()
        a = im.convert("RGBA")
        alpha = a.getchannel("A")
        lo, hi = alpha.getextrema()
        # corner pixel color
        corner = a.getpixel((0, 0))
        print(f"{p.relative_to(root).as_posix():<58} {im.format:<4} {im.mode:<5} {im.size[0]}x{im.size[1]} alpha=({lo},{hi}) corner={corner} {p.stat().st_size//1024}KB")
    except Exception as e:
        print(f"{p.relative_to(root).as_posix():<58} ERROR {e}")
