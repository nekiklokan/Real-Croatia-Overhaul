# Changelog

All notable changes to Real Croatia Overhaul (RCO) are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning: SemVer (0.x = preview).

## [0.1] — 2027-01-01

First public preview: **Leonida → Croatia** for GTA VI 1.0.2.1 on VISE 1.2.6 (tested on
Suspect Native 3.3.0).

### Added — Croatian place names

- `scripts/real_croatia.luau` — label rewriter using `VISE::_SET_TEXT_LABEL` with
  `vise.gameui.text_override` fallback (`NATIVE_MOST = 306`), unload cleanup and
  `[RealCroatia]` logging; adapted from RFO's Real South Florida (MIT).
- `scripts/lib/real_croatia_places.luau` — **392 entries / 589 label hashes**
  (391 renamed, 1 left as `Peregrine Bay`): 16 county entries with real Croatian county names
  (13 counties + Grad Zagreb),
  Split/Vice City with 15+ neighbourhoods, Zagreb/Ambrosia, Velika Gorica/Belville,
  Rijeka/Port Gellhorn, Osijek/Millport, 15 towns, islands and keys, waters, parks
  and landmarks, venues and nightlife, highways A1–A11, bridges and streets, and
  **216 brand POIs (56 brands)**.
- `scripts/lib/user_real_croatia.luau` — user override file (per-category `enabled`
  switches, kept across upgrades).

### Added — 1,070 textures (`.dgtex`, ~506.8 MB, 12 categories)

- `brands` (102) — gas stations (INA, Lukoil, Petrol, Tifon, Shell), banks/ATMs
  (ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, …), shops, food & drink, post,
  telecom, energy, transport.
- `billboards` (112) — 52 main 2048×1024 billboards + 40 far LODs.
- `storefronts` (108) — 83 transparent logo cut-outs + 25 opaque signs/collages.
- `clothes` (221) — 120 jerseys, 95 streetwear prints, 6 sneakers.
- `plates` (93), `police` (26), `police-cars` (197) — HR plates, MUP RH / Policija RH.
- `map` (106) — 10 blips/avatars + 96 district logos.
- `phone` (64), `phone2` (21) — phone UI, apps, profiles, wallpapers, iPhone 18.
- `roads` (16) — AUTOCESTA toll logo, Vinkovci, Karlovac, Opatija, Požega, Osijek,
  Korčula, Plitvice, Jadranska magistrala, Split Parking + LODs.
- `landmarks` (4) — textures for the 3D landmarks.
- All `.dgtex`: VISE `Replace`, same key/pool/dimensions/format/mips as the RFO
  source, unique keys, 0 duplicates; verified by `build/verify_*.py` and
  `tools/hr/verify_map_phone2.py`.

### Added — 3D landmarks (experimental, optional)

- Four addon props (`.zdr` + `.ztyp`) in `mods/stream/real-croatia/addon/`:
  `arena_pula`, `zagreb_katedrala`, `dioklecijanova_palaca`, `sv_marko` — 100 %
  procedural geometry, LOD0–LOD3, photo-based textures, archetype bounds patched.
- `scripts/real_croatia_landmarks.luau` — **F9** cycles and spawns the next landmark
  ~15 m in front of the player; VISE events `real_croatia_landmarks:spawn`
  (`{ model = "sv_marko" }` / `{ next = true }`) and `real_croatia_landmarks:next`.
- **Not confirmed in-game** in this release; see "Known issues".

### Added — installer & docs

- `Install.cmd` / `Install.ps1` — copies scripts, textures and stream addons into a
  VISE folder (default `E:\suspect\native`), validates `vise_core.dll`, refuses to
  run while the game is open, writes `real_croatia_install.json`; `-Uninstall`
  removes exactly the installed files and empty folders.
- `README.md` (English), `README.hr.md` (Croatian), `CREDITS.md`, `LICENSE`,
  `DISCLAIMER.md`, `CHANGELOG.md`, `AUDIT.md`.
- GitHub Pages site in `docs/` (static, self-contained, no JS, no external fonts).

### Fixed

- County names: the 16 county label slots in `real_croatia_places.luau` and the 5 map
  district textures (`hr_broward_county`, `hr_collier_county`, `hr_marion_county`,
  `hr_monroe_county`, `hr_miami_dade_county`) now use real Croatian counties (Zadarska,
  Primorsko-goranska, Varaždinska, Dubrovačko-neretvanska, Splitsko-dalmatinska and 9 more)
  instead of the invented macro-counties; all label hashes unchanged.

### Known issues / limitations

- 3D landmarks are experimental: never confirmed in-game, no real collision, no
  heading on spawn, stock specular/bump slots, patched `.ztyp` bounds; addons were
  still being polished when v0.1 was packaged.
- Not every texture was checked in-game (structural + visual verification only).
- RCO covers 1,070 slots; RFO has ~2,880 — the rest stays stock (or RFO, if RFO is
  left enabled). Do not run RFO and RCO together.
- No radio, vehicle, weapon or map-geometry changes.
- `$` in engine-level native UI is not replaced by `€`.

### Credits

- Real Florida Overhaul by ZBGC (MIT) and its modules; VISE by letilav0 (MIT);
  OpenRAGE (tool only); Vice Living by pictoe (context only); 24 Wikimedia Commons
  photographers; see `CREDITS.md`.
