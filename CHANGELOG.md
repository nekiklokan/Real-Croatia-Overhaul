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
- Verified in game on Suspect Native 3.3.0 + VISE 1.2.6: all four load and register
  (`stream:registered_addon`), F9 places each model, and a probe confirmed the entity
  exists and is visible; see "Known issues" for the remaining limits.

### Added — installer & docs

- Clean-install test: on Suspect Native 3.3.0 with stock VISE 1.2.6 and no other mods
  (no RFO, default `vise.ini`), the zip's `Install.cmd` installed 1,084 files; the save
  loaded, all 589 labels loaded (0 failed), all 1,070 textures were indexed, the four
  landmarks registered, and F9 placed two models. Uninstall removed everything.
- `Install.cmd` / `Install.ps1` — copies scripts, textures and stream addons into a
  VISE folder (default `E:\suspect\native`), validates `vise_core.dll`, refuses to
  run while the game is open and writes `real_croatia_install.json`. Conflicting
  RFO files (same texture key, plus `scripts\real_south_florida.luau`) are moved to
  `..\rco_disabled_rfo\` on install and put back on `-Uninstall`; uninstall removes
  exactly the installed files and empty folders.
- `README.md` (English), `README.hr.md` (Croatian), `CREDITS.md`, `LICENSE`,
  `DISCLAIMER.md`, `CHANGELOG.md`, `AUDIT.md`. Both READMEs and the site document
  the automatic installer and a manual copy install/uninstall.
- Build source code published in the repository under `tools/` (`build/`, `hr/`,
  `3d/landmarks/`, MIT) next to the Luau scripts and installer.
- GitHub Pages site in `docs/`: `index.html` (English, primary) and `hr.html`
  (Croatian), sharing the same CSS, assets and anchors, with an English / Hrvatski
  language switch (static, self-contained, no JS, no external fonts).

### Fixed

- County names: the 16 county label slots in `real_croatia_places.luau` and the 10 county
  map textures (`hr_*_county[_glow]`) now use real Croatian counties (13 counties + Grad
  Zagreb) placed by map geography instead of the invented macro-counties; all label
  hashes unchanged. The concept map `mapa_hrvatska_prijedlog.png` was updated to match.
- Brand typography and logos: brands, storefronts and billboards were rebuilt with real
  brand logos where available and brand-matched fonts (open-source Google Fonts + Windows
  fonts) instead of one generic Arial style; billboard layouts vary between split, centered
  and band templates.

### Known issues / limitations

- 3D landmarks are experimental: verified loading, registering and spawning in game,
  but there is no real collision, no heading on spawn, models spawn at player height
  (they float if the player is on a roof), specular/bump slots are stock and the `.ztyp`
  uses patched bounds.
- Not every texture was checked in-game (structural + visual verification only).
- RCO covers 1,070 slots; RFO has ~2,880 — the rest stays stock (or RFO, if RFO is
  left enabled). Do not run RFO and RCO together.
- No radio, vehicle, weapon or map-geometry changes.
- `$` in engine-level native UI is not replaced by `€`.

### Credits

- Real Florida Overhaul by ZBGC (MIT) and its modules; VISE by letilav0 (MIT);
  OpenRAGE (tool only); Vice Living by pictoe (context only); 24 Wikimedia Commons
  photographers; see `CREDITS.md`.
