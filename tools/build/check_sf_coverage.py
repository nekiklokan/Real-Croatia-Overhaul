import csv, pathlib, sys
ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
import make_storefronts as ms
rows = list(csv.DictReader(open(ROOT / "build" / "rfo_inventory.csv", encoding="utf-8")))
rem = {"store_sign_" + r["name"][-8:] for r in []}
allss = [r for r in rows if r["name"].startswith("store_sign_")]
rem = [r for r in allss if r["name"] not in ms.ALREADY_DONE]
specs = ms.specs()
print("specs", len(specs), "remaining", len(rem))
spec_slots = {"store_sign_" + s["slot"] for s in specs}
rem_names = {r["name"] for r in rem}
print("missing from specs:", sorted(rem_names - spec_slots))
print("extra in specs:", sorted(spec_slots - rem_names))
# check assets resolve
for s in specs:
    items = []
    if "items" in s: items += s["items"]
    for side in ("left", "right"):
        if side in s and isinstance(s[side], dict): items += s[side]["items"]
    for side in ("left", "right"):
        if side in s and isinstance(s[side], list): items += s[side]
    for it in items:
        if it["kind"] in ("logo", "clogo"):
            try:
                im = ms.logo_img(it["asset"], bool(it.get("strip")), it.get("tint"), True)
            except Exception as e:
                print("ASSET FAIL", s["out"], it["asset"], e)
    if s["style"] == "pattern_pleter":
        ms.logo_img(s.get("asset", "flags/hrvatski_pleter_11.png"), False, s.get("tint", "FFFFFF"), True)
print("asset check done")
print("styles:", {s['style']: sum(1 for x in specs if x['style']==s['style']) for s in specs})
