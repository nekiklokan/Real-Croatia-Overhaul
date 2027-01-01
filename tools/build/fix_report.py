import pathlib
p=pathlib.Path(r"E:\real_croatia_overhaul\mod\TEXTURES_BILLBOARDS.md")
t=p.read_text(encoding="utf-8")
old="nema duplih keyeva među billboardima, ni preklapanja s 482 keya u ostalim podfolderima `real-croatia` (brands, phone, plates, police, police-cars)."
new="nema duplih keyeva među billboardima, ni preklapanja s keyevima u ostalim podfolderima `real-croatia` (zadnja provjera: 733 .dgtex datoteke / 733 keya izvan billboards, 0 preklapanja)."
assert old in t, "old not found"
p.write_text(t.replace(old,new),encoding="utf-8")
print("ok")
