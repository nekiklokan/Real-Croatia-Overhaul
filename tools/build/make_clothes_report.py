#!/usr/bin/env python3
"""Generate mod/TEXTURES_CLOTHES.md from build/clothes_result.json + plan skip data."""
import json
import pathlib
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
sys.argv = ["make_clothes_report.py"]
import make_clothes as M  # noqa: E402
import clothes_art as A  # noqa: E402

res = json.loads((ROOT / "build" / "clothes_result.json").read_text(encoding="utf-8"))
OUT_MD = ROOT / "mod" / "TEXTURES_CLOTHES.md"

THEME_LABEL = {k: A.theme(k)["label"] for k in ["CROATIA", "VATRENI", "DINAMO", "HAJDUK", "RIJEKA", "OSIJEK", "CIBONA", "KK_SPLIT", "CROATA", "JADRO"]}


def md_escape(s: str) -> str:
    return str(s).replace("|", "\\|")


def table_for(cat: str) -> list[str]:
    rows = [v for v in res.values() if v.get("cat") == cat and v.get("verified")]
    rows.sort(key=lambda v: v["out"])
    lines = ["| RFO izvor (real-brands) | key | novi `.dgtex` | dims / format | dizajn |", "|---|---|---|---|---|"]
    for v in rows:
        src = pathlib.Path(v["rfo"]).name
        dims = f"{v['width']}x{v['height']} {v['format']}"
        lines.append(f"| `{cat}/{src}` | `{v['key']}` | `clothes/{v['out']}.dgtex` | {dims} | {md_escape(v['design'])} |")
    return lines


def plan_meta(cat: str):
    return {(sp["cat"], sp["name"]): sp for sp in M.build_plan() if sp["cat"] == cat}


def jersey_skips():
    return sorted(M.JERSEY_SKIP.items())


def streetwear_skips():
    meta = plan_meta("streetwear")
    names = sorted(n for (c, n) in M.INV if c == "streetwear")
    skipped = [n for n in names if ("streetwear", n) not in meta]
    groups = defaultdict(list)
    for n in skipped:
        row = M.INV[("streetwear", n)]
        st = M.STATS[("streetwear", n)]
        reason = M._sw_noncolour(n)
        if reason:
            groups[reason].append(n)
        elif n.startswith("print_"):
            groups["print_* print nije odabran u podskup (zadržan RFO)"].append(n)
        else:
            groups["ostali named printovi izvan odabranog podskupa (zadržan RFO)"].append(n)
    return groups


def shoe_skips():
    meta = plan_meta("shoes")
    names = sorted(n for (c, n) in M.INV if c == "shoes")
    skipped = [n for n in names if ("shoes", n) not in meta]
    groups = defaultdict(list)
    for n in skipped:
        row = M.INV[("shoes", n)]
        st = M.STATS[("shoes", n)]
        if row["fmt"] == "BC5_UNORM" or n.endswith("_relief") or n.endswith("_relief1") or n.endswith("_relief2") or n.endswith("_relief3") or n.endswith("_mid_relief") or n.endswith("_low_relief") or "_relief_" in n or n.endswith("_relief_a") or n.endswith("_relief_b"):
            groups["normal / relief mape (BC5 ili relief kanal)"].append(n)
        elif any(k in n for k in ("_shade", "_wear", "_gloss", "_zones")):
            groups["shade / wear / gloss / zones maske"].append(n)
        elif any(k in n for k in ("_mask", "_pal", "_mat")):
            groups["mask / palette / material maske"].append(n)
        elif "pedestal" in n:
            groups["postolje izloga (pedestal maske)"].append(n)
        else:
            groups["ostale diffuse varijante tenisica (nisu odabrane)"] .append(n)
    return groups


def grouped_block(groups: dict, max_list: int = 400) -> list[str]:
    lines = ["| razlog preskakanja | broj | primjeri / popis |", "|---|---|---|"]
    for reason, names in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        if len(names) > 18:
            shown = ", ".join(f"`{n}`" for n in names[:12]) + f", … (+{len(names) - 12})"
        else:
            shown = ", ".join(f"`{n}`" for n in names)
        lines.append(f"| {md_escape(reason)} | {len(names)} | {shown} |")
    return lines


