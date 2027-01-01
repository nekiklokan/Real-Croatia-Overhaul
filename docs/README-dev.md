# docs/ â€” GitHub Pages site (developer notes)

`index.html` is a single static page: inline CSS, **no JavaScript**, no external fonts
or CDNs. It works when opened from disk (`file://`) and from GitHub Pages
(Settings â†’ Pages â†’ branch `main`, folder `/docs`; `.nojekyll` is included).

## Updating the repository URL

The page links to GitHub for `README`, `CREDITS.md`, `LICENSE`, issues and releases
using the placeholder repository URL `https://github.com/nekiklokan/Real-Croatia-Overhaul`.
If the repo lives elsewhere, replace that base URL in `index.html` (search for
`github.com/nekiklokan/Real-Croatia-Overhaul`).

## Where the images in `assets/` come from

All previews are generated from RCO's own outputs (no game screenshots). To refresh
them, regenerate the previews in `build/` and re-run the copy step.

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

- `build/preview_clothes/_euro2020_kit_small.png`, `_Croatia_home.png`, `_sheet_*.png`,
  `_assets_*.png` â€” reference/RFO previews (private GTA V reference kit; not cleared).
- `build/preview_gas/sheet_small_gas.png`, `sheet_more_gas.png`, `grid/rfo_*`,
  `rfo_*` previews of RFO originals, `preview_maps_phone/real-*` â€” RFO source decodes.
- `logs/screen_*.png` â€” game/menu screenshots.
- Anything from `assets_sources/`, `assets_raw/`, `tools/` or `test_state/`.

See `../AUDIT.md` Â§5 for the full exclusion list.

## Size

`assets/` is ~23 MB (39 files). Keep new images compressed (PNG `optimize=True` or
JPEG/WebP) and prefer existing previews over new screenshots.
