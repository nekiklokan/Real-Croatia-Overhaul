import json
import sys

rows = json.load(open(r"E:\real_croatia_overhaul\build\clothes_stats.json", encoding="utf-8"))
cat = sys.argv[1]
filt = sys.argv[2] if len(sys.argv) > 2 else None
for x in rows:
    if x["cat"] != cat:
        continue
    kind = "BC5-NM" if x["fmt"] == "BC5_UNORM" else ("BC4" if x["fmt"] == "BC4_UNORM" else (
        "alpha" if x["trans"] > 0.05 else ("black" if x["black"] > 0.3 else ("white" if x["white"] > 0.3 else "other"))))
    if filt and filt not in kind:
        continue
    print(f"{x['name']:<38} {x['w']}x{x['h']} {x['fmt']:<16} {kind:<6} tr={x['trans']:.2f} bl={x['black']:.2f} wh={x['white']:.2f} mean={x['mean']}")
