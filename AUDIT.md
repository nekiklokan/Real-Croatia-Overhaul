# AUDIT â€” Real Croatia Overhaul v0.1 (release readiness, licensing & source hygiene)

**Date:** 2027-01-01 Â· **Scope:** `E:\real_croatia_overhaul\mod\` (shipped pack), release docs/site/zip, generators in `build\`, `tools\hr\`, `tools\3d\landmarks\`, reference material in `assets_raw\` and `assets_sources\`. `E:\suspect` was **not** modified and the game was **not** run for this audit.

**Verdict:** the shipped pack is clean of GTA V / FiveM / EURO 2020 reference material. The main obligations are attribution (RFO, VISE, 24 Wikimedia photographers), share-alike on the artwork (CC BY-SA 4.0), and the usual trademark/non-free-logo caveat for real Croatian brands. Details and residual risks below.

---

## 1. What ships (inventory)

`mod\` contains **1,093 files, 512.43 MB**:

| Type | Count | Notes |
|---|---:|---|
| `.dgtex` | 1,070 | 506.78 MB; 12 folders under `mods\textures\real-croatia\`; 0 duplicate SHA-256 |
| `.zdr` + `.ztyp` | 4 + 4 | 3D landmark addons in `mods\stream\real-croatia\addon\` (experimental/optional) |
| `.luau` | 4 | `real_croatia.luau`, `real_croatia_landmarks.luau`, `lib\real_croatia_places.luau`, `lib\user_real_croatia.luau` |
| installer | 2 | `Install.cmd`, `Install.ps1` |
| `.md` | 9 | `README.md`, `README_NAMES.md`, `TEXTURES_*.md` (dev reports, not in release zip) |

- **No** `.rpf`, `.ttpf`, `.ytd`, `.ydd`, `.dds`, `.exe`, `.dll`, `.bat` or archive files; no original game files.
- File names in `mod\` scanned for `euro_2020|fivem|gta5|gta_v|.ytd|.ydd|.dds|.rpf` â†’ **0 hits**.
- Release zip (`Real-Croatia-Overhaul-v0.1.zip`): 8 root docs + `mods\` (1,078 files) + `scripts\` (4 files) = **1,090 files**, built by `_tools\build_zip.py`; no previews, PNGs, dev reports, generators or reference material. See `GITHUB_REPO.md`.

---

## 2. Checks performed

| # | Check | Method | Result |
|---:|---|---|---|
| 1 | GTA V / GTA SA / FiveM reference downloads not used in shipped textures | Grepped all 85 generator files in `build\`, `tools\hr\`, `tools\3d\landmarks\` for `assets_sources|gta5|euro_2020|EURO 2020|.ytd|.ydd|.rpf|fm_tigrotto|plates_best|Croatia_home` | **0 hits.** Generators read only `assets_raw\` (brand logos, flags, 24 photos) and decoded RFO `.dgtex` sources |
| 2 | EURO 2020 kit not used | Same grep + manual review of `build\make_clothes.py`, `build\clothes_art.py` (logos are `brands:*` / `flags:*` from `assets_raw`; base sheets are RFO `jerseys/streetwear/shoes` decoded PNGs) | **Not used.** Only private reference previews exist in `build\preview_clothes\` (`_euro2020_kit_small.png`, `_Croatia_home.png`) â€” excluded from docs and zip |
| 3 | No downloaded GTA V textures in `mod\` | File-type + name scan of `mod\`; `.dgtex` keys all match stock/RFO slot inventory; `verify_*.py` reports | **Clean.** Only `.dgtex`, `.zdr`, `.ztyp`, `.luau`, `.md`, installer |
| 4 | Duplicates | SHA-256 over all 1,093 files in `mod\` | **0 duplicate groups** |
| 5 | 3D landmarks don't use OSM | Grepped `tools\3d\landmarks\*.py` for `osm|overpass`; read `3D_LANDMARKS.md` | **0 hits** â€” geometry 100 % procedural. OSM test artifacts live in `build\3d_test\` and are not shipped |
| 6 | RFO reuse | Reviewed RFO LICENSE + README (fetched 2027-01-01: `Copyright (c) 2026 ZBGC`, MIT) and RCO generators | **MIT-compliant**; attribution in `LICENSE`, `CREDITS.md`, README |
| 7 | VISE | Fetched `letilav0/VISE` LICENSE (`Copyright (c) 2026 letilav0`, MIT); checked `mod\` for VISE binaries | **No VISE binaries shipped**; tools used at build time only; credited |
| 8 | OpenRAGE | `tools\3d\openrage\...` (GPL-3.0-only) is in the workspace, not in `mod\` or release zip; no RCO code imports/links it | **Tool only, not redistributed** |
| 9 | Photo attribution | Mapped every photo path in generators (`make_billboards.py`, `make_roads.py`, `tools\hr\gen_phone.py`, `tools\3d\landmarks\*.py`) to `assets_raw\MANIFEST.csv` | **24 unique photos used**, all credited with author/license/URL in `CREDITS.md` Â§6.1 |
| 10 | Photo license breakdown | Counted licenses of the 24 used photos | CC BY-SA 4.0 Ã—11, CC BY-SA 3.0 Ã—1, CC BY-SA 2.0 Ã—2, CC BY 4.0 Ã—1, CC BY 2.0 Ã—5, CC0 Ã—3, PD Ã—1 |
| 11 | Share-alike handled | Checked `LICENSE` + `CREDITS.md` + README | Artwork released under **CC BY-SA 4.0**; code MIT; trademarks and game-derived parts excluded |
| 12 | Docs site assets clean | Reviewed every file copied to `release\docs\assets\` (38 previews + generated `phone_wallpapers.png`) | Only RCO outputs; `_euro2020_kit_small.png`, `_Croatia_home.png`, RFO contact sheets (`_sheet_*`, `rfo_*`), `sheet_small_gas.png` (RFO sources) and `logs\screen_*.png` excluded |
| 13 | Takedown process documented | README, CREDITS Â§10, DISCLAIMER | GitHub issue / maintainer contact; removal in next release |

---

## 3. What is allowed (summary)

| Material | License / status | What you may do | What you must do |
|---|---|---|---|
| RCO code â€” Luau scripts, installer, generators | **MIT** (`Â© 2027 Real Croatia Overhaul contributors`; RFO `Â© 2026 ZBGC`, VISE `Â© 2026 letilav0` under MIT) | Use, modify, redistribute, even commercially | Keep copyright + MIT notice |
| RCO original artwork â€” textures, 3D landmark geometry, docs/previews | **CC BY-SA 4.0** | Share, adapt, including commercially | Credit "Real Croatia Overhaul contributors" + photographers/authors from `CREDITS.md`, link licenses, state changes, license derivatives under CC BY-SA 4.0 |
| Wikimedia photos inside textures (24) | CC BY-SA (14), CC BY (6), CC0/PD (4) | As above; CC0/PD need nothing | Attribution for CC BY / CC BY-SA; share-alike for the CC BY-SA ones (covered by artwork CC BY-SA 4.0) |
| RFO-derived slot data, label hashes, config structure | **MIT** (RFO, ZBGC) | Reuse with notice | Credit ZBGC / Real Florida Overhaul; keep MIT notice |
| VISE (runtime, tools) | **MIT** (letilav0) â€” not shipped | Use VISE to run/rebuild | Credit letilav0/VISE; do not imply endorsement |
| OpenRAGE | GPL-3.0-only â€” tool only, not shipped | Use as a separate tool | Do not redistribute its binaries/code as part of RCO; no GPL obligation triggered for RCO code |
| Third-party trademarks, logos, crests, non-free Wikipedia logos | **Not licensed** â€” owners' property | Nominative reference in a non-commercial fan mod only | No commercial use, no implied endorsement; remove on rights-holder request |
| Game-derived textures/models (edited GTA VI textures, `.ztyp` from stock prop) | **Â© Rockstar Games / Take-Two** (not licensed here) | Personal offline use with an owned copy of the game | Do not sell, do not claim ownership, do not include game files |

**Project policy (not a license term):** RCO is non-commercial and free; do not sell it or put it behind a paywall. MIT/CC BY-SA technically permit commercial reuse of the code/artwork, but trademark and game-derived parts do not come with those rights.

---

## 4. Findings & residual risks

1. **RFO reuse (OK, MIT).** RCO reuses RFO's label hashes/config structure and texture keys/records, and some textures are re-composited from decoded RFO textures. MIT permits this with attribution; RFO's own notice says replaced textures are edited versions of the game's files and brand names belong to owners â€” RCO repeats that in `LICENSE` Â§3â€“4 and `CREDITS.md`. *No action needed.*
2. **CC BY-SA share-alike (handled).** 14 of the 24 used photos are CC BY-SA; textures containing them (billboards `croatia_airlines_bb2`, `htz_plitvice_bb1`, `htz_zlatni_rat_bb1`, `htz_dubrovnik_bb1`, `htz_hvar_road_bb`; road signs `karlovac_welcome_sign`, `pozega_welcome_mural`; landmark textures `arena_pula`, `zagreb_katedrala`, `sv_marko`; phone wallpapers `real_apps_vi_wp_neon_3`, `real_apps_vi_wp_sunset_2`, `real_apps_vi_wp_sunset_4`, `iphone18_burgundy*`, `iphone18_silver`, `real_apps_vi_tinder_background`) must be distributed under CC BY-SA 4.0 with the credits in `CREDITS.md`. This is stated in `LICENSE` Â§2, `CREDITS.md` Â§6.2 and both READMEs. *Note:* the CC BY-SA obligation covers the adapted artwork, not the whole mod's code.
3. **Non-free logos (residual risk, flagged).** Some brand/club logos were taken from Wikipedia as non-free ("fair use") files or from official brand websites (per `assets_raw/SOURCES.md`: ZABA, PBZ, INA, Dukat, Franck, Ledo, Croatia osiguranje, HNS, HOO, HT, HAC, Nova TV, HRT and others). They are not free-licensed; their presence in a publicly distributed pack relies on nominative, non-commercial fan use. This is the **largest legal uncertainty** in the release. Mitigation: clear takedown process (CREDITS Â§10, DISCLAIMER), no commercial framing, no claim of license. *Recommendation for v0.2:* replace non-free logos with own drawings / PD / CC0 / CC-BY equivalents or obtain permission; keep `assets_raw/` private.
4. **GTA V / FiveM / EURO 2020 reference material (clean, but do not publish).** `assets_sources\gta5\` (522 MiB of archives, 1,079+ extracted YTD/DDS textures, EURO 2020 kit, FM Tigrotto kits, Rimac/VHS-2/Rafale mods, paid items notes) is **private reference only**; licenses are unclear or explicitly prohibit modification/redistribution. Verified none of it is referenced by any generator or present in `mod\`. The two preview files `build\preview_clothes\_euro2020_kit_small.png` and `_Croatia_home.png` are reference images of that kit and **must not be published** (they are not in `docs\assets\` or the zip).
5. **OSM (not applicable in v0.1).** No OSM data is shipped; the OSM pipeline in `3D_PIPELINE.md` is research only. If future landmarks/buildings use OSM footprints, add "Â© OpenStreetMap contributors" (ODbL) and treat the derived database accordingly.
6. **3D landmarks (experimental).** The four `.zdr`/`.ztyp` files are new addon models built with VISE's `stream_prop.py` on a stock camera-prop donor; the `.ztyp` is a patched copy of the donor archetype (bounds/LOD distances), i.e. game-derived data. Not confirmed in-game; marked experimental/optional in README, CHANGELOG and the docs site. At packaging time the addons were still being polished by another agent (`E:\suspect\native` â€” read-only for this audit).
7. **Fonts.** Only rendered glyphs of Windows system fonts (Arial, Bahnschrift, Georgia, Bookman Old Style, Impact, Segoe Script) appear in textures; no font files are redistributed.
8. **Personal data.** Release docs contain no usernames, local user paths, save data or logs; the only Windows path mentioned is the product's default install target `E:\suspect\native`.

---

## 5. Files NOT to publish (keep private / out of git and zip)

| Path | Why |
|---|---|
| `assets_sources\gta5\**` | GTA5-Mods / GTAinside / FiveM / FM Tigrotto / EURO 2020 downloads; licenses unclear, explicitly non-redistributable; includes extracted GTA V YTD/DDS and Rockstar-derived assets |
| `assets_raw\**` (entire folder, 140 MB) | Private reference library: contains non-free (fair use) Wikipedia logos, official-site logos, 118 photos of which only 24 are used; publish only the credits (already in `CREDITS.md`), not the raw library |
| `build\preview_clothes\_euro2020_kit_small.png`, `_Croatia_home.png`, `_sheet_*.png`, `_grid_057.png`, `_preview.png`, `_assets_*.png` | Reference/preview images of RFO originals or the EURO 2020 kit; not cleared for redistribution |
| `build\preview_billboards\rfo_*`, `build\preview_gas\rfo_*` / `grid\rfo_*` / `sheet_small_gas.png` / `sheet_more_gas.png`, `build\preview_banks\rfo_*`, `build\preview_maps_phone\real-*` (RFO source decodes), `build\preview_roads\` RFO sources, `build\preview_storefronts\rfo_sheet_*` / `decoded_sheet_*` | Decoded RFO textures (MIT, but US-brand artwork and game-derived; not needed publicly). **Exception:** the four comparison sheets `build\preview_roads\final\audit_roads_1..4.png` are published as `docs\assets\roads_audit_1..4.png` â€” they show RFO originals (Â© ZBGC, MIT) beside RCO's replacements and are covered by the RFO notice in `LICENSE`/`CREDITS.md` |
| `build\` generators & intermediates (`pngs_*`, `src_png`, `brand_pngs`, JSON inventories, `3d_test\`, `3d_landmarks\out`, `objs`, `atlases`) | Dev artifacts; may contain RFO-decoded material and local paths. Publish generators selectively only after a separate review |
| `tools\3d\openrage\**` | OpenRAGE GPL-3.0 binaries â€” third-party tool, do not redistribute in this repo |
| `tools\vise_stream\**`, `tools\rfo_ref\**`, `tools\stream-prop\**` | Third-party tool copies / RFO reference files (MIT, but keep as local copies; link upstream instead) |
| `tools\hr\**`, `tools\3d\landmarks\**`, `tools\3d\*.py` | Build tooling (optional to publish later; not in release) |
| `logs\screen_*.png`, `logs\**` | Game/menu screenshots and logs (contain local paths / user data) |
| `test_state\**` | Backups of `E:\suspect` state, saves, disabled RFO files |
| `release\_tools\**`, `release\_frag*` | Internal helper scripts (not part of the mod); keep out of the public repo or move to `scripts/dev/` after review |
| `E:\suspect\**` | The user's game folder â€” never copy or publish |

Everything else in `release\` (`README.md`, `README.hr.md`, `CREDITS.md`, `LICENSE`, `DISCLAIMER.md`, `CHANGELOG.md`, `AUDIT.md`, `GITHUB_REPO.md`, `Install.cmd`, `Install.ps1`, `docs\`, the zip) is publish-ready. `AUDIT.md` can be published too â€” it documents compliance; remove nothing from it.

---

## 6. GitHub CLI status

`gh` **is installed and authenticated**: `gh version 2.106.1 (2026-12-04)`, logged in to **github.com** as **`nekiklokan`** (keyring, scopes `gist`, `read:org`, `repo`, `workflow`). No repository was created and nothing was pushed (per instructions). See `GITHUB_REPO.md` for the ready-to-paste description, topics and publish checklist.
