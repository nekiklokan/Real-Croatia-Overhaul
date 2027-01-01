import csv, sys
rows = list(csv.DictReader(open(r"E:\real_croatia_overhaul\build\rfo_inventory.csv", encoding="utf-8")))
for cat in sys.argv[1:]:
    names = [r["name"] for r in rows if r["category"] == cat]
    print("=====", cat, len(names))
    print(", ".join(names))
