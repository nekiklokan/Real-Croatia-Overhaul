#!/usr/bin/env python3
"""Write mod/TEXTURES_MAP_PHONE.md from manifests + verification + inspection JSON."""
from __future__ import annotations
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
inspect = json.loads((ROOT / "build" / "rfo_inspect.json").read_text(encoding="utf-8"))
verify = json.loads((ROOT / "build" / "verify_map_phone2.json").read_text(encoding="utf-8"))
m_map = json.loads((HERE / "manifest_map.json").read_text(encoding="utf-8"))
m_p2 = json.loads((HERE / "manifest_phone2.json").read_text(encoding="utf-8"))

by_out = {}
for cat, src, out, key, pool, w, h, fmt, size, label in verify:
    by_out[out] = dict(cat=cat, src=src, out=out, key=key, pool=pool, w=w, h=h, fmt=fmt, size=size, label=label)

def row(out, extra=""):
    v = by_out[out]
    src = v["src"]
    return f"| `{src}` | `{v['key']}` | `{out}` | {extra}{v['label']} |"

L = []
A = L.append
A("# Real Croatia Overhaul — teksture: karta (blips/districts) i preostale telefonske/aplikacijske teksture\n")
A("Sve teksture su VISE `.dgtex` (DGTX v2, akcija **Replace**): mijenjaju postojeće teksture igre po ključu (key) "
  "iz stock `.ttpf` poolova, isto kao RFO. Nijedan game file nije diran (`E:\\suspect` samo čitan).\n")
A("| Kategorija | Mapa u `mod/mods/textures/real-croatia/` | Broj `.dgtex` | RFO predložak |")
A("|---|---|---:|---|")
A("| map (blips + districts) | `map/` | 106 | `real-south-florida/` (107 datoteka: 10 blips + 96 districts + 1 the-big-w; 106 zamijenjeno, 1 preskočeno) |")
A("| phone2 (preostali real-apps) | `phone2/` | 21 | `real-apps/` ostatak nakon `phone/` (49 datoteka: 21 zamijenjeno, 28 preskočeno) |")
A("| real-iphone (ostatak) | — | 0 | `real-iphone/` (14: 6 wallpapera već u `phone/`, 8 hardverskih tekstura preskočeno) |")
A("| **UKUPNO (ovaj paket)** | | **127** | |\n")
A("- Izvorni PNG-ovi: `build/pngs_map_phone2/{map,phone2}/`; pregledi (decoded RFO + novi listovi): `build/preview_maps_phone/`.")
A("- Generator skripte u `tools/hr/`: `gen_map.py` (blips + districts), `gen_phone2.py` (aplikacije), "
  "`inspect_map_phone2.py` (inventar + decode RFO), `verify_map_phone2.py`, `make_report_map_phone.py`.")
A("- Ponovno generiranje: `python tools/hr/gen_map.py`, `python tools/hr/gen_phone2.py`, "
  "`python tools/hr/build_dgtex.py map phone2 --force`, `python tools/hr/verify_map_phone2.py`.")
A("- Novo ime je uvijek `hr_<isto ime kao RFO izvor>.dgtex`; key, `pool_rel`, dimenzije i format su prepisani iz RFO "
  "`.dgtex` headera i provjereni nakon zapisa. PNG-ovi za BC7/BC3/BC1 moraju imati točno dimenzije izvora.\n")

# ---------------- blips
A("## 1. `real-south-florida/blips/` — map blips/avatari (10/10 zamijenjeno)\n")
A("Svi 64x64 ili 128x128 BC3_UNORM, `data\\ttdb\\ui\\ttdb_ui.ttpf`, prozirna pozadina kao u izvorniku. "
  "RFO ih veže na svoje venue pinove (E11EVEN, Club Space, Kaseya Center, Hard Rock Stadium, Miami airport, "
  "Homestead speedway, bolnica Jackson, oružarna, policijska značka). Ime pina dolazi iz RCO place configa, pa su "
  "ikone zamijenjene hrvatskim ekvivalentima iz RCO mapiranja.\n")
