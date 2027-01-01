# Credits & Attribution — Real Croatia Overhaul (RCO) v0.1

Real Croatia Overhaul is a fan-made, non-commercial, offline single-player mod for
GTA VI (1.0.2.1) built on VISE. It would not exist without the work of the people
and communities listed here. Thank you!

- [Real Croatia Overhaul (RCO) v0.1](#real-croatia-overhaul-rco-v01)
- [1. Real Florida Overhaul (ZBGC) — MIT](#1-real-florida-overhaul-zbgc--mit)
- [2. VISE (letilav0) — MIT](#2-vise-letilav0--mit)
- [3. OpenRAGE — tool only (GPL-3.0)](#3-openrage--tool-only-gpl-30)
- [4. Vice Living (pictoe) — compatibility context only](#4-vice-living-pictoe--compatibility-context-only)
- [5. OpenStreetMap](#5-openstreetmap)
- [6. Wikimedia Commons photographs](#6-wikimedia-commons-photographs)
- [7. Brand logos, symbols and trademarks](#7-brand-logos-symbols-and-trademarks)
- [8. Build tools and fonts](#8-build-tools-and-fonts)
- [9. Fan project disclaimer](#9-fan-project-disclaimer)
- [10. Takedown requests and contact](#10-takedown-requests-and-contact)
- [Appendix A — all reference photographs (not shipped)](#appendix-a--all-reference-photographs-not-shipped)

---

## 1. Real Florida Overhaul (ZBGC) — MIT

**Real Florida Overhaul (RFO)** by **ZBGC** — <https://github.com/ZBGC/Real-Florida-Overhaul>
— is the direct model and technical foundation of RCO. RFO is licensed under the
**MIT License** (`Copyright (c) 2026 ZBGC`).

What RCO derived from RFO (with thanks and under the MIT License):

- the **text label hashes and config structure** of the place-name script
  (`real_croatia.luau` / `real_croatia_places.luau` follow RFO's Real South Florida
  layout: 392 entries, 589 label hashes, `VISE::_SET_TEXT_LABEL` store with
  `vise.gameui.text_override` fallback, `NATIVE_MOST = 306`, per-category `enabled`
  switches and a `user_*.luau` override file);
- the **texture slot data**: every `.dgtex` in RCO is a VISE `Replace` on the same
  texture key, pool, dimensions and format as the corresponding RFO texture, so RFO's
  slot inventory (keys, pools, records) is the backbone of the texture set;
- several RCO textures are **re-composited from decoded RFO textures** (layout-aware
  recolours and overpaints, e.g. gas-station pumps, ATM screens, storefronts,
  billboards and the clothing print sheets), which are themselves edited versions of
  the game's own files;
- the **installer pattern** (copy into `<target>\scripts`, `mods\textures`,
  `mods\stream`, manifest-based uninstall, no `.rpf`/`.ttpf` edits).

**RFO modules and their authors** (all by ZBGC, MIT, each also available as a
standalone repository; none of their files are bundled in RCO except the derived
data described above):

| Module | Repository | Used for in RCO |
|---|---|---|
| Real Florida Overhaul (all-in-one) | <https://github.com/ZBGC/Real-Florida-Overhaul> | Overall structure, installer, texture slot inventory |
| Real South Florida | <https://github.com/ZBGC/Real-South-Florida> | Place-name config & label hashes; map blips/districts (106 textures) |
| Real Brands VI | <https://github.com/ZBGC/Real-Brands-VI> | Brand and clothing slots: RCO's clothes textures replace RFO's `real-brands\{jerseys,streetwear,shoes}` slots; brand/storefront slots follow the same inventory |
| Real Apps VI | <https://github.com/ZBGC/Real-Apps-VI> | Phone app icons, in-app screens, profiles, wallpapers (64 + 21 textures) |
| Real iPhone | <https://github.com/ZBGC/Real-iPhone> | iPhone 18 Pro wallpapers (phone/ and phone2/) |
| Real Miami Signage | <https://github.com/ZBGC/Real-Miami-Signage> | Billboard / signage slot layout |
| Real Miami Radio | <https://github.com/ZBGC/Real-Miami-Radio> | Not used (no radio changes in RCO v0.1) |

RFO's own credit note is preserved here: **retsamekohC**
(<https://github.com/retsamekohC>) — idea, card list and texture keys for Randy's
phone album and WANTED board in RFO.

RFO license notice: *"MIT License for the scripts and original artwork... The road
signs, car decals and other replaced textures and models are edited versions of the
game's own files or built on its file formats, so parts of them belong to Rockstar
Games. Brand, venue and agency names belong to their owners. Fan-made,
non-commercial, for offline single-player use only."*

---

## 2. VISE (letilav0) — MIT

**VISE (VI Script Extender)** by **letilav0** — <https://github.com/letilav0/VISE>
(release v1.2.6) — is the mod loader RCO runs on. VISE is licensed under the **MIT
License** (`Copyright (c) 2026 letilav0`). VISE is **not** included in this pack;
users install it separately.

VISE components and tools used by RCO:

- runtime: `vise_core.dll`, `vise-luau.asi` (Luau scripts), `vise-textures.asi`
  (`.dgtex` replacements), `vise-vfs.asi` (addon `.zdr`/`.ztyp` in `mods\stream`);
- build tools (copies in the RCO workspace `tools\vise_stream\`, not redistributed):
  - `scripts/stream-texture/stream_texture.py` — PNG → `.dgtex` (`add`, `replace`,
    `slot`), plus `dgtex_preview.py` for decoding previews;
  - `scripts/stream-prop/stream_prop.py` — OBJ + donor `.zdr`/`.ztyp` → addon
    `.zdr`/`.ztyp` (used for the four 3D landmarks);
- documentation: `docs/custom-textures.md`, `docs/custom-props.md`;
- the Luau scripts follow VISE 1.2.6 APIs (`VISE::_SET_TEXT_LABEL`,
  `VISE::_CLEAR_TEXT_LABEL`, `VISE::_CREATE_OBJECT`, `STREAMING::*`,
  `vise.events`, `vise.gameui.text_override`).

Thank you to letilav0 and the VISE community (Fluxer) for the framework, the
documentation and the tooling.

---

## 3. OpenRAGE — tool only (GPL-3.0)

**OpenRAGE** by Two-Play — <https://github.com/Two-Play/openRAGE> (v0.10.0,
GPL-3.0-only; parts AGPL/MIT) — was used **only as a desktop tool** to inspect the
user's own game dump and extract the stock prop donor (`Prop_Am_Camera_Action_01a`)
used for the 3D landmark archetypes, and for format research.

- OpenRAGE is **not** shipped with RCO, and no OpenRAGE code is linked, included or
  redistributed. RCO's scripts and tools are independent.
- The donor data comes from the user's own copy of GTA VI and is not included as an
  original game file; the landmark `.zdr`/`.ztyp` are new addon files in the game's
  format (see LICENSE, section 4).

---

## 4. Vice Living (pictoe) — compatibility context only

**Vice Living** by **pictoe** is a separate community mod that was installed in the
test environment alongside VISE. RCO **does not include, copy or modify** any code
or assets from Vice Living; it is credited only as context — RCO was designed to
coexist with it (separate `real-croatia` folders, separate VISE text-label store
usage, no shared texture keys). Thank you for the inspiration that a "lived-in"
Leonida should feel consistent.

---

## 5. OpenStreetMap

**No OpenStreetMap data is shipped in RCO v0.1.** The geometry of all four 3D
landmarks (Arena Pula, Zagreb Cathedral, Diocletian's Palace, St. Mark's Church) is
100% procedural, written in Python for this project; no OSM footprints, Overpass
extracts or OSM2World output are part of the mod. OSM/Overpass was only tested as a
possible pipeline for future buildings (see `3D_PIPELINE.md` in the source
repository) and those test artifacts are not shipped.

If a future version ships buildings derived from OpenStreetMap, they will carry the
required attribution: **© OpenStreetMap contributors**, data available under the
**Open Database License (ODbL) 1.0** — <https://www.openstreetmap.org/copyright>.

---

## 6. Wikimedia Commons photographs

All photographs used in RCO textures come from **Wikimedia Commons** and were
downloaded with their author and license metadata (reference copies live in
`assets_raw/photos/`, catalogued in `assets_raw/MANIFEST.csv`). In total 118
reference photos were collected; **24 of them are used in shipped textures** and
are credited below.

### 6.1 Photographs used in shipped RCO textures (24)

| # | Photo (`assets_raw/`) | Author | License | Used in (RCO texture / feature) | Source (Wikimedia Commons) |
|---:|---|---|---|---|---|
| 1 | `photos/gradovi/dubrovnik_panorama_1.jpg` | Chensiyuan Edit by: Bammesk | CC BY-SA 4.0 | Billboard `croatia_airlines_bb2` (Croatia Airlines, Dubrovnik); phone wallpaper `real_apps_vi_wp_sunset_3` | <https://commons.wikimedia.org/wiki/File:1_dubrovnik_pano_-_edit1.jpg> |
| 2 | `photos/priroda/plitvicka_jezera_1.jpg` | Thomas Dahlstrøm Nielsen | CC BY 4.0 | Billboard `htz_plitvice_bb1` (HTZ, Plitvice Lakes) | <https://commons.wikimedia.org/wiki/File:2012_in_Plitvice_Lakes_National_Park_-_j.jpg> |
| 3 | `photos/more_otoci/brac_zlatni_rat_2.jpg` | dronepicr | CC BY 2.0 | Billboard `htz_zlatni_rat_bb1` (HTZ, Zlatni rat) | <https://commons.wikimedia.org/wiki/File:Aerial_view_of_Zlatni_rat_(Golden_Horn)_Beach_in_Bol,_Croatia_(48608813081).jpg> |
| 4 | `photos/gradovi/dubrovnik_zidine_1.jpg` | Diego Delso | CC BY-SA 3.0 | Billboard `htz_dubrovnik_bb1` (HTZ, Dubrovnik walls) | <https://commons.wikimedia.org/wiki/File:Casco_viejo_de_Dubrovnik,_Croacia,_2014-04-14,_DD_04.JPG> |
| 5 | `photos/more_otoci/hvar_grad_1.jpg` | Julia | CC BY-SA 2.0 | Billboard `htz_hvar_road_bb` (HTZ, Hvar); phone wallpaper `real_apps_vi_wp_neon_3` | <https://commons.wikimedia.org/wiki/File:Hvar_Town.jpg> |
| 6 | `photos/gradovi/karlovac_grad_1.jpg` | Bukovacka | CC BY-SA 4.0 | Road sign `karlovac_welcome_sign` (GRAD KARLOVAC plaque) | <https://commons.wikimedia.org/wiki/File:Centar_Karlovca-_Autor-_Igor_%C4%8Cepurkovski.jpg> |
| 7 | `photos/gradovi/osijek_tvrda_1.jpg` | Predrag Ivankovic Pjer | CC BY-SA 4.0 | Road mural `pozega_welcome_mural` (Požega, oval photo of Osijek Tvrđa) | <https://commons.wikimedia.org/wiki/File:Osijek-Tvrdja_DSC_0144_999.jpg> |
| 8 | `photos/gradovi/pula_arena_2.jpg` | Diego Delso | CC BY-SA 4.0 | 3D landmark texture `arena_pula` | <https://commons.wikimedia.org/wiki/File:Anfiteatro_de_Pula,_Croacia,_2017-04-17,_DD_13-18_HDR_PAN.jpg> |
| 9 | `photos/gradovi/zagreb_katedrala_1.jpg` | Larisa Uhryn | CC BY-SA 4.0 | 3D landmark texture `zagreb_katedrala` | <https://commons.wikimedia.org/wiki/File:Zagreb_cathedral_at_sunrise.jpg> |
| 10 | `photos/gradovi/zagreb_katedrala_2.jpg` | Koreanovsky | CC BY-SA 4.0 | 3D landmark textures `zagreb_katedrala`, `sv_marko` | <https://commons.wikimedia.org/wiki/File:Cathedral_of_the_Assumption_of_Mary_in_Zagreb.jpg> |
| 11 | `photos/gradovi/zagreb_gornji_grad_1.jpg` | Paula Borkovic | CC BY-SA 4.0 | 3D landmark textures `sv_marko` (roof with coats of arms), `zagreb_katedrala` (roof tone) | <https://commons.wikimedia.org/wiki/File:Roof_of_St,_Mark%27s_Church,_Zagreb.jpg> |
| 12 | `photos/gradovi/split_dioklecijanova_palaca_1.jpg` | TimeTravelRome | CC BY 2.0 | 3D landmark texture `dioklecijanova_palaca` | <https://commons.wikimedia.org/wiki/File:Diocletian_Palace_-_Split_-_51387559597.jpg> |
| 13 | `photos/gradovi/split_dioklecijanova_palaca_2.jpg` | Jazzmaster1997 | CC0 | 3D landmark texture `dioklecijanova_palaca` | <https://commons.wikimedia.org/wiki/File:Visitors_walking_through_the_Peristyle_of_Diocletian%E2%80%99s_Palace_in_Split_-_October_2026.jpg> |
| 14 | `photos/more_otoci/jadransko_more_1.jpg` | Sergei Gussev | CC BY 2.0 | Phone wallpaper `real_apps_vi_wp_neon_1` | <https://commons.wikimedia.org/wiki/File:Sunset_over_the_Adriatic_Sea_in_Podstrana,_Croatia,_May_2019.jpg> |
| 15 | `photos/more_otoci/brac_zlatni_rat_1.jpg` | Silverije | CC0 | Phone wallpaper `real_apps_vi_wp_neon_2` | <https://commons.wikimedia.org/wiki/File:Bol_na_Bra%C4%8Du_-_pla%C5%BEa_Zlatni_rat.jpg> |
| 16 | `photos/more_otoci/krk_otok_1.jpg` | Zoran Knez | Public domain | Phone wallpaper `real_apps_vi_wp_neon_4` | <https://commons.wikimedia.org/wiki/File:Krk_Bridge_Tihi_Kanal-2.jpg> |
| 17 | `photos/gradovi/zadar_pozdrav_suncu_1.jpg` | dronepicr | CC BY 2.0 | Phone wallpaper `real_apps_vi_wp_sunset_1` | <https://commons.wikimedia.org/wiki/File:The_Greeting_to_the_Sun_monument_in_Zadar,_Croatia_(48607769932).jpg> |
| 18 | `photos/gradovi/split_riva_1.jpg` | Marie Thérèse Hébert & Jean Robert Thibault from Québec, Canada | CC BY-SA 2.0 | Phone wallpaper `real_apps_vi_wp_sunset_2` | <https://commons.wikimedia.org/wiki/File:Croatie,_Split,_Riva_(46048446165).jpg> |
| 19 | `photos/gradovi/rijeka_korzo_1.jpg` | Szeder László | CC BY-SA 4.0 | Phone wallpaper `real_apps_vi_wp_sunset_4` | <https://commons.wikimedia.org/wiki/File:HR-PG-Rijeka031.jpg> |
| 20 | `photos/more_otoci/korcula_stari_grad_1.jpg` | Silverije | CC0 | iPhone wallpaper `iphone18_black` | <https://commons.wikimedia.org/wiki/File:Kor%C4%8Dula_-_riva_s_kulama_u_pozadini.jpg> |
| 21 | `photos/more_otoci/hvar_grad_2.jpg` | Tomasz Chralowicz | CC BY-SA 4.0 | iPhone wallpapers `iphone18_burgundy`, `iphone18_burgundy_dim` | <https://commons.wikimedia.org/wiki/File:Panorama_of_Hvar_harbour_and_the_Pakleni_archipelago_(IMG_3669).jpg> |
| 22 | `photos/more_otoci/vis_otok_1.jpg` | dronepicr | CC BY 2.0 | iPhone wallpapers `iphone18_glacier`, `iphone18_glacier_dim` | <https://commons.wikimedia.org/wiki/File:Ravnik_island_with_a_view_to_the_south-east_end_of_Vis_island_in_Croatia_(48608632411).jpg> |
| 23 | `photos/more_otoci/mljet_1.jpg` | Andvladimir | CC BY-SA 4.0 | iPhone wallpaper `iphone18_silver` | <https://commons.wikimedia.org/wiki/File:Nacionalni_park_Mljet_11.jpg> |
| 24 | `photos/more_otoci/hvar_grad_3.jpg` | Shawabunga | CC BY-SA 4.0 | Phone app background `real_apps_vi_tinder_background` | <https://commons.wikimedia.org/wiki/File:Hvar_Town_-_Fortress_and_Town_main_square.jpg> |

**License summary of the 24 used photos:** CC BY-SA 4.0 ×11, CC BY-SA 3.0 ×1,
CC BY-SA 2.0 ×2, CC BY 4.0 ×1, CC BY 2.0 ×5, CC0 ×3, Public domain ×1.

### 6.2 What this means for reuse (share-alike)

- **CC BY-SA** photos (14 of 24) require attribution **and** that derivative works
  are shared under the same license. RCO textures that contain them — billboards
  `croatia_airlines_bb2`, `htz_plitvice_bb1`, `htz_zlatni_rat_bb1`,
  `htz_dubrovnik_bb1`, `htz_hvar_road_bb`; road signs `karlovac_welcome_sign`,
  `pozega_welcome_mural`; landmark textures `arena_pula`, `zagreb_katedrala`,
  `sv_marko`, `dioklecijanova_palaca`; phone wallpapers
  `real_apps_vi_wp_neon_3`, `real_apps_vi_wp_sunset_2`, `real_apps_vi_wp_sunset_4`,
  `iphone18_burgundy*`, `iphone18_silver`, `real_apps_vi_tinder_background` — are
  therefore released under **CC BY-SA 4.0** (see `LICENSE`, section 2). The rest
  of RCO's original artwork — including the landmark texture
  `dioklecijanova_palaca`, which uses a CC BY 2.0 and a CC0 photo — is released
  under the same license for consistency. If you redistribute or adapt them,
  credit the photographers above and keep the same license.
- **CC BY** photos (6 of 24) require attribution (author, license, source link) and
  an indication of changes; they do not impose share-alike, but the textures
  containing them are covered by RCO's CC BY-SA 4.0 artwork license anyway.
- **CC0 / Public domain** photos (4 of 24) need no attribution; they are credited
  here as a courtesy.
- All photos were cropped, resized, colour-graded, overlaid with text/gradients or
  blended into procedural surfaces — i.e. **changes were made**.
- The four comparison sheets `docs/assets/roads_audit_1.png` … `roads_audit_4.png`
  on the GitHub Pages site show RFO's original textures (© ZBGC, MIT) next to
  RCO's replacements; the RFO copyright and MIT notice are in `LICENSE`.

### 6.3 Reference photos not shipped

The other 94 photos in `assets_raw/photos/` are reference material only and are not
part of the mod, the release zip or the GitHub Pages site. They are listed in
Appendix A with their authors and licenses for completeness.

---

## 7. Brand logos, symbols and trademarks

RCO uses real Croatian brand names, logos, club crests, coats of arms and agency
marks to replace fictional GTA VI brands. **All names, logos, crests and marks are
the property of their respective owners** and are used nominatively, without any
affiliation, sponsorship or endorsement, in a non-commercial fan project.

Brands and organisations whose names or marks appear in RCO textures and names
include (non-exhaustive): Konzum, Lidl, Kaufland, SPAR, Plodine, Studenac, Tommy,
dm, Tisak, Emmezeta, Harvey Norman, Nama, Pepco, Müller, H&M, Zara, C&A, New
Yorker, Lesnina XXXL, Zagrebačka banka (ZABA), PBZ, Erste banka, OTP banka,
Raiffeisen banka, Addiko Bank, HPB, Agram banka, IKB, Imex banka, HNB, FINA, INA,
Lukoil, Petrol, Tifon, Shell, Podravka, Vegeta, Kraš, Jamnica, Jana, Ožujsko,
Karlovačko, Dukat, Vindija, Ledo, Zvijezda, Franck, Badel 1862, Gavrilović, PIK
Vrbovec, Vupik, Belje, Cedevita, Cockta, HT, A1, Telemach, HEP, Hrvatska pošta,
HŽPP, Jadrolinija, Croatia Airlines, HAC, Hrvatske ceste, ZET, HNS, GNK Dinamo,
HNK Hajduk, HNK Rijeka, NK Osijek, KK Cibona, KK Split, HOO, Adidas, Nike, Hervis,
Sport Vision, Rimac Automobili, Volkswagen, Audi, Škoda, Renault, Toyota, Hyundai,
Kia, Ford, Mercedes-Benz, BMW, Porsche, Volvo, Peugeot, Opel, Citroën, Dacia, Fiat,
Croatia osiguranje, Euroherc, Allianz, Wiener, Generali, Triglav, HTZ, HRT, Nova
TV, RTL, HZJZ, MUP RH, Policija RH, Hrvatski Crveni križ, Končar, Infobip, Atlantic
Grupa, ACI Marina, Croata, Arena, Startas, Borovo, Ivko, Pevex, Mlinar, Dubravica,
Tasty, Cedevita and others.

Sources of the logo/symbol reference files (`assets_raw/brands/`,
`assets_raw/flags_symbols/`, catalogued in `assets_raw/MANIFEST.csv`):

1. **Wikimedia Commons** — free licenses (public domain, CC0, CC BY, CC BY-SA,
   GFDL) for many flags, coats of arms, plates, police insignia and some logos
   (e.g. dm, Hrvatski pleter, Croatian flag and coat of arms). The per-file author,
   license and URL are in `assets_raw/MANIFEST.csv` (source repository).
2. **Wikipedia (en/hr)** — some logos are local "fair use" / non-free files
   (e.g. Zagrebačka banka, PBZ, INA, Dukat, Franck, Ledo, Croatia osiguranje, HNS,
   HOO, Hrvatski Telekom, HAC, Nova TV, HRT). They are **not** free-licensed and
   are used as nominative references in a non-commercial fan mod; rights holders
   may request removal.
3. **Official brand websites** — publicly served logo files (inline SVG, `<img>`,
   JSON-LD) used as brand references; ownership remains with the brands.
4. **Drawn in code** — where no logo asset existed, simple marks/wordmarks were
   drawn in code (e.g. HZJZ, Tommy, Tisak box, Viro, Automotodrom Grobnik, Alma
   Quattro, Ljekarna, Müller wordmark, PEPCO wordmark).

**Euro:** Croatia's currency is the euro (€). The euro sign, a stylised € glyph and
a generic "100 €" banknote icon appear on some phone textures, drawn in code;
euro banknote designs are © European Central Bank and are not reproduced as
photographs in RCO.

---

## 8. Build tools and fonts

Thank you to the open-source tools that built RCO (none are bundled unless noted):

- **Python 3** and **Pillow (PIL)** — image composition, previews, contact sheets;
- **NumPy** — texture math (BC7 helpers via VISE's `stream_texture.py`);
- **resvg-py** — SVG rasterisation of brand logos;
- **fivefury** — private extraction of GTA V reference archives (reference only,
  nothing extracted with it is shipped; see `AUDIT.md`);
- **7-Zip** — archive extraction of reference downloads (private only);
- **GitHub CLI (`gh`)** — repository preparation.

**Fonts** used to draw text into textures: Windows system fonts (Arial, Arial Black,
Georgia, Segoe UI, Segoe Script, Impact, Bahnschrift and others) and open-source fonts
from the Google Fonts repository, mostly under the SIL Open Font License 1.1 (Roboto
Slab, Permanent Marker, Satisfy and Yellowtail under Apache 2.0). Brand-matched typography
is covered in `assets_src/fonts/README.md`. Font files are not redistributed with the
mod; only rendered lettering appears in the textures.

---

## 9. Fan project disclaimer

- Real Croatia Overhaul is a **fan-made, non-commercial** project. It is **not
  affiliated with, endorsed by or associated with Rockstar Games, Take-Two
  Interactive, ZBGC, letilav0, any launcher (VODKA, Suspect Native, Tequila, etc.)
  or any brand, club, agency or photographer mentioned here.**
- **No game files are included.** RCO does not modify `.rpf` or `.ttpf` archives,
  does not touch saves and can be removed completely with the installer. You must
  own a legitimate copy of GTA VI (1.0.2.1) to use it.
- For **offline single-player use only**. Do not use RCO online, do not sell it,
  do not put it behind a paywall.
- All trademarks, logos and copyrighted works remain the property of their owners.

---

## 10. Takedown requests and contact

If you are a rights holder (photographer, brand, club, agency or author) and you
want a texture, name or file removed or credited differently, please open an issue
in the GitHub repository (or contact the maintainer through GitHub). Requests will
be honoured promptly: the affected file(s) will be removed in the next release and
the repository history cleaned where appropriate. Corrections to credits are
welcome and will be fixed quickly.

---

## Appendix A — all reference photographs (not shipped)

The full 118-photo reference library in `assets_raw/photos/` (not part of the mod,
zip or website). Photos marked in bold in section 6.1 are the 24 used in shipped
textures. Licenses are as recorded on Wikimedia Commons at download time
(2027-01-01).

| Photo (`assets_raw/`) | Author | License | Source |
|---|---|---|---|
| `photos/gradovi/dubrovnik_panorama_1.jpg` | Chensiyuan Edit by: Bammesk | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:1_dubrovnik_pano_-_edit1.jpg> |
| `photos/gradovi/dubrovnik_panorama_2.jpg` | japus | CC BY 2.5 | <https://commons.wikimedia.org/wiki/File:Dubrovnik-panorama_from_town_walls-2.JPG> |
| `photos/gradovi/dubrovnik_panorama_3.jpg` | Neoneo13 | Public domain | <https://commons.wikimedia.org/wiki/File:Dubrovnik,_Croatia_Panorama.JPG> |
| `photos/gradovi/dubrovnik_stari_grad_1.jpg` | Diego Delso | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Casco_viejo_de_Dubrovnik,_Croacia,_2014-04-14,_DD_07.JPG> |
| `photos/gradovi/dubrovnik_stari_grad_2.jpg` | kallerna | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Dubrovnik_Old_Town_1.jpg> |
| `photos/gradovi/dubrovnik_zidine_1.jpg` | Diego Delso | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Casco_viejo_de_Dubrovnik,_Croacia,_2014-04-14,_DD_04.JPG> |
| `photos/gradovi/dubrovnik_zidine_2.jpg` | Diego Delso | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Casco_viejo_de_Dubrovnik,_Croacia,_2014-04-13,_DD_18.JPG> |
| `photos/gradovi/karlovac_grad_1.jpg` | Bukovacka | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Centar_Karlovca-_Autor-_Igor_%C4%8Cepurkovski.jpg> |
| `photos/gradovi/karlovac_grad_2.jpg` | Miroslav.vajdic | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Stari_grad_Dubovac_-_Karlovac_2.jpg> |
| `photos/gradovi/osijek_panorama_1.jpg` | Rp031 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Osijek_panorama_Gornji_grad.jpg> |
| `photos/gradovi/osijek_panorama_2.jpg` | Maddock13 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Konkatedrala_Osijek.jpg> |
| `photos/gradovi/osijek_tvrda_1.jpg` | Predrag Ivankovic Pjer | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Osijek-Tvrdja_DSC_0144_999.jpg> |
| `photos/gradovi/osijek_tvrda_2.jpg` | Patrik Kunec | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Osijek,_Croatia_-_City_Guard_Building_in_the_Baroque_Fortress.jpg> |
| `photos/gradovi/pula_arena_1.jpg` | Diego Delso | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Anfiteatro_de_Pula,_Croacia,_2017-04-17,_DD_49-57_HDR_PAN.jpg> |
| `photos/gradovi/pula_arena_2.jpg` | Diego Delso | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Anfiteatro_de_Pula,_Croacia,_2017-04-17,_DD_13-18_HDR_PAN.jpg> |
| `photos/gradovi/pula_grad_1.jpg` | Silverije | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Pula_-_kapetanijski_brodi%C4%87_u_luci.jpg> |
| `photos/gradovi/pula_grad_2.jpg` | Silverije | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Pula_-_brodovi_u_luci.jpg> |
| `photos/gradovi/rijeka_korzo_1.jpg` | Szeder László | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:HR-PG-Rijeka031.jpg> |
| `photos/gradovi/rijeka_korzo_2.jpg` | Antonio199cro | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Korzo0.jpg> |
| `photos/gradovi/rijeka_luka_1.jpg` | Viktar Palstsiuk | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Port_of_Rijeka,_2025.jpg> |
| `photos/gradovi/rijeka_luka_2.jpg` | This Photo was taken by Miha Peče . Feel free to use my photos, but please mention me as the author. I would much appreciate if you send me… | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Rijeka_port.jpg> |
| `photos/gradovi/rijeka_luka_3.jpg` | Dirk.heldmaier | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Croatia_Rijeka_Port_Panorama_Night_001.jpg> |
| `photos/gradovi/rijeka_panorama_1.jpg` | Bjoertvedt | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Panorama_Rijeka_from_Krk.JPG> |
| `photos/gradovi/rijeka_panorama_2.jpg` | Antonio199cro | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Rijeka_nocu_panorama_iz_zraka.jpg> |
| `photos/gradovi/rijeka_panorama_3.jpg` | RijekaPhotos | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:View_over_Rijeka_city.jpg> |
| `photos/gradovi/sibenik_katedrala_1.jpg` | Argo Navis | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Cathedral_of_St._James,_%C5%A0ibenik_20240113_02.jpg> |
| `photos/gradovi/sibenik_katedrala_2.jpg` | Argo Navis | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Cathedral_of_St._James,_%C5%A0ibenik_20240113_01.jpg> |
| `photos/gradovi/sibenik_panorama_1.jpg` | Alexander Rumpel | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:240531_View_to_Sibenik_(may_2024)_(1_von_1).jpg> |
| `photos/gradovi/sibenik_panorama_2.jpg` | BiljanaST | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Grad_%C5%A0ibenik,_pogled_s_Martinske.jpg> |
| `photos/gradovi/slavonski_brod_1.jpg` | Petar Milošević | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Tvr%C4%91ava_Brod_(Brod_Fortress,_Slavonski_Brod,_Croatia).jpg> |
| `photos/gradovi/slavonski_brod_2.jpg` | unknown | Public domain | <https://commons.wikimedia.org/wiki/File:Slavonski_Brod,_Synagogue.jpg> |
| `photos/gradovi/split_dioklecijanova_palaca_1.jpg` | TimeTravelRome | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Diocletian_Palace_-_Split_-_51387559597.jpg> |
| `photos/gradovi/split_dioklecijanova_palaca_2.jpg` | Jazzmaster1997 | CC0 | <https://commons.wikimedia.org/wiki/File:Visitors_walking_through_the_Peristyle_of_Diocletian%E2%80%99s_Palace_in_Split_-_October_2026.jpg> |
| `photos/gradovi/split_marjan_1.jpg` | Zoran Knez at English Wikipedia | Public domain | <https://commons.wikimedia.org/wiki/File:Split_from_Marjan.jpg> |
| `photos/gradovi/split_marjan_2.jpg` | Marjanko1103 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Marjan_Split.jpg> |
| `photos/gradovi/split_panorama_1.jpg` | acediscovery | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:Panorama-Split.jpg> |
| `photos/gradovi/split_panorama_2.jpg` | August Dominus | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Panorama_Splita.jpg> |
| `photos/gradovi/split_riva_1.jpg` | Marie Thérèse Hébert & Jean Robert Thibault from Québec, Canada | CC BY-SA 2.0 | <https://commons.wikimedia.org/wiki/File:Croatie,_Split,_Riva_(46048446165).jpg> |
| `photos/gradovi/split_riva_2.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Riva_promenade_in_Split,_Croatia_(48693340418).jpg> |
| `photos/gradovi/turopolje_1.jpg` | Ivan zilich | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Oak_forest_in_Turopolje.jpg> |
| `photos/gradovi/turopolje_2.jpg` | Bravodeltamedia | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:%C4%8Cardak-Obitelji-Debi%C4%87-Turopolje.jpg> |
| `photos/gradovi/varazdin_grad.jpg` | Ptrnc7965 | CC0 | <https://commons.wikimedia.org/wiki/File:Vara%C5%BEdin_Center_Croatia_2025.jpg> |
| `photos/gradovi/varazdin_stari_grad_1.jpg` | Krzysztof Golik | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Castle_of_Varazdin_(17).jpg> |
| `photos/gradovi/varazdin_stari_grad_2.jpg` | Ptrnc7965 | CC0 | <https://commons.wikimedia.org/wiki/File:Vara%C5%BEdin_Stari_Grad_Castle_August_2025.jpg> |
| `photos/gradovi/velika_gorica_1.jpg` | Divna Jaksic | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Velika_Gorica_from_air.JPG> |
| `photos/gradovi/velika_gorica_2.jpg` | Manfred Kopka | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Velika_Gorica_(Kolodvor).jpg> |
| `photos/gradovi/zadar_morske_orgulje_2.jpg` | Andrej Šalov | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Sea_organ_Zadar_1.jpg> |
| `photos/gradovi/zadar_pozdrav_suncu_1.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:The_Greeting_to_the_Sun_monument_in_Zadar,_Croatia_(48607769932).jpg> |
| `photos/gradovi/zadar_pozdrav_suncu_2.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:The_Greeting_to_the_Sun_solar_panel_installation_in_Zadar,_Croatia_(48607775792).jpg> |
| `photos/gradovi/zadar_stari_grad_1.jpg` | Matti Blume | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Old_Town,_Zadar_(P1080839).jpg> |
| `photos/gradovi/zadar_stari_grad_2.jpg` | Matti Blume | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Old_Town,_Zadar_(P1080713).jpg> |
| `photos/gradovi/zagreb_donji_grad.jpg` | Miroslav.vajdic | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Zagreb_trznica_Dolac_2005.jpg> |
| `photos/gradovi/zagreb_gornji_grad_1.jpg` | Paula Borkovic | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Roof_of_St,_Mark%27s_Church,_Zagreb.jpg> |
| `photos/gradovi/zagreb_gornji_grad_2.jpg` | Qwe144 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:CRO_Race_2021_-_Stage_6_-_Ilirski_trg.jpg> |
| `photos/gradovi/zagreb_katedrala_1.jpg` | Larisa Uhryn | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Zagreb_cathedral_at_sunrise.jpg> |
| `photos/gradovi/zagreb_katedrala_2.jpg` | Koreanovsky | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Cathedral_of_the_Assumption_of_Mary_in_Zagreb.jpg> |
| `photos/gradovi/zagreb_noc.jpg` | Branko Radovanović | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Advent_in_Zagreb_20161229_DSC_6557P.jpg> |
| `photos/gradovi/zagreb_panorama_1.jpg` | ZLK at English Wikipedia | Public domain | <https://commons.wikimedia.org/wiki/File:ZagrebGornjiGradview.jpg> |
| `photos/gradovi/zagreb_panorama_2.jpg` | Zeitblick | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Zagreb_Centar.JPG> |
| `photos/gradovi/zagreb_panorama_3.jpg` | Zeitblick | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Zagreb_Altstadt.JPG> |
| `photos/gradovi/zagreb_trg_bana_jelacica_1.jpg` | Valerio2468 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Statue_of_Ban_Jela%C4%8Di%C4%87.jpg> |
| `photos/gradovi/zagreb_trg_bana_jelacica_2.jpg` | Nick Savchenko from Kiev, Ukraine | CC BY-SA 2.0 | <https://commons.wikimedia.org/wiki/File:Zagreb_(29255640143).jpg> |
| `photos/more_otoci/brac_otok.jpg` | Saman Bahmani | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:The_Bra%C4%8D_Island,_the_most_beautiful_Croatian_island_in_the_Adriatic_sea.jpg> |
| `photos/more_otoci/brac_zlatni_rat_1.jpg` | Silverije | CC0 | <https://commons.wikimedia.org/wiki/File:Bol_na_Bra%C4%8Du_-_pla%C5%BEa_Zlatni_rat.jpg> |
| `photos/more_otoci/brac_zlatni_rat_2.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Aerial_view_of_Zlatni_rat_(Golden_Horn)_Beach_in_Bol,_Croatia_(48608813081).jpg> |
| `photos/more_otoci/brac_zlatni_rat_3.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Blick_von_oben_auf_den_Strand_Zlatni_rat_in_Bol,_Kroatien_(48608815426).jpg> |
| `photos/more_otoci/cres_otok_1.jpg` | Palauenc05 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Prizna_Kroatien_F%C3%A4hre_Cres.jpg> |
| `photos/more_otoci/cres_otok_2.jpg` | Alexander Leisser | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Cres_01.jpg> |
| `photos/more_otoci/hvar_grad_1.jpg` | Julia | CC BY-SA 2.0 | <https://commons.wikimedia.org/wiki/File:Hvar_Town.jpg> |
| `photos/more_otoci/hvar_grad_2.jpg` | Tomasz Chralowicz | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Panorama_of_Hvar_harbour_and_the_Pakleni_archipelago_(IMG_3669).jpg> |
| `photos/more_otoci/hvar_grad_3.jpg` | Shawabunga | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Hvar_Town_-_Fortress_and_Town_main_square.jpg> |
| `photos/more_otoci/hvar_otok.jpg` | Carsten Steger | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Aerial_image_of_Stari_Grad,_island_of_Hvar_(view_from_the_south).jpg> |
| `photos/more_otoci/jadransko_more_1.jpg` | Sergei Gussev | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Sunset_over_the_Adriatic_Sea_in_Podstrana,_Croatia,_May_2019.jpg> |
| `photos/more_otoci/jadransko_more_2.jpg` | Pudelek (Marcin Szala) | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Adriatic_Sea_in_Croatia_by_Pudelek.jpg> |
| `photos/more_otoci/jadransko_more_3.jpg` | Federico Gatto | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Rocky_beach_at_Bra%C4%8D_island,_in_the_Adriatic_Sea_within_Croatia.jpg> |
| `photos/more_otoci/korcula_stari_grad_1.jpg` | Silverije | CC0 | <https://commons.wikimedia.org/wiki/File:Kor%C4%8Dula_-_riva_s_kulama_u_pozadini.jpg> |
| `photos/more_otoci/korcula_stari_grad_2.jpg` | Silverije | CC0 | <https://commons.wikimedia.org/wiki/File:Kor%C4%8Dula_-_ulica_u_starom_dijelu_grada.jpg> |
| `photos/more_otoci/krk_otok_1.jpg` | Zoran Knez | Public domain | <https://commons.wikimedia.org/wiki/File:Krk_Bridge_Tihi_Kanal-2.jpg> |
| `photos/more_otoci/krk_otok_2.jpg` | Olgierd Rudak | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:The_town_of_Krk,_Krk_island,_Croatia.jpg> |
| `photos/more_otoci/makarska_1.jpg` | Dreizung | Public domain | <https://commons.wikimedia.org/wiki/File:Baska_Voda_Kroatien.jpg> |
| `photos/more_otoci/makarska_2.jpg` | enblomskan | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Makarska_Riviera,_Brela_(7403556450).jpg> |
| `photos/more_otoci/mljet_1.jpg` | Andvladimir | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Nacionalni_park_Mljet_11.jpg> |
| `photos/more_otoci/mljet_2.jpg` | Andvladimir | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Nacionalni_park_Mljet_3.jpg> |
| `photos/more_otoci/pag_otok_1.jpg` | Marija19th11 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Pag_Island_(Croatia).jpg> |
| `photos/more_otoci/pag_otok_2.jpg` | Olgierd Rudak | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Uvala_Beritnica_Pag_island_(2025-05-15).jpg> |
| `photos/more_otoci/rab_otok_1.jpg` | pollobarca2 | CC BY-SA 2.0 | <https://commons.wikimedia.org/wiki/File:Around_islands_Krk_Rab.jpg> |
| `photos/more_otoci/rab_otok_2.jpg` | Olgierd Rudak | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Prvi%C4%87,_Sveti_Gurgur_and_Rab_islands_--_and_Velebit_in_the_background.jpg> |
| `photos/more_otoci/trogir_1.jpg` | Berthold Werner | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Trogir_BW_2024-10-02_14-55-33.jpg> |
| `photos/more_otoci/trogir_2.jpg` | Argo Navis | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Zgrada_%C5%A0imac,_Trogir_20230101_02.jpg> |
| `photos/more_otoci/vis_otok_1.jpg` | dronepicr | CC BY 2.0 | <https://commons.wikimedia.org/wiki/File:Ravnik_island_with_a_view_to_the_south-east_end_of_Vis_island_in_Croatia_(48608632411).jpg> |
| `photos/more_otoci/vis_otok_2.jpg` | ModriDirkac | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Dra%C4%8Devo_Polje,_Island_of_Vis,_Croatia.jpg> |
| `photos/priroda/biokovo_1.jpg` | Bokema Tarael | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Planina_Biokovo_-_Hrvatska.jpg> |
| `photos/priroda/biokovo_2.jpg` | Tomislav Mravičić | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Mountain_Biokovo_sunrise.jpg> |
| `photos/priroda/cetina_1.jpg` | Cs.adri | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Cetina_River_Spring,_Croatia.jpg> |
| `photos/priroda/cetina_2.jpg` | Berthold Werner | CC0 | <https://commons.wikimedia.org/wiki/File:Omi%C5%A1_BW_2024-10-05_10-16-14.jpg> |
| `photos/priroda/dinara_1.jpg` | Minestrone | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Dinara_mountain_seen_from_Knin,_Croatia.JPG> |
| `photos/priroda/dinara_2.jpg` | Minestrone | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Dinara_mountain_(3)_seen_from_Knin,_Croatia.JPG> |
| `photos/priroda/kopacki_rit_1.jpg` | Misalalic | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Kopa%C4%8Dki_rit_water_lilies_and_reeds.JPG> |
| `photos/priroda/kopacki_rit_2.jpg` | Antimuonium | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Kopa%C4%8Dki_Rit,_Sakada%C5%A1_lake,_Kopa%C4%8Devo,_2025_(9).jpg> |
| `photos/priroda/krka_1.jpg` | Skot | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Skradinski_buk_waterfall_%E2%80%93_NP_Krka_%E2%80%93_2016.jpg> |
| `photos/priroda/krka_2.jpg` | kallerna | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Skradinski_buk_Krka_National_Park_10.jpg> |
| `photos/priroda/krka_3.jpg` | kallerna | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Skradinski_buk_Krka_National_Park_6.jpg> |
| `photos/priroda/lonjsko_polje_1.jpg` | Marko Jukić -Majkl | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:3._Rode_-_Lonjsko_polje.jpg> |
| `photos/priroda/lonjsko_polje_2.jpg` | Silvestar.loznjak1996 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Lonjsko_polje,_Repu%C5%A1nica.jpg> |
| `photos/priroda/paklenica_1.jpg` | Harald Hetzner | CC0 | <https://commons.wikimedia.org/wiki/File:Planinarski_dom_Paklenica_20250915_HDR.jpg> |
| `photos/priroda/paklenica_2.jpg` | Harald Hetzner | CC0 | <https://commons.wikimedia.org/wiki/File:Velika_Paklenica_20250915_HDR.jpg> |
| `photos/priroda/plitvicka_jezera_1.jpg` | Thomas Dahlstrøm Nielsen | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:2012_in_Plitvice_Lakes_National_Park_-_j.jpg> |
| `photos/priroda/plitvicka_jezera_2.jpg` | Thomas Dahlstrøm Nielsen | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:2012_in_Plitvice_Lakes_National_Park_-_d.jpg> |
| `photos/priroda/plitvicka_jezera_3.jpg` | Thomas Dahlstrøm Nielsen | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:2012_in_Plitvice_Lakes_National_Park_-_ea.jpg> |
| `photos/priroda/risnjak_1.jpg` | PepeJanja | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Razloge,_Risnjak.jpg> |
| `photos/priroda/risnjak_2.jpg` | Michal Klajban | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Dni%C4%87,_Risnjak_National_Park,_Croatia_16.jpg> |
| `photos/priroda/ucka_1.jpg` | HeliosJ | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Vela_Draga,_U%C4%8Dka.jpg> |
| `photos/priroda/ucka_2.jpg` | Damir debeuc | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:U%C4%8Dka_above_Kvarner_bay.jpg> |
| `photos/priroda/velebit_1.jpg` | Harald Hetzner | CC0 | <https://commons.wikimedia.org/wiki/File:Komi%C4%87_and_Borovnik_in_Velebit_20250915_HDR.jpg> |
| `photos/priroda/velebit_2.jpg` | Harald Hetzner | CC0 | <https://commons.wikimedia.org/wiki/File:Velebit_20250915_133901_HDR.jpg> |
| `photos/priroda/velebit_3.jpg` | Harald Hetzner | CC0 | <https://commons.wikimedia.org/wiki/File:Velebit_scree_field_20250915_132608_HDR.jpg> |
| `photos/priroda/zrmanja_1.jpg` | Wasserwiki.eu | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:Zrmanja_Berkerov_Buk.jpg> |
| `photos/priroda/zrmanja_2.jpg` | Zrilezrno | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Berberov_buk,_Zrmanja.jpg> |
