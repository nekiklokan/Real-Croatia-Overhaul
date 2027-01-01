import json, pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
from make_brands import specs

res = json.loads((ROOT / "build" / "brands_result.json").read_text(encoding="utf-8"))
L = specs()
groups = [
    ("Benzinske postaje i convenience (Exxon/Mobil/Gulf/Shell/7-Eleven/Wawa)", {"ina", "petrol", "tifon", "lukoil"}),
    ("Banke i bankomati (BofA/Chase/Citi/TD/Truist/Santander/PNC/Capital One/HSBC)", {"zaba", "pbz", "erste", "otp", "raiffeisen", "hpb", "addiko", "imex", "agram"}),
    ("Trgovine (anonimni store_sign_* slotovi u RFO)", {"konzum", "lidl", "plodine", "kaufland", "spar", "tommy", "dm", "nama", "emmezeta", "lesnina"}),
    ("Hrana i piće (pića, grickalice, začini)", {"cockta", "jamnica", "cedevita", "ozujsko", "karlovacko", "vindija", "badel", "podravka", "vegeta", "zvijezda", "kras"}),
    ("Pošta, struja, telekom", {"hrvatska_posta", "hep", "ht", "a1"}),
    ("Prijevoz, zračna luka, luka", {"croatia_airlines", "hz", "zet", "luka_rijeka"}),
]


def group_of(out):
    for title, prefixes in groups:
        for p in prefixes:
            if out == p or out.startswith(p + "_"):
                return title
    return "Ostalo"


lines = []
lines.append("# RCO – hrvatske brendovske teksture (.dgtex)\n")
lines.append("Zamjena RFO (Real Florida Overhaul) tekstura znakova, bankomata, trgovina, pića i sl. hrvatskim brendovima, preko VISE `vise-textures` mehanizma (`Replace` po keyu).")
lines.append("Sadržaj je provjeren u igri (RCO instaliran, save v630): `vise-textures` je pročitao sve `.dgtex` datoteke, primijenio 32 pool-a i nijedna nije preskočena.\n")
lines.append("## Sažetak\n")
tot = sum(r["dgtex_bytes"] for r in res.values() if r.get("verified"))
lines.append(f"- **Broj .dgtex datoteka:** {sum(1 for r in res.values() if r.get('verified'))} (sve verificirane: key, pool_rel, action=Replace, dimenzije/format/record i veličina podataka jednaki RFO izvoru, key postoji u stock poolu, nema duplih keyeva)")
lines.append(f"- **Ukupno:** {tot/1024/1024:.2f} MB")
lines.append("- **Lokacija:** `mod\\mods\\textures\\real-croatia\\brands\\<ime>.dgtex` (u paketu `E:\\real_croatia_overhaul\\mod`)")
lines.append("- **Među-PNG-ovi (točne dimenzije izvorne teksture):** `build\\brand_pngs\\<ime>.png`")
lines.append("- **Alat:** `build\\make_brands.py` (specifikacija + pokretanje), `build\\brand_layout.py` (layout-aware kompozicija: RFO izvor + recolor + patch preko istih boxova), `tools\\vise_stream\\stream_texture.py replace` (kodiranje), `build\\audit_sheet.py` (audit RFO izvor | naše).")
lines.append("- **Ponovna izgradnja:** `python build\\make_brands.py --force` (sve), ili `--force --only <imena>`; provjera `python build\\verify_brands.py`; report `python build\\make_report.py`.\n")

