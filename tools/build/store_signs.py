import csv
rows = list(csv.DictReader(open(r"E:\real_croatia_overhaul\build\rfo_inventory.csv", encoding="utf-8")))
ss = [r for r in rows if r["name"].startswith("store_sign_")]
from collections import Counter
print(len(ss), Counter((r["width"], r["height"]) for r in ss))
for r in ss:
    print(f"{r['name']:<24} {r['key']} {r['width']}x{r['height']:<4} {r['format']:<16} {r['size_kb']:>5}KB {r['pool_rel'].split(chr(92))[-1]}")
