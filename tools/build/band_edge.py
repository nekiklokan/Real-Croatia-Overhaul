import pathlib, sys, json
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
for n,t in (("adidas_miami_bb",185),("bofa_miami_bb2",206),("starbucks_miami_bb",206),("td_bank_ai_bb",342),("morgan_and_morgan_bb1",206),("supreme_miami_bb",185)):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(n+".dgtex")).convert("RGB"))
    print(n, [tuple(int(v) for v in im[y,1024]) for y in range(t-4,t+4)])
for n,t in (("adidas_miami_bb_far_1",23),("bofa_miami_bb2_far_1",26)):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(n+".dgtex")).convert("RGB"))
    print(n, [tuple(int(v) for v in im[y,128]) for y in range(t-3,t+3)])
