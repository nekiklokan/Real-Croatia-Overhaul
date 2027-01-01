#!/usr/bin/env python3
"""Generate mod/TEXTURES_PLATES_POLICE_PHONE.md from build/dgtex_report.json + RFO inventories."""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "vise_stream"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402

RFO = pathlib.Path(r"E:\suspect\native\mods\textures")
REPORT = ROOT / "build" / "dgtex_report.json"
OUT = ROOT / "mod" / "TEXTURES_PLATES_POLICE_PHONE.md"


def main():
    rep = json.loads(REPORT.read_text(encoding="utf-8"))
    lines = []
    A = lines.append
    A("# Real Croatia Overhaul — teksture: tablice, policija/MUP, telefon i aplikacije")
    A("")
    A("Sve teksture su VISE `.dgtex` (DGTX v2, akcija **Replace**): mijenjaju postojeće teksture igre")
    A("po ključu (key) iz stock `.ttpf` poolova, kao RFO. Nijedan game file nije diran.")
    A("")
    A("| Kategorija | Mapa u `mod/mods/textures/real-croatia/` | Broj `.dgtex` | RFO predložak |")
    A("|---|---|---:|---|")
    src_map = {
        "plates": "`real-miami/plates/` (114 datoteka; 93 zamijenjeno, 21 normal mapa preskočeno)",
        "police": "`real-miami/police/` (26 datoteka; svih 26 zamijenjeno)",
        "police-cars": "`real-miami/police-cars/` (197 datoteka; svih 197 zamijenjeno)",
        "phone": "`real-apps/` (107) + `real-iphone/` (14); 64 zamijenjeno",
    }
    for cat in ("plates", "police", "police-cars", "phone"):
        rows = [r for r in rep[cat] if r["status"] in ("built", "cached")]
        A(f"| {cat} | `{cat}/` | {len(rows)} | {src_map[cat]} |")
    total = sum(len([r for r in rep[c] if r["status"] in ("built", "cached")]) for c in rep)
    A(f"| **UKUPNO** | | **{total}** | |")
    A("")
    A("- Izvorni PNG-ovi (međukoraci): `build/pngs_plates_police_phone/{plates,police,police-cars,phone}/`")
    A("- Generator skripte: `tools/hr/` (`gen_plates.py`, `gen_police.py`, `gen_police_cars.py`, `gen_phone.py`,")
    A("  `build_dgtex.py`, `common.py`). Ponovno generiranje: `python tools/hr/gen_*.py` pa")
    A("  `python tools/hr/build_dgtex.py all`.")
    A("- Alat: `tools/vise_stream/stream_texture.py` (u lokalnoj kopiji `zdr_slots` se importa lijeno jer")
    A("  `stream-prop` moduli nisu bili pristutni; logika `replace` je ista, preko `dgtex.write_dgtex`).")
    A("- Novo ime je uvijek `hr_<isto ime kao RFO izvor>.dgtex`; ključ i `pool_rel` su prepisani iz RFO")
    A("  `.dgtex` headera i provjereni nakon zapisa (svi key > 1 KB, svi key/pool identični izvoru).")
    A("")
    A("## 1. Registarske tablice (`plates/`, 93)")
    A("")
    A("Sve 512x256 BC1_UNORM_SRGB (kao RFO). Standardne tablice: EU plava traka s 12 zvjezdica i `HR`,")
    A("kod grada (npr. `ZG`), grb Republike Hrvatske, broj `123-AB`. Tematske tablice imaju hrvatski")
    A("motiv (klub, ustanova, grad, branitelji, županija…) i žutu HR naljepnicu s registracijom.")
    A("")
    A("| RFO izvor | Key | Novo ime | Opis |")
    A("|---|---|---|---|")
    for r in rep["plates"]:
        A(f"| `{r['src'].split('/')[-1]}` | `{r['key']}` | `hr_{pathlib.Path(r['out']).name[3:]}` | {r['label']} |")
    A("")
    A("Preskočeno (tablice): 21 normal mapa `fl_plate_norm_*_n.dgtex` (BC5_UNORM, `vehicles` poolovi) —")
    A("ostavljeni RFO-u; nove hrvatske tablice su plosnate pa RFO normala i dalje odgovara.")
    A("")
    A("## 2. Policija / MUP (`police/`, 26)")
    A("")
    A("| RFO izvor | Key | Novo ime | Opis |")
    A("|---|---|---|---|")
    for r in rep["police"]:
        A(f"| `{r['src'].split('/')[-1]}` | `{r['key']}` | `{pathlib.Path(r['out']).name}` | {r['label']} |")
    A("")
    A("## 3. Policijska vozila (`police-cars/`, 197)")
    A("")
    A("RFO `*_car_*.dgtex` su maske za liverije (kanali R/G/B = slojevi boje, alpha 255; formati BC7/BC1).")
    A("Hrvatske zamjene čuvaju dimenzije, kanale i položaj (bbox) svakog sloja: tekst → `POLICIJA` /")
    A("`MUP RH` / ime grada, pruge → pruge, pečat → okrugli pečat s grbom/MUP-om. Gradovi su mapirani")
    A("na hrvatske: Miami-Dade→Zagreb, Miami Beach→Split, Broward→Rijeka, Collier→Pula,")
    A("Clewiston→Vukovar, Fort Myers→Zadar, Fort Lauderdale→Osijek, Homestead→Slavonski Brod,")
    A("Key Largo→Makarska, Marion→Karlovac, Monroe→Dubrovnik, Naples→Šibenik, Ocala→Varaždin.")
    A("Posebno: vatrogasci (`VATROGASCI`), HGSS (`HGSS`), zatvorska policija (`ZATVORSKA POLICIJA`),")
    A("prometna policija (`PROMETNA POLICIJA`), sud. medicina (`SUDSKA MEDICINA`), hitna (`HITNA POMOĆ`),")
    A("komunalne službe (`HEP`, `ZRAČNA LUKA`, `KB ZAGREB`, `ZET`, `TAXI`).")
    A("")
    A("| RFO izvor | Key | Novo ime | Tip slojeva |")
    A("|---|---|---|---|")
    for r in rep["police-cars"]:
        A(f"| `{r['src'].split('/')[-1]}` | `{r['key']}` | `{pathlib.Path(r['out']).name}` | {r['label']} |")
    A("")
    A("## 4. Telefon, aplikacije i pozadine (`phone/`, 64)")
    A("")
    A("| RFO izvor | Key | Novo ime | Opis |")
    A("|---|---|---|---|")
    for r in rep["phone"]:
        A(f"| `{r['src'].split('/')[-1]}` | `{r['key']}` | `{pathlib.Path(r['out']).name}` | {r['label']} |")
    A("")
    # skipped list for phone
    done = {r["src"] for r in rep["phone"]}
    skipped = []
    for p in sorted((RFO / "real-apps").rglob("*.dgtex")) + sorted((RFO / "real-iphone").rglob("*.dgtex")):
        rel = p.relative_to(RFO).as_posix()
        if rel not in done:
            skipped.append(rel)
    A(f"Preskočeno (telefon/aplikacije): {len(skipped)} RFO slotova koji su globalne aplikacije/ikone")
    A("(Instagram, WhatsApp, ChatGPT, Uber, Tinder, Zillow, kamera, postavke, sat, baterija…) ili")
    A("hardverske teksture iPhone kućišta (`real-iphone/phone/*`):")
    A("")
    A(", ".join(f"`{s}`" for s in skipped))
    A("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", OUT, len(lines), "lines")


if __name__ == "__main__":
    main()
