import pathlib, sys
import numpy as np
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
for n in ("adidas_miami_bb","morgan_and_morgan_bb1","supreme_miami_bb","bofa_miami_bb2","starbucks_miami_bb"):
    im=np.asarray(dgtex_preview.decode_dgtex(RFO/(n+".dgtex")).convert("RGB")).astype(int)
    col=im[:,8,:]; col2=im[:,-8,:]
    # chroma per row along edges + full row chroma
    ch=(im.max(axis=2)-im.min(axis=2)).mean(axis=1)
    # print transitions: rows where chroma>20
    rows=np.where(ch>18)[0]
    print(n, "chroma>18 rows:", rows.min() if len(rows) else None, rows.max() if len(rows) else None, " first 12 edge px:", [tuple(col[i]) for i in range(0,1024,64)])
    # find top band end: first row where ch>18
    if len(rows):
        y0=rows.min(); 
        # scan backwards from y0 for last row that looks metal (chroma<10)
        print("   top band ends ~", y0, "col at y0-1:", tuple(im[y0-1,8]), "bottom band starts ~", rows.max(), tuple(im[min(1023,rows.max()+1),8]))
