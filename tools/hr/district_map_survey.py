import json, re, unicodedata, sys

def parse(path):
    t = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\{\s*orig\s*=\s*"([^"]*)"\s*,\s*name\s*=\s*"([^"]*)"', t):
        out.append((m.group(1), m.group(2)))
    return out

def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

rfo = parse(r"E:\real_croatia_overhaul\tools\rfo_ref\real_south_florida_places.luau")
rco = parse(r"E:\real_croatia_overhaul\mod\scripts\lib\real_croatia_places.luau")
rco_d = {o: n for o, n in rco}
rfo_d = {norm(n): (o, n) for o, n in rfo}
rows = json.load(open(r"E:\real_croatia_overhaul\build\rfo_inspect.json", encoding="utf-8"))
names = [r["name"] for r in rows if r["cat"] == "real-south-florida" and r["sub"] == "districts" and not r["name"].endswith("_glow")]
for n in names:
    key = norm(n.replace("_", " "))
    hit = rfo_d.get(key)
    if not hit:
        # try contains
        cands = [k for k in rfo_d if key.replace(" ", "") in k.replace(" ", "")]
        hit = rfo_d[cands[0]] if len(cands) == 1 else None
    if hit:
        print(f"{n:28s} RFO={hit[1]:32s} stock={hit[0]:28s} RCO={rco_d.get(hit[0], '??')}")
    else:
        print(f"{n:28s} NO RFO MATCH")