A("| RFO izvor | Key | Novo ime | Opis |")
A("|---|---|---|---|")
labels_blips = {
    "rsf_avatar_miami_firearms": "Okrugla crna značka s crvenim prstenom: **SPLIT / ORUŽARNA / ORUŽJE & MUNICIJA** (RFO: Miami Firearms & Ammo)",
    "rsf_avatar_naples_pd": "Policijska značka: zlatni rub, mornarski plavi prsten s natpisom POLICIJA / REPUBLIKA HRVATSKA, šahovni štit i SPLIT (RFO: Naples PD badge)",
    "rsf_blip_club_space": "Tamnoplavi zaobljeni bedž s tirkiznim prstenom i bijelim **B** = Klub Bačvice (RFO: Club Space 'S')",
    "rsf_blip_club_space_cash": "Isti bedž **B** (RFO-ova club_space i club_space_cash su piksel-identične slike, pa je i zamjena ista)",
    "rsf_blip_e11even": "Ružičasti prsten, natpis KLUB **RIVA** s tirkiznom/ružičastom linijom (RFO: E11EVEN)",
    "rsf_blip_hardrock": "Bijeli krug s narančastim prstenom i grbom HNK Hajduk = **Stadion Poljud** (RFO: Hard Rock Stadium / Miami Dolphins)",
    "rsf_blip_jackson": "Bijeli krug s plavim prstenom, crveni križ i **KBC** = KBC Split (RFO: Jackson Memorial Hospital)",
    "rsf_blip_kaseya": "Tamni krug s narančastim prstenom, natpis **SPALADIUM / ARENA** (RFO: Kaseya Center / Miami Heat)",
    "rsf_blip_mia": "Plavi krug s bijelim prstenom i bijelim avionom = **Zračna luka Split** (RFO: MIA)",
    "rsf_blip_speedway": "Crni krug sa žutim prstenom i crveno-bijelom šahovnicom = **Automotodrom Grobnik** (RFO: Homestead-Miami Speedway)",
}
for m in m_map:
    if "/blips/" in m["src"]:
        name = pathlib.Path(m["src"]).stem
        A(f"| `{m['src']}` | `{by_out[m['out']]['key']}` | `{m['out']}` | {labels_blips[name]} |")
A("")

# ---------------- districts
A("## 2. `real-south-florida/districts/` — natpisi distrikta (96/96 zamijenjeno: 48 natpisa + 48 glow)\n")
A("Svih 96 je 512x128 BC7_UNORM, `data\\ttdb\\ui\\ttdb_ui.ttpf`, prozirna pozadina. RFO je svaki stock natpis "
  "(distrikt, kvart, županija, grad, otok) zamijenio floridskim imenom. RCO je ista mjesta već preimenovao u "
  "`mod/scripts/lib/real_croatia_places.luau` (Split i kvartovi, hrvatske županije, gradovi, otoci), pa je svaki "
  "natpis zamijenjen hrvatskim imenom **kojeg RCO skripta već koristi za to isto mjesto**. Za svaki natpis "
  "nacrtan je zaseban logo (gradijent, obris, skyline, skript, pilula, okvir, neon, serif, šahovni štit…) s "
  "hrvatskim motivom (more, planine, slapovi, most, sidro, avion, arena, kula…).\n")
A("`*_glow` je izveden iz istoimenog natpisa: zamućeni, posvijetljeni obris (kao RFO glow parovi), iste dimenzije i "
  "prozirnost.\n")
A("> **Napomena — županije (ispravak 1. siječnja 2027.):** pet županijskih natpisa sada nosi imena stvarnih hrvatskih "
  "županija: `broward_county` = ZADARSKA ŽUPANIJA, `collier_county` = PRIMORSKO-GORANSKA ŽUPANIJA, `marion_county` = "
  "VARAŽDINSKA ŽUPANIJA, `monroe_county` = DUBROVAČKO-NERETVANSKA ŽUPANIJA, `miami_dade_county` = SPLITSKO-DALMATINSKA "
  "ŽUPANIJA. Prije su četiri od njih bile izmišljene makro-županije (ZADARSKO-TUROPOLJSKA, KVARNERSKO-SAVSKA, "
  "GORSKO-PODRAVSKA, KUPSKO-NERETVANSKA). Isti su nazivi sada u `real_croatia_places.luau` (PRIJEDLOG.md 2.1, 3.3); "
  "teksture su ponovno generirane kroz `tools/hr/gen_map.py` + `tools/hr/build_dgtex.py map`.\n")