lines.append("### Kako je slagano (v2 – layout-aware)\n")
lines.append("- **Benzinske postaje, convenience i bankomati (menu/screen)**: polazi se od dekodirane RFO izvorne slike (igrina tekstura s ugrađenim američkim brendom). Boje izvornog brenda prevode se u boje hrvatskog brenda (npr. Exxon crvena → INA plava, Shell žuta → LUKOIL bijela, 7-Eleven zelena → INA plava, Wawa crvena → TIFON žuta) uz očuvanje sjene/prljavštine, a zatim se prebojavaju točno oni pravokutnici u kojima je izvorni brend imao logo/tekst — naš logotip stane u isti pravokutnik s marginom i sačuvanim omjerom stranica. Tako stroj opreme (pumpe), rebra nadstrešnice, zidovi, cjenici i ATM UI ostanu netaknuti, a ništa se ne reže na rubu UV-a.")
lines.append("- **Banke – ATM menu/screen**: čuva se cijeli RFO ATM UI (Welcome to / Please insert your card to begin / VISA-Mastercard-AmEx-S / Cash-Card-Receipt tipke); mijenja se samo zona logotipa banke (gradijent pozadine se interpolira iz susjednih stupaca, preko nje ide logotip hrvatske banke).")
lines.append("- **Ostali brendovi (trgovine, hrana/piće, pošta/HEP/telekom, prijevoz)**: i dalje jednobojna kartica brenda s logotipom (stari compose), bez izmjena u v2.")
lines.append("- Logotipi: PNG/JPEG/SVG iz `assets_raw\\brands\\...` (SVG preko `resvg-py`); bijela inačica logotipa za tamnu/plavu podlogu radi se tintanjem alpha kanala. TIFON koristi `gorivo/tifon.jpg` (600×315, crni oval) — na bijeloj/patch podlozi radi; za tamne podloge (Wawa pump) patch box je bijeli.")
lines.append("- Svi RFO `*_mask`, `*_relief`, `*_shine`, `*_gloss`, `*_nrm` i normal mape preskočeni su namjerno.\n")

lines.append("## Ispravci u v2 (nakon testa u igri)\n")
lines.append("- **7-Eleven benzinska postaja → INA (cijela stanica)**: `seven_eleven_canopy` (key `0xDC7F1364FA6E458C`, ttdb_maps_4_7) i `seven_eleven_wall_logo` (`0x3636D2002DACF3D4`, ttdb_maps_4_7) više nisu TISAK (TISAK je kiosk/trgovina, ne benzinska postaja) — novi `ina_7e_canopy.dgtex` / `ina_7e_wall_logo.dgtex` (stari `tisak_canopy.dgtex` / `tisak_wall_logo.dgtex` uklonjeni).")
lines.append("  - `ina_7e_canopy` (1024×512): RFO nadstrešnica sa zelenim panelima, bijelom trakom i 7-Eleven logom; zeleno → INA plava, narančasto/crvene pruge → svijetloplave, a logo box (668,308)-(840,474) prebojan u INA plavu ploču s bijelim INA logotipom. Ništa se ne reže: box je unutar panela koji je izvorno nosio 7-Eleven ploču.")
lines.append("  - `ina_7e_wall_logo` (1024×512): zeleni kvadrat (334,10)-(840,502) → INA plava ploča s bijelim INA logom; bijeli zid oko njega ostaje.")
lines.append("  - `ina_7e_pump.dgtex` (novo): `seven_eleven_pump` (`0x946563F866A95391`, ttdb_props_1_3, 1024×1024) — RFO pumpa s 7-Eleven pločama na vrhu i dolje lijevo; zeleno → INA plava, ploče prebojane u bijele s INA logom (gore (352,18)-(654,148), dolje (96,840)-(336,988)); stroj pumpe ostaje.")
lines.append("  - `ina_7e_mat.dgtex` (novo, `seven_eleven_mat`, 1024×512): plava podloga + bijeli INA box; `ina_7e_price_sign` (512×512, `seven_eleven_price_sign`): INA logo + \"INA BENZINSKA POSTAJA\" / \"INA FRESH CORNER\"; `ina_7e_price_sign_far_1/2` (256×256): INA logo box + vertikalni \"INA\"; `ina_7e_window.dgtex`, `ina_7e_posters.dgtex`, `ina_7e_posters_2.dgtex` (1024×1024): 4 INA promotivna panela (kava/sendviči, INA CARD, INA PREMIUM, INA.HR) — nijedan 7-Eleven logo/tekst ne ostaje.")
lines.append("- **Wawa benzinska postaja → TIFON (cijela stanica)**: `wawa_pump` (`0xD926877AB388010C`, ttdb_props_0_3) → `tifon_wawa_pump.dgtex` (novo) — pumpa ostaje, crveno → TIFON žuta, plavo → tamno sivo, gornja i donja ploča prebojane u bijele s TIFON logom; `wawa_round` (`0x0ED2E186CA79579D`) → `tifon_wawa_round.dgtex` (zamijenio `studenac_round.dgtex`; Wawa je benzinska/konvenience stanica pa ide TIFON, ne Studenac); `tifon_wawa_round_far_1/2`, `tifon_wawa_round_sign_far_1`, `tifon_wawa_letters`, `tifon_wawa_price_board`, `tifon_wawa_price_sign_logo`, `tifon_wawa_board_far_1` (sve novo) — svi Wawa logo slotovi prebojani.")
lines.append("- **Ostale benzinske postaje (ispravljen raspored, bez rezanja)**: `ina_canopy`, `ina_canopy_far_1` (novo), `ina_tall_sign`, `ina_wall_sign`, `ina_pump`, `ina_hanging_1/2/3` (novo), `petrol_pump`, `petrol_gas_mart`, `petrol_canopy_strip`, `lukoil_canopy`, `lukoil_pump`, `lukoil_pylon`, `lukoil_pylon_far_1` (novo), `tifon_pump`, `tifon_round`, `tifon_price_sign_far`, `tifon_price_sign_far_2` (novo) — svi sada rade patch na RFO izvoru (pumpe zadržavaju kućište, nadstrešnice rebra, cjenici redove cijena, round znak betonski zid).")
lines.append("- **Bankomati (menu/screen)**: `zaba_atm_menu/screen`, `pbz_atm_menu/screen`, `erste_atm_menu/screen`, `otp_atm_menu`, `raiffeisen_atm_menu`, `hpb_atm_menu`, `addiko_atm_menu` — sada čuvaju RFO ATM UI i mijenjaju samo logo banke (prije su bili bijela kartica s logom).")
lines.append("- **Uklonjeno**: `tisak_canopy.dgtex`, `tisak_wall_logo.dgtex`, `studenac_round.dgtex` (i njihovi PNG-ovi).\n")

