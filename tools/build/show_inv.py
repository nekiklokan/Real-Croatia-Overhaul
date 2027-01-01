import csv, sys
rows = list(csv.DictReader(open(r'E:\real_croatia_overhaul\build\rfo_inventory.csv', encoding='utf-8')))
filt = sys.argv[1:] if len(sys.argv) > 1 else None
for cat in sorted(set(r['category'] for r in rows)):
    if filt and not any(f in cat for f in filt):
        continue
    print('=====', cat, sum(1 for r in rows if r['category'] == cat))
    for r in rows:
        if r['category'] == cat:
            print(f"{r['name']:<42} {r['key']} {r['width']}x{r['height']:<5} {r['format']:<5} m{r['mips']:<2} {r['size_kb']:>6}KB {r['pool_rel']}")
