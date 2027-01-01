#!/usr/bin/env python3
"""Verify map/phone2 .dgtex outputs against RFO sources + all existing RCO files."""
from __future__ import annotations
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(TOOLS)); sys.path.insert(0, str(TOOLS / "vise_stream"))
import dgtex, ttpf, dgtex_preview
from PIL import Image
RFO = pathlib.Path(r"E:\suspect\native\mods\textures")
RFO_DISABLED = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures")
MOD = ROOT / "mod" / "mods" / "textures" / "real-croatia"
rows = []
problems = []
for cat in ["map", "phone2"]:
    mf = json.loads((HERE / f"manifest_{cat}.json").read_text(encoding="utf-8"))
    for item in mf:
        src = RFO / item["src"]
        if not src.is_file() and (RFO_DISABLED / item["src"]).is_file():
            src = RFO_DISABLED / item["src"]
        out = MOD / cat / item["out"]
        if not out.is_file():
            problems.append(f"missing {out}"); continue
        ds, do = dgtex.read_dgtex(src), dgtex.read_dgtex(out)
        inf_s, inf_o = ttpf.descriptor_fields(ds["record"]), ttpf.descriptor_fields(do["record"])
        chk = {
            "key": ds["key"] == do["key"],
            "pool": ds["pool_rel"] == do["pool_rel"],
            "action_replace": do["action"] == dgtex.REPLACE,
            "align": ds["align"] == do["align"],
            "desc": (inf_s["width"], inf_s["height"], inf_s["format"], inf_s["mips"]) == (inf_o["width"], inf_o["height"], inf_o["format"], inf_o["mips"]),
            "size": out.stat().st_size > 1024,
        }
        bad = [k for k, v in chk.items() if not v]
        if bad:
            problems.append(f"{item['out']}: {bad}")
        # decode output and ensure we can read it (same dims)
        try:
            im = dgtex_preview.decode_dgtex(out)
            if im.size != (inf_o["width"], inf_o["height"]):
                problems.append(f"{item['out']}: decode size {im.size}")
            a = im.getchannel("A").histogram()
            visible = 1 - a[0] / (im.width * im.height)
            if visible < 0.01:
                problems.append(f"{item['out']}: decoded image is empty")
        except Exception as e:  # noqa: BLE001
            problems.append(f"{item['out']}: decode error {e}")
        rows.append((cat, item["src"], item["out"], f"0x{do['key']:016X}", ds["pool_rel"], inf_o["width"], inf_o["height"], ttpf.format_name(inf_o["format"]), out.stat().st_size, item.get("label", "")))
# duplicate key check across ALL RCO dgtex
seen = {}
for f in sorted(MOD.rglob("*.dgtex")):
    d = dgtex.read_dgtex(f)
    rel = f.relative_to(MOD).as_posix()
    if d["key"] in seen:
        problems.append(f"DUP KEY 0x{d['key']:016X}: {seen[d['key']]} vs {rel}")
    seen[d["key"]] = rel
print(f"verified {len(rows)} outputs; total RCO dgtex keys: {len(seen)}")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print("  ", p)
else:
    print("OK: no problems")
(ROOT / "build" / "verify_map_phone2.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
