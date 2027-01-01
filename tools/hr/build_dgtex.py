#!/usr/bin/env python3
"""Build .dgtex files from generated PNGs + manifests (same logic as stream_texture.py replace).

Usage: python build_dgtex.py [plates|police|police-cars|phone|all] [--force]
Reads tools/hr/manifest_<cat>.json: list of {src, png, out, label}. `src` is relative to
E:\\suspect\\native\\mods\\textures (e.g. real-miami/plates/fl_x.dgtex).
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(TOOLS / "vise_stream"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402

RFO_ROOT = pathlib.Path(r"E:\suspect\native\mods\textures")
# Some RFO sources were disabled/moved out of E:\suspect (e.g. real-south-florida blips/districts);
# fall back to the disabled copy read-only so rebuilds keep working.
RFO_DISABLED_ROOT = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures")
GAME_ROOT = pathlib.Path(r"C:\GTAVI_DUMP")
MOD_ROOT = HERE.parents[1] / "mod" / "mods" / "textures" / "real-croatia"
REPORT = HERE.parents[1] / "build" / "dgtex_report.json"

_pools: dict[str, dict] = {}


def get_pool(pool_rel: str) -> dict:
    if pool_rel not in _pools:
        _pools[pool_rel] = ttpf.read_pool_directory(GAME_ROOT / pool_rel.replace("\\", "/"))
    return _pools[pool_rel]


def build_one(item: dict, force: bool = False) -> dict:
    src = RFO_ROOT / item["src"]
    if not src.is_file():
        alt = RFO_DISABLED_ROOT / item["src"]
        if alt.is_file():
            src = alt
    png = pathlib.Path(item["png"])
    out = MOD_ROOT / item["cat"] / item["out"]
    d = dgtex.read_dgtex(src)
    if not force and out.is_file() and out.stat().st_mtime >= png.stat().st_mtime \
            and out.stat().st_mtime >= src.stat().st_mtime:
        return {"status": "cached", "out": str(out)}
    pool = get_pool(d["pool_rel"])
    record = d["record"]
    key = d["key"]
    if pool["index_of"].get(key) is None:
        raise SystemExit(f"{src}: key 0x{key:016X} not in pool {d['pool_rel']}")
    info = ttpf.descriptor_fields(record)
    tile = ttpf.tile_for_mode(info["mode"])
    w, h, used_mips, used_fmt, raw, layout = ttpf.encode_png(
        png, info["format"], info["mips"], tile, size=(info["width"], info["height"]))
    pieces = ttpf.template_pieces(pool, record, len(raw)) or ttpf.level_pieces(layout)
    if len(pieces) > 32 or sum(pieces) != len(raw):
        raise SystemExit(f"{src}: cannot split into <=32 pieces")
    dgtex.write_dgtex(out, action=dgtex.REPLACE, key=key, record=record, align=tile,
                      pool_rel=d["pool_rel"], data=raw, pieces=pieces)
    back = dgtex.read_dgtex(out)
    assert back["key"] == key and back["pool_rel"] == d["pool_rel"] and back["action"] == dgtex.REPLACE
    assert out.stat().st_size > 1024
    return {"status": "built", "out": str(out), "size": out.stat().st_size,
            "key": f"0x{key:016X}", "pool_rel": d["pool_rel"],
            "dim": f"{info['width']}x{info['height']}", "fmt": ttpf.format_name(info["format"])}


def main():
    cats = sys.argv[1:] or ["all"]
    force = "--force" in cats
    cats = [c for c in cats if not c.startswith("--")] or ["all"]
    if "all" in cats:
        cats = ["plates", "police", "police-cars", "phone"]
    report = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.is_file() else {}
    for cat in cats:
        mf = HERE / f"manifest_{cat}.json"
        if not mf.is_file():
            print(f"{cat}: no manifest ({mf.name}), skipping")
            continue
        items = json.loads(mf.read_text(encoding="utf-8"))
        t0 = time.time()
        rows = []
        for i, item in enumerate(items):
            try:
                res = build_one(item, force=force)
            except Exception as exc:  # noqa: BLE001
                print(f"FAIL {item['src']}: {exc}")
                rows.append({"src": item["src"], "out": item["out"], "status": f"error: {exc}",
                             "label": item.get("label", "")})
                continue
            rows.append({"src": item["src"], "out": item["out"], "label": item.get("label", ""), **res})
        report[cat] = rows
        built = sum(1 for r in rows if r["status"] == "built")
        cached = sum(1 for r in rows if r["status"] == "cached")
        errs = [r for r in rows if r["status"].startswith("error")]
        print(f"{cat}: {len(items)} items, {built} built, {cached} cached, {len(errs)} errors in {time.time() - t0:.1f}s")
        for e in errs:
            print("  ERR", e["src"], e["status"])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
