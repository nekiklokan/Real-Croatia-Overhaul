# RCO build sources

Python source code for building the Real Croatia Overhaul textures and 3D landmarks.
Licensed under the MIT License (see the root `LICENSE`).

| Folder | What it builds |
|---|---|
| `build/` | Texture generators and verifiers: brands (`make_brands.py`, `brand_layout.py`, `brand_fonts.py`), billboards (`make_billboards.py`, `bb_art.py`), storefronts (`make_storefronts.py`), clothes (`make_clothes.py`, `clothes_art.py`), roads (`make_roads.py`, `roads_lib.py`), shared DGTEX encoder helpers (`rco_tex.py`), previews and reports |
| `hr/` | Map, phone, plates and police textures: `gen_map.py`, `gen_phone.py`, `gen_phone2.py`, `gen_plates.py`, `gen_police.py`, `gen_police_cars.py`, `build_dgtex.py`, shared helpers and verifiers |
| `3d/landmarks/` | Procedural 3D landmarks: `kit.py`, `arena.py`, `katedrala.py`, `palaca.py`, `sv_marko.py`, `build_landmarks.py`, `patch_typ_bounds.py`, `texutil.py`, `render_preview.py` |

## What these scripts need (not in this repository)

The scripts are the exact generators that produced `mods\textures\real-croatia` and
`mods\stream\real-croatia`. They are not one-click reproducible on a clean machine because
the inputs are third-party or private material:

- the user's own GTA VI dump (`C:\GTAVI_DUMP` in these copies; change it to your own game folder) and decoded RFO textures (RFO is MIT);
- `assets_raw/` — brand logos, flags, coats of arms and Wikimedia Commons photos (several logos are non-free trademarks, so they are not redistributed here);
- `assets_src/fonts/` — open-source Google Fonts (OFL 1.1 / Apache 2.0) used for brand typography;
- `tools/vise_stream` helpers from VISE (MIT);

Local paths such as `E:\real_croatia_overhaul` appear in the scripts as the author's
working folder; change them to your own checkout if you rebuild. Outputs go to `build/`
(previews, PNG intermediates, decode reports) and `mod/`.

No game files are included. Replaced textures and models are edited versions of the game's
own files; brand names and logos belong to their owners. Fan-made, non-commercial, offline
single-player use only. See `../AUDIT.md` and `../CREDITS.md`.
