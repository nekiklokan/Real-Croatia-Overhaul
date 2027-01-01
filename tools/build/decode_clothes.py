#!/usr/bin/env python3
"""Decode RFO clothes .dgtex top mips to PNG previews (build/preview_clothes/<cat>/<name>.png)."""
import pathlib
import sys
import time

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools"))
import dgtex_preview as dp  # noqa: E402
from PIL import Image  # noqa: E402

SRC = {
    "jerseys": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\jerseys"),
    "streetwear": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\streetwear"),
    "shoes": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\shoes"),
}
OUT = ROOT / "build" / "preview_clothes"


def main():
    cats = sys.argv[1:] or list(SRC)
    for cat in cats:
        out = OUT / cat
        out.mkdir(parents=True, exist_ok=True)
        files = sorted(SRC[cat].glob("*.dgtex"))
        t0 = time.time()
        ok = err = 0
        for i, p in enumerate(files):
            dst = out / (p.stem + ".png")
            if dst.is_file():
                ok += 1
                continue
            try:
                im = dp.decode_dgtex(p)
                if im.mode != "RGB" and im.getchannel("A").getextrema()[1] == 255:
                    im = im.convert("RGB")
                im.save(dst)
                ok += 1
            except Exception as e:  # noqa: BLE001
                err += 1
                print("ERR", p.name, e)
        print(cat, "decoded", ok, "err", err, f"{time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
