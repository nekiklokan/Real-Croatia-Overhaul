import csv, json, pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
import dgtex, ttpf

OUT = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "brands"
# RFO source files: native (if enabled), the managed disabled store, or the test-state copy.
RFO_ROOTS = [pathlib.Path(r"E:\suspect\native\mods\textures"),
             pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures"),
             ROOT / "test_state" / "baseline_textures"]


def find_rfo(rel):
    for root in RFO_ROOTS:
        p = root / rel
        if p.is_file():
            return p
    raise FileNotFoundError(rel)


res = json.loads((ROOT / "build" / "brands_result.json").read_text(encoding="utf-8"))
files = sorted(OUT.glob("*.dgtex"))
print("dgtex files on disk:", len(files), "result entries:", len(res))
ok = 0
bad = []
total_bytes = 0
for name, r in res.items():
    f = OUT / (name + ".dgtex")
    if not f.is_file():
        bad.append((name, "missing"))
        continue
    d = dgtex.read_dgtex(f)
    info = ttpf.descriptor_fields(d["record"])
    rd = dgtex.read_dgtex(find_rfo(r["rfo"]))
    rinfo = ttpf.descriptor_fields(rd["record"])
    checks = {
        "action": d["action"] == dgtex.REPLACE,
        "key": d["key"] == rd["key"] == int(r["key"], 16),
        "pool": d["pool_rel"] == rd["pool_rel"] == r["pool_rel"],
        "dims": (info["width"], info["height"]) == (rinfo["width"], rinfo["height"]) == (int(r["width"]), int(r["height"])),
        "fmt": ttpf.format_name(info["format"]) == ttpf.format_name(rinfo["format"]) == r["format"],
        "size": f.stat().st_size > 1024 and len(d["data"]) == len(rd["data"]),
        "align": d["align"] == rd["align"],
        "record": d["record"] == rd["record"],
    }
    if all(checks.values()):
        ok += 1
        total_bytes += f.stat().st_size
    else:
        bad.append((name, checks))
print("verified vs RFO:", ok, "bad:", bad[:10])
print("total dgtex size MB:", round(total_bytes / 1024 / 1024, 2))
# stray files
extra = [f.name for f in files if f.stem not in res]
print("extra files:", extra)
# duplicates of key
keys = {}
for f in files:
    d = dgtex.read_dgtex(f)
    keys.setdefault(d["key"], []).append(f.name)
dups = {hex(k): v for k, v in keys.items() if len(v) > 1}
print("duplicate keys:", dups)
# key hit against stock pool
GAME = pathlib.Path(r"C:\GTAVI_DUMP")
pool_cache = {}
in_pool = 0
for name, r in res.items():
    pr = r["pool_rel"]
    if pr not in pool_cache:
        pool_cache[pr] = ttpf.read_pool_directory(GAME / pr.replace("\\", "/"))
    d = dgtex.read_dgtex(OUT / (name + ".dgtex"))
    if d["key"] in pool_cache[pr]["index_of"]:
        in_pool += 1
print("keys present in stock pool:", in_pool, "/", len(res))
from collections import Counter
print(str(Counter(r["brand"] for r in res.values())).encode("ascii", "replace").decode("ascii"))
