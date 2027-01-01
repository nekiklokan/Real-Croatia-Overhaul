import pathlib, sys, json
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"tools"/"vise_stream")); sys.path.insert(0, str(ROOT/"tools"))
import dgtex_preview
from PIL import Image, ImageDraw, ImageFont
RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards")
OUT = ROOT/"build"/"preview_billboards"
rows=json.loads((ROOT/"build"/"billboards_rfo.json").read_text())
font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",18)
# decode all; save full for non-2048x1024 and thumb for all
t0=__import__("time").time()
thumbs={}
for i,r in enumerate(rows):
    f=RFO/(r["name"]+".dgtex")
    im=dgtex_preview.decode_dgtex(f).convert("RGB")
    r["decoded"]=(im.width,im.height)
    if (r["w"],r["h"])!=(2048,1024):
        im.save(OUT/(r["name"]+".png"))
    thumbs[r["name"]]=im
print("decoded",len(rows),"in",round(__import__("time").time()-t0,1),"s")
bad=[r["name"] for r in rows if r.get("decoded")!=(r["w"],r["h"])]
print("decode size mismatch:",bad)
# contact sheets: 52 big ones -> 4x5 grid per sheet, 480x240 cells
big=[r for r in rows if (r["w"],r["h"])==(2048,1024)]
cols,cw,ch=3,640,360
per=15
for pi in range(0,len(big),per):
    chunk=big[pi:pi+per]; rws=(len(chunk)+cols-1)//cols
    sheet=Image.new("RGB",(cols*cw,rws*ch),(30,30,30)); d=ImageDraw.Draw(sheet)
    for k,r in enumerate(chunk):
        x,y=(k%cols)*cw,(k//cols)*ch
        im=thumbs[r["name"]]; im.thumbnail((cw-16,ch-40),Image.LANCZOS)
        sheet.paste(im,(x+(cw-im.width)//2,y+6+(ch-36-im.height)//2))
        d.text((x+8,y+ch-26),r["name"],fill=(255,220,0),font=font)
    o=OUT/f"rfo_big_{pi//per+1}.png"; sheet.save(o); print(o,sheet.size)
# non-big sheet
nb=[r for r in rows if (r["w"],r["h"])!=(2048,1024)]
cols,cw,ch=4,480,340
for pi in range(0,len(nb),24):
    chunk=nb[pi:pi+24]; rws=(len(chunk)+cols-1)//cols
    sheet=Image.new("RGB",(cols*cw,rws*ch),(30,30,30)); d=ImageDraw.Draw(sheet)
    for k,r in enumerate(chunk):
        x,y=(k%cols)*cw,(k//cols)*ch
        im=thumbs[r["name"]].copy(); im.thumbnail((cw-16,ch-40),Image.LANCZOS)
        sheet.paste(im,(x+(cw-im.width)//2,y+6+(ch-36-im.height)//2))
        d.text((x+8,y+ch-26),f"{r['name']} {r['w']}x{r['h']}",fill=(255,220,0),font=font)
    o=OUT/f"rfo_small_{pi//24+1}.png"; sheet.save(o); print(o,sheet.size)