for title, _ in groups:
    lines.append(f"\n## {title}\n")
    lines.append("| RFO slot (kategorija/datoteka) | key | pool | dimenzije / format | Hrvatski brend | out .dgtex |")
    lines.append("|---|---|---|---|---|---|")
    n = 0
    for sp in L:
        if group_of(sp["out"]) != title:
            continue
        r = res[sp["out"]]
        n += 1
        lines.append(f"| `{r['rfo']}` | `{r['key']}` | `{r['pool_rel']}` | {r['width']}×{r['height']} {r['format']} | **{sp['brand']}** | `{sp['out']}.dgtex` ({r['dgtex_bytes']//1024} KB) |")
    if n == 0:
        lines.append("| – | – | – | – | – | – |")

lines.append(r"""
## Što je preskočeno i zašto

### 1. Namjerno preskočeni tipovi datoteka (u svim kategorijama)
- `*_mask`, `*_relief`, `*_shine`, `*_gloss`, `*_nrm`, `*_n` – maske, relief/gloss/specular i normal mape (npr. `seven_eleven_wall_mask`, `seven_eleven_wall_relief`, `exxon_*_shine`, `exxon_*_relief`). Ubacivanje diffuse logotipa u njih pokvarilo bi materijal; ne sadrže čitljiv logotip pa tako ne ostavljaju 7-Eleven/Wawa vidljivim.
- Većina `*_far_1` / `*_far_2` LOD-ova i sporednih znakova izvan gornje liste (npr. `exxon_poster_*`, `exxon_window_deals`, `exxon_hanging_oil_sign`, `mobil_grandstand`, `mobil_price_sign*`, `shell_ron_window`, `shell_ron_rewards_poster`, `gulf_board_far_*`) – nisu ušli u ovaj krug. Napomena: ako je RFO instaliran, ti slotovi i dalje nose RFO grafiku; RCO ih ne mijenja.

### 2. Benzinske postaje i convenience
- Sada mapirano: sve 7-Eleven stanice (canopy, wall_logo, pump, mat, price_sign ×3, window, posters ×2) i sve Wawa stanice (pump, round ×3, letters, price_board, price_sign_logo, board_far_1) te glavni Exxon/Mobil/Shell/Gulf elementi.
- Preskočeno: `tesla_supercharger_*`, `chevron_tanker_stripe`, `gulf_tanker_stripe`, `exxon_car_wash`, `exxon_aframe_sign`, `exxon_spinner_sign`, `starbucks_round*` (kafić), `taco_bell_cup` (hrana) i sporedni far/LOD/posteri navedeni gore.

### 3. Banke i bankomati
- `cashapp_*`, `credit_card_visa_*`, `bank_inside_<hash>`, `bank_staff_signs`, generički `atm_*` – preskočeno.
- Posteri, flyeri, door stickers, window posteri (`tdbank_*`, `truist_*`, `santander_*`, `citibank_*_int`, `pnc_atm_menu_light`, `hsbc_now_open`, `imex_atm_menu`, `agram_atm_menu`) – nisu ušli u ovaj krug.
- ATM headeri (`*_atm_header`), billboard i lobby wall i dalje su jednobojna kartica s logom (stari compose); ATM menu/screen su sada UI-preserving patch.

### 4. Trgovine i trgovački centri
- 12 anonimnih `store_sign_*` slotova mapirano (KONZUM×2, LIDL×2, PLODINE, KAUFLAND, SPAR, TOMMY, DM, NAMA, EMMEZETA, LESNINA); ostalih ~108 čeka drugi krug.
- Imenovani američki lanci bez hrvatskog pandana (Walgreens, CVS, Dollar General, Hollister, Gap, Uniqlo, Diesel, Fanatics, Foot Locker, Champs, Levi's, Ralph Lauren, Avis/Enterprise, Hilton, Applebee's, Cinnabon, Häagen-Dazs, Shake Shack, Raising Cane's, KFC, Pizza Hut, Little Caesars, Dunkin, Starbucks) – preskočeno.
- `ford_dealer_oval`, `ford_window_cars` – globalni auto brend, ostavljen RFO.
- `plaza_board_logos`, `mall_map_*`, `shop_door_stickers`, `cash_register_*`, `self_checkout_*` – generički/UI sadržaj.

### 5. Hrana i piće
- Mapirano 14 pića/grickalica; preskočeni Pepsi, Dr Pepper, Inca Kola, Red Bull, Monster, Gatorade, Corona, Beck's, Guinness, Peroni, Sapporo, Presidente, Absolut, Bacardi, duhan – nema hrvatskog logotipa u assetima ili nije bilo mjesta.
- Grickalice: većina Goya proizvoda, ostali Campbell's okusi, Lay's/Cheetos/Tostitos varijante, Heinz, Reese's, Snickers – preskočeno.
- `real-brands/food`, `drinks` (143), `snacks` (67) – mapiran manji izbor.
- Napomena: pakiranja (limenke, boce, kutije) su i dalje pune kartice s logom (stari compose), ne patch RFO omota; u 3D-u limenka zato izgleda kao jednobojna ploha s logom. Kandidat za sljedeći krug.

### 6. Pošta, struja, telekom
- Hrvatska pošta (2), HEP (3), HT (1), A1 (1) – mapirano. Preskočeno: `fpl_substation_marco_island`, `fpl_substation_panama_city`, `fpl_substation_homestead`, `fpl_road_sign`, ostali `usps_*`, ostali telekom billboardi, `sunpass*`/`fl_turnpike_*`/`road_digits_95`.

### 7. Prijevoz, zračna luka, luka
- Croatia Airlines (2), HŽ Putnički prijevoz (2), ZET (1), Luka Rijeka (1) – mapirano (kartice s logom; RFO izvori su često crna/obojena podloga pa je boja pozadine drugačija od izvora).
- Preskočeno: `mia_tsa_*`, `mia_dhl_*`, `mia_ups_*`, `mia_private_aviation_sign`, `mia_sunpass_garage_sign`, `mia_airlines_board_1`, `mia_airlines_text_atlas`, `brightline_ticket_*`, `miami_metrorail_*`, `miami_beach_marina`, `miami_parking_sign*`, `sawgrass_mills_sign`, ostali landmarks.

### 8. Izvan opsega ovog zadatka
- `real-miami/gyms`, `nightlife`, `arena`, `real-brands/ammo`, `jerseys`, `shoes`, `streetwear`, `real-apps`, `real-iphone`, `plates`, `police`, `police-cars`, `vehicles`, `pollo-tropical`, `far-signs`, `towns` – drugi dijelovi RCO-a ili američki sadržaj.

### Napomene i ograničenja
- **Logotipi i tipografija (v2):** svi glavni znakovi sada koriste stvarne logotipe. TOMMY je pravi wordmark s tommy.hr (`trgovine/tommy.svg`, zaobljeni geometrijski „tommy“), TIFON je novi transparentni logo s tifon.hr (`gorivo/tifon_logo.png`, 268×65) umjesto starog 286×150 JPEG-a. Dodani su i: Müller (`trgovine/muller.svg`), HZJZ (`ostalo/hzjz_logo.png`), Viro (`hrana_pice/viro.png`), Tisak (`trgovine/tisak.png`), Lidl transparentni (`trgovine/lidl_hrvatska_t.png`).
- **Bez zajedničkog predloška (v2):** znakovi trgovina/pošte/prijevoza više nisu na šablonu „bijeli gradijent + obojena donja traka s logom“. Konzum, Kaufland, SPAR, dm, Nama, Emmezeta, Plodine, Lesnina, HŽPP, ZET, Luka Rijeka, Croatia Airlines (s tankom plavom trakom) su čiste bijele plohe; Lidl je plava fasada s Lidl krugom; Tommy je crvena fasada s bijelim wordmarkom; Hrvatska pošta žuta; HEP bijeli; Cockta plava; Ožujsko/Karlovačko krem; Badel tamna. Sporedni tekst (LUKOIL MART, AUTO PRAONICA, INA FRESH CORNER, INA BENZINSKA POSTAJA, cijene i poster-paneli) ide kroz `build\\brand_fonts.py` po brendu: INA → Barlow Black / Barlow Condensed, PETROL → Kanit, LUKOIL → Oswald Bold, TIFON → Montserrat ExtraBold, ZABA/PBZ → Montserrat, Erste/OTP/Addiko → Outfit/Rubik/Poppins, A1 → Rubik, HT → Montserrat.
- Gulf slotovi nose TIFON (Crodux više ne postoji u Hrvatskoj); TIFON logo je sada transparentni PNG s tifon.hr (268×65), oštriji od starog Facebook JPEG-a.
- LUKOIL HRVATSKA, PETROL, SPAR, LIDL, KAUFLAND, DM, NAMA, EMMEZETA, LESNINA i COCKTA su strane tvrtke koje posluju u Hrvatskoj.
- **Sukob s RFO**: RFO `real-miami` .dgtex mijenjaju iste keyeve. U instalacijskom modelu RCO-a (disable konflikata) RFO datoteke s istim keyem se premještaju u `E:\suspect_disabled_rfo` (backup) prije instalacije; ako se RFO ostavi uključen, RFO može pobijediti ovisno o redoslijedu.
- Provjera: `build\verify_brands.py` + `audit_sheet.py`; u igri (t9_synced_textures): `vise-textures` pročitao 2601 .dgtex, primijenio 32 pool-a, svi naši novi keyevi (ina_7e_canopy, ina_7e_wall_logo, ina_7e_pump, tifon_wawa_pump, tifon_wawa_round, tifon_wawa_price_board, ina_pump, petrol_pump, lukoil_pump, tifon_round, zaba_atm_menu …) prisutni u `replacing` linijama, bez `skipped`/`malformed`/`budget full`.
""")

report = "\n".join(lines)
(ROOT / "mod" / "TEXTURES_BRANDS.md").write_text(report, encoding="utf-8")
print("written, lines:", len(lines))
