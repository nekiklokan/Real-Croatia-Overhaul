# GitHub publication kit â€” Real Croatia Overhaul

Ready-to-paste metadata and a checklist for publishing RCO. **Nothing has been created or pushed** (no `gh repo create`, no `git push`).

---

## 1. Repository metadata (copy-paste)

- **Suggested repo name:** `Real-Croatia-Overhaul`
- **Suggested URL:** `https://github.com/nekiklokan/Real-Croatia-Overhaul` (signed-in `gh` account: `nekiklokan`)
- **About / description** (â‰¤ 350 chars, pick one):

  > Real Croatia Overhaul â€” Croatian place names, brands, billboards, signs, plates, police, phone apps, clothes and 3D landmarks for GTA VI (1.0.2.1) via VISE. Fan-made, offline, non-commercial.

  Shorter:

  > Leonida becomes Croatia: names, 1,070 textures and 3D landmarks for GTA VI on VISE (Suspect Native).

- **Website:** the GitHub Pages URL once enabled, e.g. `https://nekiklokan.github.io/Real-Croatia-Overhaul/`
- **Topics** (GitHub allows up to 20; recommended 12â€“14):

  ```text
  gta6, gtavi, grand-theft-auto-vi, vise, suspect-native, croatia, hrvatska, mod, overhaul, gta-mod, lua, luau, texture-pack, fan-made
  ```

  (Minimal set requested: `gta6`, `gtavi`, `vise`, `croatia`, `mod`, `overhaul`.)
- **License (GitHub license picker):** choose **MIT License** for the repo so GitHub detects `LICENSE`; the file itself explains that artwork is CC BY-SA 4.0 and trademarks/game-derived parts are excluded.
- **Features:** Issues ON (for bug reports and takedown requests), Discussions optional, Wiki OFF, Sponsorships OFF.

---

## 2. Ready-to-paste release notes (v0.1)

**Tag:** `v0.1` Â· **Title:** `Real Croatia Overhaul v0.1 â€” first preview` Â· **Asset:** `Real-Croatia-Overhaul-v0.1.zip`

```markdown
First public preview of Real Croatia Overhaul (RCO) for GTA VI 1.0.2.1 on VISE 1.2.6
(tested on Suspect Native 3.3.0). Leonida becomes Croatia: Split = Vice City,
Zagreb = Ambrosia, Velika Gorica = Belville, Rijeka = Port Gellhorn, Osijek = Millport.

## What's inside
- **392 place-name entries / 589 labels**: counties, cities, neighbourhoods, islands,
  waters, parks, venues, streets, highways A1â€“A11, bridges, 216 brand POIs (56 brands).
- **1,070 textures (~507 MB) in 12 categories**: billboards 112, brands 102,
  clothes 221, landmarks 4, map 106, phone 64, phone2 21, plates 93, police 26,
  police-cars 197, roads 16, storefronts 108.
- **4 3D landmarks (experimental, optional)**: Arena Pula, Zagreb Cathedral,
  Diocletian's Palace, St. Mark's Church. Press F9 in game to place the next one.
- **Installer / uninstaller**: Install.cmd â†’ E:\suspect\native; manifest-based
  uninstall; no .rpf/.ttpf, save or other mod is touched.

## Requirements
- GTA VI 1.0.2.1 (offline story mode), VISE 1.2.6, Suspect Native 3.0+.
  Tested on Suspect Native 3.3.0 + VISE 1.2.6.
- Do NOT run Real Florida Overhaul (RFO) at the same time â€” same label hashes and
  texture keys. Disable/remove RFO first (see README).

## Install
1. Close the game.
2. Extract the zip, double-click Install.cmd, choose Install [I].
3. Start the game. Uninstall: Install.cmd â†’ Uninstall [U].

## Known limitations
- 3D landmarks are experimental and optional: not confirmed in-game, no real
  collision, no heading on spawn, stock specular/bump slots, patched archetype
  bounds. The addons were still being polished when v0.1 was packaged.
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

Full details: README.md Â· CREDITS.md Â· LICENSE Â· CHANGELOG.md Â· AUDIT.md
```

