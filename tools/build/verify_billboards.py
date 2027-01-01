import json, pathlib, sys, csv
import numpy as np
ROOT=pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools"/"vise_stream")); sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"build"))
import dgtex, ttpf, dgtex_preview
from PIL import Image
GAME=pathlib.Path(r"C:\GTAVI_DUMP")
RFO=next((p for p in (pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards"),
                      pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami\billboards")) if p.is_dir()),
         pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards"))
OUT=ROOT/"mod"/"mods"/"textures"/"real-croatia"/"billboards"
PNG=ROOT/"build"/"pngs_billboards"
res=json.loads((ROOT/"build"/"billboards_result.json").read_text(encoding="utf-8"))
specs={s["out"]:s for s in __import__("make_billboards").specs()}
pools={}
def pool(rel):
    if rel not in pools:
        p=GAME/rel.replace("\\","/"); pools[rel]=ttpf.read_pool_directory(p) if p.is_file() else None
    return pools[rel]
outs=sorted(OUT.glob("*.dgtex"))
print("outputs:", len(outs))
errs=[]; keys={}; rows=[]
for f in outs:
    name=f.stem
    if name not in res: errs.append(f"{name}: not in result json"); continue
    r=res[name]; sp=specs[name]
    src=RFO/(sp["rfo"]+".dgtex")
    sd=dgtex.read_dgtex(src); si=ttpf.descriptor_fields(sd["record"])
    od=dgtex.read_dgtex(f); oi=ttpf.descriptor_fields(od["record"])
    ok_size=f.stat().st_size>1024
    ok_same=(od["key"]==sd["key"] and od["pool_rel"]==sd["pool_rel"] and od["action"]==dgtex.REPLACE and od["align"]==sd["align"]
             and oi["width"]==si["width"] and oi["height"]==si["height"] and oi["format"]==si["format"] and oi["mips"]==si["mips"] and oi["mode"]==si["mode"])
    pl=pool(sd["pool_rel"]); ok_pool = pl is not None and sd["key"] in pl["index_of"]
    if not(ok_size and ok_same and ok_pool): errs.append(f"{name}: size={ok_size} same={ok_same} inpool={ok_pool}")
    if od["key"] in keys: errs.append(f"{name}: dup key with {keys[od['key']]}")
    keys[od["key"]]=name
    # decode check
    im=dgtex_preview.decode_dgtex(f).convert("RGB")
    png=Image.open(PNG/(name+".png")).convert("RGB")
    if im.size!=png.size: errs.append(f"{name}: decode size {im.size} != png {png.size}")
    a=np.asarray(im).astype(np.float32); b=np.asarray(png).astype(np.float32)
    mae=float(np.abs(a-b).mean())
    if mae>8.0: errs.append(f"{name}: decoded vs png MAE {mae:.2f}")
    rows.append(dict(out=name, rfo=sp["rfo"], key=r["key"], pool=r["pool_rel"], w=r["width"], h=r["height"], fmt=r["format"],
                     out_kb=round(f.stat().st_size/1024), png_kb=round((PNG/(name+".png")).stat().st_size/1024), mae=round(mae,2), advertiser=r["advertiser"], kind=r["kind"]))
# coverage of RFO sources
rfo_keys={}
for f in sorted(RFO.glob("*.dgtex")):
    d=dgtex.read_dgtex(f); rfo_keys[f.stem]=d["key"]
spec_rfo={sp["rfo"] for sp in specs.values()}
missing_rfo=[n for n in rfo_keys if n not in spec_rfo]; missing_key=[n for n,k in rfo_keys.items() if k not in keys]
print("RFO files covered:", len(rfo_keys)-len(missing_rfo), "/", len(rfo_keys), "missing spec:", missing_rfo, "missing key in outputs:", missing_key)
print("uncovered by spec count:", len(spec_rfo-set(rfo_keys)))
# duplicate keys across other real-croatia subfolders
other={}
for sub in ("brands","phone","plates","police","police-cars"):
    d=ROOT/"mod"/"mods"/"textures"/"real-croatia"/sub
    if d.is_dir():
        for f in d.glob("*.dgtex"):
            try:
                k=dgtex.read_dgtex(f)["key"]
                other.setdefault(k,[]).append(f"{sub}/{f.name}")
            except Exception as e: pass
clash=[(keys[k], other[k]) for k in keys if k in other]
print("keys in other subfolders:", len(other), "clashes with billboards:", clash)
# also check no other subfolder already covers a billboards RFO key under a different output? (informational)
print("errors:", len(errs)); [print("  ",e) for e in errs[:30]]
tot=sum(r["out_kb"] for r in rows); print("total dgtex MB:", round(tot/1024,2), "max MAE:", max(r["mae"] for r in rows))
(ROOT/"build"/"billboards_verify.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding="utf-8")
# write verify text
lines=[f"outputs={len(outs)} errors={len(errs)} covered_rfo={len(rfo_keys)-len(missing_rfo)}/{len(rfo_keys)} clashes={len(clash)} total_mb={round(tot/1024,2)} max_mae={max(r['mae'] for r in rows)}"]+errs
(ROOT/"build"/"billboards_verify.txt").write_text("\n".join(lines),encoding="utf-8")
