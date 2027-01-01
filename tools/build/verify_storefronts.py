#!/usr/bin/env python3
"""Independent structural verification of the RCO storefront .dgtex files against RFO sources."""
import csv, json, pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
sys.path.insert(0, str(ROOT / "tools"))
import dgtex, ttpf, dgtex_preview
from PIL import Image
import numpy as np

RFO_DIRS = [pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\storefronts"),
            pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami\storefronts")]
GAME = pathlib.Path(r"C:\GTAVI_DUMP")
OUT = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "storefronts"
PNG = ROOT / "build" / "pngs_storefronts"
rows = {r["name"]: r for r in csv.DictReader(open(ROOT / "build" / "rfo_inventory.csv", encoding="utf-8"))}
res = json.loads((ROOT / "build" / "storefronts_result.json").read_text(encoding="utf-8"))

pools = {}
def pool(rel):
    if rel not in pools:
        pools[rel] = ttpf.read_pool_directory(GAME / rel.replace("\\", "/"))
    return pools[rel]

seen = {}
all_rco = {}
for p in (ROOT / "mod" / "mods" / "textures" / "real-croatia").rglob("*.dgtex"):
    rd = dgtex.read_dgtex(p)
    all_rco.setdefault(rd["key"], []).append(p)
for k, v in all_rco.items():
    if len(v) > 1:
        print("DUP KEY across RCO:", hex(k), [str(x) for x in v])

ok = 0
fails = []
out_files = sorted(OUT.glob("*.dgtex"))
for out in out_files:
    name = out.stem
    rec = res.get(name)
    if not rec:
        fails.append((name, "no result record")); continue
    slot = rec["slot"]
    r = rows[slot]
    src = next((d / (slot + ".dgtex") for d in RFO_DIRS if (d / (slot + ".dgtex")).is_file()), None)
    rd = dgtex.read_dgtex(out)
    sd = dgtex.read_dgtex(src)
    sf, of = ttpf.descriptor_fields(sd["record"]), ttpf.descriptor_fields(rd["record"])
    prob = []
    if rd["key"] != sd["key"]: prob.append("key")
    if f"0x{rd['key']:016X}" != r["key"]: prob.append("inv-key")
    if rd["pool_rel"] != r["pool_rel"] or rd["pool_rel"] != sd["pool_rel"]: prob.append("pool_rel")
    if rd["action"] != dgtex.REPLACE: prob.append("action")
    if out.stat().st_size <= 1024: prob.append("size<=1KB")
    if (sf["width"], sf["height"], sf["format"]) != (of["width"], of["height"], of["format"]): prob.append("dims/format")
    if (of["width"], of["height"]) != (int(r["width"]), int(r["height"])): prob.append("inv-dims")
    if sf["mips"] != of["mips"] or sf["mode"] != of["mode"]: prob.append("mips/mode")
    po = pool(rd["pool_rel"])
    if rd["key"] not in po["index_of"]: prob.append("not-in-stock-pool")
    else:
        import struct as _st
        prec = bytearray(po["records"][po["index_of"][rd["key"]]])
        _st.pack_into("<I", prec, 8, _st.unpack_from("<I", prec, 8)[0] & ~0x1FFFFF)
        if bytes(prec) != rd["record"]: prob.append("record!=pool(template)")
    png = PNG / (name + ".png")
    if not png.is_file(): prob.append("png missing")
    else:
        pim = Image.open(png)
        if pim.size != (of["width"], of["height"]): prob.append("png dims")
        # alpha mode matches source
        src_im = dgtex_preview.decode_dgtex(src)
        src_tr = src_im.convert("RGBA").getchannel("A").getextrema()[0] < 255
        png_tr = pim.mode == "RGBA" and np.asarray(pim.convert("RGBA"))[..., 3].min() < 255
        if src_tr != png_tr: prob.append(f"alpha mode src={src_tr} png={png_tr}")
        # decoded output alpha matches expected mode
        dim = dgtex_preview.decode_dgtex(out).convert("RGBA")
        if dim.size != src_im.size: prob.append("decoded dims")
        dtr = np.asarray(dim)[..., 3].min() < 255
        if dtr != src_tr: prob.append(f"decoded alpha mode {dtr} != src {src_tr}")
    if prob:
        fails.append((name, prob))
    else:
        ok += 1
print("files:", len(out_files), "ok:", ok, "fails:", len(fails))
for f in fails[:30]: print("FAIL", f)
# duplicates
keys = [dgtex.read_dgtex(p)["key"] for p in out_files]
print("dup keys inside storefronts:", len(keys) - len(set(keys)))
print("keys overlapping other RCO subfolders:", sum(1 for p in out_files if len(all_rco[dgtex.read_dgtex(p)["key"]]) > 1))
# report stats
from collections import Counter
print("source-alpha vs style:", Counter((v.get("source_transparent"), v.get("style")) for v in res.values()))
print("total bytes:", sum(p.stat().st_size for p in out_files), "MB", round(sum(p.stat().st_size for p in out_files) / 1048576, 2))