---

## 3. Publish checklist (when the user says go)

1. **Create a clean repo folder** (do not push `E:\real_croatia_overhaul` as-is). Suggested tracked files:
   ```text
   .gitignore
   LICENSE
   README.md
   README.hr.md
   CREDITS.md
   DISCLAIMER.md
   CHANGELOG.md
   AUDIT.md
   Install.cmd
   Install.ps1
   docs/                 (index.html, .nojekyll, README-dev.md, assets/)
   mods/                 â† copy of E:\real_croatia_overhaul\mod\mods
   scripts/              â† copy of E:\real_croatia_overhaul\mod\scripts
   ```
   Note: `mods/` is ~517 MB of binary `.dgtex`/`.zdr`; GitHub warns above 50 MB per file
   (largest `.dgtex` is ~1.4 MB, fine) and recommends repos under 1 GB / 5 GB â€” 517 MB
   is workable, but if repo size matters, publish only the docs/code/installer and
   attach the full pack as the release zip asset. Either way, attach the zip.
2. **Never commit** anything listed in `AUDIT.md` Â§5: `assets_sources/`, `assets_raw/`,
   `build/`, `tools/`, `logs/`, `test_state/`, `release/_tools/`, `PRIJEDLOG.md` drafts
   with local paths (only if reviewed), or `E:\suspect`.
3. Suggested `.gitignore`:
   ```gitignore
   # private reference material â€” never publish
   assets_raw/
   assets_sources/
   tools/
   build/
   logs/
   test_state/
   release/_tools/
   *.zip
   __pycache__/
   *.pyc
   # keep docs assets, ignore stray screenshots
   *.log
   ```
   (Keep the release zip out of git history; upload it as a release asset. If you want
   the generators public later, review them separately first.)
4. `gh repo create nekiklokan/Real-Croatia-Overhaul --public --source <clean-folder> --push` (only after approval), then set description/topics/homepage:
   ```powershell
   gh repo edit nekiklokan/Real-Croatia-Overhaul --description "Real Croatia Overhaul â€” Croatian place names, brands, billboards, signs, plates, police, phone apps, clothes and 3D landmarks for GTA VI (1.0.2.1) via VISE. Fan-made, offline, non-commercial." --add-topic gta6 --add-topic gtavi --add-topic vise --add-topic suspect-native --add-topic croatia --add-topic hrvatska --add-topic mod --add-topic overhaul --add-topic luau --add-topic texture-pack --add-topic fan-made
   ```
5. **GitHub Pages:** Settings â†’ Pages â†’ Source: *Deploy from a branch* â†’ branch `main`, folder `/docs`. `docs/.nojekyll` is included so files starting with `_` (none currently) are served.
6. **Release:** `gh release create v0.1 "release\Real-Croatia-Overhaul-v0.1.zip" --title "Real Croatia Overhaul v0.1" --notes-file release\RELEASE_NOTES.md` (the block in Â§2 saved as a file).
7. **Check after publishing:** repo renders README images (`docs/assets/...`), Pages site loads `docs/index.html`, release asset downloads and unzips with `Install.cmd` at root.

---

## 4. GitHub CLI status

- `gh` installed: **yes** â€” `gh version 2.106.1 (2026-12-04)`
- Authenticated: **yes** â€” account **`nekiklokan`** on github.com (keyring), token scopes `gist`, `read:org`, `repo`, `workflow`
- No repo created, no push performed.

---

## 5. Site notes

- `docs/index.html` is fully static: inline CSS, no JavaScript, no external fonts or CDNs, works from `file://` and GitHub Pages.
- All images referenced by `index.html` are in `docs/assets/` (39 files, ~23 MB). Preview images are generated from RCO textures/models; the `roads_audit_*` sheets also show RFO originals (MIT, credited).
- `docs/README-dev.md` lists the image sources inside `build/` for regenerating the site.