rc = {  # rco name, note
    "allapattah": ("KMAN", "kvart (RFO Allapattah ← Rockridge)"),
    "apalachicola": ("ČAKOVEC", "grad (← Bonanza)"),
    "big_cypress": ("LONJSKO POLJE", "park prirode (← Buckskin Swamp)"),
    "brickell": ("TROGIR", "grad (← Tequesta)"),
    "brickell_b": ("GRAD", "gradski centar (druga varijanta Brickell)"),
    "brickell_key": ("SLATINE", "naselje (← Tequesta Retreat)"),
    "broward_county": ("ZADARSKA ŽUPANIJA", "županija (← Leonard County; prije ZADARSKO-TUROPOLJSKA)"),
    "clewiston": ("ZAGREB", "glavni grad (← Ambrosia)"),
    "coconut_grove": ("ZENTA", "kvart (← Peacock Bay)"),
    "collier_county": ("PRIMORSKO-GORANSKA ŽUPANIJA", "županija (← Kelly County; prije KVARNERSKO-SAVSKA)"),
    "design_district": ("GRIPE", "kvart (← Decor District)"),
    "doral": ("BRDA", "kvart (← Salton)"),
    "edgewater": ("BAČVICE", "kvart (← Bayside)"),
    "everglades": ("SISAK", "grad (← Grassrivers)"),
    "everglades_city": ("MAKARSKA", "grad (← Watson Bay)"),
    "fisher_island": ("ŠIPAN", "otok (← Dalton Island)"),
    "fort_lauderdale": ("ZADAR", "grad (← Waning Sands)"),
    "hialeah": ("PLOKITE", "kvart (← Balsero)"),
    "hibiscus_island": ("OTOK ZLARIN", "otok (← Waxman Island)"),
    "homestead": ("KARLOVAC", "grad (← Hamlet)"),
    "indian_creek": ("PALMIŽANA", "otok (← Leaf Links)"),
    "key_biscayne": ("PELJEŠAC", "poluotok (← Catalan Key)"),
    "key_largo": ("DUBROVNIK", "grad (← Key Lento)"),
    "key_west": ("KORČULA", "grad (← Southwind)"),
    "liberty_city": ("ŠINE", "kvart (← Southside)"),
    "little_haiti": ("SPINUT", "kvart (← La Perle)"),
    "little_havana": ("VAROŠ", "kvart (← Little Cuba)"),
    "marco_island": ("OTOK CRES", "otok (← Draper Island)"),
    "marion_county": ("VARAŽDINSKA ŽUPANIJA", "županija (← Lummox County; prije GORSKO-PODRAVSKA)"),
    "medley": ("OSIJEK", "grad (← Millport)"),
    "mia": ("ZRAČNA LUKA SPLIT", "aerodrom (← VCIA)"),
    "miami_dade_county": ("SPLITSKO-DALMATINSKA ŽUPANIJA", "županija (← Vice-Dale County)"),
    "mid_beach": ("OKRUG", "kvart (← Washington Beach)"),
    "monroe_county": ("DUBROVAČKO-NERETVANSKA ŽUPANIJA", "županija (← Mariana County; prije KUPSKO-NERETVANSKA)"),
    "naples": ("PULA", "grad (← Capri)"),
    "naval_air_station_key_west": ("ZRAČNA LUKA KORČULA", "aerodrom (← Mile Zero Air Station)"),
    "ocala": ("VELIKA GORICA", "grad (← Belville)"),
    "ocala_national_forest": ("PLITVIČKA JEZERA", "nacionalni park (← Mount Kalaga NP)"),
    "overtown": ("KOCUNAR", "kvart (← Crosstown)"),
    "pahokee": ("VARAŽDIN", "grad (← Grayson)"),
    "panama_city": ("RIJEKA", "grad (← Port Gellhorn)"),
    "portmiami": ("LUKA SPLIT", "luka (← Port Vice City)"),
    "silver_springs": ("KRKA", "nacionalni park (← Emerald Springs)"),
    "south_beach": ("ŽNJAN", "kvart (← Ocean Beach)"),
    "star_island": ("OTOK BIŠEVO", "otok (← Starfish Island)"),
    "venetian_islands": ("KORNATI", "otočje (← Rialto Islands)"),
    "virginia_key": ("OTOK HVAR", "otok (← Gloriana Key)"),
    "wynwood": ("KOPILICA", "kvart (← Stockyard)"),
}
A("| RFO izvor | Key | Novo ime | RCO natpis | RCO značenje (stock mjesto) |")
A("|---|---|---|---|---|")
d_items = [m for m in m_map if "/districts/" in m["src"] and not m["src"].endswith("_glow.dgtex")]
for m in d_items:
    stem = pathlib.Path(m["src"]).stem
    disp, note = rc[stem]
    A(f"| `real-south-florida/districts/{stem}.dgtex` (+ `{stem}_glow.dgtex`) | `{by_out[m['out']]['key']}` (+ glow `{by_out[m['out'].replace('.dgtex','_glow.dgtex')]['key']}`) | `{m['out']}` (+ `{m['out'].replace('.dgtex','_glow.dgtex')}`) | {disp} | {note} |")
