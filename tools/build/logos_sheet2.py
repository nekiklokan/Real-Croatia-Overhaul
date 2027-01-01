import sys, pathlib
ROOT=pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"build"))
import rco_tex
from PIL import Image, ImageDraw, ImageFont
cands="ostalo/rtl_hrvatska.svg ostalo/hrt_2.png ostalo/hrt.png ostalo/htz.png ostalo/hrvatski_crveni_kriz.svg auto/porsche.png auto/porsche_2.png auto/volkswagen.svg auto/audi.svg auto/volvo.svg auto/skoda.svg auto/toyota.svg auto/kia_logo.svg auto/hyundai.svg auto/ford.svg auto/peugeot.svg auto/opel.svg auto/citroen.svg hrana_pice/badel_1862.svg hrana_pice/ozujsko.svg odjeca_sport/gnk_dinamo_2.png odjeca_sport/hrvatska_reprezentacija.png odjeca_sport/hoo.png banke/otp_banka_2.png banke/addiko_bank_2.png banke/erstebank.svg banke/raiffeisen.png banke/pbz.png hrana_pice/kras_2.png hrana_pice/gavrilovic_boja_2.png hrana_pice/vegeta_2.png hrana_pice/ledo_2.png hrana_pice/franck.png hrana_pice/zvijezda.png hrana_pice/dukat.png hrana_pice/vindija.png hrana_pice/podravka.svg hrana_pice/jamnica.png hrana_pice/karlovacko.png telekom_energija_posta/telemach_hrvatska.svg telekom_energija_posta/hz_putnicki_prijevoz.svg telekom_energija_posta/jadrolinija.svg telekom_energija_posta/croatia_airlines.png telekom_energija_posta/hac.png telekom_energija_posta/hrvatske_ceste.png telekom_energija_posta/hep.svg telekom_energija_posta/hrvatska_posta.svg telekom_energija_posta/zet_zagreb.png ostalo/koncar.svg ostalo/infobip.svg banke/hpb.png trgovine/kaufland_hrvatska.svg trgovine/plodine.png trgovine/studenac.svg trgovine/spar_hrvatska.png trgovine/tisak.png trgovine/emmezeta.svg trgovine/lesnina.png trgovine/nama.png trgovine/lidl_hrvatska.png trgovine/konzum_2.png gorivo/tifon.jpg gorivo/lukoil_hrvatska.png gorivo/ina.png gorivo/petrol_hrvatska.png osiguranje/croatia_osiguranje.jpg osiguranje/allianz_hrvatska.png flags_symbols/mup_rh.png flags_symbols/policija_rh.png flags_symbols/grb_hrvatske.png flags_symbols/zastava_hrvatske.png flags_symbols/hrvatski_pleter_19.png".split()
font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",14)
cols,cw,ch=6,320,190
rows=(len(cands)+cols-1)//cols
sheet=Image.new("RGB",(cols*cw,rows*ch),(200,200,200)); d=ImageDraw.Draw(sheet)
for i,c in enumerate(cands):
    x,y=(i%cols)*cw,(i//cols)*ch
    d.rectangle([x+2,y+2,x+cw-3,y+ch-3],fill=(250,250,250) if i%2==0 else (40,40,40))
    try:
        lg=rco_tex.load_logo(c)
        im=lg.copy(); im.thumbnail((cw-24,ch-34),Image.LANCZOS)
        sheet.paste(im,(x+8+(cw-24-im.width)//2,y+6+(ch-34-im.height)//2),im)
        d.text((x+6,y+ch-22),f"{c.split('/')[-1]} {lg.width}x{lg.height}",fill=(255,220,0),font=font)
    except Exception as e:
        d.text((x+6,y+40),f"ERR {e}",fill=(255,0,0),font=font)
sheet.save(ROOT/"build"/"preview_billboards"/"logos_sheet2.png"); print(sheet.size,len(cands))
im=Image.open(ROOT/"build"/"preview_billboards"/"logos_sheet2.png")
h3=190*((rows+2)//3)
im.crop((0,0,1920,min(im.height,4*190))).save(ROOT/"build"/"preview_billboards"/"logos_sheet2_a.png")
im.crop((0,4*190,1920,min(im.height,8*190))).save(ROOT/"build"/"preview_billboards"/"logos_sheet2_b.png")
im.crop((0,8*190,1920,im.height)).save(ROOT/"build"/"preview_billboards"/"logos_sheet2_c.png")
