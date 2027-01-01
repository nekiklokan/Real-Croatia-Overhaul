#!/usr/bin/env python3
"""Inventory RFO real-south-florida / real-apps / real-iphone .dgtex + decode previews.

Writes build/rfo_inspect.json and PNG previews to build/preview_maps_phone/ + contact sheets.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "vise_stream"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402
import dgtex_preview  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

RFO_ROOT = pathlib.Path(r"E:\suspect\native\mods\textures")
RFO_DIS = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures")
RCO = ROOT / "mod" / "mods" / "textures" / "real-croatia"
PREV = ROOT / "build" / "preview_maps_phone"
OUT_JSON = ROOT / "build" / "rfo_inspect.json"

CATS = ["real-south-florida", "real-apps", "real-iphone"]


def rco_existing() -> dict[int, str]:
    keys: dict[int, str] = {}
    if not RCO.is_dir():
        return keys
    for f in sorted(RCO.rglob("*.dgtex")):
        try:
            d = dgtex.read_dgtex(f)
        except Exception as e:  # noqa: BLE001
            print("RCO unreadable", f, e)
            continue
        rel = f.relative_to(RCO).as_posix()
        if d["key"] in keys:
            print("DUP in RCO:", hex(d["key"]), rel, keys[d["key"]])
        keys[d["key"]] = rel
    return keys


def main():
    PREV.mkdir(parents=True, exist_ok=True)
    existing = rco_existing()
    rows = []
    for cat in CATS:
        for root in (RFO_ROOT / cat, RFO_DIS / cat):
            if not root.is_dir():
                continue
            for f in sorted(root.rglob("*.dgtex")):
                d = dgtex.read_dgtex(f)
                info = ttpf.descriptor_fields(d["record"])
                stem = f"{cat}__{f.relative_to(root).with_suffix('').as_posix().replace('/', '__')}"
                prev = PREV / f"{stem}.png"
                row = {
                    "cat": cat,
                    "sub": f.relative_to(root).parent.as_posix(),
                    "name": f.stem,
                    "src": f.relative_to(root.parent).as_posix(),
                    "origin": "native" if root == RFO_ROOT / cat else "disabled_rfo",
                    "key": f"0x{d['key']:016X}",
                    "key_int": d["key"],
                    "pool_rel": d["pool_rel"],
                    "width": info["width"], "height": info["height"],
                    "format": ttpf.format_name(info["format"]),
                    "mips": info["mips"], "mode": info["mode"], "align": d["align"],
                    "bytes": f.stat().st_size,
                    "already_rco": existing.get(d["key"]),
                }
                try:
                    im = dgtex_preview.decode_dgtex(f)
                    im.save(prev)
                    a = im.getchannel("A")
                    h = a.histogram()
                    row["alpha_transparent_pct"] = round(100.0 * h[0] / (im.width * im.height), 1)
                    row["alpha_any_pct"] = round(100.0 * (im.width * im.height - h[255]) / (im.width * im.height), 1)
                except Exception as e:  # noqa: BLE001
                    row["decode_error"] = str(e)
                rows.append(row)
    OUT_JSON.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")

    # contact sheets per (cat, sub)
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        groups.setdefault((r["cat"], r["sub"]), []).append(r)
    for (cat, sub), items in groups.items():
        cols = 8
        cell = 150
        n = len(items)
        rws = (n + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell, rws * (cell + 18)), (40, 40, 40))
        dr = ImageDraw.Draw(sheet)
        for i, it in enumerate(items):
            x, y = (i % cols) * cell, (i // cols) * (cell + 18)
            p = PREV / f"{cat}__{it['sub'].replace('/', '__')}__{it['name']}.png"
            if p.is_file():
                im = Image.open(p).convert("RGBA")
                im.thumbnail((cell - 8, cell - 8))
                bg = Image.new("RGBA", (cell - 8, cell - 8), (90, 90, 90, 255))
                for cy in range(0, cell - 8, 16):
                    for cx in range(0, cell - 8, 16):
                        if ((cx + cy) // 16) % 2:
                            bg.paste((120, 120, 120, 255), (cx, cy, min(cx + 16, cell - 8), min(cy + 16, cell - 8)))
                bg.alpha_composite(im, ((cell - 8 - im.width) // 2, (cell - 8 - im.height) // 2))
                sheet.paste(bg.convert("RGB"), (x + 4, y + 4))
            dr.text((x + 4, y + cell + 2), it["name"][:24], fill=(255, 255, 255))
        out = PREV / f"_sheet_{cat}__{sub.replace('/', '__')}.jpg"
        sheet.save(out, "JPEG", quality=85)
        print("sheet", out.relative_to(ROOT), n, "items")

    # summary
    for cat in CATS:
        cr = [r for r in rows if r["cat"] == cat]
        print(f"== {cat}: {len(cr)} files; already RCO: {sum(1 for r in cr if r['already_rco'])}")
        by = {}
        for r in cr:
            k = (r["sub"], r["width"], r["height"], r["format"], r["pool_rel"], bool(r["already_rco"]))
            by[k] = by.get(k, 0) + 1
        for k, v in sorted(by.items()):
            print("   ", v, k)


if __name__ == "__main__":
    main()
