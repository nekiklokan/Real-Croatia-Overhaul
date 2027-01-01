First public preview of Real Croatia Overhaul (RCO) for GTA VI 1.0.2.1 on VISE 1.2.6
(tested on Suspect Native 3.3.0). Leonida becomes Croatia: Split = Vice City,
Zagreb = Ambrosia, Velika Gorica = Belville, Rijeka = Port Gellhorn, Osijek = Millport.

## What's inside
- **392 place-name entries / 589 labels**: counties, cities, neighbourhoods, islands,
  waters, parks, venues, streets, highways A1–A11, bridges, 216 brand POIs (56 brands).
- **1,070 textures (~507 MB) in 12 categories**: billboards 112, brands 102,
  clothes 221, landmarks 4, map 106, phone 64, phone2 21, plates 93, police 26,
  police-cars 197, roads 16, storefronts 108.
- **4 3D landmarks (experimental, optional)**: Arena Pula, Zagreb Cathedral,
  Diocletian's Palace, St. Mark's Church. All four tested loading, registering and
  spawning in game; press F9 to place the next one.
- **Clean install tested**: works on Suspect Native 3.3.0 + stock VISE 1.2.6 with no RFO
  and no other mods (589 labels, 1,070 textures, 4 landmarks; F9 spawn verified).
- **Install options**: automatic `Install.cmd` (manifest, RFO conflict handling, uninstall)
  or manual copy of the 4 scripts + 2 folders; both are documented in the READMEs.
- **Open source code (MIT)**: scripts, installer, site and 86 Python build generators
  are in the repository under `tools/`; third-party assets stay private.
- **Installer / uninstaller**: Install.cmd → E:\suspect\native; manifest-based
  uninstall; conflicting RFO files are moved aside on install and restored on uninstall;
  no .rpf/.ttpf, save or other mod is touched.
- **Real Croatian counties** in all 16 county name slots and on the county map textures,
  placed by geography (13 counties + Grad Zagreb).
- **Brand logos and typography**: real logos where available and brand-matched fonts
  for brands, storefronts and billboards.

## Requirements
- GTA VI 1.0.2.1 (offline story mode), VISE 1.2.6, Suspect Native 3.0+.
  Tested on Suspect Native 3.3.0 + VISE 1.2.6.
- Real Florida Overhaul (RFO) uses the same label hashes and texture keys. The
  installer automatically moves conflicting RFO files aside (and restores them on
  uninstall); do not keep both overhauls enabled at the same time.

## Install
1. Close the game.
2. Extract the zip, double-click Install.cmd, choose Install [I].
3. Start the game. Uninstall: Install.cmd → Uninstall [U].

## Known limitations
- 3D landmarks are experimental and optional: tested in game (load, registration,
  F9 spawn, visibility), but no real collision, no heading on spawn, models spawn at
  player height, stock specular/bump slots and patched archetype bounds.
- Not every texture was checked in-game (structural + visual verification).
- RCO covers 1,070 slots; the rest of RFO's ~2,880 slots stay stock (or RFO, if left on).
- No radio, vehicle, weapon or map-geometry changes.

## Credits & license
- Real Florida Overhaul by ZBGC (MIT) and modules; VISE by letilav0 (MIT);
  OpenRAGE (tool only); Vice Living by pictoe (context only); 24 Wikimedia Commons
  photographers; see CREDITS.md.
- Code: MIT. Original artwork: CC BY-SA 4.0. Trademarks and game-derived parts are
  not licensed here. Fan-made, non-commercial, offline single-player only; not
  affiliated with Rockstar Games / Take-Two Interactive. No game files included.

Full details: README.md · CREDITS.md · LICENSE · CHANGELOG.md · AUDIT.md