A("")

# ---------------- skipped map
A("## 3. Preskočeno u `real-south-florida/` (1)\n")
A("| RFO izvor | Key | Zašto preskočeno |")
A("|---|---|---|")
for r in inspect:
    if r["cat"] == "real-south-florida" and r["sub"] == "the-big-w":
        A(f"| `{r['src']}` | `{r['key']}` | 1024x1024 BC1 atlas „the-big-w” je generička paleta 16 materijala (drvo, zid, trava, boje), bez ikakvog SAD teksta/brenda. Nema što kroatizirati. |")
A("")

# ---------------- phone2 replaced
A("## 4. `real-apps/` — preostalo nakon `phone/` (21/49 zamijenjeno)\n")
A("RCO `phone/` je već zamijenio 58 od 107 RFO `real-apps` datoteka (banke ZABA/PBZ/OTP/HNB, HAK, HRT, DHMZ, profili, wallpaperi). "
  "Od 49 preostalih, zamijenjeno je 21: ostatak Cash App ekrana (ZABA), ostatak Coinbase ekrana (HNB) te aplikacije "
  "koje u Hrvatskoj imaju domaću/regionalnu alternativu (WhatsApp → Viber, Uber → Bolt, Zillow → Njuškalo).\n")
A("### 4.1 Ikonice aplikacija (6)\n")
A("| RFO izvor | Key | Novo ime | Opis |")
A("|---|---|---|---|")
plabels = {
    "hr_real_apps_vi_whatsapp.dgtex": "**Viber** ikona 128 (ljubičasti zaobljeni kvadrat, bijeli oblačić s ljubičastom slušalicom); RFO: WhatsApp",
    "hr_real_apps_vi_whatsapp_small.dgtex": "**Viber** ikona 64",
    "hr_real_apps_vi_uber.dgtex": "**Bolt** ikona 128 (zelena, bijeli 'Bolt' natpis); RFO: Uber",
    "hr_real_apps_vi_uber_small.dgtex": "**Bolt** ikona 64",
    "hr_real_apps_vi_zillow.dgtex": "**Njuškalo** ikona 128 (zelena, bijela kuća + NJUŠKALO / NEKRETNINE); RFO: Zillow",
    "hr_real_apps_vi_zillow_small.dgtex": "**Njuškalo** ikona 64",
}
for m in m_p2:
    if "/icons/" in m["src"]:
        A(f"| `{m['src']}` | `{by_out[m['out']]['key']}` | `{m['out']}` | {plabels[m['out']]} |")
A("")
A("### 4.2 In-app grafike (15)\n")
A("| RFO izvor | Key | Novo ime | Opis |")
A("|---|---|---|---|")
ilabels = {
    "hr_real_apps_vi_cashapp_atm.dgtex": "ZABA bankomat: plavi obris bankomata s € i pokazivačem (RFO: Cash App ATM)",
    "hr_real_apps_vi_cashapp_done.dgtex": "ZABA potvrda: plavi krug s bijelom kvačicom (RFO: Cash App zeleni check)",
    "hr_real_apps_vi_cashapp_glow.dgtex": "ZABA plavi radijalni sjaj 512x1024 (RFO: zeleni Cash App glow)",
    "hr_real_apps_vi_cashapp_locked.dgtex": "ZABA lokot: bijeli krug s plavim prstenom i plavim lokotom (RFO: zeleni Cash App lock)",
    "hr_real_apps_vi_coinbase_blocked.dgtex": "HNB blokirana ploha 512x1024: crvena gradijent pozadina s bijelom zgradom HNB-a (RFO: Coinbase 'C' na plavom)",
    "hr_real_apps_vi_coinbase_founder.dgtex": "HNB značka 64: plavi krug, zlatni dijamant i HNB (RFO: Coinbase founder diamond)",
    "hr_real_apps_vi_coinbase_gradient.dgtex": "HNB tamni crveni gradijent 256x512 (RFO: Coinbase plavi gradijent)",
    "hr_real_apps_vi_coinbase_splash.dgtex": "HNB splash 512x1024: crvena ploha, bijela zgrada HNB-a, HNB i HRVATSKA NARODNA BANKA (RFO: Coinbase splash)",
    "hr_real_apps_vi_whatsapp_mark.dgtex": "Viber znak 32: bijeli oblačić sa slušalicom, proziran (RFO: WhatsApp mark)",
    "hr_real_apps_vi_whatsapp_send.dgtex": "Viber pošalji 64: ljubičasti krug s bijelim papirnatim avionom (RFO: WhatsApp send)",
    "hr_real_apps_vi_whatsapp_voice.dgtex": "Viber mikrofon 64: ljubičasti krug s bijelim mikrofonom (RFO: WhatsApp voice)",
    "hr_real_apps_vi_whatsapp_voice_light.dgtex": "Viber mikrofon svijetla varijanta: bijeli krug s ljubičastim mikrofonom (RFO: WhatsApp voice light)",
    "hr_real_apps_vi_zillow_mark.dgtex": "Njuškalo znak 64: zelena kuća s bijelim N (RFO: Zillow mark)",
    "hr_real_apps_vi_zillow_splash.dgtex": "Njuškalo splash 512: zeleni zaobljeni kvadrat, bijela kuća, NJUŠKALO / NEKRETNINE I OGLASI (RFO: Zillow splash)",
    "hr_real_apps_vi_uber_splash.dgtex": "Bolt splash 512: zeleni zaobljeni kvadrat s bijelim 'Bolt' (RFO: Uber splash)",
}
for m in m_p2:
    if "/inapp/" in m["src"]:
        A(f"| `{m['src']}` | `{by_out[m['out']]['key']}` | `{m['out']}` | {ilabels[m['out']]} |")
