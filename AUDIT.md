# AUDIT: Real Croatia Overhaul v0.1 (release readiness, licensing and source hygiene)

**Date:** 2027-01-01 · **Scope:** `E:\real_croatia_overhaul\mod\` (shipped pack), release docs, site and zip, generators in `build\`, `tools\hr\` and `tools\3d\landmarks\`, reference material in `assets_raw\` and `assets_sources\`. The audit itself did not modify `E:\suspect` or run the game. Load tests are recorded separately in `CHANGELOG.md`.

**Verdict:** the shipped pack contains no GTA V, FiveM or EURO 2020 reference material. The main obligations are attribution (RFO, VISE, 24 Wikimedia photographers), share-alike on the artwork (CC BY-SA 4.0) and the usual trademark and non-free-logo caveat for real Croatian brands. Details and residual risks below.

---

## 1. What ships (inventory)

`mod\` contains **1,093 files, 512.44 MB**:

| Type | Count | Notes |
|---|---:|---|
| `.dgtex` | 1,070 | 506.78 MB. 12 folders under `mods\textures\real-croatia\`. 0 duplicate SHA-256. |
| `.zdr` + `.ztyp` | 4 + 4 | 3D landmark addons in `mods\stream\real-croatia\addon\` (experimental, optional) |
| `.luau` | 4 | `real_croatia.luau`, `real_croatia_landmarks.luau`, `lib\real_croatia_places.luau`, `lib\user_real_croatia.luau` |
| installer | 2 | `Install.cmd`, `Install.ps1` |
| `.md` | 9 | `README.md`, `README_NAMES.md`, `TEXTURES_*.md` (dev reports, not in the release zip) |

- No `.rpf`, `.ttpf`, `.ytd`, `.ydd`, `.dds`, `.exe`, `.dll`, `.bat` or archive files. No original game files.
- A scan of `mod\` file names for `euro_2020|fivem|gta5|gta_v|.ytd|.ydd|.dds|.rpf` returned **0 hits**.
- Release zip (`Real-Croatia-Overhaul-v0.1.zip`): 8 root docs + `mods\` (1,078 files) + `scripts\` (4 files) = **1,090 files**. It is built by `_tools\build_zip.py` and contains no previews, PNGs, dev reports, generators or reference material.
- Repository source code (outside the zip): the four Luau scripts, `Install.cmd`/`Install.ps1`, the site in `docs\`, and **86 Python build generators** in `tools\` (`build\`, `hr\`, `3d\landmarks\`), MIT licensed. Input assets (game dump, logos, photos, fonts, RFO decoded sources) and build previews are not in the repo.

---

## 2. Checks performed

| # | Check | Method | Result |
|---:|---|---|---|
| 1 | GTA V, GTA SA and FiveM reference downloads not used in shipped textures | Grepped all 85 generator files in `build\`, `tools\hr\`, `tools\3d\landmarks\` for `assets_sources|gta5|euro_2020|EURO 2020|.ytd|.ydd|.rpf|fm_tigrotto|plates_best|Croatia_home` | **0 hits.** Generators read only `assets_raw\` (brand logos, flags, 24 photos) and decoded RFO `.dgtex` sources. |
| 2 | EURO 2020 kit not used | Same grep plus manual review of `build\make_clothes.py` and `build\clothes_art.py` (logos come from `brands:*` and `flags:*` in `assets_raw`, base sheets are decoded RFO `jerseys`, `streetwear` and `shoes` PNGs) | **Not used.** Only private reference previews exist in `build\preview_clothes\` (`_euro2020_kit_small.png`, `_Croatia_home.png`), and they are excluded from docs and zip. |
| 3 | No downloaded GTA V textures in `mod\` | File-type and name scan of `mod\`. All `.dgtex` keys match the stock/RFO slot inventory. `verify_*.py` reports checked. | **Clean.** Only `.dgtex`, `.zdr`, `.ztyp`, `.luau`, `.md` and the installer. |
| 4 | Duplicates | SHA-256 over all 1,093 files in `mod\` | **0 duplicate groups.** |
| 5 | 3D landmarks do not use OSM | Grepped `tools\3d\landmarks\*.py` for `osm|overpass`. Read `3D_LANDMARKS.md`. | **0 hits.** Geometry is 100% procedural. OSM test artifacts live in `build\3d_test\` and are not shipped. |
| 6 | RFO reuse | Reviewed RFO LICENSE and README (fetched 2027-01-01: `Copyright (c) 2026 ZBGC`, MIT) and the RCO generators | **MIT-compliant.** Attribution is in `LICENSE`, `CREDITS.md` and the READMEs. |
| 7 | VISE | Fetched the `letilav0/VISE` LICENSE (`Copyright (c) 2026 letilav0`, MIT). Checked `mod\` for VISE binaries. | **No VISE binaries shipped.** Tools were used at build time only and are credited. |
| 8 | OpenRAGE | `tools\3d\openrage\...` (GPL-3.0-only) is in the workspace, not in `mod\` or the release zip. No RCO code imports or links it. | **Tool only, not redistributed.** |
| 9 | Photo attribution | Mapped every photo path in generators (`make_billboards.py`, `make_roads.py`, `tools\hr\gen_phone.py`, `tools\3d\landmarks\*.py`) to `assets_raw\MANIFEST.csv` | **24 unique photos used.** All are credited with author, license and URL in `CREDITS.md` §6.1. |
| 10 | Photo license breakdown | Counted licenses of the 24 used photos | CC BY-SA 4.0 ×11, CC BY-SA 3.0 ×1, CC BY-SA 2.0 ×2, CC BY 4.0 ×1, CC BY 2.0 ×5, CC0 ×3, PD ×1 |
| 11 | Share-alike handled | Checked `LICENSE`, `CREDITS.md` and both READMEs | Artwork is released under **CC BY-SA 4.0**. Code is MIT. Trademarks and game-derived parts are excluded. |
| 12 | Docs site assets clean | Reviewed every file copied to `release\docs\assets\` (38 previews plus generated `phone_wallpapers.png`) | Only RCO outputs. `_euro2020_kit_small.png`, `_Croatia_home.png`, RFO contact sheets (`_sheet_*`, `rfo_*`), `sheet_small_gas.png` and `logs\screen_*.png` are excluded. |
| 13 | Takedown process documented | README, CREDITS §10, DISCLAIMER | GitHub issue or maintainer contact. Removal in the next release. |
| 14 | In-game load test | Launched Suspect Native 3.3.0 + VISE 1.2.6 with the full pack and 4 addons on save v630 | **Passed.** `WORLD loaded` → `STATE foot` stayed for 30+ s. `[RealCroatia]` 589 labels, 0 failed. `[RealCroatiaLandmarks]` ready. 4 addons registered, `map_types=48 failures=0`. Textures folder 2605 `.dgtex`. |
| 15 | Clean install, no RFO, no other mods | Fresh Suspect Native 3.3.0 + stock VISE 1.2.6 (manifest hashes verified, default `vise.ini`, unpatched `vise_core.dll`), release zip installed with `Install.cmd` | **Passed, no RFO dependency.** 1,084 files installed, 0 RFO conflicts. Save loaded, 589 labels (306 native, 283 gameui, 0 failed), 1,070 `.dgtex` indexed, 4 addons registered, F9 placed 2 models. Uninstall left no RCO files. |

---

## 3. What is allowed (summary)

| Material | License / status | What you may do | What you must do |
|---|---|---|---|
| RCO code: Luau scripts, installer, generators | **MIT** (`© 2027 Real Croatia Overhaul contributors`. RFO `© 2026 ZBGC`, VISE `© 2026 letilav0` under MIT) | Use, modify, redistribute, even commercially | Keep the copyright and MIT notice |
| RCO original artwork: textures, 3D landmark geometry, docs and previews | **CC BY-SA 4.0** | Share and adapt, including commercially | Credit "Real Croatia Overhaul contributors" and the photographers and authors from `CREDITS.md`, link licenses, state changes, license derivatives under CC BY-SA 4.0 |
| Wikimedia photos inside textures (24) | CC BY-SA (14), CC BY (6), CC0/PD (4) | As above. CC0 and PD need nothing. | Attribution for CC BY and CC BY-SA. Share-alike for the CC BY-SA ones (covered by artwork CC BY-SA 4.0). |
| RFO-derived slot data, label hashes, config structure | **MIT** (RFO, ZBGC) | Reuse with notice | Credit ZBGC / Real Florida Overhaul and keep the MIT notice |
| VISE (runtime, tools) | **MIT** (letilav0), not shipped | Use VISE to run or rebuild | Credit letilav0 / VISE. Do not imply endorsement. |
| OpenRAGE | GPL-3.0-only, tool only, not shipped | Use as a separate tool | Do not redistribute its binaries or code as part of RCO. No GPL obligation is triggered for RCO code. |
| Third-party trademarks, logos, crests, non-free Wikipedia logos | **Not licensed**, owners' property | Nominative reference in a non-commercial fan mod only | No commercial use, no implied endorsement, remove on rights-holder request |
| Game-derived textures and models (edited GTA VI textures, `.ztyp` from a stock prop) | **© Rockstar Games / Take-Two** (not licensed here) | Personal offline use with an owned copy of the game | Do not sell, do not claim ownership, do not include game files |

**Project policy (not a license term):** RCO is non-commercial and free. Do not sell it or put it behind a paywall. MIT and CC BY-SA technically permit commercial reuse of the code and artwork, but trademark and game-derived parts do not come with those rights.

---

## 4. Findings and residual risks

1. **RFO reuse (OK, MIT).** RCO reuses RFO's label hashes, config structure, texture keys and records. Some textures are re-composited from decoded RFO textures. MIT permits this with attribution. RFO's own notice says replaced textures are edited versions of the game's files and brand names belong to their owners. RCO repeats that in `LICENSE` §3–4 and `CREDITS.md`. *No action needed.*
2. **CC BY-SA share-alike (handled).** 14 of the 24 used photos are CC BY-SA. Textures containing them (billboards `croatia_airlines_bb2`, `htz_plitvice_bb1`, `htz_zlatni_rat_bb1`, `htz_dubrovnik_bb1`, `htz_hvar_road_bb`; road signs `karlovac_welcome_sign`, `pozega_welcome_mural`; landmark textures `arena_pula`, `zagreb_katedrala`, `sv_marko`; phone wallpapers `real_apps_vi_wp_neon_3`, `real_apps_vi_wp_sunset_2`, `real_apps_vi_wp_sunset_4`, `iphone18_burgundy*`, `iphone18_silver`, `real_apps_vi_tinder_background`) must be distributed under CC BY-SA 4.0 with the credits in `CREDITS.md`. `LICENSE` §2, `CREDITS.md` §6.2 and both READMEs state this. The CC BY-SA obligation covers the adapted artwork, not the whole mod's code.
3. **Non-free logos (residual risk, flagged).** Some brand and club logos come from Wikipedia as non-free ("fair use") files or from official brand websites. `assets_raw/SOURCES.md` lists ZABA, PBZ, INA, Dukat, Franck, Ledo, Croatia osiguranje, HNS, HOO, HT, HAC, Nova TV, HRT and others. The brand pass added logos from tommy.hr, tifon.hr, hzjz.hr, viro.hr and studenac.hr, plus Müller from Wikimedia Commons. These logos are not free-licensed. Their presence in a publicly distributed pack relies on nominative, non-commercial fan use. This is the **largest legal uncertainty** in the release. Mitigation: a clear takedown process (CREDITS §10, DISCLAIMER), no commercial framing and no claim of license. *Recommendation for v0.2:* replace non-free logos with own drawings or PD, CC0 and CC BY equivalents, or obtain permission. Keep `assets_raw/` private.
4. **GTA V, FiveM and EURO 2020 reference material (clean, but do not publish).** `assets_sources\gta5\` (522 MiB of archives, 1,079+ extracted YTD/DDS textures, EURO 2020 kit, FM Tigrotto kits, Rimac/VHS-2/Rafale mods, paid items notes) is **private reference only**. Its licenses are unclear or explicitly prohibit modification and redistribution. No generator references it and none of it is in `mod\`. The two preview files `build\preview_clothes\_euro2020_kit_small.png` and `_Croatia_home.png` are reference images of that kit and **must not be published**. They are not in `docs\assets\` or the zip.
5. **OSM (not applicable in v0.1).** No OSM data is shipped. The OSM pipeline in `3D_PIPELINE.md` is research only. If future landmarks or buildings use OSM footprints, add "© OpenStreetMap contributors" (ODbL) and treat the derived database accordingly.
6. **3D landmarks (experimental).** The four `.zdr` and `.ztyp` files are new addon models built with VISE's `stream_prop.py` on a stock camera-prop donor. The `.ztyp` is a patched copy of the donor archetype (bounds and LOD distances), so it is game-derived data. They were verified in game on Suspect Native 3.3.0 + VISE 1.2.6 (registered, spawned with F9, visible). README, CHANGELOG and the docs site still mark them experimental and optional because collision, spawn heading and material slots are limited.
7. **Fonts.** Text in textures is rendered with Windows system fonts (Arial, Georgia, Segoe UI, Impact, Bahnschrift and others) and open-source fonts from Google Fonts (SIL OFL 1.1 or Apache 2.0, see `assets_src/fonts/README.md`). Only rendered glyphs are shipped in the pack. No font files are in the zip or the public repo. If the font sources are ever published, include the OFL and Apache license texts.
8. **Personal data.** Release docs contain no usernames, local user paths, save data or logs. The only Windows path mentioned is the product's default install target `E:\suspect\native`.

---

## 5. Files NOT to publish (keep private, out of git and zip)

| Path | Why |
|---|---|
| `assets_sources\gta5\**` | GTA5-Mods, GTAinside, FiveM, FM Tigrotto and EURO 2020 downloads. Licenses are unclear or explicitly non-redistributable. Includes extracted GTA V YTD/DDS and Rockstar-derived assets. |
| `assets_raw\**` (entire folder, 140 MB) | Private reference library. Contains non-free (fair use) Wikipedia logos, official-site logos and 118 photos of which only 24 are used. Publish only the credits (already in `CREDITS.md`), not the raw library. |
| `assets_src\fonts\**` | Font binaries (OFL and Apache 2.0). Not needed in the pack. Publish only together with their license texts. |
| `assets_src\mapa_hrvatska_prijedlog_old_counties.png` | Older concept map with the previous county names. Private reference only. |
| `build\preview_clothes\_euro2020_kit_small.png`, `_Croatia_home.png`, `_sheet_*.png`, `_grid_057.png`, `_preview.png`, `_assets_*.png` | Reference or preview images of RFO originals or the EURO 2020 kit. Not cleared for redistribution. |
| `build\preview_billboards\rfo_*`, `build\preview_gas\rfo_*`, `grid\rfo_*`, `sheet_small_gas.png`, `sheet_more_gas.png`, `build\preview_banks\rfo_*`, `build\preview_maps_phone\real-*`, `build\preview_roads\` RFO sources, `build\preview_storefronts\rfo_sheet_*`, `decoded_sheet_*` | Decoded RFO textures (MIT, but US-brand artwork and game-derived, not needed publicly). **Exception:** the four comparison sheets `build\preview_roads\final\audit_roads_1..4.png` are published as `docs\assets\roads_audit_1..4.png`. They show RFO originals (© ZBGC, MIT) beside RCO's replacements and are covered by the RFO notice in `LICENSE` and `CREDITS.md`. |
| `build\` intermediates (`pngs_*`, `src_png`, `brand_pngs`, JSON inventories, `3d_test\`, `3d_landmarks\out`, `objs`, `atlases`) and `assets_src\mapa_hrvatska_prijedlog_old_counties.png` | Dev artifacts. They may contain RFO-decoded material, fonts and local paths. **The Python generator source is published in the repo under `tools\` (code only);** previews and intermediates stay private. |
| `tools\3d\openrage\**` | OpenRAGE GPL-3.0 binaries. Third-party tool, do not redistribute in this repo. |
| `tools\vise_stream\**`, `tools\rfo_ref\**`, `tools\stream-prop\**` | Third-party tool copies and RFO reference files (MIT, but keep as local copies and link upstream instead). |
| `tools\build\**`, `tools\hr\**`, `tools\3d\landmarks\**` (Python source) | **Published in the repo under `tools\`** (MIT, code only; local paths replaced with `C:\GTAVI_DUMP`). Not included in the release zip. Private stay: `tools\3d\openrage\**`, `tools\vise_stream\**`, `tools\rfo_ref\**`, `tools\stream-prop\**` and `tools\3d\*.py` outside `landmarks\`. |
| `logs\screen_*.png`, `logs\**` | Game and menu screenshots and logs. They contain local paths and user data. |
| `test_state\**` | Backups of `E:\suspect` state, saves and disabled RFO files. |
| `release\_tools\**`, `release\.unslop\**`, `release\_frag*` | Internal helper scripts and lint backups. Not part of the mod. Keep out of the public repo. |
| `E:\suspect\**` | The user's game folder. Never copy or publish. |

Everything else in `release\` (`README.md`, `README.hr.md`, `CREDITS.md`, `LICENSE`, `DISCLAIMER.md`, `CHANGELOG.md`, `AUDIT.md`, `Install.cmd`, `Install.ps1`, `docs\`, the zip) is published. `AUDIT.md` documents compliance. Internal-only (kept out of the public repo): `GITHUB_REPO.md`, `_tools\`, `.unslop\`.

---

## 6. GitHub status

`gh` **is installed and authenticated**: `gh version 2.106.1 (2026-12-04)`, logged in to **github.com** as **`nekiklokan`** (keyring, scopes `gist`, `read:org`, `repo`, `workflow`).

Repository: <https://github.com/nekiklokan/Real-Croatia-Overhaul> (**public**, branch `main`). Release `v0.1` carries `Real-Croatia-Overhaul-v0.1.zip` and its `.sha256`. GitHub Pages is live at <https://nekiklokan.github.io/Real-Croatia-Overhaul/> from `docs/` on `main` (`.nojekyll` included). The primary page `docs/index.html` is in English (`lang="en"`); the Croatian version is `docs/hr.html` (`lang="hr"`), reachable at <https://nekiklokan.github.io/Real-Croatia-Overhaul/hr.html>. Both pages share the same CSS, assets and anchors and carry a plain English / Hrvatski switch (no JavaScript). Repository topics cover GTA VI, VISE, modding, Croatia and texture overhaul.
