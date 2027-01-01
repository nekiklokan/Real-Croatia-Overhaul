import pathlib, sys, json, csv, time
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
sys.path.insert(0, str(ROOT/"tools"))
import dgtex, ttpf
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
MIR = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami\billboards")
files = sorted(RFO.glob("*.dgtex"))
print("RFO files:", len(files), "mirror:", len(list(MIR.glob('*.dgtex'))) if MIR.exists() else "none")
rows=[]
for f in files:
    d=dgtex.read_dgtex(f)
    info=ttpf.descriptor_fields(d["record"])
    rows.append(dict(name=f.stem,key=f"0x{d['key']:016X}",pool_rel=d["pool_rel"],action=d["action"],align=d["align"],
        w=info["width"],h=info["height"],fmt=ttpf.format_name(info["format"]),mips=info["mips"],mode=info["mode"],kb=round(f.stat().st_size/1024),base=info.get("base")))
(ROOT/"build"/"billboards_rfo.json").write_text(json.dumps(rows,indent=1))
from collections import Counter
print(Counter((r["w"],r["h"],r["fmt"]) for r in rows))
print(Counter(r["pool_rel"] for r in rows))
print(Counter(r["action"] for r in rows))
inv=list(csv.DictReader(open(ROOT/"build"/"rfo_inventory.csv",encoding="utf-8")))
inames={r["name"]:r for r in inv if r["category"]=="billboards"}
print("inventory billboards:", len(inames), "missing from inv:", [r["name"] for r in rows if r["name"] not in inames], "extra in inv:", [n for n in inames if n not in {r["name"] for r in rows}])
mism=[r["name"] for r in rows if r["name"] in inames and (inames[r["name"]]["key"]!=r["key"] or inames[r["name"]]["pool_rel"]!=r["pool_rel"] or int(inames[r["name"]]["width"])!=r["w"] or int(inames[r["name"]]["height"])!=r["h"] or inames[r["name"]]["format"]!=r["fmt"])]
print("mismatch vs inventory:", mism)