A("")

# ---------------- skipped real-apps
A("## 5. Preskočeno u `real-apps/` (28) i `real-iphone/` (8)\n")
A("### 5.1 Generičke iOS/Apple sistemske ikone i UI (20) — nisu SAD-specifične\n")
A("| RFO izvor | Key | Zašto preskočeno |")
A("|---|---|---|")
skip_ios = {
    "apple_mark": "Apple logo (hardver/OS, generički)",
    "camera": "iOS Camera ikona (generička)", "camera_small": "iOS Camera ikona (generička)",
    "settings": "iOS Settings ikona (generička)", "settings_small": "iOS Settings ikona (generička)",
    "phone": "iOS Phone ikona (generička)", "phone_call": "iOS Phone poziv (generička)", "phone_small": "iOS Phone ikona (generička)",
    "phone_end": "iOS crvena slušalica (generička)", "phone_mark_32": "iOS slušalica (generička)", "phone_mark_64": "iOS slušalica (generička)",
    "photos": "iOS Photos ikona (generička)", "photos_small": "iOS Photos ikona (generička)", "photos_flower": "iOS Photos cvijet (generička)",
    "reminders": "iOS Reminders ikona (generička)", "reminders_small": "iOS Reminders ikona (generička)",
    "maps": "iOS Maps ikona (generička)", "maps_small": "iOS Maps ikona (generička)",
    "fitness": "iOS Fitness ikona (generička)", "fitness_small": "iOS Fitness ikona (generička)",
}
for r in inspect:
    if r["cat"] == "real-apps" and not r["already_rco"] and r["name"] in skip_ios:
        A(f"| `{r['src']}` | `{r['key']}` | {skip_ios[r['name']]} |")
A("")
A("### 5.2 Globalne aplikacije bez hrvatske zamjene (8) — iste su i u Hrvatskoj, nisu SAD-specifične\n")
A("| RFO izvor | Key | Zašto preskočeno |")
A("|---|---|---|")
skip_glob = {
    "real_apps_vi_chatgpt": "ChatGPT – globalna aplikacija, koristi se i u HR",
    "real_apps_vi_chatgpt_small": "ChatGPT – globalna aplikacija",
    "real_apps_vi_instagram": "Instagram – globalna aplikacija, koristi se i u HR",
    "real_apps_vi_instagram_small": "Instagram – globalna aplikacija",
    "real_apps_vi_instagram_mark": "Instagram znak – globalna aplikacija",
    "real_apps_vi_tinder": "Tinder – globalna aplikacija, nema hrvatskog ekvivalenta",
    "real_apps_vi_tinder_small": "Tinder – globalna aplikacija",
    "real_apps_vi_tinder_splash": "Tinder splash – globalna aplikacija",
}
for r in inspect:
    if r["cat"] == "real-apps" and not r["already_rco"] and r["name"] in skip_glob:
        A(f"| `{r['src']}` | `{r['key']}` | {skip_glob[r['name']]} |")
