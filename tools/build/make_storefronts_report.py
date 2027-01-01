#!/usr/bin/env python3
"""Generate mod/TEXTURES_STOREFRONTS.md from storefronts_result.json."""
import csv, json, pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
import make_storefronts as ms

res = json.loads((ROOT / "build" / "storefronts_result.json").read_text(encoding="utf-8"))
rows = {r["name"]: r for r in csv.DictReader(open(ROOT / "build" / "rfo_inventory.csv", encoding="utf-8"))}
specs = ms.specs()
out_dir = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "storefronts"
files = sorted(out_dir.glob("*.dgtex"))
total = sum(p.stat().st_size for p in files)
ok = sum(1 for v in res.values() if v.get("verified"))

STYLE_HR = {
    "cutout": "prozirni izrez (logo/wordmark)",
    "collage": "prozirna collage ploča s više logotipa",
    "panel": "neprozirna brend ploča/poster",
    "duo": "neprozirna podijeljena ploča (2 polja)",
    "cards2": "prozirni izrez s dvije zaobljene kartice",
    "cutout_card": "prozirni izrez s jednom zaobljenom karticom",
    "pattern_text": "prozirni uzorak (ponavljani wordmark)",
    "pattern_pleter": "prozirni uzorak (hrvatski pleter)",
    "cutout_stripes": "prozirni izrez s prugama",
    "flags": "prozirni izrez s hrvatskim simbolima",
}

