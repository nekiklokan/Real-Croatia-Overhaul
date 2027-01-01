import pathlib, sys, json
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
rows=json.loads((ROOT/"build"/"billboards_rfo.json").read_text())
def metalrows(name):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(name+".dgtex")).convert("RGB")).astype(int)
    H,W,_=im.shape
    mx=im.max(axis=2); mn=im.min(axis=2); mean=im.mean(axis=2)
    metal=((mx-mn)<18)&(mean>80)&(mean<155)
    frac=metal.mean(axis=1)
    top=0
    while top<H and frac[top]>0.5: top+=1
    bot=0
    while bot<H and frac[H-1-bot]>0.5: bot+=1
    return top,bot,W,H
out={}
for r in rows:
    if (r["w"],r["h"]) in ((2048,1024),(256,128),(512,256)):
        t,b,W,H=metalrows(r["name"]); out[r["name"]]=(t,b)
        print(f"{r['name']:34s} {W}x{H} top={t:4d} bot={b:4d} ad_h={H-t-b:4d}  ({t/H:.2f}, {b/H:.2f})")
(ROOT/"build"/"billboard_bands.json").write_text(json.dumps(out,indent=1))
