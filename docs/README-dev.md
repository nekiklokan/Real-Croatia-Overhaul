# docs/ — GitHub Pages site (developer notes)

`index.html` (English, `<html lang="en">`) and `hr.html` (Croatian, `<html lang="hr">`) are two single static pages that share the same structure, inline CSS, anchors and images: **no JavaScript**, no external fonts or CDNs. Both work when opened from disk (`file://`) and from GitHub Pages (Settings → Pages → branch `main`, folder `/docs`; `.nojekyll` is included). `index.html` is the primary page served at the Pages root; `hr.html` is the Croatian version.

## Language switch

- The header nav and the footer on both pages carry a plain two-link switch: "English" points to `index.html`, "Hrvatski" points to `hr.html`.
- The link to the current page has `aria-current="page"` (styled as the active pill in the header and underlined in the footer). Both links carry `lang` and `hreflang`.
- There is no JavaScript and no language redirect: the switch is just `<a href="index.html">` and `<a href="hr.html">` links, so it also works from `file://`.

## Files

| File | Language | Role |
|---|---|---|
| `index.html` | English (`lang="en"`) | Primary page, served at the Pages root |
| `hr.html` | Croatian (`lang="hr"`) | Croatian version |
| `assets/` | — | The same 39 previews on both pages |
| `.nojekyll` | — | Tells GitHub Pages to serve the folder as-is |

## Keeping the translations in sync

The two pages are translated copies of each other, not generated from a template. When you change one, make the same change in the other:

- Same IDs/anchors, class names, element order and image files (`assets/*`). A structural comparison of the two bodies should show no tag differences.
- Same facts and numbers: 392 names / 589 labels, 1,070 textures / 506.8 MB / 12 categories (the Croatian page writes `1.070` and `506,8 MB`), 4 landmarks, VISE 1.2.6, Suspect Native 3.3.0 tested, GTA VI 1.0.2.1, MIT code / CC BY-SA 4.0 artwork, same repository, release and issues URLs.
- Brand names, file paths, code blocks, commands and URLs are not translated. Croatian proper names keep their diacritics (Split, Zagreb, Rijeka, Osijek, Varaždinska, Splitsko-dalmatinska, Dubrovačko-neretvanska, Konzum, INA, ZABA, Kraš, Ožujsko…).
- Launcher wording stays generic: "(VODKA, Suspect Native or your own launcher)" on the English page, "(VODKA, Suspect Native ili svoj launcher)" on the Croatian page. Do not name a specific `.bat` launcher file.
- Kicker labels use the same pattern on both pages: the page's own language first, the other language after the slash (`01 Map / Karta` on the English page, `01 Mapa / The map` on the Croatian page).
- Number formatting follows the page language: `1,070` and `506.8 MB` in English, `1.070` and `506,8 MB` in Croatian.

The pages use system fonts only (`Palatino Linotype`/Georgia for display, `system-ui` for body, `ui-monospace` for labels) and a navy/red/white palette with an inline SVG checker crest (`#rco-crest` symbol defined at the top of `<body>`). The language-switch styles are the `.lang` rules next to the nav CSS and `.footnav a[aria-current="page"]` in the footer CSS.

## Updating the repository URL

Both pages link to GitHub for the READMEs, `CREDITS.md`, `LICENSE`, `DISCLAIMER.md`, issues and releases using the repository URL `https://github.com/nekiklokan/Real-Croatia-Overhaul`. If the repo moves, replace that base URL in `index.html` and `hr.html` (search for `github.com/nekiklokan/Real-Croatia-Overhaul`).

## Page structure

Anchors are identical on both pages: `#vrh`, `#mapa`, `#mijenja`, `#galerija`, `#instalacija`, `#krediti`, `#odricanje`, plus `#sadrzaj` (skip-link target) and `#rco-crest` (SVG symbol). The English and Croatian section names below refer to the same anchor on each page.

| Section | Anchor | Contents |
|---|---|---|
| Hero | `#vrh` | Wordmark, tagline, buttons, meta chips, "passport" card with counts |
| Map / Mapa | `#mapa` | `assets/map.png`, Leonida → Croatia list, 14 county chips, map facts |
| What changes / Što mijenja | `#mijenja` | Bento cards, 12-category texture table inside `<details>`, landmark warning |
| Gallery / Galerija | `#galerija` | CSS-columns masonry with all 39 previews and captions |
| How to install / Kako instalirati | `#instalacija` | Steps, requirements, RFO note, uninstall, optional tweaks and manual install inside `<details>` |
| Credits / Krediti | `#krediti` | Attribution cards |
| Disclaimer / Odricanje | `#odricanje` | Fan-project disclaimer |
| Footer | — | Checker strip, language links, project links, © 2027 RCO contributors · MIT code / CC BY-SA artwork |

The map image (`assets/map.png`) is the concept map with real Croatian county plates (Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska, Dubrovačko-neretvanska). In the mod, the 16 county label slots carry 13 real counties + Grad Zagreb; the captions and the county chips under `#mapa` on both pages match that.

## Where the images in `assets/` come from

All previews are generated from RCO's own outputs (no game screenshots). To refresh them, regenerate the previews in `build/` and re-run the copy step. All 39 files are used by both `index.html` and `hr.html` (the map appears twice: in `#mapa` and in the gallery).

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

`assets/` is ~23 MB (39 files). Keep new images compressed (PNG `optimize=True` or JPEG/WebP) and prefer existing previews over new screenshots. Gallery `<img>` tags carry `width`/`height` attributes, `loading="lazy"` and `decoding="async"`; add new items as `<figure class="gitem">` blocks inside `.masonry` on both pages, with translated `alt` text and captions.
