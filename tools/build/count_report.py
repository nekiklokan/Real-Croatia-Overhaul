import re, collections
t = open(r"E:\real_croatia_overhaul\mod\TEXTURES_BRANDS.md", encoding="utf-8").read()
rows = [l for l in t.splitlines() if l.startswith("| `real-miami") or l.startswith("| `real-brands") or l.startswith("| `real-")]
print("table rows:", len(rows))
outs = re.findall(r"`([a-z0-9_]+\.dgtex)` \(\d+ KB\)", t)
print("out refs:", len(outs), len(set(outs)))
print("dgtex mention counts:", t.count("TEXTURES"), "len", len(t))
# group counts
sec = None
cnt = collections.Counter()
for l in t.splitlines():
    if l.startswith("## "):
        sec = l
    if l.startswith("| `real-"):
        cnt[sec] += 1
for k, v in cnt.items():
    print(v, k)
print(t[-1200:])
