# GitHub publication kit — Real Croatia Overhaul

Metadata, commands and checklist for publishing RCO. Update this file whenever the repository settings, release or website change.

## 0. Current status (2027-01-01)

- **Repository:** <https://github.com/nekiklokan/Real-Croatia-Overhaul> — exists, **private**, default branch `main`, `gh` authenticated as `nekiklokan`.
- **Release:** tag `v0.1` — "Real Croatia Overhaul v0.1", assets `Real-Croatia-Overhaul-v0.1.zip` and `Real-Croatia-Overhaul-v0.1.zip.sha256`.
- **README / site:** `README.md`, `README.hr.md` and `docs/index.html` use RCO's own identity (Croatian-first site, "Leonida govori hrvatski", navy/red/white, checker crest). The site is static and works from `file://`.
- **GitHub Pages:** not enabled. Pages on a private repository needs a paid plan; the site works locally from `docs/index.html`. Enable Pages only if the repo becomes public (`/docs` on `main`).
- **Repo description / topics:** set with `gh repo edit` (see §1). Homepage is left empty until Pages is live.
- **Clean-install test (2027-01-01):** fresh Suspect Native 3.3.0 + stock VISE 1.2.6 (no RFO, no other mods, default `vise.ini`): `Install.cmd` from the release zip installed 1,084 files, the save loaded, 589 labels 0 failed, 1,070 textures indexed, 4 addons registered, F9 placed 2 landmarks. Uninstall removed everything. RCO has no RFO dependency.
- **Zip vs. repo:** the release zip matches the current `main` (1,090 files, rebuilt by `release/_tools/build_zip.py` and re-uploaded with `--clobber`).

---

## 1. Repository metadata (copy-paste)

- **Description** (≤ 350 chars):

  > Real Croatia Overhaul (RCO) — Croatian place names, brands, billboards, storefronts, signs, plates, police, phone apps, clothes and 3D landmarks for GTA VI (1.0.2.1) on VISE. 392 names, 1,070 textures, installer with automatic RFO conflict handling. Fan-made, offline, non-commercial.

  Shorter alternative:

  > Leonida govori hrvatski: 392 Croatian place names, 1,070 textures and 3D landmarks for GTA VI on VISE. Fan-made, offline, non-commercial.

- **Website (homepage):** `https://nekiklokan.github.io/Real-Croatia-Overhaul/` (only after Pages is enabled on a public repo)
- **Topics** (GitHub allows up to 20; 14 recommended):

  ```text
  gta6, gtavi, grand-theft-auto-vi, vise, suspect-native, croatia, hrvatska, mod, overhaul, gta-mod, lua, luau, texture-pack, fan-made
  ```

- **License (GitHub license picker):** MIT if GitHub asks (the `LICENSE` file itself explains that code is MIT, original artwork is CC BY-SA 4.0, and trademarks/game-derived parts are excluded).
- **Features:** Issues ON (bug reports and takedown requests), Discussions optional, Wiki OFF, Sponsorships OFF.

Command:

```powershell
gh repo edit nekiklokan/Real-Croatia-Overhaul `
  --description "Real Croatia Overhaul (RCO) - Croatian place names, brands, billboards, storefronts, signs, plates, police, phone apps, clothes and 3D landmarks for GTA VI (1.0.2.1) on VISE. 392 names, 1,070 textures, installer with automatic RFO conflict handling. Fan-made, offline, non-commercial." `
  --add-topic gta6 --add-topic gtavi --add-topic grand-theft-auto-vi --add-topic vise `
  --add-topic suspect-native --add-topic croatia --add-topic hrvatska --add-topic mod `
  --add-topic overhaul --add-topic gta-mod --add-topic lua --add-topic luau `
  --add-topic texture-pack --add-topic fan-made
```

---

## 2. Release notes

The ready-to-paste body lives in [`RELEASE_NOTES.md`](RELEASE_NOTES.md) (tag `v0.1`, title "Real Croatia Overhaul v0.1", asset `Real-Croatia-Overhaul-v0.1.zip` + `.sha256`). To refresh the published release text without touching the asset:

```powershell
gh release edit v0.1 --title "Real Croatia Overhaul v0.1" --notes-file RELEASE_NOTES.md
```

The v0.1 notes already cover the real Croatian counties (13 counties + Grad Zagreb in 16 slots), the installer's RFO conflict handling, the brand logos and fonts, and the in-game tests of the 3D landmarks.

---

## 3. Publish checklist

Done:

- [x] Clean repo folder (`repo_stage`): docs, installer, READMEs, credits, license, audit. No `assets_raw/`, `assets_sources/`, `build/`, `tools/`, `logs/`, `test_state/`, `release/_tools/` or zip in git.
- [x] Repo created and pushed (`main`).
- [x] Release `v0.1` published with the zip and `.sha256`.
- [x] Build source published under `tools\` (86 Python generators, code only; inputs and previews stay private).

Still to do (when going public):

- [x] Set the repo description and topics with `gh repo edit` (homepage stays empty until Pages is live).
- [ ] **GitHub Pages** (public repo only, or with a paid plan): Settings → Pages → Source: *Deploy from a branch* → branch `main`, folder `/docs`. `docs/.nojekyll` is included.
- [x] Refresh `Real-Croatia-Overhaul-v0.1.zip` with `release/_tools/build_zip.py` so the READMEs, installer and mod inside the zip match `main`, then `gh release upload v0.1 ... --clobber`.
- [ ] Make the repository public (only after the user confirms).
- [ ] Verify: README images load on GitHub (`docs/assets/...`), the Pages site loads `docs/index.html`, the release asset downloads and unzips with `Install.cmd` at its root.

Never commit (see `AUDIT.md` §5): `assets_sources/`, `assets_raw/`, `assets_src/fonts/`, `build/` previews and intermediates, `tools/3d/openrage/`, `tools/vise_stream/`, `tools/rfo_ref/`, `logs/`, `test_state/`, `release/_tools/`, the zip, `E:\suspect`. (The Python generators in `repo_stage/tools/` are published on purpose.)

---

## 4. GitHub CLI status

- `gh` installed: **yes** — `gh version 2.106.1 (2026-12-04)`.
- Authenticated: **yes** — account **`nekiklokan`** on github.com (keyring), token scopes `gist`, `read:org`, `repo`, `workflow`.
- Repo `nekiklokan/Real-Croatia-Overhaul`: exists, private, default branch `main`.

---

## 5. Site notes

- `docs/index.html` is a single static page in Croatian: inline CSS, **no JavaScript**, no external fonts or CDNs; works from `file://` and GitHub Pages.
- Structure: hero (wordmark, "Leonida govori hrvatski.", download/install/GitHub buttons, RCO "passport" card) → `#mapa` (concept map + Leonida → Croatia table + county chips) → `#mijenja` ("Što mijenja" bento cards and the 12-category texture table in a `<details>`) → `#galerija` (CSS masonry with all 39 previews and captions) → `#instalacija` (steps, requirements, RFO note, uninstall, optional tweaks) → `#krediti` → `#odricanje` → footer.
- All 39 files in `docs/assets/` are referenced (map appears in the map section and in the gallery). `docs/README-dev.md` lists where each preview comes from.
- Photo credits and RFO attribution: `CREDITS.md`, `LICENSE`, and the credits/disclaimer sections on the page.