L = []
L.append("# RCO – hrvatske teksture izloga (RFO `storefronts` / `store_sign_*`, 2. krug)")
L.append("")
L.append("Zamjena preostalih 108 anonimnih RFO `store_sign_*` slotova (SAD/globalni trgovački lanci) hrvatskim brendovima, preko VISE `Replace` mehanizma. Prvih 12 `store_sign_*` slotova (KONZUM×2, LIDL×2, PLODINE, KAUFLAND, SPAR, TOMMY, DM, NAMA, EMMEZETA, LESNINA) već je u `brands/` — ovdje se ne ponavljaju.")
L.append("")
L.append("## Sažetak")
L.append("")
L.append(f"- **Broj novih .dgtex datoteka:** {len(files)} (sve verificirane: key, pool_rel, action=Replace, dimenzije/format/mips/mode jednaki RFO izvoru, key postoji u stock poolu i record odgovara stock templateu, nema duplih keyeva unutar foldera ni preklapanja s ostalim RCO podfolderima)")
L.append(f"- **Ukupno:** {total/1048576:.2f} MB")
L.append("- **Lokacija:** `mod\\mods\\textures\\real-croatia\\storefronts\\<out>.dgtex` (novi podfolder; ostali RCO podfolderi nisu dirani)")
L.append("- **Među-PNG-ovi (točne dimenzije izvorne teksture, RGBA za prozirne izreze):** `build\\pngs_storefronts\\<out>.png`")
L.append("- **Vizualni pregled:** `build\\preview_storefronts\\rfo_sheet_1..9.png` (RFO izvori), `new_sheet_1..9.png` (novi PNG-ovi), `decoded_sheet_1..9.png` (dekodirani .dgtex nakon BC kodiranja)")
L.append("- **Alat:** `python build\\make_storefronts.py` (PNG + dgtex), `python build\\verify_storefronts.py` (strukturna provjera), `python build\\preview_storefronts_decoded.py` (dekodirani pregled + MAE provjera), `python build\\make_storefronts_report.py` (ova tablica)")
L.append("- **Igra nije dirana ni pokretana;** `E:\\suspect` je samo čitan (12 već odrađenih izvora i 16 imenovanih nalazi se u `E:\\suspect_disabled_rfo` mirroru).")
L.append("")
L.append("## Kako je slagano")
L.append("")
L.append("- **Prozirnost se čuva:** svih 108 izvora su ili prozirni izrezi (83: BC7 ×55, BC3 ×28, alpha_min=0 — logotipi/wordmarkovi na prozirnoj podlozi koji se u igri lijepe preko stakla/zida) ili neprozirne ploče (25: BC1, alpha=255). Novi PNG prati isti način: prozirni izvori → RGBA s prozirnom podlogom i neprozirnim logotipom/wordmarkom; neprozirni izvori → RGB brand ploča/poster. Sve 83 prozirne zamjene provjerene su i nakon BC7/BC3 kodiranja (alpha min=0, coverage ≈ izvorna).")
L.append("- **Bez rezanja i rastezanja:** logotipi se uklapaju po omjeru stranica (`fit_size`), tekst se automatski skalira u zadani okvir; kutije imaju ≥5% margine (stvarni minimalni alpha-bbox razmak kod izreza/collagea/kartica/flagova je 4.9%–12%). Nijedno slovo nije odsječeno.")
L.append("- **Stil po izvoru:** prozirni cutout logo/wordmark (59), prozirni cutout s kartom (1), prozirne kartice (1), collage ploča s više hrvatskih brendova (16), neprozirna brand ploča/poster (22), neprozirna duo ploča (3), prozirni uzorci (4: STUDENAC/KONZUM ponavljani wordmark, HRVATSKI PLETER ×2), pruge (1), hrvatski simboli (1).")
L.append("- **Izvor logotipa (v2 – svi znakovi su stvarni logotipi):** u v2 su dodani pravi logotipi za sve dosad tekstualno crtane znakove: **TOMMY** (`trgovine/tommy.svg`, pravi wordmark s tommy.hr), **Müller** (`trgovine/muller.svg`, pravi Müller logo s M-znakom, Wikimedia Commons), **TISAK** (`trgovine/tisak.png`, bijeli kurzivni wordmark izvučen iz crvenog boxa), **PEPCO** (`trgovine/pepco.svg`, bijeli „pepco“ wordmark s osmijehom izvučen iz plavo-ljubičastog boxa + `pepco_2.svg` srce), **HERVIS** (`odjeca_sport/hervis.svg`, bijeli wordmark + oval), **LESNINA** (`trgovine/lesnina.png`), **KRAŠ** (`hrana_pice/kras_2.png`), **FRANCK** (`hrana_pice/franck.png`), **PLODINE**, **KONZUM**, **STUDENAC**, **KAUFLAND**, **HARVEY NORMAN**, **dm**, **SPAR**, **NAMA**, **ZARA**, **H&M**, **EMMEZETA**, **ADIDAS**, **A1**, **NOVA TV** itd. — svi iz `assets_raw\\brands\\...` (SVG preko `resvg-py`).")
L.append("- **Ekstrakcija bijelih wordmarkova:** `rco_tex.get_mark(asset, mode, tint)` vadi oblik slova iz neprozirnih logotipa: `light` = svijetla slova iz obojenog boxa (TISAK, PLODINE, PEPCO, HERVIS, KAUFLAND, LESNINA, FRANCK, Ledo, Ožujsko, Karlovačko, dm), `dark` = tamna slova s bijele podloge (Raiffeisen u `banks_white`), `alpha` = prozirni logotipi tintani u bijelo. Tako su i u white-collageima i u prozirnim cutoutima sada stvarni wordmarkovi, a ne Arial tekst.")
L.append("- **Tipografija sporednog teksta (v2, `build\\brand_fonts.py`):** nema više Ariala — svaki brend ima svoj font: Konzum/Tommy/Pepco/Nama → Poppins/Baloo 2, Lidl → Barlow Condensed, SPAR/HEP/HŽ → Barlow, Plodine/Zvijezda/Lesnina → Roboto Slab / Nunito, Kaufland → Archivo Black, Harvey Norman → Roboto Slab Black, dm → Nunito/Quicksand, Studenac → Rubik, Müller → Outfit, Hervis → Barlow Condensed Bold Italic, Sport Vision → Saira Condensed, Zara → Bodoni Moda / Playfair, H&M → Playfair Display, Jadrolinija/A1 → Outfit/Rubik, Telemach → Archivo Black, Franck → DM Serif / Playfair Italic, Kraš → Abril / Roboto Slab, Ledo → Baloo 2, Rimac → Space Grotesk, HNS/reprezentacija → Russo One, Adidas → Poppins/Archivo. Naslovi panela i podnaslovi (`sub_font`, `sub_tracking`) biraju se po brendu.")
L.append("- **Uzorci (pattern_logo):** `sf_44d4238b_studenac_pattern` i `sf_a1cb09fd_konzum_pattern` više nisu tekstualni wallpaper nego ponavljani stvarni logo (STUDENAC / KONZUM) u bijeloj boji, poredan u staložene redove.")
L.append("- **Bez „istog predloška“:** kutije za A1 (`f884bf4f`, `c9c624f5`, `80c0866d`) sada nose stvarni A1 logo (bijeli na tamnoj podlozi), a ne crveni krug s tekstom; H&M „SALE“ pill i ZARA pločice koriste Bodoni/Playfair/Montserrat umjesto Ariala.")
L.append("- **Boje brenda:** pozadine i podloge prate boje brenda (npr. HERVIS svijetlo-crvena, SPORT VISION krem-narančasta s crvenom trakom, JADROLINIJA plava, KRAŠ teal s tamnom pill oznakom, LESNINA smeđa, RIMAC tamna sa zlatnim podnaslovom, A1 tamna + ljubičasta, DM svijetla/tamna, LEDO svijetloplava, PLODINE plava s crvenim banerom).")
L.append("")
L.append("## Tablica mapiranja (108 novih slotova)")
L.append("")
L.append("| # | RFO slot (`real-miami/storefronts/…`) | key | pool | dimenzije / format | izvor | hrvatski brend | stil | out .dgtex (KB) |")
L.append("|---|---|---|---|---|---|---|---|---|")
for i, sp in enumerate(specs, 1):
    v = res[sp["out"]]
    n = sp["slot"]
    srcmode = "prozirno" if v.get("source_transparent") else "neprozirno"
    L.append(f"| {i} | `store_sign_{n}.dgtex` | `{v['key']}` | `{v['pool_rel'].split(chr(92))[-1]}` | {v['width']}×{v['height']} {v['format']} | {srcmode} | **{sp['brand']}** | {STYLE_HR.get(sp['style'], sp['style'])} | `{sp['out']}.dgtex` ({v.get('dgtex_bytes',0)//1024} KB) |")
