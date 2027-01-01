import json, pathlib, sys
ROOT=pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"build"))
from PIL import Image, ImageDraw, ImageFont
from make_billboards import specs
PNG=ROOT/"build"/"pngs_billboards"; OUT=ROOT/"build"/"preview_billboards"
L={s["out"]:s for s in specs()}
font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",17)
def sheet(items, cols, cw, ch, name, label_fn):
    rows=(len(items)+cols-1)//cols
    sh=Image.new("RGB",(cols*cw,rows*ch),(28,28,28)); d=ImageDraw.Draw(sh)
    for i,it in enumerate(items):
        x,y=(i%cols)*cw,(i//cols)*ch
        p=PNG/(it["out"]+".png")
        if not p.exists(): d.text((x+8,y+8),"MISSING "+it["out"],fill=(255,0,0),font=font); continue
        im=Image.open(p).convert("RGB"); im.thumbnail((cw-16,ch-40),Image.LANCZOS)
        sh.paste(im,(x+(cw-im.width)//2,y+6+(ch-32-im.height)//2))
        d.text((x+8,y+ch-24),label_fn(it),fill=(255,220,0),font=font)
    o=OUT/name; sh.save(o); print(o, sh.size)
allsp=specs()
big=[s for s in allsp if s["kind"] in ("split","photo","collection") and L[s["out"]]["rfo"] not in ("e11even_road_bb","hms_rolex_track_banner","liv_miami_road_bb")]
fars=[s for s in allsp if s["kind"]=="far"]
cust=[s for s in allsp if s["kind"] not in ("far","split","photo","collection") or s["out"] in ("ozujsko_road_bb","ina_track_banner","htz_hvar_road_bb")]
print(len(big),len(fars),len(cust))
# big mains: 3 cols, cell 640x350, 15 per sheet
for pi in range(0,len(big),15):
    sheet(big[pi:pi+15],3,640,350,f"our_big_{pi//15+1}.png",lambda s: f"{s['out']}  [{s['advertiser'][:44]}]")
# custom: 4 cols cell 480x420
for pi in range(0,len(cust),16):
    sheet(cust[pi:pi+16],4,480,430,f"our_custom_{pi//16+1}.png",lambda s: f"{s['out']} ({s['advertiser'][:34]})")
# far: 8 cols cell 240x150
sheet(fars,8,240,150,"our_far.png",lambda s: s["out"])
