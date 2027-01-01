"""Decode mapped RFO source textures and build side-by-side contact sheets (RFO | ours)."""
import json
import pathlib
import sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
import dgtex_preview as P  # noqa: E402

RFO_ROOT = ROOT / "test_state" / "baseline_textures"
PNG_DIR = ROOT / "build" / "brand_pngs"
OUT = ROOT / "build" / "audit"
RFO_DIR = OUT / "rfo"
OUR_DIR = OUT / "our"

res = json.loads((ROOT / "build" / "brands_result.json").read_text(encoding="utf-8"))


def decode_all():
    RFO_DIR.mkdir(parents=True, exist_ok=True)
    OUR_DIR.mkdir(parents=True, exist_ok=True)
    for name, r in res.items():
        src = RFO_ROOT / r["rfo"]
        dst = RFO_DIR / (name + ".png")
        if not dst.exists():
            try:
                im = P.decode_dgtex(src)
                im.save(dst)
            except Exception as e:  # noqa: BLE001
                print("decode fail", name, e)
        our = PNG_DIR / (name + ".png")
        if our.exists():
            im = Image.open(our).convert("RGB")
            im.save(OUR_DIR / (name + ".png"))


def sheet(names, out, cols=2, cell_w=640, cell_h=360):
    """Each entry: pair (RFO top, ours bottom) side by side; cols pairs per row."""
    rows = (len(names) + cols - 1) // cols
    W, H = cols * (2 * cell_w + 24), rows * (cell_h + 44)
    canvas = Image.new("RGB", (W, H), (30, 30, 34))
    d = ImageDraw.Draw(canvas)
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        x0 = c * (2 * cell_w + 24) + 8
        y0 = r * (cell_h + 44) + 4
        d.text((x0, y0), f"{name}  (RFO src | OURS)", fill=(255, 255, 120))
        for j, folder in enumerate((RFO_DIR, OUR_DIR)):
            p = folder / (name + ".png")
            if not p.exists():
                continue
            im = Image.open(p).convert("RGB")
            im.thumbnail((cell_w, cell_h), Image.LANCZOS)
            ox = x0 + j * (cell_w + 4) + (cell_w - im.width) // 2
            oy = y0 + 20
            canvas.paste(im, (ox, oy))
            d.rectangle([x0 + j * (cell_w + 4), oy, x0 + j * (cell_w + 4) + cell_w - 1, oy + cell_h - 1],
                        outline=(80, 80, 90))
    canvas.save(out, optimize=True)
    print("sheet", out, canvas.size)


if __name__ == "__main__":
    decode_all()
    names = list(res.keys())
    gas = [n for n in names if res[n]["rfo"].startswith("real-miami/gas-stations")]
    print("gas", len(gas), gas)
    sheet(gas[:10], OUT / "gas_1.png")
    sheet(gas[10:20], OUT / "gas_2.png")
    rest = [n for n in names if n not in gas]
    # banks
    banks = [n for n in rest if any(x in res[n]["rfo"] for x in ("atm", "bank", "billboard", "lobby", "round_sign", "square_sign")) and "tmobile" not in res[n]["rfo"]]
    print("banks", len(banks), banks)
    sheet(banks[:12], OUT / "banks_1.png")
    sheet(banks[12:], OUT / "banks_2.png")
    stores = [n for n in rest if n in ("konzum_sign_1", "konzum_sign_2", "lidl_sign_1", "lidl_sign_2", "plodine_sign", "kaufland_sign", "spar_sign", "tommy_sign", "dm_sign", "nama_sign", "emmezeta_sign", "lesnina_sign", "studenac_round")]
    sheet(stores, OUT / "stores_1.png")
    other = [n for n in rest if n not in banks and n not in stores]
    print("other", len(other), other)
    for k in range(0, len(other), 12):
        sheet(other[k:k + 12], OUT / f"other_{k // 12 + 1}.png")