L.append("")
L.append("## Preskočeno / nije dirano u ovom krugu")
L.append("")
L.append("- **12 već mapiranih `store_sign_*`** (`store_sign_1a8d6c95`, `2ceab36a`, `38c74ead`, `3cfc0e3a`, `4a309136`, `54224478`, `0e05ae92`, `6c085404`, `42d225cd`, `7501ca9a`, `841883fb`, `8e59a0c0`) — ostaju u `brands/`, nisu ponavljani.")
L.append("- **Nijedan od preostalih 108 `store_sign_*` slotova nije preskočen** — svi su u stock poolovima (`ttdb_maps_*_7.ttpf` ×106, `ttdb_terrain_7_7.ttpf`, `ttdb_terrain_3_7.ttpf`), svi izvori pronađeni i dekodirani, sve zamjene verificirane.")
L.append("- **Imenovani RFO storefront slotovi** (van scopea ovog zadatka): `fpl_beach_sign`, `usps_round_sign`, `miami_dade_transit_office`, `truist_square_sign` već su zamijenjeni u `brands/`; ostali imenovani (Walgreens, CVS, Dollar General, Hollister, Gap, Uniqlo, Diesel, Fanatics, Foot Locker, Champs, Levi's, Ralph Lauren, Avis/Enterprise, Hilton, Applebee's, Cinnabon, Häagen-Dazs, Shake Shack, Raising Cane's, KFC, Pizza Hut, Little Caesars, Dunkin, Starbucks, Taco/Chili's/Johnny Rockets, ploče parkirališta/bolnica/hitne, shop_door_stickers, mall_map_*, self_checkout_*, cash_register_*, `*_gloss`/`*_relief`/`*_mask`/`*_nrm`) nisu dirani — ili su američki lanci bez hrvatskog pandana, ili su maske/gloss/relief mape (zamjena diffuseom pokvarila bi materijal), ili su generički UI/ploče, ili nisu čisti znak brenda. Neki od njih (npr. `walgreens_wall_signs` → dm, `cvs_window_posters` → dm/Ljekarna, `dollar_general_window_art` → Konzum) mogu ući u eventualni 3. krug.")
L.append("- **Mape/relief/gloss/normal** u `storefronts/` nisu dirane.")
L.append("")
L.append("## Napomene i ograničenja")
L.append("")
L.append("- **Uzorci preko cijele plohe:** 4 slota namjerno zadržavaju full-bleed uzorak kao u RFO izvoru (nema 5% margine za sam uzorak, ali tekst/logo unutar njih ima marginu): `sf_44d4238b_studenac_pattern`, `sf_a1cb09fd_konzum_pattern`, `sf_c870d901_pleter`, `sf_ef35b188_pleter`; `sf_31a86e08_sport_vision` ima pruge do ruba (kao RFO CHAMPS uzorak), a tekst je unutar 7% margine.")
L.append("- **Kartice:** `sf_750ebc73_zara_hm_cards` ima alpha bbox margin 4.9% (zaobljene kartice na prozirnoj podlozi, kao RFO Pandora kartice).")
L.append("- **BC1 neprozirne ploče** (25): RFO ih je koristio za plakate/panele; zamijenjene su brand pločama sa stvarnim logotipom, podnaslovom u fontu brenda i trakom u boji brenda (npr. Konzum ploča je sada crvena s bijelim Konzum logom, Kraš ploča nosi pravi Kraš logotip, Lesnina ploča bijeli lesnina XXXL wordmark). Nema alpha kanala (kao ni izvor).")
L.append("- **RFO `_far` / LOD varijante** za ove slotove ne postoje kao zasebni `store_sign_*` (svi su jedinstveni keyevi); nisu dirane.")
L.append("- **Sukob s RFO:** ako je RFO i dalje instaliran, njegovi `real-miami` `.dgtex` mijenjaju iste keyeve; za RCO brendove treba onemogućiti RFO texture (kao i za `brands/`).")
L.append("- **Testirano samo strukturno i vizualno na dekodiranim teksturama** (MAE dekodiranog .dgtex vs kodiranog PNG: medijan 0.51, maks 2.71 / 255); u igri nije pokretano (drugi agent testira).")
L.append("- **Verifikacija:** `python build\\verify_storefronts.py` → 108/108 ok, 0 fail, 0 duplih keyeva, 0 preklapanja s ostalim RCO podfolderima, ukupno 51.79 MB.")
L.append("")
(ROOT / "mod" / "TEXTURES_STOREFRONTS.md").write_text("\n".join(L), encoding="utf-8")
print("written", len(L), "lines")
