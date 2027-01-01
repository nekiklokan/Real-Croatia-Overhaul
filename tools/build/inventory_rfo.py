#!/usr/bin/env python3
"""Inventory RFO .dgtex templates: name, key, pool_rel, dims, format, whether key exists in game pool."""
from __future__ import annotations
import csv, pathlib, sys, json

TOOLS = pathlib.Path(r"E:\real_croatia_overhaul\tools\vise_stream")
sys.path.insert(0, str(TOOLS))
import dgtex, ttpf  # noqa: E402

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
RFO = pathlib.Path(r"E:\suspect\native\mods\textures")

_pool_cache: dict[str, dict | None] = {}


def get_pool(pool_rel: str):
    if pool_rel not in _pool_cache:
        p = GAME / pool_rel.replace("\\", "/")
        try:
            _pool_cache[pool_rel] = ttpf.read_pool_directory(p) if p.is_file() else None
        except Exception:
            _pool_cache[pool_rel] = None
    return _pool_cache[pool_rel]


def inv_dir(root: pathlib.Path):
    rows = []
    for f in sorted(root.rglob("*.dgtex")):
        try:
            d = dgtex.read_dgtex(f)
        except Exception as e:
            rows.append({"file": str(f.relative_to(RFO)), "error": str(e)})
            continue
        info = ttpf.descriptor_fields(d["record"])
        pool = get_pool(d["pool_rel"])
        in_pool = None
        if pool is not None:
            in_pool = d["key"] in pool["index_of"]
            if in_pool:
                pidx = pool["index_of"][d["key"]]
                pinfo = ttpf.descriptor_fields(pool["records"][pidx])
                # dims/format should match the pool's stock record
                pool_dims = f"{pinfo['width']}x{pinfo['height']}/{ttpf.format_name(pinfo['format'])}"
            else:
                pool_dims = "KEY_NOT_IN_POOL"
        else:
            pool_dims = "POOL_MISSING"
        rows.append({
            "file": str(f.relative_to(RFO)).replace("\\", "/"),
            "category": f.parent.name,
            "name": f.stem,
            "key": f"0x{d['key']:016X}",
            "pool_rel": d["pool_rel"],
            "action": d["action"],
            "width": info["width"],
            "height": info["height"],
            "format": ttpf.format_name(info["format"]),
            "mips": info["mips"],
            "mode": info["mode"],
            "size_kb": round(f.stat().st_size / 1024),
            "in_pool": in_pool,
            "pool_dims": pool_dims,
        })
    return rows


def main():
    cats = sys.argv[1:] or ["real-miami", "real-brands", "real-south-florida", "real-apps", "real-iphone"]
    all_rows = []
    for c in cats:
        root = RFO / c
        if root.is_dir():
            all_rows += inv_dir(root)
    out = pathlib.Path(r"E:\real_croatia_overhaul\build\rfo_inventory.csv")
    keys = ["file", "category", "name", "key", "pool_rel", "action", "width", "height", "format", "mips", "mode", "size_kb", "in_pool", "pool_dims"]
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in all_rows:
            w.writerow(r)
    from collections import Counter
    print("rows", len(all_rows))
    print(Counter((r.get("category"), r.get("in_pool")) for r in all_rows))
    print("errors", [r for r in all_rows if "error" in r][:10])
    print("pools:", Counter(r.get("pool_rel") for r in all_rows).most_common(20))


if __name__ == "__main__":
    main()
