#!/usr/bin/env python3
"""Independent verification of mod/mods/textures/real-croatia/roads/*.dgtex against RFO sources."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
BUILD = ROOT / "build"
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
sys.path.insert(0, str(BUILD))
sys.path.insert(0, str(ROOT / "tools"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402
import roads_preview as RP  # noqa: E402
from make_roads import specs, source_meta  # noqa: E402

OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "roads"
PNG_DIR = BUILD / "pngs_roads"
GAME = pathlib.Path(r"C:\GTAVI_DUMP")


def main():
    res = json.loads((BUILD / "roads_result.json").read_text(encoding="utf-8"))
    S = specs()
    errors = []
    keys = {}
    pool_cache = {}
    checked = 0
    rt_max = 0.0
    rt_worst = ""
    total_bytes = 0
    per_group = {}
    for sp in S:
        name = sp["out"]
        sm = source_meta(sp["rel"])
        out = OUT_DIR / f"{name}.dgtex"
        png = PNG_DIR / f"{name}.png"
        grp = sp["group"]
        per_group.setdefault(grp, [0, 0])
        if not out.is_file():
            errors.append(f"{name}: missing output")
            continue
        rd = dgtex.read_dgtex(out)
        ri = ttpf.descriptor_fields(rd["record"])
        # structural equality with source
        checks = [
            ("key", f"0x{rd['key']:016X}" == sm["key"], f"0x{rd['key']:016X}", sm["key"]),
            ("pool_rel", rd["pool_rel"] == sm["pool_rel"], rd["pool_rel"], sm["pool_rel"]),
            ("action", rd["action"] == dgtex.REPLACE == sm["action"], rd["action"], sm["action"]),
            ("dims", (ri["width"], ri["height"]) == (sm["w"], sm["h"]), (ri["width"], ri["height"]), (sm["w"], sm["h"])),
            ("format", ri["format"] == sm["fmt_num"], ttpf.format_name(ri["format"]), sm["fmt"]),
            ("mips", ri["mips"] == sm["mips"], ri["mips"], sm["mips"]),
            ("mode", ri["mode"] == sm["mode"], ri["mode"], sm["mode"]),
            ("align", rd["align"] == sm["align"], rd["align"], sm["align"]),
            ("size>1KB", out.stat().st_size > 1024, out.stat().st_size, ">1024"),
        ]
        for label, ok, got, want in checks:
            if not ok:
                errors.append(f"{name}: {label} mismatch got={got} want={want}")
        if rd["key"] in keys:
            errors.append(f"{name}: duplicate key {sm['key']} also used by {keys[rd['key']]}")
        keys[rd["key"]] = name
        # stock pool agreement
        if rd["pool_rel"] not in pool_cache:
            pool_cache[rd["pool_rel"]] = ttpf.read_pool_directory(GAME / rd["pool_rel"].replace("\\", "/"))
        pool = pool_cache[rd["pool_rel"]]
        if rd["key"] not in pool["index_of"]:
            errors.append(f"{name}: key not in stock pool {rd['pool_rel']}")
        else:
            pinfo = ttpf.descriptor_fields(pool["records"][pool["index_of"][rd["key"]]])
            if (pinfo["width"], pinfo["height"], pinfo["format"], pinfo["mips"], pinfo["mode"]) != (ri["width"], ri["height"], ri["format"], ri["mips"], ri["mode"]):
                errors.append(f"{name}: pool record differs from dgtex record")
        # PNG checks
        if not png.is_file():
            errors.append(f"{name}: PNG missing")
        else:
            im = Image.open(png)
            if im.size != (sm["w"], sm["h"]):
                errors.append(f"{name}: PNG size {im.size} != {(sm['w'], sm['h'])}")
        # round-trip decode
        try:
            dec = RP.decode_dgtex_any(out).convert("RGBA")
            ref = Image.open(png).convert("RGBA")
            a = np.asarray(dec).astype(np.float32)
            b = np.asarray(ref).astype(np.float32)
            pa, pb = a[..., :3] * a[..., 3:] / 255.0, b[..., :3] * b[..., 3:] / 255.0
            mae = float(np.abs(pa - pb).mean() + np.abs(a[..., 3] - b[..., 3]).mean() * 0.5)
            if mae > rt_max:
                rt_max, rt_worst = mae, name
            if mae > 12.0:
                errors.append(f"{name}: round-trip error too high ({mae:.1f})")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: decode failed {e!r}")
        checked += 1
        total_bytes += out.stat().st_size
        per_group[grp][0] += 1
        per_group[grp][1] += out.stat().st_size

    # no stray .dgtex in the roads folder
    on_disk = {p.stem for p in OUT_DIR.glob("*.dgtex")}
    expected = {sp["out"] for sp in S}
    stray = sorted(on_disk - expected)
    missing = sorted(expected - on_disk)
    if stray:
        errors.append(f"stray dgtex files: {stray}")
    if missing:
        errors.append(f"missing dgtex files: {missing}")

    # cross-folder duplicate key check against other real-croatia texture sets
    other_keys = {}
    rco = ROOT / "mod" / "mods" / "textures" / "real-croatia"
    for sub in sorted(p for p in rco.iterdir() if p.is_dir() and p.name != "roads"):
        for f in sub.rglob("*.dgtex"):
            try:
                d = dgtex.read_dgtex(f)
                other_keys.setdefault(d["key"], []).append(str(f.relative_to(rco)))
            except Exception:
                pass
    cross = [(keys[k], other_keys[k]) for k in keys if k in other_keys]
    for ours, others in cross:
        errors.append(f"cross-folder key collision: {ours} vs {others}")

    not_verified = [sp["out"] for sp in S if not res.get(sp["out"], {}).get("verified")]
    print(f"checked: {checked}/{len(S)}  total_bytes: {total_bytes/1024/1024:.2f} MB  unique keys: {len(keys)}")
    print("per group:", {g: (v[0], round(v[1] / 1024 / 1024, 2)) for g, v in per_group.items()})
    print(f"round-trip worst: {rt_worst} ({rt_max:.2f})")
    print("cross-folder key collisions:", len(cross))
    print("not verified in result json:", not_verified)
    print("errors:", len(errors))
    for e in errors[:40]:
        print("  -", e)
    if errors or not_verified:
        raise SystemExit(1)
    print("ALL OK")


if __name__ == "__main__":
    main()
