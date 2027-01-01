import pathlib, sys, json
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
def profile(name):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(name+".dgtex")).convert("RGB")).astype(int)
    H,W,_=im.shape
    mx=im.max(axis=2); mn=im.min(axis=2); mean=im.mean(axis=2)
    metal=((mx-mn)<14)&(mean>85)&(mean<150)
    frac=metal.mean(axis=1)
    # rows classified metal if frac>0.6
    ismet=frac>0.6
    # find longest non-metal contiguous run
    best=(0,0,0); start=None
    for y in range(H+1):
        v=(y<H and not ismet[y])
        if v and start is None: start=y
        if not v and start is not None:
            if y-start>best[0]: best=(y-start,start,y)
            start=None
    return best, H, W
res={}
for name in ("adidas_miami_bb","american_airlines_bb1","bofa_miami_bb2","morgan_and_morgan_bb1","supreme_miami_bb","starbucks_miami_bb","td_bank_ai_bb","nike_miami_billboard","miami_police_recruit_bb","hard_rock_guitar_bb","publix_miami_bb","the_collection_bb1","citi_miami_bb" ):
    try:
        b,H,W=profile(name); res[name]=b
        print(f"{name:28s} ad-run len={b[0]:4d} y={b[1]:4d}..{b[2]:4d}  of {H}  ({b[1]/H:.3f}..{b[2]/H:.3f})")
    except Exception as e: print(name,"ERR",e)