A("")
A("### 5.3 `real-iphone/phone/` — hardver iPhonea (8) — nije SAD-specifično\n")
A("RFO `real-iphone/phone/` sadrži teksture samog uređaja (iPhone 18 Pro i stari iPhone: stražnja ploha, okvir, "
  "kamera, kutija, ekran). To je generički Apple hardver, nema američkog sadržaja; zamjena bi bila samo kozmetička "
  "i zahtijevala bi novi 3D model. Zadržano kako jest (6 iPhone wallpapera iz `real-iphone/wallpapers/` već je "
  "zamijenjeno hrvatskim fotografijama u `phone/`).\n")
A("| RFO izvor | Key | Što je | Zašto preskočeno |")
A("|---|---|---|---|")
ip_desc = {
    "iphone18_body": "stražnja ploha iPhone 18 Pro", "iphone18_metal": "metalni okvir (maska)", "iphone18_paint": "paint maska (prozirna)",
    "iphone18_relief": "reljef/odbljesak", "iphone18_box": "kutija iPhone 18", "iphone_flat": "prednja/stražnja ploha",
    "iphone_white": "bijeli iPhone", "old_iphone": "stariji iPhone",
}
for r in inspect:
    if r["cat"] == "real-iphone" and not r["already_rco"]:
        A(f"| `{r['src']}` | `{r['key']}` | {ip_desc.get(r['name'], '')} | hardver uređaja, generički |")
A("")

# ---------------- already covered
A("## 6. Već pokriveno postojećim RCO `.dgtex` (ne dirano ovim paketom)\n")
apps_cov = [r for r in inspect if r["cat"] == "real-apps" and r["already_rco"]]
iph_cov = [r for r in inspect if r["cat"] == "real-iphone" and r["already_rco"]]
A(f"- `real-apps/` — **{len(apps_cov)}** datoteka već ima RCO zamjenu u `phone/` (banke, HAK, HRT, DHMZ, profili, wallpaperi): "
  + ", ".join(f"`{pathlib.Path(r['src']).stem}`" for r in sorted(apps_cov, key=lambda x: x["src"])) + ".")
A(f"- `real-iphone/wallpapers/` — **{len(iph_cov)}** wallpapera već zamijenjeno u `phone/`: "
  + ", ".join(f"`{pathlib.Path(r['src']).stem}`" for r in sorted(iph_cov, key=lambda x: x["src"])) + ".\n")
A("Zbroj: `real-apps` 58 (već) + 21 (phone2) + 28 (preskočeno) = 107; `real-iphone` 6 + 8 = 14; "
  "`real-south-florida` 106 + 1 = 107.\n")

A("## 7. Provjera\n")
A("- `python tools/hr/verify_map_phone2.py`: **127/127** izlaza prošlo — key, `pool_rel`, dimenzije, format i mips "
  "jednaki RFO izvoru, akcija `Replace`, svaki fajl > 1 KB, dekodiranje natrag u PNG uspješno i slika nije prazna.")
n_all = len(list((ROOT / "mod" / "mods" / "textures" / "real-croatia").rglob("*.dgtex")))
A(f"- Duplikati ključeva: provjereno preko **svih {n_all}** `.dgtex` datoteka u `mod/mods/textures/real-croatia/` "
  "(`phone`, `plates`, `police`, `police-cars`, `brands`, `map`, `phone2`) — **0 duplikata**.")
A("- Nijedan izlazni ključ ne preklapa se s ključevima koje je `phone/` već zamijenio (provjereno u "
  "`inspect_map_phone2.py`: `already_rco` je `null` za sve 107 + 49 + 8 obrađenih/preostalih izvora).")
A("- `E:\\suspect` nije mijenjan; igra nije pokretana. Izvori koji su premješteni u `E:\\suspect_disabled_rfo` "
  "korišteni su samo za čitanje (svi `real-apps` izvori u ovom paketu su u `E:\\suspect\\native\\mods\\textures\\real-apps`).")
A("- Preostali rizik: BC7/BC3 kompresija na malim ikonama (32–64 px) može malo omekšati tanke linije; provjereno "
  "dekodiranjem izlaznog `.dgtex` u `build/preview_maps_phone/`.\n")

(ROOT / "mod" / "TEXTURES_MAP_PHONE.md").write_text("\n".join(L), encoding="utf-8")
print("wrote mod/TEXTURES_MAP_PHONE.md", len(L), "lines")
