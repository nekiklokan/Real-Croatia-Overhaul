import json, collections, csv
ROOT = r"E:\real_croatia_overhaul"
info = json.load(open(ROOT + r"\build\preview_storefronts\rfo_info.json"))
rows = {r["name"]: r for r in csv.DictReader(open(ROOT + r"\build\rfo_inventory.csv", encoding="utf-8"))}
c = collections.Counter()
for n, v in info.items():
    f = rows[n]["format"].split("_")[0]
    tr = v["alpha_min"] < 255
    c[(f, "transp" if tr else "opaque")] += 1
print(c)
for n, v in sorted(info.items()):
    r = rows[n]
    tag = "T" if v["alpha_min"] < 255 else "O"
    print(f"{n} {tag} {r['width']}x{r['height']:<4} {r['format'].split('_')[0]:4} amin={v['alpha_min']:3} amean={v['alpha_mean']:6} std={v['std']:6} rgb={v['rgb_mean']}")
