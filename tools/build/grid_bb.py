import pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools")); sys.path.insert(0, str(ROOT/"tools"/"vise_stream"))
import dgtex_preview
from PIL import Image, ImageDraw
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
OUT = ROOT/"build"/"preview_billboards"
for n in ("adidas_miami_bb","starbucks_miami_bb","american_airlines_bb1"):
    im=dgtex_preview.decode_dgtex(RFO/(n+".dgtex")).convert("RGB").resize((1024,512), Image.LANCZOS)
    d=ImageDraw.Draw(im)
    for y in range(0,512,25):
        d.line([(0,y),(1024,y)],fill=(255,0,255),width=1); d.text((4,y+2),str(y*2),fill=(255,255,0))
    im.save(OUT/f"grid_{n}.png")
print("ok")
