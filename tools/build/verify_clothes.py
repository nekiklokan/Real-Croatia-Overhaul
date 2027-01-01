#!/usr/bin/env python3
"""Independent structural verification of the RCO clothes .dgtex outputs against RFO sources."""
import json
import pathlib
import sys

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402

OUT = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "clothes"
SRC = pathlib.Path(r"E:\suspect\native\mods\textures\real-brands")
CATS = ["jerseys", "streetwear", "shoes"]


def desc(path):
    rd = dgtex.read_dgtex(path)
    i = ttpf.descriptor_fields(rd["record"])
    return dict(key=rd["key"], pool=rd["pool_rel"], action=rd["action"], align=rd["align"], record=rd["record"],
                w=i["width"], h=i["height"], fmt=ttpf.format_name(i["format"]), mips=i["mips"], mode=i["mode"],
                pieces=len(rd["pieces"]), data=len(rd["data"]))


res = json.loads((ROOT / "build" / "clothes_result.json").read_text(encoding="utf-8"))
outs = sorted(OUT.glob("*.dgtex"))
print(f"output files: {len(outs)}  results: {len(res)} verified: {sum(1 for v in res.values() if v.get('verified'))}")
problems = []
keys = {}
n_by_cat = {"jerseys": 0, "streetwear": 0, "shoes": 0}
for k, v in res.items():
    if not v.get("verified"):
        problems.append(f"not verified in result: {k}")
        continue
    cat = v["cat"]
    n_by_cat[cat] += 1
    src_p = pathlib.Path(v["rfo"])
    out_p = pathlib.Path(v["dgtex"])
    if not out_p.is_file():
        problems.append(f"missing output {out_p}")
        continue
    s, o = desc(src_p), desc(out_p)
    # spec fields must match exactly; chunk piece splitting may legitimately differ
    spec_fields = ("key", "pool", "action", "align", "record", "w", "h", "fmt", "mips", "mode", "data")
    diff = {kk: (s[kk], o[kk]) for kk in spec_fields if s[kk] != o[kk]}
    if diff:
        problems.append(f"{k}: descriptor mismatch {diff}")
    if o["action"] != dgtex.REPLACE:
        problems.append(f"{k}: action not REPLACE")
    if out_p.stat().st_size <= 1024:
        problems.append(f"{k}: too small")
    if o["key"] in keys:
        problems.append(f"{k}: duplicate key with {keys[o['key']]}")
    keys[o["key"]] = k
    png = pathlib.Path(v["png"])
    if not png.is_file():
        problems.append(f"{k}: preview PNG missing")
    else:
        from PIL import Image
        im = Image.open(png)
        if im.size != (s["w"], s["h"]):
            problems.append(f"{k}: PNG size {im.size} != {(s['w'], s['h'])}")
    # source must be untouched RFO (Replace action)
    if s["action"] != dgtex.REPLACE:
        problems.append(f"{k}: source action unexpected")

# outputs on disk not in results
listed = {pathlib.Path(v.get("dgtex", "")).name for v in res.values() if v.get("dgtex")}
for p in outs:
    if p.name not in listed:
        problems.append(f"stray output file {p.name}")

# key collisions with other RCO texture subfolders
other = {}
for p in (ROOT / "mod" / "mods" / "textures" / "real-croatia").rglob("*.dgtex"):
    if p.parent == OUT:
        continue
    raw = p.read_bytes()
    kk = int.from_bytes(raw[16:24], "little")
    other.setdefault(kk, []).append(str(p.relative_to(ROOT)))
coll = [k for k in keys if k in other]
print("by cat:", n_by_cat)
print("key collisions with other RCO subfolders:", len(coll), coll[:5])
print("problems:", len(problems))
for pr in problems[:40]:
    print("  -", pr)