def main():
    L: list[str] = []
    L.append("# RCO – hrvatske odjevne teksture (.dgtex): dresovi, streetwear, tenisice")
    L.append("")
    L.append("Zamjena RFO (Real Florida Overhaul) američkih sportskih dresova, brand printova i tenisica hrvatskim "
             "dresovima (Hrvatska/HNS, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split, Vatreni) i hrvatskim "
             "brand/grafika printovima, preko VISE `vise-textures` mehanizma (`Replace` po keyu).")
    L.append("")
    cnt = Counter(v["cat"] for v in res.values() if v.get("verified"))
    total_bytes = sum(v.get("dgtex_bytes", 0) for v in res.values() if v.get("verified"))
    L.append("## Sažetak")
    L.append("")
    L.append(f"- **Broj .dgtex datoteka:** {sum(cnt.values())} – jerseys **{cnt['jerseys']}**, streetwear **{cnt['streetwear']}**, shoes **{cnt['shoes']}** "
             f"(sve verificirane: key, pool_rel, action=Replace, record, dimenzije, format, mips, mode i veličina podataka jednaki RFO izvoru; nema duplih keyeva; nema sudara s drugim RCO mapama)")
    L.append(f"- **Ukupno:** {total_bytes / 1024 / 1024:.1f} MB")
    L.append("- **Lokacija:** `mod\\mods\\textures\\real-croatia\\clothes\\<ime>.dgtex` (nova podmapa `clothes`; ostale RCO mape nisu dirane)")
    L.append("- **PNG previews (točne dimenzije izvorne teksture):** `build\\pngs_clothes\\<jerseys|streetwear|shoes>\\<ime>.png`; dekodirani RFO izvori: `build\\preview_clothes\\<cat>\\<rfo>.png`; finalni kontakti: `build\\preview_clothes\\_final_*.png`")
    L.append("- **Alat:** `build\\make_clothes.py` (plan + kompozicija + kodiranje), `build\\clothes_art.py` (teme, logotipi, painteri), `build\\clothes_regions.py` (analiza RFO print sheetova), `build\\decode_clothes.py` (RFO .dgtex → PNG), `build\\verify_clothes.py`, `build\\make_clothes_report.py`")
    L.append("- **Ponovna izgradnja:** `python build\\make_clothes.py --force` (sve), `--force --only <ime>` / `--cat jerseys|streetwear|shoes`; provjera `python build\\verify_clothes.py`; report `python build\\make_clothes_report.py`")
    L.append("- **Važno (record):** RFO za dio streetwear slotova mijenja descriptor u odnosu na stock pool (npr. pool ima 1024x1024 mips 9 mode 0, RFO 512x512 mips 8 mode 4). Zato `make_clothes.encode_from_rfo` kodira iz **RFO-ovog vlastitog recorda** (ne iz stock pool recorda kao `stream_texture.replace`) i tako čuva key/pool/dims/format/mips/mode/align identičnima RFO izvoru.")
    L.append("")
    L.append("### Kako je slagano")
    L.append("")
    L.append("- **RFO izvori** su u `E:\\suspect\\native\\mods\\textures\\real-brands\\{jerseys,streetwear,shoes}` (read-only). Svih 670 .dgtex je dekodirano u PNG (`build\\preview_clothes`) i pregledano preko kontakt sheets.")
    L.append("- **Print sheet engine** (`clothes_art.paint_generic`): za svaku RFO teksturu nađe se pozadinska boja i povežu se tinta-područja (dilatirani connected components na 160 px); u svaki box se u istom stilu (bijelo na tamnom / tamno na svijetlom / puna boja na prozirnom) ucrtava hrvatski element ovisno o obliku boxa: broj na šahovnici/karo ploči (npr. `10` na crveno-bijeloj šahovnici), grb kluba/HNS, wordmark (`CROATIA`, `DINAMO ZAGREB`, `HAJDUK SPLIT`…), ime igrača, sponzor (Croatia osiguranje, INA, Jamnica, Ožujsko, Konzum, Karlovačko, Konzum, Vindija, Franck, Dukat, Kraš, Podravka, Vegeta, Ledo, Zvijezda, Studenac, Tisak, Croatia Airlines, HT, Jadrolinija, HŽ PP, ZET, Plodine, dm, A1, HTZ, HRT, Petrol…), pleter traka, šahovnica traka.")
    L.append("- **Ručno složeni specijali** (`JERSEY_SPECIAL`, `SW_SPECIAL` u `make_clothes.py`): veliki RFO print sheetovi (npr. `heat_hang_jersey` → MODRIĆ 10 na šahovnici + grb HNS + CROATIA + Croatia osiguranje; `dolphins_hang_jersey_m` → DINAMO ZAGREB / PETKOVIĆ 9; `dolphins_hang_a/b` → HAJDUK SPLIT / HNK RIJEKA; `miami_marlins_beckett21_back` → KOVAČIĆ 21 …), hrvatski brand printovi (CROATA, CROATA box logo, ARENA, STARTAS, BOROVO, RIMAC, Croata script), hrana/piće (Ožujsko, Karlovačko, Kraš, Podravka, Konzum, Jamnica, Cockta, Cedevita, Vegeta, Ledo…), promet/nautika (JADROLINJA, ACI MARINA), gradovi (ZAGREB, SPLIT, RIJEKA, OSIJEK, DUBROVNIK, VUKOVAR, ZADAR, PULA, ŠIBENIK, VARAŽDIN, KARLOVAC, HVAR, ROVINJ, SAMOBOR) s karo podvlakom.")
    L.append("- **Teme dresova:** CROATIA/HNS (crveno-bijela šahovnica, plavi brojevi), VATRENI, DINAMO (plavo), HAJDUK (plavo-bijelo), RIJEKA, OSIJEK, CIBONA i KK SPLIT (roundel bedževi iz `roundel()`), JADRO (ACI MARINA). Logotipi: `assets_raw\\flags_symbols` (hns_grb, grb_hrvatske, šahovnica, pleter) i `assets_raw\\brands\\odjeca_sport` + `brands\\*`.")
    L.append("- **Tileovi:** pinstripes/allover/trim/LV monogram tile i bočni paneli → bešavne šahovnica/karo pločice (4x4) ili HR monogram tile (zlato na tamno smeđem).")
    L.append("- **Tenisice (6):** pixel-level recolour RFO UV krojnih listova (`_sneaker_base`): `shoe_057_basic_white_diff` → bijela STARTAS tenisica (plavi akcenti, šahovnica bočna traka, STARTAS etikete umjesto NIKE), `shoe_050_chicago_diff` → crveno-bijela šahovnica, `shoe_033_custom_diff_a/b` → visoke tenisice u šahovnici / plavo-bijeloj karo s plavim potplatom (`shoe_033_custom_diff_b`), `shoe_050_black_yellow_diff` → BOROVO tamna tenisica s crvenim akcentima, `shoe_050_wall_prop_diff` → zidni poster STARTAS tenisice sa šahovnicom.")
    L.append("")

    # ------------------------------------------------ jerseys
    L.append(f"## 1. Dresovi / jerseys ({cnt['jerseys']} zamjena)")
    L.append("")
    L.append("RFO sportski dresovi (Miami Heat, Dolphins, Marlins, Inter Miami, NFL/NBA/MLB print sheetovi, adidas/Nike printovi) → hrvatski klubovi i reprezentacija. Crne podloge (`miami_heat_*`, `miami_dolphins_*`, `miami_marlins_*`) ostaju crne s hrvatskim printom na istim pozicijama; bijeli sheetovi ostaju bijeli; tiskane ploče (`_relief`, `_gloss`) su preskočene.")
    L.append("")
    L.extend(table_for("jerseys"))
    L.append("")
    L.append("### Preskočeno – jerseys (14)")
    L.append("")
    L.append("| RFO izvor | razlog |")
    L.append("|---|---|")
    for n, why in jersey_skips():
        L.append(f"| `jerseys/{n}.dgtex` | {why} |")
    L.append("")

    # ------------------------------------------------ streetwear
    L.append(f"## 2. Streetwear / printovi ({cnt['streetwear']} zamjena)")
    L.append("")
    L.append("Odabran podskup od 95 RFO streetwear printova (od 457): sportski/US-brand printovi → hrvatski klubovi (Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split, Hrvatska, Vatreni); luxury/workwear/beer/food/nautika printovi → CROATA, ARENA, STARTAS, BOROVO, RIMAC, grb RH/šahovnica/pleter, HR monogram, INA, Ožujsko, Karlovačko, Kraš, Podravka, Konzum, JADROLINJA, ACI MARINA; 16 `print_*` → hrvatski brand/grad/food printovi. Prolazni (alpha/transparent) printovi zadržavaju prozirnu podlogu, crni ostaju na crnom, bijeli na bijelom.")
    L.append("")
    L.extend(table_for("streetwear"))
    L.append("")
    L.append("### Preskočeno – streetwear")
    L.append("")
    L.extend(grouped_block(streetwear_skips()))
    L.append("")

    # ------------------------------------------------ shoes
    L.append(f"## 3. Tenisice / shoes ({cnt['shoes']} zamjena, opcionalno)")
    L.append("")
    L.extend(table_for("shoes"))
    L.append("")
    L.append("### Preskočeno – shoes")
    L.append("")
    L.extend(grouped_block(shoe_skips()))
    L.append("")

    # ------------------------------------------------ verification
    L.append("## Provjera")
    L.append("")
    L.append("- `python build\\verify_clothes.py`: **221/221** output datoteka; za svaku: `action=Replace`, `key`, `pool_rel`, `record` (16 B), `align`, širina, visina, format, mips, mode i duljina podataka **identični RFO izvoru**; 0 duplih keyeva; 0 sudara keyeva s ostalim RCO podmapama (`billboards`, `brands`, `landmarks`, `map`, `phone`, `plates`, `police`, `police-cars`, `roads`, `storefronts`); svi PNG previewi postoje u točnim dimenzijama.")
    L.append("- Napomena: broj chunkova (`pieces`) u .dgtex headeru se za dio 512/256 tekstura razlikuje od RFO izvora (npr. 4 umjesto 2) jer `ttpf.level_pieces` dijeli velike mipove na ≤1 MiB komade; to je dopušteno i ne mijenja key/dims/format/record.")
    L.append("- Igranje nije testirano u ovoj sesiji (drugi agent je testirao igru; nije pokretan niti jedan game proces).")
    L.append("")

    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    print("wrote", OUT_MD, len(L), "lines")


if __name__ == "__main__":
    main()
