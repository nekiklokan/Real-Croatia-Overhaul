import csv, sys
rows = list(csv.DictReader(open(r"E:\real_croatia_overhaul\build\rfo_inventory.csv", encoding="utf-8")))
by = {r["name"]: r for r in rows}
for n in sys.argv[1:]:
    if n not in by:
        print(f"{n:<40} NOT FOUND")
        continue
    r = by[n]
    print(f"{r['name']:<40} {r['category']:<22} {r['key']} {r['width']}x{r['height']:<5} {r['format']:<18} m{r['mips']:<2} {r['size_kb']:>5}KB {r['pool_rel']}")
