# docs/ — GitHub Pages site (developer notes)

`index.html` is a single static page: inline CSS, **no JavaScript**, no external fonts or CDNs. It works when opened from disk (`file://`) and from GitHub Pages (Settings → Pages → branch `main`, folder `/docs`; `.nojekyll` is included).

The page is in Croatian (`<html lang="hr">`). It uses system fonts only (`Palatino Linotype`/Georgia for display, `system-ui` for body, `ui-monospace` for labels) and a navy/red/white palette with an inline SVG checker crest (`#rco-crest` symbol defined at the top of `<body>`).

## Updating the repository URL

The page links to GitHub for the READMEs, `CREDITS.md`, `LICENSE`, `DISCLAIMER.md`, issues and releases using the repository URL `https://github.com/nekiklokan/Real-Croatia-Overhaul`. If the repo moves, replace that base URL in `index.html` (search for `github.com/nekiklokan/Real-Croatia-Overhaul`).

## Page structure

| Section | Anchor | Contents |
|---|---|---|
| Hero | `#vrh` | Wordmark, tagline, buttons, meta chips, "passport" card with counts |
| Mapa | `#mapa` | `assets/map.png`, Leonida → Croatia list, 14 county chips, map facts |
| Što mijenja | `#mijenja` | Bento cards, 12-category texture table inside `<details>`, landmark warning |
| Galerija | `#galerija` | CSS-columns masonry with all 39 previews and captions |
| Kako instalirati | `#instalacija` | Steps, requirements, RFO note, uninstall, optional tweaks inside `<details>` |
| Krediti | `#krediti` | Attribution cards |
| Odricanje | `#odricanje` | Fan-project disclaimer |
| Footer | — | Checker strip, links, © 2027 RCO contributors · MIT code / CC BY-SA artwork |

The map image (`assets/map.png`) is the concept map with real Croatian county plates (Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska, Dubrovačko-neretvanska). In the mod, the 16 county label slots carry 13 real counties + Grad Zagreb; the captions and the county chips under `#mapa` match that.

## Where the images in `assets/` come from

All previews are generated from RCO's own outputs (no game screenshots). To refresh them, regenerate the previews in `build/` and re-run the copy step. All 39 files are used by `index.html`.

| `assets/` file | Source in the workspace |
|---|---|
| `map.png` | `mapa_hrvatska_prijedlog.png` |
| `landmarks.png` | `build/3d_landmarks/previews/contact_sheet.png` |
| `brands_1..4.png` | `build/preview_brands/preview_1..4.png` |
| `billboards_1..4.png` | `build/preview_billboards/our_big_1..4.png` |
| `billboards_custom_1..2.png`, `billboards_far.png` | `build/preview_billboards/our_custom_1..2.png`, `our_far.png` |
| `storefronts_1..9.png` | `build/preview_storefronts/new_sheet_1..9.png` |
| `clothes_jerseys_1..2.png` | `build/preview_clothes/_out_jerseys_1..2.png` |
| `clothes_streetwear_1..2.png` | `build/preview_clothes/_final_streetwear_1..2.png` |
| `clothes_shoes.png` | `build/preview_clothes/_final_shoes.png` |
| `roads_audit_1..4.png` | `build/preview_roads/final/audit_roads_1..4.png` (RFO original vs RCO, RFO MIT) |
| `roads_karlovac.png`, `roads_osijek.png`, `roads_opatija.png`, `roads_vinkovci.png`, `roads_plitvice.png`, `roads_jadranska.png`, `roads_split_parking.png` | `build/preview_roads/final/decoded_*.png` |
| `phone_wallpapers.png` | built from `build/pngs_plates_police_phone/phone/hr_real_apps_vi_wp_*.png` and `hr_iphone18_*.png` |

## Do NOT add to `assets/`

- `build/preview_clothes/_euro2020_kit_small.png`, `_Croatia_home.png`, `_sheet_*.png`, `_assets_*.png` — reference/RFO previews (private GTA V reference kit; not cleared).
- `build/preview_gas/sheet_small_gas.png`, `sheet_more_gas.png`, `grid/rfo_*`, `rfo_*` previews of RFO originals, `preview_maps_phone/real-*` — RFO source decodes.
- `logs/screen_*.png` — game/menu screenshots.
- Anything from `assets_sources/`, `assets_raw/`, `assets_src/fonts/`, `tools/3d/openrage/`, `tools/vise_stream/`, `tools/rfo_ref/`, `build/` previews or `test_state/`. (The Python generator source under `tools/build`, `tools/hr` and `tools/3d/landmarks` is published in the repo on purpose.)

See `../AUDIT.md` §5 for the full exclusion list.

## Size

`assets/` is ~23 MB (39 files). Keep new images compressed (PNG `optimize=True` or JPEG/WebP) and prefer existing previews over new screenshots. Gallery `<img>` tags carry `width`/`height` attributes, `loading="lazy"` and `decoding="async"`; add new items as `<figure class="gitem">` blocks inside `.masonry`.
