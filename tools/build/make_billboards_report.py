import json, pathlib, sys
ROOT=pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT/"build"))
from make_billboards import specs
rows={r["out"]:r for r in json.loads((ROOT/"build"/"billboards_verify.json").read_text(encoding="utf-8"))}
specs_l=specs(); spec_by={s["out"]:s for s in specs_l}
def fmt_dim(r):
    return f"{r['w']}×{r['h']} {r['fmt']}"
def clean(t): return t.replace("\n"," ") if t else ""
def content(s):
    k=s["kind"]
    if k=="far":
        m=spec_by[s["far_from"]] if s.get("far_from") else None
        base=s["advertiser"] or m["advertiser"].split(" (glavni")[0]
        extra=""
        if s.get("far_brand"):
            extra=f" (1/8 downscale od brands/{s['far_brand']})"
        else:
            extra=f" (1/8 downscale od `{s['far_from']}`)"
        return f"**{base}** — far LOD{extra}"
    parts=[f"**{s['advertiser']}**"]
    if s.get("headline"):
        parts.append(f"„{clean(s['headline'])}“")
        if s.get("sub"): parts.append(clean(s["sub"]))
    if s.get("bar_text") and k in ("split","photo"):
        parts.append("bar: "+clean(s["bar_text"]))
    if k=="collection": pass
    if k in ("sq_ljekarna","sq_kras",) or k.startswith("sq_") or k.startswith("poster_") or k=="hep_sign" or k=="frame_alma":
        parts.append("(vlastiti layout)")
    if k=="photo": parts.append("[foto]")
    return " · ".join(parts)
def table(items):
    out=["| RFO izvor (`real-miami/billboards/…`) | key | pool | dimenzije / format | Oglašivač — sadržaj | out `.dgtex` (KB) |","|---|---|---|---|---|---|"]
    for s in items:
        r=rows[s["out"]]
        out.append(f"| `{s['rfo']}.dgtex` | `{r['key']}` | `{r['pool']}` | {fmt_dim(r)} | {content(s)} | `{s['out']}.dgtex` ({r['out_kb']} KB) |")
    return "\n".join(out)
