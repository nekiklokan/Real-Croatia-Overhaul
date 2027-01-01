# Real Croatia Overhaul (RCO) v0.1

**Leonida becomes Croatia.** A fan-made VISE pack for GTA VI (1.0.2.1): Croatian place names, brands, billboards, storefronts, road signs, license plates, police, phone apps and wallpapers, clothes, and four 3D landmarks — installed into `Suspect Native` (or any VISE launcher) without touching a single `.rpf` or `.ttpf` file.

`GTA VI 1.0.2.1` · `VISE 1.2.6` · `Suspect Native 3.0+` · `v0.1` · `Code: MIT` · `Artwork: CC BY-SA 4.0` · `Fan-made, non-commercial`

![Real Croatia Overhaul map — Leonida renamed to Croatia](docs/assets/map.png)

---

## Contents

- [What is Real Croatia Overhaul?](#what-is-real-croatia-overhaul)
- [Screenshots](#screenshots)
- [Features](#features)
- [Leonida → Croatia mapping](#leonida--croatia-mapping)
- [Requirements](#requirements)
- [Installation](#installation)
- [Uninstall](#uninstall)
- [File layout](#file-layout)
- [Configuration](#configuration)
- [Known limitations](#known-limitations)
- [Credits](#credits)
- [License](#license)
- [Disclaimer](#disclaimer)
- [Reporting bugs, feedback & takedowns](#reporting-bugs-feedback--takedowns)
- [Hrvatski](#hrvatski)
- [For developers](#for-developers)

---

## What is Real Croatia Overhaul?

Real Croatia Overhaul (RCO) is a Croatian counterpart to [Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul) (RFO). Instead of Miami and South Florida, the map of Leonida is re-skinned as an adapted Croatia: **Split** takes the place of Vice City, **Zagreb** sits in the inland capital region (Ambrosia), **Velika Gorica** becomes Belville, **Rijeka** is Port Gellhorn and **Osijek** is Millport — with counties, islands, rivers, parks, highways A1–A11, 56 Croatian brands, 1,070 replacement textures and four hand-built 3D landmarks.

RCO only uses VISE's own mechanisms:

- **text labels** via `VISE::_SET_TEXT_LABEL` with `vise.gameui.text_override` fallback (same approach as RFO, no memory scanning);
- **textures** via `vise-textures` — `.dgtex` `Replace` files keyed to the same stock texture slots RFO uses;
- **3D addons** via `vise-vfs` — `.zdr` + `.ztyp` in `mods\stream\real-croatia\addon`;
- **Luau scripts** via `vise-luau`.

No `.rpf`/`.ttpf` archive, save file or existing mod is modified. The installer writes a manifest and the uninstaller removes exactly what was installed.

> **v0.1 status:** names, 2D textures and installer are usable. The four 3D landmarks are **experimental and optional** — read [Known limitations](#known-limitations) before spawning them.

---

## Screenshots

All images are generated previews of RCO's textures and models (no game screenshots). The four `roads_audit_*` sheets also show the RFO originals next to RCO's replacements for comparison (RFO by ZBGC, MIT — see [CREDITS.md](CREDITS.md)). More in the [gallery on the GitHub Pages site](docs/index.html) — `docs/index.html` can be opened locally.

| | |
|---|---|
| ![Billboards](docs/assets/billboards_1.png) **Billboards** — 52 main 2048×1024 ads + 40 far LODs (HNS, Croatia Airlines, HTZ, Konzum, INA, Rimac, Podravka…) | ![Storefronts](docs/assets/storefronts_1.png) **Storefronts** — 108 shop-window signs and logo cut-outs (Konzum, dm, H&M, Zara, SPAR, Hervis, Sport Vision…) |
| ![Jerseys](docs/assets/clothes_jerseys_1.png) **Clothes** — 221 textures: 120 jerseys, 95 streetwear prints, 6 sneakers (Croatia, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split, Croata, Borovo, Startas…) | ![Road signs](docs/assets/roads_audit_1.png) **Road signs & town welcomes** — 16 textures (AUTOCESTA toll logo, Vinkovci, Karlovac, Opatija, Požega, Osijek, Korčula, Plitvice, Split Parking…) |
| ![Landmarks](docs/assets/landmarks.png) **3D landmarks (experimental)** — Arena Pula, Zagreb Cathedral, Diocletian's Palace, St. Mark's Church | ![Phone wallpapers](docs/assets/phone_wallpapers.png) **Phone & wallpapers** — Croatian wallpapers, ZABA/PBZ/OTP/HNB banking apps, HAK, HRT, DHMZ, Konzum/Karlovačko/Jamnica profiles |

More previews: [brands](docs/assets/brands_1.png) · [more billboards](docs/assets/billboards_2.png) · [more storefronts](docs/assets/storefronts_3.png) · [streetwear](docs/assets/clothes_streetwear_1.png) · [sneakers](docs/assets/clothes_shoes.png) · [welcome signs](docs/assets/roads_karlovac.png).

---

## Features

| Feature | What it does | Count | Where it lives |
|---|---|---:|---|
| **Croatian place names** | Counties, cities, neighbourhoods, islands, waters, parks, venues, streets, highways A1–A11, bridges and brand POIs, in Croatian with diacritics | **392 entries / 589 label hashes** (391 renamed, 1 left as-is) | `scripts\real_croatia.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau` |
| **Textures** | Croatian replacements for stock/RFO texture slots via `vise-textures` `Replace` | **1,070 `.dgtex`** (~507 MB) in **12 categories** | `mods\textures\real-croatia\<category>\` |
| **3D landmarks** (experimental, optional) | Four addon props with procedural geometry, LODs and photo-based textures; **F9** spawns the next one ~15 m in front of the player, or emit the VISE event `real_croatia_landmarks:spawn` with `{ model = "arena_pula" }` | **4 models** (`.zdr` + `.ztyp`) + **4 landmark textures** | `mods\stream\real-croatia\addon\`, `mods\textures\real-croatia\landmarks\`, `scripts\real_croatia_landmarks.luau` |
| **Installer** | Copies files to `<target>` (default `E:\suspect\native`), refuses to run while the game is open, writes `real_croatia_install.json`; `-Uninstall` removes only what it installed | 1 manifest, 0 archive edits | `Install.cmd`, `Install.ps1` |

### Texture categories (1,070 `.dgtex`, ~507 MB)

| Category | Files | Size | What it covers |
|---|---:|---:|---|
| `clothes` | 221 | 179.7 MB | 120 jerseys (Croatia/HNS, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split, Vatreni), 95 streetwear prints (Croata, Arena, Startas, Borovo, Rimac, INA, Ožujsko, Karlovačko, Kraš, Podravka, Konzum, Jadrolinija, ACI Marina, city prints…), 6 sneakers (Startas, checkerboard, Borovo) |
| `police-cars` | 197 | 67.5 MB | MUP RH / Policija RH vehicle liveries, markings, lightbars and decals |
| `billboards` | 112 | 98.7 MB | 52 main 2048×1024 billboards (HNS, Croatia Airlines, HTZ photo ads, ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, INA, Konzum, Lidl, SPAR, Plodine, Studenac, dm, Petrol, Cockta, Karlovačko, Badel 1862, Jamnica, Podravka, Rimac Nevera, Volkswagen, Toyota, Škoda, Hyundai, Porsche, HOO, Dinamo, Hajduk, MUP RH, HZJZ, HRT, Nova TV, RTL, Hrvatski Crveni križ, Končar…) + 40 far LODs |
| `storefronts` | 108 | 54.3 MB | 83 transparent logo cut-outs + 25 opaque shop signs / brand boards / collages |
| `brands` | 102 | 40.4 MB | Gas stations (INA, Lukoil, Petrol, Tifon, Shell), banks & ATMs (ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB…), shops, food & drink, post/telecom/energy, transport, billboard-size brand signs |
| `map` | 106 | 6.4 MB | 10 map blips/avatars (Split Armory, Split PD badge, Klub Riva, Klub Bačvice, Poljud, KBC Split, Spaladium Arena…) + 96 district name logos (48 names × base/glow) |
| `plates` | 93 | 8.4 MB | Standard HR plates (ZG, ST, RI, OS, ZD, PU, DU, ČK… with EU band and coat of arms) and themed plates |
| `phone` | 64 | 11.0 MB | Phone UI, app icons, ZABA/PBZ/OTP/HNB banking apps, HAK, HRT, DHMZ, profiles, Adriatic wallpapers, iPhone 18 wallpapers |
| `phone2` | 21 | 1.5 MB | Remaining Real Apps VI icons/screens (e.g. € glyph, Konzum/Tisak/dm/INA profiles) |
| `police` | 26 | 23.9 MB | MUP RH / Policija RH badges, patches, boat/helicopter/vehicle markings |
| `roads` | 16 | 10.1 MB | AUTOCESTA toll logo, road digits, Vinkovci / Karlovac / Opatija / Požega / Osijek / Korčula town signs, Plitvice info sign, Jadranska magistrala sign, Split Parking sign (+ LODs) |
| `landmarks` | 4 | 4.9 MB | Textures for the four 3D landmarks (Arena Pula 2048², Zagreb Cathedral, Diocletian's Palace, St. Mark's Church) |
| **Total** | **1,070** | **506.8 MB** | all verified: unique keys, `action=Replace`, key/pool/record identical to the RFO source |

Every texture keeps the RFO/stock key, pool and format (BC1/BC3/BC7, same mip count) so the game's UV layouts and materials work unchanged.

### 3D landmarks (experimental, optional)

| Model | Landmark | LOD0 tris | Size in game | Notes |
|---|---|---:|---|---|
| `arena_pula` | Arena Pula — amphitheatre 132 × 104 m, 72 arches × 2 tiers, attic, cavea | 18,296 | ~132 × 105 × 30 m | 2048² photo+procedural texture; painted arcade strip for far LODs |
| `zagreb_katedrala` | Zagreb Cathedral — twin spires, 108 m towers, rose window, apse, sacristy | 4,864 | ~52 × 84 × 113 m | limestone from Commons photos, procedural roof, stained glass, gold |
| `dioklecijanova_palaca` | Diocletian's Palace (Split) — 120 × 100 m walls, 4 gates, 14 towers, peristyle, vestibule, mausoleum, Jupiter's temple | 6,564 | ~132 × 112 × 24 m | stone/tiles from Commons photos, procedural marble |
| `sv_marko` | St. Mark's Church (Zagreb) — glazed tile roof with coats of arms, 41 m bell tower | 1,147 | ~36 × 43 × 41 m | roof cropped directly from a Commons photo |

- **F9** cycles through the four landmarks and places the next one about 15 m in front of the player (VISE `_CREATE_OBJECT`).
- Scripted spawning: `vise.events.emit("real_croatia_landmarks:spawn", { model = "sv_marko" })` or `{ next = true }`; event `real_croatia_landmarks:next` also exists.
- Geometry is 100% procedural Python; LODs 0–3; texture slots use VISE's `stream_texture.py add` + `slot DiffuseTex`.
- **Status:** never confirmed in-game. Collision is inherited from the camera-prop donor (effectively none), there is no heading parameter on spawn (orientation may be off), and specular/bump slots are stock. **Treat as experimental/optional.** If you do not want them, remove `mods\stream\real-croatia` and `mods\textures\real-croatia\landmarks` after installation (or don't press F9).

---

## Leonida → Croatia mapping

RCO adapts rather than mirrors geography: the peninsula, islands and terrain of Leonida stay as they are, while Croatian names are assigned by size, role and position. The five original Leonida counties become five macro-counties (županije).

| Leonida (GTA VI) | RCO Croatia | Notes |
|---|---|---|
| Vice City | **Split** | Grad, Varoš, Gripe, Kopilica, Spinut, Bačvice, Kman, Kocunar, Plokite, Brda, Šine, Žnjan, Zenta, Marjan, Riva, Luka Split, Zračna luka Split… |
| Ambrosia | **Zagreb** | Inland capital region; Gornji/Donji grad, Maksimir, Medvednica, Ilica, Avenija Dubrovnik… |
| Belville | **Velika Gorica** | Just south-east of Zagreb, as in Croatia |
| Port Gellhorn | **Rijeka** | Korzo, luka, Kvarnerski zaljev, Rječina… |
| Millport | **Osijek** | Slavonia / Podravina; Osječko-baranjska županija |
| Other towns | Zadar, Pula, Dubrovnik, Šibenik, Varaždin, Karlovac, Sisak, Slavonski Brod, Bjelovar, Požega, Vukovar, Čakovec, Koprivnica, Krapina, Gospić, Knin, Sinj, Makarska, Trogir, Metković, Ploče, Opatija, Vinkovci, Rovinj, Samobor, Split hinterland… | 15 town entries / 43 hashes |
| Keys & outer islands | Krk, Cres, Lošinj, Rab, Pag, Brač, Hvar, Korčula, Mljet, Vis, Lastovo, Dugi Otok, Ugljan, Pašman, Šolta, Kornati, Pelješac, Brijuni, Elafiti, Šipan, Lopud… | 11 + 13 entries |
| Waters & parks | Jadransko more, Brački kanal, Pelješki kanal, Vransko jezero, Plitvička jezera, Krka, Lonjsko polje, Kopački rit, Velebit, Biokovo, Paklenica, Risnjak, Učka, Dinara, Cetina, Zrmanja, Turopolje… | 9 state/waters + 20 parks/landmarks |
| Highways | **A1–A11** (e.g. I-97 → A7, I-297 → A2, I-404 → A6, US-628 → A4, Sunbelt Hwy → A1, Mariner's Hwy → Jadranska magistrala D8), Pelješki/Krčki/Trogirski/Šibenski most, Most Čiovo | 28 + 10 street/highway entries |
| 56 brand POIs | 216 map POIs, e.g. Fleeca → ZAGREBAČKA BANKA, Lombank → PBZ, Maze Bank → ERSTE BANKA, ShoreFront → OTP BANKA, Druthers State Bank → ADDIKO BANK; Xero Gas / Globe Oil → INA, LTD Gas → TIFON, RON Gas → Shell, Arrow Gas → PETROL, 247 Gas → KONZUM Benzinska; 247 → KONZUM, Shiners Leonida → PLODINE, Superprecios Market → STUDENAC, One Stop Liquor → TISAK; Burger Shot → TASTY, Marbles → ĆEVAPI, Chacey's → SENDVIČ BAR, Alderney Joe's → BUREK BAR, Taco Bomb → TACO BAR, Pollo Diablo → PILEĆI BAR, Peewees → PEČENO PILE, Chihuahua Hotdogs → KOBASICE, Milk King → LEDO, coffee shops → FRANCK CAFFE; Callus → ZARA, Ferruccio Tucci → CROATA, Slinger → IVKO, Suburban / Endzone → HNS FAN SHOP, MID → PEPCO, Nola → NEW YORKER, Eris / Alpha Sports / Podium Sports → SPORT VISION / HERVIS, WHS → BOROVO; Passenger Rail / Amloco Railway → HŽ PUTNIČKI PRIJEVOZ, Top Fun Drones → PEVEX, Pawn & Gun → ORUŽARNA, Pay 'n' Spray → AUTO SERVIS, Payday Loans / Quick Buck → FINA | 216 entries / 265 hashes |

The full mapping document is in the source repository (`PRIJEDLOG.md`, `mapiranje.csv`, Croatian). Currency is the euro (€), as in Croatia since 2023.

---

## Requirements

- **GTA VI build 1.0.2.1**, offline story mode only.
- **VISE 1.2.6** (1.2.2 or newer is the practical minimum; 1.2.6 is what RCO was built and tested with).
- **Suspect Native 3.0+** (tested on **Suspect Native 3.3.0 + VISE 1.2.6**).
- RCO only uses VISE APIs, so it should work on any launcher where VISE 1.2.6 works (VODKA, Tequila, larp, LMB, …) — but only **Suspect Native 3.3.0 + VISE 1.2.6** is the tested configuration.
- `vise.ini`: `text_label_max_overrides = 4096` and `text_label_store_kib = 2048` (already the case in Suspect Native's `native\vise.ini`). Without enough label slots some names will fall back to stock.
- Enough disk space: ~520 MB installed.
- Windows PowerShell 5.1 (built into Windows) for the installer.

---

## Installation

1. **Close the game.**
2. Download the latest release zip (`Real-Croatia-Overhaul-v0.1.zip`) and extract it anywhere.
3. Double-click **`Install.cmd`**.
   - Default target: `E:\suspect\native`. For another folder run `Install.cmd "D:\path\to\native"` or `powershell -ExecutionPolicy Bypass -File Install.ps1 -Target "D:\path\to\native"`.
   - The installer checks that `vise_core.dll` exists in the target, refuses to run while a supported game process is open, then asks **Install [I] or Uninstall [U]** (Enter = Install).
4. Start the game as usual (`Pokreni Suspect.bat` or your launcher).

What the installer copies into `<target>`:

- `scripts\real_croatia.luau`, `scripts\real_croatia_landmarks.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau`
- `mods\textures\real-croatia\` — 12 sub-folders with 1,070 `.dgtex`
- `mods\stream\real-croatia\addon\` — 4 × `.zdr` + 4 × `.ztyp` (optional 3D landmarks)
- `mods\textures\real-croatia\README.md` and `CREDITS.md` (for reference)
- `real_croatia_install.json` — the manifest used by the uninstaller

It **never** edits `.rpf`/`.ttpf`, saves or other mods.

### ⚠ Conflict with Real Florida Overhaul (and other name/texture mods)

RCO is the Croatian counterpart of [Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul) and uses the **same label hashes and the same texture keys**. Do not run RFO and RCO together:

- **Names:** both write to VISE's `_SET_TEXT_LABEL` store keyed by hash — the last writer wins, so RFO names can overwrite Croatian ones (or vice versa).
- **Textures:** both `Replace` the same slots (RFO in `mods\textures\real-miami`, `real-brands`, `real-apps`, `real-iphone`, `real-south-florida`; RCO in `mods\textures\real-croatia`). Whichever loads last wins per texture, giving a mixed US/Croatian world.

**Recommended:** remove or disable RFO before installing RCO — at minimum its scripts (`real_south_florida.luau`, `real_brands_vi.luau`, `real_apps_vi.luau`, `the_big_w.luau` and the other `real_*.luau` / `lib\real_*` / `lib\user_real_*` files) and its texture folders. The RCO installer does **not** touch RFO; this is a manual step. Other mods that replace the same GTA VI labels or textures (e.g. other city overhauls) conflict the same way; mods in separate folders with their own keys (e.g. Vice Living) are fine.

If names do not change immediately, wait a few seconds after the world loads (VISE loads scripts after the world is ready), then check `vise.log` for `[RealCroatia]` lines.

---

## Uninstall

Run `Install.cmd` again and choose **U** (or `Install.ps1 -Uninstall -Target "<target>"`). The uninstaller reads `real_croatia_install.json` and deletes only the files and empty folders RCO created. No game file is touched, so stock GTA VI is restored immediately.

---

## File layout

Release zip (`Real-Croatia-Overhaul-v0.1.zip`):

```text
Real-Croatia-Overhaul-v0.1/
├─ Install.cmd                    ← double-click installer / uninstaller
├─ Install.ps1
├─ README.md                      ← this file (English)
├─ README.hr.md                   ← Croatian readme
├─ CREDITS.md                     ← attribution (RFO, VISE, photographers, trademarks)
├─ LICENSE                        ← MIT (code) + CC BY-SA 4.0 (artwork) + exclusions
├─ DISCLAIMER.md                  ← fan project / trademark / takedown notice
├─ CHANGELOG.md
├─ mods/
│  ├─ textures/real-croatia/
│  │  ├─ billboards/    (112)     brands/ (102)       clothes/ (221)
│  │  ├─ landmarks/     (4)       map/ (106)          phone/ (64)
│  │  ├─ phone2/        (21)      plates/ (93)        police/ (26)
│  │  ├─ police-cars/   (197)     roads/ (16)         storefronts/ (108)
│  └─ stream/real-croatia/addon/
│     ├─ arena_pula.zdr / .ztyp            zagreb_katedrala.zdr / .ztyp
│     ├─ dioklecijanova_palaca.zdr / .ztyp sv_marko.zdr / .ztyp
└─ scripts/
   ├─ real_croatia.luau
   ├─ real_croatia_landmarks.luau
   └─ lib/
      ├─ real_croatia_places.luau
      └─ user_real_croatia.luau
```

Source repository (for developers): `docs/` holds the GitHub Pages site, `build/` and `tools/` hold the generators (Python) and the VISE tools used at build time. Reference material (`assets_raw/`, `assets_sources/`, `tools/`, `build/`, `logs/`, `test_state/`) is **not** published — see `AUDIT.md`.

---

## Configuration

- **Turn categories on/off:** edit `scripts\lib\user_real_croatia.luau` (kept across upgrades) or `scripts\lib\real_croatia_places.luau`:

  ```lua
  local UserCfg = {
      enabled = {
          map_descriptions = false,
          map_store_pois = false,
      },
  }
  return UserCfg
  ```

- **Landmark spawning:** F9 (cycle), or from another script:

  ```lua
  vise.events.emit("real_croatia_landmarks:spawn", { model = "arena_pula" })
  ```

  Models: `arena_pula`, `zagreb_katedrala`, `dioklecijanova_palaca`, `sv_marko`.

- **Skip optional parts:** delete `mods\stream\real-croatia` (3D landmarks), `mods\textures\real-croatia\landmarks`, `scripts\real_croatia_landmarks.luau` after install, or any texture category folder you do not want (e.g. `clothes`).

---

## Known limitations

- **3D landmarks are experimental and optional.** They were never confirmed in-game: collision is effectively absent (camera-prop donor), spawn has no heading (orientation may be off), specular/bump slots are stock, and the addon `.ztyp` uses patched bounds (a deliberate deviation from the stock-archetype copy). The landmark addons were still being polished when v0.1 was packaged — if you have trouble with them, do not use them (or remove `mods\stream\real-croatia`).
- **Not every texture was checked in-game.** All 1,070 `.dgtex` were verified structurally (key, pool, dimensions, format, mips, `action=Replace`, no duplicate keys) and visually through decoded previews; the brands pack was confirmed loading in-game earlier in development. Expect occasional spots to polish (e.g. a logo that reads oddly at distance).
- **RCO covers 1,070 texture slots, RFO has ~2,880.** Slots RCO does not replace stay stock GTA VI if RFO is removed. If RFO stays installed, its remaining US textures (far-signs, 3D sign models, car badges, extra prints, radio, etc.) may still appear — disable RFO for a clean Croatian world.
- **Adapted, not 1:1 geography.** Leonida is a peninsula; Croatia is not. The mapping follows size, role and position (see table above).
- **Currency:** Croatian prices/currency use € where VISE lets us change them (phone apps, textures, text). Engine-level `$` in native UI that VISE cannot safely override stays as-is.
- **Labels:** VISE's native text store is finite; RCO keeps 306 slots for the game and spills the rest to `vise.gameui.text_override` (512 slots). If the store is exhausted, remaining labels stay stock.
- **Clothes:** 221 textures replace a subset of RFO's clothing set; other streetwear prints remain stock/RFO. Some jerseys use real player names and numbers in fan-made designs.
- **No radio, vehicle model, weapon or map-geometry changes** in v0.1.
- **Requires VISE.** RCO does not work with ViceHook-only setups.

---

## Credits

Full attribution is in **[CREDITS.md](CREDITS.md)**. Summary:

- **[Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul)** by **ZBGC** (MIT) — label hashes, config structure, texture slot keys/records and installer patterns; plus its modules Real South Florida, Real Brands VI, Real Apps VI, Real iPhone, Real Miami Signage (all ZBGC, MIT).
- **[VISE](https://github.com/letilav0/VISE)** by **letilav0** (MIT) — mod loader, Luau/`vise-textures`/`vise-vfs`, and the `stream_texture.py` / `stream_prop.py` tools used to build RCO. Not shipped.
- **[OpenRAGE](https://github.com/Two-Play/openRAGE)** (GPL-3.0) — used only as a tool to read the user's own game dump; not shipped, no code linked.
- **Vice Living** by **pictoe** — compatibility context only; nothing used or shipped.
- **Wikimedia Commons photographers** — 24 photos used in textures (Delso, Uhryn, Koreanovsky, Borkovic, TimeTravelRome, Jazzmaster1997, dronepicr, Silverije, and more); full per-photo credits and licenses in [CREDITS.md](CREDITS.md).
- **OpenStreetMap** — no OSM data is shipped in v0.1 (landmark geometry is 100% procedural).
- **All trademarks and logos** (Konzum, INA, ZABA, HEP, HNS, Dinamo, Hajduk, Rimac, …) belong to their owners; used nominatively, no affiliation or endorsement.

Thank you also to the GTA modding community — the RFO, VISE, OpenRAGE and Vice Living authors and testers.

---

## License

- **Code** (Luau scripts, installer, generators): **MIT License** — `Copyright (c) 2027 Real Croatia Overhaul contributors`; third-party MIT notices: Real Florida Overhaul `Copyright (c) 2026 ZBGC`, VISE `Copyright (c) 2026 letilav0`.
- **Original artwork** (textures, 3D landmark geometry, docs): **CC BY-SA 4.0** — because several textures incorporate CC BY-SA photographs. Credit "Real Croatia Overhaul contributors" plus the authors in `CREDITS.md`, link the licenses, indicate changes, and share derivatives under the same license.
- **Not licensed:** third-party trademarks/logos/non-free logos (property of their owners) and game-derived material (edited versions of GTA VI textures/models — Rockstar Games / Take-Two Interactive).

See **[LICENSE](LICENSE)** for the full text and the exact scope.

---

## Disclaimer

Real Croatia Overhaul is a **fan-made, non-commercial** project for **offline single-player** use. It is **not affiliated with, endorsed by or associated with Rockstar Games, Take-Two Interactive, ZBGC, letilav0, any launcher or any brand, club, agency or person mentioned**. **No game files are included**; you must own GTA VI. RCO does not modify `.rpf`/`.ttpf` archives or saves. All trademarks and copyrighted works belong to their owners. Do not sell RCO or put it behind a paywall.

---

## Reporting bugs, feedback & takedowns

- **Bugs / feedback:** open a GitHub issue with your launcher + VISE version, what you expected, what happened, and the relevant `[RealCroatia]` / `[stream:` / `[textures` lines from `vise.log`.
- **Takedown / credit corrections:** rights holders (photographers, brands, clubs, agencies, authors) can open an issue or contact the maintainer via GitHub; affected files will be removed or re-credited promptly in the next release.

---

## Hrvatski

Hrvatska verzija: **[README.hr.md](README.hr.md)**. Kratko: RCO je fan-made VISE paket koji Leonidu pretvara u Hrvatsku (Split = Vice City, Zagreb = Ambrosia, Velika Gorica = Belville, Rijeka = Port Gellhorn, Osijek = Millport) — 392 zapisa imena (589 labela), 1.070 tekstura u 12 kategorija i 4 eksperimentalne 3D landmarke (F9). Instalacija: zatvori igru, dvoklik na `Install.cmd` (cilj `E:\suspect\native`, odaberi **I**). Deinstalacija: `Install.cmd` → **U**. Ne uključuj RFO i RCO u isto vrijeme. Detalji, licence i zahvale u `README.hr.md`, `CREDITS.md` i `LICENSE`.

---

## For developers

- `docs/` — GitHub Pages site (static HTML/CSS, no JS, no external fonts): open `docs/index.html` locally or enable Pages from `/docs`.
- Generators (not shipped): Python scripts in `build/` and `tools/hr/`, `tools/3d/landmarks/`; VISE tools in `tools/vise_stream/`. Rebuild: `python build\make_*.py --force`, `python build\verify_*.py`, `python tools\3d\landmarks\build_landmarks.py`.
- Audit and license compliance notes: `AUDIT.md` (in this release folder) and `CREDITS.md`.
- The release zip is built with `_tools/build_zip.py` in the release folder.

*Real Croatia Overhaul v0.1 — January 2027.*
