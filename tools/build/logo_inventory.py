import io, json, pathlib, sys
import numpy as np
from PIL import Image
import resvg_py

B = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")
OUT = pathlib.Path(r"E:\real_croatia_overhaul\build\preview_storefronts\logos")
OUT.mkdir(parents=True, exist_ok=True)

names = """
trgovine/konzum_2.png trgovine/konzum.png trgovine/lidl_hrvatska.png trgovine/kaufland_hrvatska.svg trgovine/plodine.png trgovine/spar_hrvatska.png
trgovine/studenac.svg trgovine/studenac_2.svg trgovine/tisak.png trgovine/dm.png trgovine/nama.png trgovine/emmezeta.svg trgovine/lesnina.png
trgovine/harvey_norman.svg trgovine/hm.png trgovine/hm.svg trgovine/zara.png trgovine/zara.svg trgovine/pepco.svg trgovine/pepco_2.svg
odjeca_sport/hervis.svg odjeca_sport/sport_vision.svg odjeca_sport/nike.png odjeca_sport/adidas.png odjeca_sport/gnk_dinamo.png odjeca_sport/hnk_hajduk.png
odjeca_sport/hrvatska_reprezentacija.png odjeca_sport/hns.png odjeca_sport/hnk_rijeka.svg odjeca_sport/nk_osijek.svg
hrana_pice/dukat.png hrana_pice/franck.png hrana_pice/ledo.png hrana_pice/jana.png hrana_pice/vindija.png hrana_pice/zvijezda.png hrana_pice/kras_2.png
hrana_pice/vegeta_2.png hrana_pice/podravka.svg hrana_pice/jamnica.png hrana_pice/cedevita.png hrana_pice/cockta.svg hrana_pice/ozujsko.svg
hrana_pice/karlovacko.png hrana_pice/badel_1862.svg hrana_pice/gavrilovic_2.png hrana_pice/belje.svg hrana_pice/pik_vrbovec.png hrana_pice/vupik.svg
telekom_energija_posta/telemach_hrvatska.svg telekom_energija_posta/hrvatski_telekom.png telekom_energija_posta/a1_hrvatska.png telekom_energija_posta/croatia_airlines.png
telekom_energija_posta/jadrolinija.svg telekom_energija_posta/zet_zagreb.png telekom_energija_posta/hep.svg telekom_energija_posta/hrvatska_posta.svg
telekom_energija_posta/hac.svg telekom_energija_posta/hrvatske_ceste.png
ostalo/atlantic_grupa.png ostalo/hrt.png ostalo/nova_tv.png ostalo/rtl_hrvatska.svg ostalo/hrvatska_lutrija_2.png ostalo/hrvatske_sume_2.png
ostalo/hrvatske_vode_2.png ostalo/hrvatski_crveni_kriz.svg ostalo/hs_produkt.png ostalo/infobip.png ostalo/koncar.svg ostalo/htz.png
banke/zaba.png banke/pbz.png banke/erstebank.svg banke/otp_banka_2.png banke/raiffeisen.png banke/hpb.png banke/addiko_bank_2.png banke/agram_banka_2.png banke/imex_banka.png banke/fina.svg
gorivo/ina.png gorivo/petrol_hrvatska.png gorivo/lukoil_hrvatska.png gorivo/tifon.jpg gorivo/shell_hrvatska.png
osiguranje/allianz_hrvatska.png osiguranje/euroherc.png osiguranje/generali_hrvatska.svg osiguranje/triglav_osiguranje.png osiguranje/wiener_osiguranje.svg osiguranje/croatia_osiguranje.jpg
auto/rimac_automobili.png auto/volkswagen.png auto/toyota.png auto/audi.png auto/bmw.png auto/kia_3.png auto/hyundai.png auto/skoda.png
flags_symbols/grb_hrvatske.png flags_symbols/hrvatski_pleter_uzorak.png
""".split()
res = []
for rel in names:
    p = B / rel
    try:
        if p.suffix.lower() == ".svg":
            b = resvg_py.svg_to_bytes(svg_path=str(p), width=600)
            im = Image.open(io.BytesIO(b)).convert("RGBA")
        else:
            im = Image.open(p).convert("RGBA")
        a = np.asarray(im)
        al = a[..., 3]
        trans_frac = float((al < 128).mean())
        # corners opaque?
        corners = [int(al[0, 0]), int(al[0, -1]), int(al[-1, 0]), int(al[-1, -1])]
        opaque_bg = min(corners) > 128
        vis = a[al > 128][:, :3]
        mean = [int(v) for v in vis.mean(axis=0)] if len(vis) else [0, 0, 0]
        rec = dict(rel=rel, w=im.width, h=im.height, trans=round(trans_frac, 2), opaque_bg=opaque_bg, mean=mean)
        im.save(OUT / (rel.replace("/", "_").rsplit(".", 1)[0] + ".png"))
    except Exception as e:
        rec = dict(rel=rel, error=str(e))
    res.append(rec)
    print(rec)
json.dump(res, open(OUT / "logo_inv.json", "w"), indent=1)
