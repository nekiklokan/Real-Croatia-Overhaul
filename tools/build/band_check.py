import pathlib, sys, json
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
from PIL import Image
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
rows=json.loads((ROOT/"build"/"billboards_rfo.json").read_text())
def band(name):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(name+".dgtex")).convert("RGB")).astype(int)
    H,W,_=im.shape
    # row "non-gray" score: mean abs diff of row from its own median gray? use chroma + variance
    chroma=(im.max(axis=2)-im.min(axis=2)).mean(axis=1)
    rowstd=im.std(axis=1).mean(axis=1)
    score=chroma+rowstd
    thr=max(12.0, np.percentile(score,90)*0.45)
    m=score>thr
    ys=np.where(m)[0]
    return int(ys.min()), int(ys.max()), H, W
for r in rows:
    if r["name"] in ("adidas_miami_bb","american_airlines_bb1","bofa_miami_bb2","morgan_and_morgan_bb1","nike_miami_billboard","supreme_miami_bb","td_bank_ai_bb","miami_police_recruit_bb","starbucks_miami_bb","hard_rock_guitar_bb"):
        print(r["name"], band(r["name"]))
for r in rows:
    if r["name"].endswith("_far_1") and r["w"]==256:
        print(r["name"], band(r["name"]))
        break
print(band("adidas_miami_bb_far_1")); print(band("sprite_miami_bb_far_1")); print(band("sprite_miami_bb_far_2"))
