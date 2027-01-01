import csv
from collections import Counter
rows = list(csv.DictReader(open(r"E:\real_croatia_overhaul\build\rfo_inventory.csv", encoding="utf-8")))
by = {}
for r in rows:
    by.setdefault(r["name"], []).append(r)
for n, rs in by.items():
    if len(rs) > 1 and not n.startswith(("store_sign", "city_sign", "bank_inside", "restaurant_inside")):
        print(n, [(r["file"], r["width"] + "x" + r["height"]) for r in rs])
print("---")
for n in ["tmobile_5g_bb1", "tmobile_5g_bb2", "sprite_miami_bb", "publix_miami_bb"]:
    r = by[n][0]
    print(n, r["key"], r["width"] + "x" + r["height"], r["format"], r["size_kb"], r["file"])
