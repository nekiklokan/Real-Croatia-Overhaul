import sys, pathlib
ROOT=pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"build"))
import rco_tex
from PIL import Image, ImageDraw, ImageFont
cands = """trgovine/konzum_2.png trgovine/konzum.png trgovine/lidl_hrvatska.png trgovine/kaufland_hrvatska.svg trgovine/plodine.png trgovine/studenac.svg trgovine/spar_hrvatska.png trgovine/tisak.png trgovine/dm.png trgovine/emmezeta.svg trgovine/lesnina.png trgovine/nama.png trgovine/harvey_norman.svg trgovine/pepco.svg trgovine/hm.png trgovine/zara.png
gorivo/ina.png gorivo/petrol_hrvatska.png gorivo/lukoil_hrvatska.png gorivo/tifon.jpg gorivo/shell_hrvatska.png
banke/zaba.png banke/pbz.png banke/erstebank.svg banke/otp_banka_2.png banke/raiffeisen.png banke/hpb.png banke/addiko_bank_2.png banke/imex_banka.png banke/agram_banka_2.png
telekom_energija_posta/hrvatski_telekom.png telekom_energija_posta/a1_hrvatska.png telekom_energija_posta/telemach_hrvatska.svg telekom_energija_posta/hep.svg telekom_energija_posta/hrvatska_posta.svg telekom_energija_posta/croatia_airlines.png telekom_energija_posta/jadrolinija.svg telekom_energija_posta/hz_putnicki_prijevoz.svg telekom_energija_posta/zet_zagreb.png telekom_energija_posta/hac.png telekom_energija_posta/hrvatske_ceste.png
hrana_pice/jamnica.png hrana_pice/ozujsko.svg hrana_pice/karlovacko.png hrana_pice/cockta.svg hrana_pice/cedevita.png hrana_pice/kras_2.png hrana_pice/podravka.svg hrana_pice/vegeta_2.png hrana_pice/vindija.png hrana_pice/dukat.png hrana_pice/ledo.png hrana_pice/ledo_2.png hrana_pice/ledo_3.png hrana_pice/zvijezda.png hrana_pice/franck.png hrana_pice/badel_1862.svg hrana_pice/jana.png hrana_pice/gavrilovic_boja_2.png hrana_pice/belje.svg hrana_pice/vupik.svg hrana_pice/pik_vrbovec.png
auto/rimac_automobili.png auto/porsche.png auto/volkswagen.svg auto/skoda.svg auto/toyota.svg auto/kia_logo.svg auto/renault.svg auto/peugeot.svg auto/citroen.svg auto/opel.svg auto/hyundai.svg auto/dacia.svg auto/ford.svg auto/fiat.svg auto/bmw.svg auto/audi.svg auto/mercedes_benz.png auto/volvo.svg
ostalo/htz.png ostalo/hgss_2.png ostalo/hrt.png ostalo/nova_tv.png ostalo/rtl_hrvatska.svg ostalo/hrvatske_vode_2.png ostalo/hrvatske_sume_2.png ostalo/hrvatski_crveni_kriz.svg ostalo/hrvatska_lutrija_2.png ostalo/infobip.svg ostalo/koncar.svg ostalo/atlantic_grupa.png ostalo/hs_produkt.png
osiguranje/allianz_hrvatska.png osiguranje/triglav_osiguranje.png osiguranje/euroherc.png osiguranje/generali_hrvatska.svg osiguranje/wiener_osiguranje.svg osiguranje/croatia_osiguranje.jpg
odjeca_sport/hns.png odjeca_sport/gnk_dinamo_2.png odjeca_sport/hnk_hajduk.png odjeca_sport/hnk_rijeka.png odjeca_sport/nk_osijek_2.png odjeca_sport/hrvatska_reprezentacija.png odjeca_sport/hervis.png odjeca_sport/adidas.png odjeca_sport/nike.png odjeca_sport/hoo.png odjeca_sport/sport_vision.svg""".split()
font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",14)
cols,cw,ch=6,320,170
rows=(len(cands)+cols-1)//cols
sheet=Image.new("RGB",(cols*cw,rows*ch),(120,120,120)); d=ImageDraw.Draw(sheet)
for i,c in enumerate(cands):
    x,y=(i%cols)*cw,(i//cols)*ch
    d.rectangle([x+2,y+2,x+cw-3,y+ch-3],fill=(150,150,150))
    try:
        lg=rco_tex.load_logo(c)
        im=lg.copy(); im.thumbnail((cw-24,ch-34),Image.LANCZOS)
        sheet.paste(im,(x+8+(cw-24-im.width)//2,y+6+(ch-34-im.height)//2),im)
        d.text((x+6,y+ch-22),f"{c.split('/')[-1]} {lg.width}x{lg.height}",fill=(255,255,0),font=font)
    except Exception as e:
        d.text((x+6,y+40),f"ERR {e}",fill=(255,0,0),font=font)
out=ROOT/"build"/"preview_billboards"/"logos_sheet.png"; sheet.save(out); print(out,sheet.size,len(cands))
