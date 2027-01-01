import json, pathlib
from PIL import Image
res = json.loads(pathlib.Path(r"E:\real_croatia_overhaul\build\brands_result.json").read_text(encoding="utf-8"))
bad = []
for name, r in res.items():
    p = pathlib.Path(r"E:\real_croatia_overhaul\build\brand_pngs") / (name + ".png")
    im = Image.open(p)
    if im.size != (int(r["width"]), int(r["height"])) or im.mode != "RGB":
        bad.append((name, im.size, im.mode, r["width"], r["height"]))
print("PNG dims mismatches:", bad)
print("png count:", len(list(pathlib.Path(r"E:\real_croatia_overhaul\build\brand_pngs").glob("*.png"))))
