# Real Croatia Overhaul

**Leonida speaks Croatian.** RCO is a fan-made VISE pack for GTA VI (build 1.0.2.1). It brings an adapted Croatia into the game: 392 Croatian place names, 1,070 replacement textures in 12 categories and four optional 3D landmarks. One script installs it, and no `.rpf` or `.ttpf` file is touched.

`v0.1` · `GTA VI 1.0.2.1` · `VISE 1.2.6` · `Suspect Native 3.3.0 (tested)` · `Code: MIT` · `Artwork: CC BY-SA 4.0` · `Fan-made · non-commercial · offline`

**[Hrvatski →](README.hr.md)** · **[Website →](docs/index.html)** · **[Download v0.1 →](https://github.com/nekiklokan/Real-Croatia-Overhaul/releases/latest)**

## Contents

- [Quick start](#quick-start)
- [What changes](#what-changes)
- [The map](#the-map)
- [Gallery](#gallery)
- [How to install](#how-to-install)
- [Requirements](#requirements)
- [Known limits](#known-limits)
- [Credits](#credits)
- [License](#license)
- [Disclaimer](#disclaimer)
- [Links](#links)
- [For developers](#for-developers)

## Quick start

1. **Close the game.**
2. Download [`Real-Croatia-Overhaul-v0.1.zip`](https://github.com/nekiklokan/Real-Croatia-Overhaul/releases/latest) and extract it anywhere.
3. Double-click **`Install.cmd`** (default VISE folder: `E:\suspect\native`. Pass another folder as the first argument.) Don't want to run a script? [Manual install](#manual-install) is four copy steps.
4. Choose **Install [I]** (Enter = Install). If Real Florida Overhaul (RFO) is installed, the installer disables its conflicting files and restores them on uninstall.
5. Start the game. Press **F9** in game to place the next optional 3D landmark.

**Uninstall:** run `Install.cmd` again and choose **Uninstall [U]**. It removes only what RCO installed and puts back any disabled RFO files.

## What changes

| Part | Count | What you get |
|---|---:|---|
| **Place names** | 392 entries · 589 label hashes | Counties, cities, neighbourhoods, islands, waters, parks, venues, streets, highways A1–A11, bridges and 216 brand POIs. 391 entries are renamed, in Croatian with diacritics |
| **Textures** | 1,070 `.dgtex` · ~507 MB · 12 categories | Croatian brands, billboards, storefronts, clothes, plates, map, phone and road signs |
| **3D landmarks** *(experimental, optional)* | 4 models + 4 textures | Arena Pula, Zagreb Cathedral, Diocletian's Palace, St. Mark's Church (press **F9**) |
| **Installer** | 1 manifest · 0 archive edits | Copies into the VISE folder, checks `vise_core.dll`, refuses to run while the game is open, handles RFO conflicts, removes exactly what it installed |

Every texture keeps the stock/RFO key, pool, size and format (BC1/BC3/BC7, same mip count), so UV layouts and materials work unchanged. RCO writes nothing into `.rpf`/`.ttpf` archives, saves or other mods.

### Texture categories

Everything sits under `mods\textures\real-croatia\`: 1,070 `.dgtex` files, 506.8 MB.

| Category | Files | Size | What's inside |
|---|---:|---:|---|
| `clothes` | 221 | 179.7 MB | 120 jerseys (Croatia/HNS, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split), 95 streetwear prints (Croata, Arena, Startas, Borovo, Rimac, INA, Ožujsko, Karlovačko, Kraš, Podravka, Konzum, Jadrolinija, ACI Marina…), 6 sneakers |
| `police-cars` | 197 | 67.5 MB | MUP RH / Policija RH vehicle liveries, markings, lightbars and decals |
| `billboards` | 112 | 98.7 MB | 52 main 2048×1024 ads (HNS, Croatia Airlines, HTZ, ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, INA, Konzum, Lidl, SPAR, Plodine, Studenac, dm, Petrol, Cockta, Karlovačko, Badel 1862, Jamnica, Podravka, Rimac Nevera, Toyota, Škoda, Hyundai, Porsche, HOO, Dinamo, Hajduk, MUP RH, HZJZ, HRT, Nova TV, RTL, Hrvatski Crveni križ, Končar…), 40 far LODs and 20 custom posters |
| `storefronts` | 108 | 54.3 MB | 83 transparent logo cut-outs + 25 opaque shop signs, brand boards and collages |
| `brands` | 102 | 40.4 MB | Gas stations (INA, Lukoil, Petrol, Tifon, Shell), banks and ATMs (ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, Agram, Imex), shops, food and drink, post, telecom, energy, transport |
| `map` | 106 | 6.4 MB | 10 map blips/avatars (Split Armory, Split PD badge, Klub Riva, Klub Bačvice, Poljud, KBC Split, Spaladium Arena…) + 96 district name logos (48 names × base/glow) |
| `plates` | 93 | 8.4 MB | HR plates (ZG, ST, RI, OS, ZD, PU, DU, ČK… with EU band and coat of arms) and themed plates |
| `phone` | 64 | 11.0 MB | Phone UI, app icons, ZABA/PBZ/OTP/HNB banking apps, HAK, HRT, DHMZ, profiles, Adriatic wallpapers, iPhone 18 wallpapers |
| `phone2` | 21 | 1.5 MB | Remaining Real Apps VI icons and screens (€ glyph, Konzum/Tisak/dm/INA profiles…) |
| `police` | 26 | 23.9 MB | MUP RH / Policija RH badges, patches, boat, helicopter and vehicle markings |
| `roads` | 16 | 10.1 MB | AUTOCESTA toll logo, road digits, Vinkovci / Karlovac / Opatija / Požega / Osijek / Korčula town signs, Plitvice info sign, Jadranska magistrala, Split Parking (+ LODs) |
| `landmarks` | 4 | 4.9 MB | Textures for the four 3D landmarks |
| **Total** | **1,070** | **506.8 MB** | |

### 3D landmarks (experimental, optional)

| Model | Landmark | LOD0 triangles | Size in game |
|---|---|---:|---|
| `arena_pula` | Arena Pula: amphitheatre, 72 arches × 2 tiers | 18,296 | ~132 × 105 × 30 m |
| `zagreb_katedrala` | Zagreb Cathedral: twin spires, rose window, apse | 4,864 | ~52 × 84 × 113 m |
| `dioklecijanova_palaca` | Diocletian's Palace (Split): walls, four gates, peristyle | 6,564 | ~132 × 112 × 24 m |
| `sv_marko` | St. Mark's Church (Zagreb): tiled roof with coats of arms | 1,147 | ~36 × 43 × 41 m |

Four addon props use procedural geometry, LODs 0–3 and photo-based textures. All four were tested in game on Suspect Native 3.3.0 + VISE 1.2.6: they load, register and spawn. They are still experimental. Collision is effectively absent, spawn has no heading (orientation may be off), models spawn at player height and specular/bump slots are stock. **F9** cycles through the models about 15 m in front of the player. Scripts can emit `real_croatia_landmarks:spawn` with `{ model = "sv_marko" }`. Don't want them? Don't press F9, or delete `mods\stream\real-croatia` and `mods\textures\real-croatia\landmarks` after installing.

## The map

<p align="center"><img src="docs/assets/map.png" width="330" alt="Concept map of Leonida renamed as Croatia: county plates Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska and Dubrovačko-neretvanska, cities from Zagreb to Dubrovnik, islands and highways A1–A11"><br><sub>Concept map: county plates show real Croatian counties (Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska, Dubrovačko-neretvanska). All 16 county slots in the mod carry real counties. See below.</sub></p>

RCO adapts rather than mirrors. Leonida stays a peninsula, and Croatian names are assigned by size, role and position. The 16 county label slots carry **real Croatian counties**: 13 counties and the City of Zagreb. They are Istarska, Primorsko-goranska, Ličko-senjska, Zadarska, Šibensko-kninska, Splitsko-dalmatinska, Dubrovačko-neretvanska, Karlovačka, Sisačko-moslavačka, Zagrebačka, Grad Zagreb, Krapinsko-zagorska, Varaždinska and Osječko-baranjska. The currency is the euro (€), as in Croatia since 2023.

| Leonida (GTA VI) | RCO Croatia | Notes |
|---|---|---|
| **Vice City** | **Split** | Grad, Varoš, Gripe, Kopilica, Spinut, Bačvice, Kman, Kocunar, Plokite, Brda, Šine, Žnjan, Zenta, Marjan, Riva, Luka Split, Zračna luka Split… |
| **Ambrosia** | **Zagreb** | Inland capital: Gornji/Donji grad, Maksimir, Medvednica, Ilica, Avenija Dubrovnik… |
| **Belville** | **Velika Gorica** | South-east of Zagreb, as in Croatia |
| **Port Gellhorn** | **Rijeka** | Korzo, luka, Kvarnerski zaljev, Rječina… |
| **Millport** | **Osijek** | Slavonia / Podravina, Osječko-baranjska županija |
| Other towns | Zadar, Pula, Dubrovnik, Šibenik, Varaždin, Karlovac, Sisak, Slavonski Brod, Bjelovar, Požega, Vukovar, Čakovec, Koprivnica, Krapina, Gospić, Knin, Sinj, Makarska, Trogir, Metković, Ploče, Opatija, Vinkovci, Rovinj, Samobor… | 15 town entries / 43 hashes |
| Islands | Krk, Cres, Lošinj, Rab, Pag, Brač, Hvar, Korčula, Mljet, Vis, Lastovo, Dugi Otok, Ugljan, Pašman, Šolta, Kornati, Pelješac, Brijuni, Elafiti… | 11 + 13 entries |
| Waters & parks | Jadransko more, Brački kanal, Pelješki kanal, Vransko jezero, Plitvička jezera, Krka, Lonjsko polje, Kopački rit, Velebit, Biokovo, Paklenica, Risnjak, Učka, Dinara, Cetina, Zrmanja, Turopolje… | 9 + 20 entries |
| Highways & streets | **A1–A11** (I-97 → A7, I-297 → A2, I-404 → A6, US-628 → A4, Sunbelt Hwy → A1, Mariner's Hwy → Jadranska magistrala D8), Pelješki, Krčki, Trogirski and Šibenski bridges, Most Čiovo | 28 + 10 entries |
| Brand POIs | 56 fictional brands → 216 POIs: Fleeca → ZAGREBAČKA BANKA, Lombank → PBZ, Maze Bank → ERSTE BANKA, ShoreFront → OTP BANKA, Druthers State Bank → ADDIKO BANK. Xero Gas / Globe Oil → INA, LTD Gas → TIFON, RON Gas → Shell, Arrow Gas → PETROL, 247 Gas → KONZUM Benzinska. 247 → KONZUM, Shiners Leonida → PLODINE, Superprecios Market → STUDENAC, One Stop Liquor → TISAK. Burger Shot → TASTY, Marbles → ĆEVAPI, Chacey's → SENDVIČ BAR, Alderney Joe's → BUREK BAR, Taco Bomb → TACO BAR, Pollo Diablo → PILEĆI BAR, Peewees → PEČENO PILE, Chihuahua Hotdogs → KOBASICE, Milk King → LEDO, coffee shops → FRANCK CAFFE. Callus → ZARA, Ferruccio Tucci → CROATA, Slinger → IVKO, Suburban / Endzone → HNS FAN SHOP, MID → PEPCO, Nola → NEW YORKER, Eris / Alpha Sports / Podium Sports → SPORT VISION / HERVIS, WHS → BOROVO. Passenger Rail / Amloco Railway → HŽ PUTNIČKI PRIJEVOZ, Top Fun Drones → PEVEX, Pawn & Gun → ORUŽARNA, Pay 'n' Spray → AUTO SERVIS, Payday Loans / Quick Buck → FINA | 216 entries / 265 hashes |

The full mapping document (Croatian) is `PRIJEDLOG.md` / `mapiranje.csv` in the author's working archive. It is not part of the release.

## Gallery

All previews come from RCO's own textures and models, not from game screenshots. Click any image to open it full size. The `roads_audit_*` sheets show the Real Florida Overhaul originals next to RCO's replacements (RFO by ZBGC, MIT). The [full gallery in docs/index.html](docs/index.html) shows all 39 previews in a masonry grid.

<table>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/billboards_1.png"><img src="docs/assets/billboards_1.png" alt="Billboard sheet 1: HNS, Croatia Airlines, PBZ, Volkswagen, OTP banka, Addiko Bank, Raiffeisen, Jadrolinija, Cockta, Karlovačko, Badel 1862, Nova TV, Konzum and Petrol." width="100%"></a>
<br><b>Main billboards 1</b>: HNS, Croatia Airlines (Zagreb &amp; Dubrovnik), PBZ, Volkswagen, OTP banka, Addiko Bank, Raiffeisen, Jadrolinija, Cockta, Karlovačko, Badel 1862, Nova TV, Konzum, Petrol.
</td>
<td width="50%" valign="top">
<a href="docs/assets/billboards_3.png"><img src="docs/assets/billboards_3.png" alt="Billboard sheet 3: MUP RH, Hrvatska pošta, HTZ Zlatni rat and Dubrovnik, Dinamo, HOO, Podravka, Zvijezda, Vindija, Dukat, Porsche, Studenac, Lidl, Jamnica and Franck." width="100%"></a>
<br><b>Main billboards 3</b>: MUP RH “Postanite policajac”, Hrvatska pošta, HTZ Zlatni rat &amp; Dubrovnik, Dinamo, HOO, Podravka, Zvijezda, Vindija, Dukat, Porsche, Studenac, Lidl, Jamnica, Franck.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/billboards_custom_1.png"><img src="docs/assets/billboards_custom_1.png" alt="Custom posters: Ljekarna, Kraš, HNS, Ledo, Croatia osiguranje, HŽPP, Gavrilović, Cedevita, Autodrom Grobnik, Ožujsko, INA and HTZ Hvar." width="100%"></a>
<br><b>Custom posters &amp; bus stops</b>: Ljekarna, Kraš, HNS, Ledo, Croatia osiguranje (×2), HŽPP, Gavrilović, Cedevita, Autodrom Grobnik, Ožujsko, INA, HTZ Hvar and partner boards.
</td>
<td width="50%" valign="top">
<a href="docs/assets/storefronts_1.png"><img src="docs/assets/storefronts_1.png" alt="Storefront sheet 1: logo collages of Konzum, dm, Tisak, H&M, Müller, nama, pepco and SPAR, plus Hervis, Sport Vision, HNS Navijaj za Hrvatsku and the Croatian flag with pleter." width="100%"></a>
<br><b>Storefronts 1</b>: logo collages (Konzum, dm, Tisak, H&amp;M, Müller, nama, pepco, SPAR, Plodine, Kaufland, Studenac, Zara…), Hervis, Sport Vision, HNS “Navijaj za Hrvatsku”, flag and pleter.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/storefronts_6.png"><img src="docs/assets/storefronts_6.png" alt="Storefront sheet 6: Kraš, Croatian flag with pleter, dm, Plodine, H&M, bank logos ZABA, PBZ, OTP, Raiffeisen, HPB and Addiko, Konzum pattern, nama, Tommy, Hervis and Studenac." width="100%"></a>
<br><b>Storefronts 6</b>: Kraš, flag &amp; pleter, dm, Plodine, H&amp;M, bank logos (ZABA, PBZ, OTP, Raiffeisen, HPB, Addiko), Konzum pattern, nama, Tommy, Hervis, Studenac.
</td>
<td width="50%" valign="top">
<a href="docs/assets/brands_3.png"><img src="docs/assets/brands_3.png" alt="Brand sheet 3: Agram Banka, Konzum, Lidl, Plodine, Kaufland, SPAR, Tommy, dm, nama, emmezeta, Lesnina, Cockta, Jamnica, Cedevita, Ožujsko and Karlovačko." width="100%"></a>
<br><b>Brands 3</b>: Agram Banka, Konzum, Lidl, Plodine, Kaufland, SPAR, Tommy, dm, nama, emmezeta, Lesnina, Cockta, Jamnica, Cedevita, Ožujsko, Karlovačko.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/brands_1.png"><img src="docs/assets/brands_1.png" alt="Brand sheet 1: INA canopies, signs and pumps, Petrol, Tifon, Lukoil Hrvatska, Tisak, Studenac and Zagrebačka banka." width="100%"></a>
<br><b>Brands 1</b>: INA (canopy, signs, pump, price panel), Petrol, Tifon, Lukoil Hrvatska, Tisak, Studenac, Zagrebačka banka (ZABA).
</td>
<td width="50%" valign="top">
<a href="docs/assets/brands_4.png"><img src="docs/assets/brands_4.png" alt="Brand sheet 4: Vindija, Badel 1862, Podravka, Vegeta, Zvijezda, Kraš, Hrvatska pošta, HEP, Hrvatski Telekom, A1, Croatia Airlines, HŽ Putnički prijevoz, ZET and Luka Rijeka." width="100%"></a>
<br><b>Brands 4</b>: Vindija, Badel 1862, Podravka, Vegeta, Zvijezda, Kraš, Hrvatska pošta, HEP, Hrvatski Telekom, A1, Croatia Airlines, HŽPP, ZET, Luka Rijeka.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/clothes_jerseys_1.png"><img src="docs/assets/clothes_jerseys_1.png" alt="Jersey textures: Croatia/HNS, Dinamo Zagreb, Hajduk Split, HNK Rijeka, NK Osijek, KK Split, Cibona, sponsor logos and checkerboard patterns." width="100%"></a>
<br><b>Jerseys 1</b>: Croatia/HNS (Petriković 9, Modrić 10, Rakitić 7…), Dinamo Zagreb, Hajduk Split, HNK Rijeka, NK Osijek, KK Split, Cibona, sponsor logos and checker patterns.
</td>
<td width="50%" valign="top">
<a href="docs/assets/clothes_streetwear_1.png"><img src="docs/assets/clothes_streetwear_1.png" alt="Streetwear print textures: Arena Centar, Croata, Ožujsko, INA, Karlovačko, Osijek, Vatreni, Rimac Nevera, Cockta, KK Split, Cibona, HR, ACI Marina, Jadrolinija, GNK Dinamo, Startas and Podravka." width="100%"></a>
<br><b>Streetwear 1</b>: Arena Centar, Croata, Ožujsko, INA, Karlovačko, Osijek, Vatreni, Rimac Nevera, Cockta, KK Split, Cibona, HR, ACI Marina, Jadrolinija, GNK Dinamo, Startas, Podravka, Zagreb.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/roads_audit_1.png"><img src="docs/assets/roads_audit_1.png" alt="Road sign audit sheet 1: RFO turnpike atlas vs Croatian outline, SunPass vs AUTOCESTA toll logo, road digits and Clewiston vs Vinkovci welcome sign." width="100%"></a>
<br><b>Roads audit 1</b>: RFO original → RCO: highway atlas → Croatian outline, SunPass → AUTOCESTA toll logo, road digits, Clewiston → “Dobro došli u Vinkovce”.
</td>
<td width="50%" valign="top">
<a href="docs/assets/roads_audit_3.png"><img src="docs/assets/roads_audit_3.png" alt="Road sign audit sheet 3: RFO Pahokee, Ocala and Key Largo signs vs RCO Požega mural, GRAD OSIJEK seal, Korčula sponsor line and Plitvička jezera info sign." width="100%"></a>
<br><b>Roads audit 3</b>: RFO Pahokee, Ocala and Key Largo → RCO Požega mural, GRAD OSIJEK seal, Korčula sponsor line, Plitvička jezera info sign.
</td>
</tr>
<tr>
<td width="25%" valign="top">
<a href="docs/assets/roads_vinkovci.png"><img src="docs/assets/roads_vinkovci.png" alt="Welcome sign: Dobro došli u Vinkovce — Najslađi grad Hrvatske." width="100%"></a>
<br><b>Vinkovci</b>: “Najslađi grad Hrvatske”.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_karlovac.png"><img src="docs/assets/roads_karlovac.png" alt="Wall plaque: GRAD KARLOVAC 1579 with coat of arms and a photo of Karlovac." width="100%"></a>
<br><b>GRAD KARLOVAC</b>: 1579 plaque.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_osijek.png"><img src="docs/assets/roads_osijek.png" alt="Golden seal of GRAD OSIJEK, Osječko-baranjska županija." width="100%"></a>
<br><b>GRAD OSIJEK</b>: golden town seal.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_opatija.png"><img src="docs/assets/roads_opatija.png" alt="Opatija welcome mural with the town coat of arms and a palm tree." width="100%"></a>
<br><b>Opatija</b>: welcome mural.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/landmarks.png"><img src="docs/assets/landmarks.png" alt="Software renders of four 3D models: Arena Pula, Zagreb Cathedral, Diocletian's Palace and St. Mark's Church." width="100%"></a>
<br><b>3D landmarks (experimental)</b>: Arena Pula, Zagreb Cathedral, Diocletian's Palace, St. Mark's Church. Software renders, not in-game screenshots; all four were tested spawning in game.
</td>
<td width="50%" valign="top">
<a href="docs/assets/phone_wallpapers.png"><img src="docs/assets/phone_wallpapers.png" alt="Twelve phone wallpapers: Adriatic Sea, Zlatni rat, Hvar, Krk bridge, Zadar Greeting to the Sun, Split Riva, Dubrovnik, Rijeka Korzo, Korčula, Hvar, Vis and Mljet." width="100%"></a>
<br><b>Phone wallpapers</b>: 8 Real Apps wallpapers + 4 iPhone 18 wallpapers: Adriatic, Zlatni rat, Krk bridge, Zadar, Split Riva, Dubrovnik, Rijeka, Korčula, Hvar, Vis, Mljet.
</td>
</tr>
</table>

## How to install

1. **Close the game.** The installer stops if a supported game process is running.
2. **Extract** the release zip (`Real-Croatia-Overhaul-v0.1.zip`) anywhere.
3. **Run `Install.cmd`**: double-click it, or run it from a terminal:
   - default target `E:\suspect\native`: `Install.cmd`
   - another VISE folder: `Install.cmd "D:\path\to\native"` or `powershell -ExecutionPolicy Bypass -File Install.ps1 -Target "D:\path\to\native"`

   The installer checks that `vise_core.dll` is in the target, refuses to run while the game is open, then asks **Install [I] or Uninstall [U]** (Enter = Install).
4. **Choose I.** If Real Florida Overhaul (RFO) is installed, the installer disables the RFO files that clash with RCO and records them in the manifest.
5. **Start the game** the way you normally do (VODKA, Suspect Native or your own launcher script). Press **F9** for the next optional 3D landmark.

The installer copies into `<target>`:

- `scripts\real_croatia.luau`, `scripts\real_croatia_landmarks.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau`
- `mods\textures\real-croatia\`: 12 folders with 1,070 `.dgtex`
- `mods\stream\real-croatia\addon\`: 4 × `.zdr` + 4 × `.ztyp` (optional 3D landmarks)
- `mods\textures\real-croatia\README.md` and `CREDITS.md` (for reference)
- `real_croatia_install.json`: the manifest used by the uninstaller and for restoring disabled RFO files

It never edits `.rpf`/`.ttpf` archives, saves or other mods.

**RFO and other overhauls.** RCO uses the same label hashes and texture keys as [Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul). Don't keep both enabled: names and textures are “last writer wins”, so you would get a mixed US/Croatian world. The RCO installer disables conflicting RFO files automatically and restores them when you uninstall RCO. Other mods that replace the same GTA VI labels or textures clash the same way. Mods in their own folders with their own keys (e.g. Vice Living) are fine.

If names do not change immediately, wait a few seconds after the world loads (VISE loads scripts after the world is ready) and check `vise.log` for `[RealCroatia]` lines.

### Manual install

No installer, no PowerShell, no manifest. The zip root has `scripts\` and `mods\`:

1. Close the game.
2. Copy the four scripts into your VISE folder (`<target>`, e.g. `E:\suspect\native`):
   - `scripts\real_croatia.luau` and `scripts\real_croatia_landmarks.luau` → `<target>\scripts\`
   - `scripts\lib\real_croatia_places.luau` and `scripts\lib\user_real_croatia.luau` → `<target>\scripts\lib\`
3. Copy `mods\textures\real-croatia\` → `<target>\mods\textures\real-croatia\` (12 folders, 1,070 `.dgtex`).
4. Copy `mods\stream\real-croatia\` → `<target>\mods\stream\real-croatia\` (the four landmark addons, `.zdr` + `.ztyp`).
5. Start the game. VISE reads those folders directly; no manifest or registry entry is needed.

If Real Florida Overhaul is installed, first remove or move aside the RFO `.dgtex` files that share a key with RCO and `<target>\scripts\real_south_florida.luau` (see "RFO and other overhauls" above). The automatic installer does that for you.

**Manual uninstall:** delete `scripts\real_croatia.luau`, `scripts\real_croatia_landmarks.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau`, `mods\textures\real-croatia\` and `mods\stream\real-croatia\`. RFO files you moved aside go back where they were.

### Uninstall

Run `Install.cmd` again and choose **U** (or `Install.ps1 -Uninstall -Target "<target>"`). The uninstaller reads `real_croatia_install.json`, deletes only the files and empty folders RCO created and restores any RFO files the installer had disabled. Stock GTA VI returns immediately.

## Requirements

- **GTA VI 1.0.2.1**, offline story mode only.
- **VISE 1.2.6** (1.2.2 or newer should work in practice; RCO was built and tested with 1.2.6).
- **Suspect Native 3.0+**: tested on **Suspect Native 3.3.0 + VISE 1.2.6**.
- RCO uses only VISE APIs, so it should work on any launcher where VISE 1.2.6 works (VODKA, Tequila, larp, LMB…). Only Suspect Native 3.3.0 + VISE 1.2.6 is tested.
- `vise.ini`: stock VISE 1.2.6 defaults work (`text_label_max_overrides = 1024`, `text_label_store_kib = 256`). A clean install with those defaults loaded all 589 labels with 0 failures. Larger values (`4096`, `2048`) are harmless.
- ~520 MB of free disk space and Windows PowerShell 5.1 (built into Windows).

## Known limits

- **3D landmarks are experimental and optional.** All four were tested in game (load, registration, F9 spawn, visibility), but collision is effectively absent (camera-prop donor), spawn has no heading (orientation may be off), models spawn at player height, specular/bump slots are stock and the addon `.ztyp` uses patched bounds. If they misbehave, don't use them or delete `mods\stream\real-croatia`.
- **Not every texture was checked in game.** All 1,070 `.dgtex` were verified structurally (key, pool, dimensions, format, mips, `action=Replace`, no duplicate keys) and visually through decoded previews. The brands pack was confirmed loading in game, and the full pack passed load tests. Occasional rough spots are possible.
- **RCO covers 1,070 texture slots. RFO has about 2,880.** Slots RCO does not replace stay stock GTA VI.
- **Adapted, not 1:1 geography.** Leonida is a peninsula and Croatia is not, so names follow size, role and position.
- **Currency:** € where VISE allows it (phone apps, textures, text). The engine-level `$` in native UI stays as-is because VISE cannot safely override it.
- **Labels:** VISE's native text store is finite. RCO keeps 306 slots for the game and spills the rest to `vise.gameui.text_override` (512 slots). If the store is exhausted, remaining labels stay stock.
- **Clothes:** 221 textures cover a subset of the clothing set, and other prints stay stock. Some jerseys use real player names and numbers in fan-made designs.
- **No radio, vehicle, weapon or map-geometry changes** in v0.1. **VISE is required.** RCO does not work with ViceHook-only setups.

## Credits

Full attribution, per-photo credits and licenses: **[CREDITS.md](CREDITS.md)**. Thank you!

- **[Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul)** by **ZBGC** (MIT): label hashes, config structure, texture slot keys and records, installer pattern. Also its modules Real South Florida, Real Brands VI, Real Apps VI, Real iPhone and Real Miami Signage (all ZBGC, MIT).
- **[VISE](https://github.com/letilav0/VISE)** by **letilav0** (MIT): mod loader, Luau, `vise-textures`, `vise-vfs`, and the `stream_texture.py` / `stream_prop.py` tools used to build RCO. Not shipped.
- **[OpenRAGE](https://github.com/Two-Play/openRAGE)** (GPL-3.0): used only as a tool to read the user's own game dump. Not shipped, no code linked.
- **Vice Living** by **pictoe**: compatibility context only, nothing used or shipped.
- **Wikimedia Commons photographers**: 24 photos used in textures (Diego Delso, Larisa Uhryn, Koreanovsky, Paula Borkovic, TimeTravelRome, Jazzmaster1997, dronepicr, Silverije, and more). Per-photo credits and licenses are in [CREDITS.md](CREDITS.md).
- **OpenStreetMap**: no OSM data is shipped in v0.1. Landmark geometry is 100% procedural.
- **All trademarks and logos** (Konzum, INA, ZABA, HEP, HNS, Dinamo, Hajduk, Rimac…) belong to their owners and are used nominatively, without affiliation or endorsement.

## License

- **Code** (Luau scripts, installer, generators): **MIT License**, `Copyright (c) 2027 Real Croatia Overhaul contributors`. Third-party MIT notices: Real Florida Overhaul `Copyright (c) 2026 ZBGC`, VISE `Copyright (c) 2026 letilav0`.
- **Original artwork** (textures, 3D landmark geometry, docs): **CC BY-SA 4.0**. Several textures incorporate CC BY-SA photographs. Credit “Real Croatia Overhaul contributors” plus the authors in `CREDITS.md`, link the licenses, indicate changes and share derivatives under the same license.
- **Not licensed:** third-party trademarks, logos and non-free marks (property of their owners) and game-derived material (edited versions of GTA VI textures and models, © Rockstar Games / Take-Two Interactive).

Full text and exact scope: **[LICENSE](LICENSE)**.

## Disclaimer

Real Croatia Overhaul is a **fan-made, non-commercial** project for **offline single-player** use. It is **not affiliated with, endorsed by or associated with Rockstar Games, Take-Two Interactive, ZBGC, letilav0, any launcher or any brand, club, agency or person mentioned**. **No game files are included**; you must own GTA VI (1.0.2.1). RCO does not modify `.rpf`/`.ttpf` archives or saves. All trademarks and copyrighted works belong to their owners. Do not sell RCO or put it behind a paywall. Full text: **[DISCLAIMER.md](DISCLAIMER.md)**.

Takedowns and credit corrections: open an issue on [GitHub](https://github.com/nekiklokan/Real-Croatia-Overhaul/issues). Affected files will be removed or re-credited in the next release.

## Links

| | |
|---|---|
| Repository | <https://github.com/nekiklokan/Real-Croatia-Overhaul> |
| Releases / download | <https://github.com/nekiklokan/Real-Croatia-Overhaul/releases> |
| Issues & feedback | <https://github.com/nekiklokan/Real-Croatia-Overhaul/issues> |
| Website | [docs/index.html](docs/index.html) (English) · [docs/hr.html](docs/hr.html) (Croatian): static GitHub Pages site |
| Croatian README | [README.hr.md](README.hr.md) |
| Credits | [CREDITS.md](CREDITS.md) · [LICENSE](LICENSE) · [DISCLAIMER.md](DISCLAIMER.md) |
| Changelog & audit | [CHANGELOG.md](CHANGELOG.md) · [AUDIT.md](AUDIT.md) |

## For developers

- `docs/index.html` (English) and `docs/hr.html` (Croatian) are single static pages sharing the same inline CSS, assets and anchors, linked by a language switch: no JavaScript, no external fonts or CDNs. They work from `file://` or GitHub Pages (`/docs` on `main`, `.nojekyll` included). [docs/README-dev.md](docs/README-dev.md) lists where each preview in `docs/assets/` comes from.
- `Install.ps1` accepts `-Target <folder>`, `-Uninstall` and `-NoPause`.
- Per-category switches live in `scripts\lib\user_real_croatia.luau` (kept across upgrades). Landmark event: `vise.events.emit("real_croatia_landmarks:spawn", { model = "arena_pula" })`; models: `arena_pula`, `zagreb_katedrala`, `dioklecijanova_palaca`, `sv_marko`.
- **Source code (MIT):** everything RCO runs or was built with is in this repository: the four Luau scripts, `Install.cmd` / `Install.ps1`, the site in `docs/`, and the Python generators in `tools/` (`build/`, `hr/`, `3d/landmarks/`). Not in the repository: third-party assets (game files, brand logos, photos, fonts) and generated previews. The textures and models themselves are in `mods/`. See [tools/README.md](tools/README.md) and [AUDIT.md](AUDIT.md).

*Real Croatia Overhaul v0.1, January 2027.*