# groups
g_main=[s for s in specs_l if s["kind"] in ("split","photo","collection") and rows[s["out"]]["w"]==2048 and rows[s["out"]]["h"]==1024]
g_far=[s for s in specs_l if s["kind"]=="far"]
g_sq=[s for s in specs_l if rows[s["out"]]["w"] in (512,1024) and rows[s["out"]]["h"]==512 and s["kind"] not in ("split","photo","collection")]
g_sq=[s for s in g_sq if rows[s["out"]]["w"]==512] + [s for s in specs_l if rows[s["out"]]["w"]==1024 and rows[s["out"]]["h"]==1024]
g_road=[s for s in specs_l if rows[s["out"]]["w"]==1024 and rows[s["out"]]["h"]==512]
g_post=[s for s in specs_l if rows[s["out"]]["w"]==2048 and rows[s["out"]]["h"]==2048]
g_misc=[s for s in specs_l if s["kind"]!="far" and (rows[s["out"]]["w"],rows[s["out"]]["h"]) in ((1024,2048),(512,256))]
tot=sum(r["out_kb"] for r in rows.values())/1024
main_mae=max(rows[s["out"]]["mae"] for s in g_main)
far_mae=max(rows[s["out"]]["mae"] for s in g_far)
assert len(g_main)+len(g_far)+len(g_sq)+len(g_road)+len(g_post)+len(g_misc)==112,(len(g_main),len(g_far),len(g_sq),len(g_road),len(g_post),len(g_misc))
advs=sorted({s["advertiser"].split(" (")[0].split(" – ")[0] for s in specs_l if s["kind"]!="far"})
md=f"""# RCO – hrvatski billboardi (.dgtex)

Zamjena RFO (Real Florida Overhaul) reklamnih billboarda i pripadajućih oglasa hrvatskim oglasima, preko VISE `vise-textures` mehanizma (`Replace` po keyu).
Igra nije dirana (`E:\\suspect` i `C:\\GTAVI_DUMP` samo čitani), igra nije pokretana. Sve je zapisano samo u `E:\\real_croatia_overhaul`.

## Sažetak

- **Broj .dgtex datoteka:** 112 (sve verificirane: key, pool_rel, align, action=Replace, dimenzije, format, mips i mode jednaki RFO izvoru; key postoji u stock poolu; nema duplih keyeva)
- **Ukupno:** {tot:.2f} MB
- **Lokacija:** `mod\\mods\\textures\\real-croatia\\billboards\\<ime>.dgtex` (u paketu `E:\\real_croatia_overhaul\\mod`)
- **Među-PNG-ovi (točne dimenzije izvorne teksture):** `build\\pngs_billboards\\<ime>.png`
- **Vizualni pregled:** `build\\preview_billboards\\our_big_1.png` … `our_big_4.png` (52 glavna billboarda), `our_custom_1.png` … `our_custom_2.png` (kvadratni oglasi, cestovni, posteri, znakovi), `our_far.png` (40 far LOD-ova); RFO izvori u istom folderu (`rfo_big_*.png`, `rfo_small_*.png`)
- **Alat:** `tools\\vise_stream\\stream_texture.py replace` (pozvan in-process kroz `build\\make_billboards.py`), izvorni RFO predlošci iz `E:\\suspect\\native\\mods\\textures\\real-miami\\billboards` (čitani samo; ako je RFO onemogućen, skripta automatski čita mirror `E:\\suspect_disabled_rfo\\mods\\textures\\real-miami\\billboards`)
- **Mapiranje i ponovna izgradnja:** `python build\\make_billboards.py` (PNG + dgtex; `--png-only` samo slike, `--only <out…>` podskup), `python build\\verify_billboards.py` (provjera), `python build\\preview_billboards.py` (contact sheets)
- **Rezultati:** `build\\billboards_result.json`, `build\\billboards_verify.json`

### Kako je slagano

- **52 glavna billboarda 2048×1024** (36 ih ima far LOD; `ford_bronco_bb_far_2` je drugi glavni billboard, ne LOD). RFO je na većini ovih tekstura čuvao stock metalnu traku na vrhu (185, 205–207 ili 339–342 px; 7 slotova je full-bleed bez trake). Ta traka je kopirana iz RFO izvora piksel-po-piksel (redovi `0..top−1`, dekodirano kroz `tools\\dgtex_preview.py`), a gornji redovi koji pripadaju BC1 graničnom bloku (`floor(top/4)*4 .. top−1`) zamijenjeni su čistim redom trake da se ne prenese obojeni rub RFO oglasa. Oglas je slikan u preostali dio (2048×(1024−top)), pa je dobiveni PNG točno 2048×1024.
- **40 far LOD slotova** (38 × 256×128 + 2 × 512×256): 1/8 downscale istog glavnog PNG-a (LANCZOS), točno kako je RFO gradio svoje far LOD-ove. Tri far LOD-a (`bofa_miami_bb1_far_1`, `tmobile_5g_bb1_far_1`, `tmobile_5g_bb2_far_1`) su downscale glavnih billboarda iz `brands/` (`zaba_billboard.png`, `ht_billboard.png`, `a1_billboard.png`) da LOD odgovara glavnom billboardu koji je već u modu; `sprite_miami_bb_far_1` i `_far_2` su oba downscale `jamnica_bb1`.
- **Fotografski oglasi (5):** HTZ „Hrvatska. Puna života.“ — Plitvička jezera (`gucci_bb`), Zlatni rat (`morgan_and_morgan_bb3`), Dubrovnik (`morgan_and_morgan_es`), Hvar (`liv_miami_road_bb`); Croatia Airlines — Dubrovnik (`american_airlines_bb2`). Fotografije su iz `assets_raw\\photos` (izvorne, bez izmišljanja), s tamnim gradijentom lijevo za čitljivost. HTZ znak (v2) = grb Hrvatske + „HRVATSKA“ u Montserrat ExtraBold + „Croatia Full of Life“ u Lobster skriptu (umjesto Arial Black); naslovi u Playfair Display ExtraBold (turistički oglasi), Croatia Airlines u Lato Bold/Regular.
- **Tipografija (v2, `build\\brand_fonts.py` + `assets_src\\fonts`):** nema više jednog Ariala — svaki brend ima svoj font (Google Fonts, OFL/Apache, svi s č ć š ž đ): INA → Barlow Black (podnaslov Barlow SemiBold), PETROL → Kanit ExtraBold, LUKOIL → Oswald Bold, Cockta → Pacifico (script), Karlovačko → Libre Baskerville Bold/Italic, Ožujsko → Alfa Slab One, Jamnica → Yeseva One, Kraš → Abril Fatface, Badel 1862 → Cinzel Bold, Franck → DM Serif Display, Podravka/Gavrilović/Viro → Bree Serif / Libre Baskerville, Vindija/HNS/reprezentacija → Russo One, Ledo/Cedevita → Baloo 2, ZABA/PBZ/Raiffeisen/hrvatška pošta → Montserrat, OTP → Rubik, Addiko/Konzum/Tommy → Poppins, Erste/Toyota/Jadrolinija → Outfit / Inter, HPB → Playfair Display + Lato, dm/Ledo podnaslovi → Nunito, Lidl/SPAR/HŽPP/HEP → Barlow (Condensed) ExtraBold, Telemach/Dinamo/Kaufland → Archivo Black, Hajduk/Sport Vision → Saira Condensed Black / Barlow Condensed Italic, HT/A1 → Montserrat/Rubik, Rimac/Volkswagen/Hyundai → Space Grotesk / Outfit, Porsche → Oswald Bold, HOO → Righteous, HTZ → Playfair Display + Lobster, Croatia Airlines → Lato. Naslovi su često u caps s trackingom; podnaslovi i donja traka imaju sekundarni font brenda.
- **Raznolikost rasporeda (v2):** `comp_split` sada podržava 4 layouta: `split` (logo u bijeloj kartici lijevo, tekst desno), `split_r` (zrcalno: tekst lijevo, logo kartica desno), `center` (veliki logo gore centrirano — u kartici ili sam na podlozi — naslov i podnaslov centrirani ispod), `band` (puna traka u boji brenda s logom, naslov i podnaslov ispod). 30+ glavnih billboarda prebačeno je na layout koji odgovara brendu: center → PBZ, Volkswagen, Addiko, Cockta, Badel 1862, Konzum, Rimac, INA, SPAR, Cedevita, Hrvatska pošta, HOO, Vindija, Crveni križ, Tommy; band → HNS, Raiffeisen (žuta traka na crnom), Nova TV, Hyundai (bijela traka na plavom), dm, Dinamo, Lidl, Erste; split_r → Croatia Airlines, OTP, Karlovačko, Petrol, Škoda, HPB, Telemach, Zvijezda, Jamnica, Končar. Time više nema istog šablona „bijela kartica lijevo + tekst desno + traka“ na svakom billboardu.
- **Logotipi:** PNG/SVG iz `assets_raw\\brands\\…` (SVG preko `resvg-py`), grb/MUP/policija iz `assets_raw\\flags_symbols`. U v2 su dodani stvarni logotipi za dosad crtane znakove: Tommy (`trgovine/tommy.svg`, tommy.hr), HZJZ (`ostalo/hzjz_logo.png`, hzjz.hr), Viro (`hrana_pice/viro.png`, viro.hr), Tisak (`trgovine/tisak.png` – bijeli kurzivni wordmark izvučen iz crvenog boxa preko `rco_tex.get_mark`), Müller (`trgovine/muller.svg`). Bez vanjskog logotipa ostaju samo: Ljekarna (križ + „LJEKARNA“ u Rubik Boldu — „ljekarna“ je generički naziv, ne brend), Automotodrom Grobnik (znak u Oswald Boldu + kockice), Alma Quattro (okvir u Poppins SemiBold s ljubičastim „QUATTRO“), te HZJZ fallback u kodu.
- **4 RFO slota kojih nema u folderu `billboards`:** `bofa_miami_bb1`, `tmobile_5g_bb1`, `tmobile_5g_bb2`, `usps_road_sign` premješteni su u `E:\\suspect_disabled_rfo\\mods\\textures\\real-miami\\billboards` i već su zamijenjeni u `brands/` (`zaba_billboard`, `ht_billboard`, `a1_billboard`, `hrvatska_posta_road_sign`). Ovdje su obrađeni njihovi far LOD-ovi gdje postoje (`bofa_miami_bb1_far_1`, `tmobile_5g_bb1_far_1`, `tmobile_5g_bb2_far_1`).

## 1. Glavni billboardi 2048×1024 (52)

{table(g_main)}

## 2. Far LOD billboardi (40)

{chr(10).join(["| RFO izvor (`real-miami/billboards/…`) | key | pool | dimenzije / format | Oglašivač / sadržaj | out `.dgtex` (KB) |","|---|---|---|---|---|---|"] + [f"| `{s['rfo']}.dgtex` | `{rows[s['out']]['key']}` | `{rows[s['out']]['pool']}` | {fmt_dim(rows[s['out']])} | {content(s)} | `{s['out']}.dgtex` ({rows[s['out']]['out_kb']} KB) |" for s in g_far])}

## 3. Bus-stop oglasi 512×512 (7) i veliki kvadratni oglasi 1024×1024 (2)

{table(g_sq)}

## 4. Cestovni billboardi i track banner 1024×512 (3)

{table(g_road)}

## 5. Poster-billboardi i znakovi 2048×2048 (6)

{table(g_post)}

## 6. Vertikalni cestovni znak 1024×2048 (1) i okvir 512×256 (1)

{table(g_misc)}

## Preskočeno

- **Nijedan slot iz foldera `real-miami\\billboards` nije preskočen — obrađeno je svih 112/112 .dgtex datoteka** (52 glavna + 40 far LOD + 7 bus-stop 512×512 + 2 kvadratna 1024×1024 + 3 cestovna/track 1024×512 + 6 poster/znak 2048×2048 + 1 vertikalni znak 1024×2048 + 1 okvir 512×256).
- `outfront_media_frame` (512×256) nije klasičan oglas nego okvir medijske kuće; zamijenjen je hrvatskim vanjskim oglašivačem **Alma Quattro** (bijeli okvir s crnim rubom, „ALMA QUATTRO · VANJSKO OGLAŠAVANJE“).
- `hms_rolex_track_banner` je jedini BC7_UNORM_SRGB slot (1024×512); zamijenjen je INA track bannerom i kodiran kao BC7 (688 KB).
- 4 slota iz `rfo_inventory.csv` (`bofa_miami_bb1`, `tmobile_5g_bb1`, `tmobile_5g_bb2`, `usps_road_sign`) nisu u folderu izvora (premješteni u `E:\\suspect_disabled_rfo` mirror) — već su pokriveni u `brands/`, pa ovdje nisu duplicirani; njihovi far LOD-ovi su pokriveni gore.
- U ovoj kategoriji nema `*_mask`, `*_relief`, `*_shine`, `*_gloss` ni normal mapa, pa ništa nije izostavljeno zbog materijala.

## Verifikacija (`build\\verify_billboards.py`)

- 112/112 outputa: `key`, `pool_rel`, `align`, `action=Replace`, širina, visina, format, mips i mode jednaki RFO izvoru.
- 112/112 keyeva postoji u odgovarajućem stock poolu (`C:\\GTAVI_DUMP\\data\\ttdb\\…`).
- Pokrivenost: svih 112 RFO izvornih keyeva (112/112) ima svoj output; nema duplih keyeva među billboardima, ni preklapanja s 482 keya u ostalim podfolderima `real-croatia` (brands, phone, plates, police, police-cars).
- Svi outputi > 1 KB (najmanji su far LOD-ovi 256×128, ~24 KB; najveći posteri 2048×2048, ~2,7 MB).
- Decode provjera: dekodirani output vs. među-PNG: najveća MAE {far_mae:.2f} (256×128 far LOD, BC1), glavni 2048×1024 do {main_mae:.2f} (BC1 kompresija), bez zamjene kanala ili krive orijentacije.
- {len(advs)} različitih oglašivača / kampanja u 72 unikatna oglasa (52 glavna + 20 ostalih), 40 far LOD-ova ih ponavlja.
"""
(ROOT/"mod"/"TEXTURES_BILLBOARDS.md").write_text(md,encoding="utf-8")
print("written", len(md), "chars; groups", len(g_main),len(g_far),len(g_sq),len(g_road),len(g_post),len(g_misc), "main_mae",main_mae,"far_mae",far_mae)

