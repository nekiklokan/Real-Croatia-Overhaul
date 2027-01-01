#!/usr/bin/env python3
"""End-to-end builder for the RCO Croatian landmark addon props.

For each landmark:
  1. builds the atlas PNG (PIL, photo-based) and LOD0..LOD3 OBJs (procedural, kit.py)
  2. stream_prop.py: OBJ + camera donor -> addon/<name>.zdr + addon/<name>.ztyp (on VISE 1.2.6)
  3. patch_typ_bounds.py: archetype bounds / lodDist of the addon ztyp set to the model's real size
  4. stream_texture.py add: atlas PNG -> <name>_base.dgtex (new texture in ttdb_props_2_3 pool)
  5. stream_texture.py slot: shader 0 DiffuseTex -> the new texture
  6. check_zdr.py + typ_info.py validation, then copies the final files into mod/

Run (no -I, numpy is in the user site):
  python tools/3d/landmarks/build_landmarks.py [name ...]
"""
import importlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "stream-prop"))
from patch_typ_bounds import patch as patch_typ  # noqa: E402
import kit  # noqa: E402

GAME = r"C:\GTAVI_DUMP"
POOL = os.path.join(GAME, "data", "ttdb", "props", "ttdb_props_2_3.ttpf")
STREAM_PROP = os.path.join(ROOT, "tools", "stream-prop", "stream_prop.py")
STREAM_TEX = os.path.join(ROOT, "tools", "vise_stream", "stream_texture.py")
CHECK_ZDR = os.path.join(ROOT, "tools", "3d", "check_zdr.py")
TYP_INFO = os.path.join(ROOT, "tools", "3d", "typ_info.py")
DONOR_DR = os.path.join(ROOT, "build", "3d_test", "donor_trim", "Prop_Am_Camera_Action_01a.#dr")
DONOR_TYP = os.path.join(ROOT, "build", "3d_test", "donor_trim", "am_electronics.#typ")
DONOR_MODEL = "prop_am_camera_action_01a"
DR_FLAGS = "0x5DAB,0x11D71"
TYP_FLAGS = "0xB0000,0x3"

BUILD = os.path.join(ROOT, "build", "3d_landmarks")
MOD = os.path.join(ROOT, "mod")
MOD_ADDON = os.path.join(MOD, "mods", "stream", "real-croatia", "addon")
MOD_TEX = os.path.join(MOD, "mods", "textures", "real-croatia", "landmarks")

# template 0x173AE9353D888102 = ttdb_props_2_3 index 938 BC1_UNORM_SRGB 2048x2048 (2048 atlas)
# template 0xFFE5E295FAAFF3D2 = ttdb_props_2_3 index 10792 BC1_UNORM_SRGB 1024x1024 (1024 atlas)
TPL_2048 = "0x173AE9353D888102"
TPL_1024 = "0xFFE5E295FAAFF3D2"

LANDMARKS = {
    "arena_pula": dict(module="arena", template=TPL_2048, lod=(110, 260, 520, 9998), typ_lod=700, hd=200,
                       tex_name="rco_lm_arena_pula_base"),
    "zagreb_katedrala": dict(module="katedrala", template=TPL_1024, lod=(90, 220, 450, 9998), typ_lod=650, hd=200,
                             tex_name="rco_lm_zagreb_katedrala_base"),
    "dioklecijanova_palaca": dict(module="palaca", template=TPL_1024, lod=(90, 220, 450, 9998), typ_lod=600, hd=180,
                                  tex_name="rco_lm_dioklecijanova_palaca_base"),
    "sv_marko": dict(module="sv_marko", template=TPL_1024, lod=(70, 160, 320, 9998), typ_lod=450, hd=140,
                     tex_name="rco_lm_sv_marko_base"),
}


def run(cmd, cwd=ROOT):
    print("> " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.stdout:
        print(r.stdout.rstrip())
    if r.stderr.strip():
        print(r.stderr.rstrip())
    if r.returncode != 0:
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(cmd)}")
    return r.stdout


def build_one(name, report):
    cfg = LANDMARKS[name]
    mod = importlib.import_module(cfg["module"])
    work = os.path.join(BUILD, "out", name)
    obj_dir = os.path.join(BUILD, "objs")
    atl_dir = os.path.join(BUILD, "atlases")
    os.makedirs(obj_dir, exist_ok=True)
    os.makedirs(atl_dir, exist_ok=True)
    print(f"\n================ {name} ================")

    # 1) atlas + OBJs
    atlas_img = mod.make_atlas()
    atlas_png = os.path.join(atl_dir, name + ".png")
    atlas_img.save(atlas_png)
    print(f"atlas {name}.png {atlas_img.size}")
    objs, tris = [], []
    bounds0 = None
    for lvl in range(4):
        mesh = mod.build(lvl)
        oname = name if lvl == 0 else f"{name}_lod{lvl}"
        path = os.path.join(obj_dir, oname + ".obj")
        n, lo, hi = kit.write_obj(path, mesh, oname)
        objs.append(path)
        tris.append(n)
        if lvl == 0:
            bounds0 = (lo, hi)

    # 2) stream_prop -> addon/<name>.zdr + addon/<name>.ztyp
    out_dir = os.path.join(work, "stream")
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    cmd = [sys.executable, "-I", STREAM_PROP,
           "--obj", objs[0], "--lod-obj", *objs[1:],
           "--out", out_dir,
           "--donor-dr", DONOR_DR, "--dr-flags", DR_FLAGS,
           "--donor-typ", DONOR_TYP, "--typ-flags", TYP_FLAGS,
           "--donor-model", DONOR_MODEL,
           "--name", name, "--textured", "surf@0",
           "--lod-dist", ",".join(str(x) for x in cfg["lod"])]
    run(cmd)
    zdr = os.path.join(out_dir, "addon", name + ".zdr")
    ztyp = os.path.join(out_dir, "addon", name + ".ztyp")
    zdr_size_before_tex = os.path.getsize(zdr)

    # 3) archetype bounds / lodDist
    lo, hi = bounds0
    patch_typ(ztyp, lo, hi, cfg["typ_lod"], cfg["hd"], name, pad=2.0)

    # 4) texture add
    tex_dgtex = os.path.join(work, "textures", name + "_base.dgtex")
    out = run([sys.executable, STREAM_TEX, "add", "--pool", POOL, "--template", cfg["template"],
               "--png", atlas_png, "--name", cfg["tex_name"], "--out", tex_dgtex])
    m = re.search(r"added texture '([^']+)' \(key (0x[0-9A-Fa-f]+), nameHash (0x[0-9A-Fa-f]+)\) (\S+) (\S+)", out)
    if not m:
        raise SystemExit("could not parse stream_texture.py add output")
    tex_actual, tex_key, tex_hash, tex_fmt, tex_dim = m.groups()

    # 5) slot shader 0 DiffuseTex
    run([sys.executable, "-I", STREAM_TEX, "slot", zdr, "--slot", "DiffuseTex", "--texture", tex_actual])

    # 6) validation
    chk = run([sys.executable, "-I", CHECK_ZDR, zdr])
    run([sys.executable, "-I", TYP_INFO, ztyp, "--model", name])

    # 7) copy into mod/
    os.makedirs(MOD_ADDON, exist_ok=True)
    os.makedirs(MOD_TEX, exist_ok=True)
    shutil.copy2(zdr, os.path.join(MOD_ADDON, name + ".zdr"))
    shutil.copy2(ztyp, os.path.join(MOD_ADDON, name + ".ztyp"))
    shutil.copy2(tex_dgtex, os.path.join(MOD_TEX, name + "_base.dgtex"))
    report[name] = dict(
        model=name, tris_lod=tris, lod_dist=list(cfg["lod"]), typ_lod=cfg["typ_lod"],
        bounds=[[round(v, 2) for v in lo], [round(v, 2) for v in hi]],
        zdr_bytes=os.path.getsize(zdr), ztyp_bytes=os.path.getsize(ztyp),
        texture=dict(name=tex_actual, key=tex_key, name_hash=tex_hash, format=tex_dim, size=tex_fmt,
                     dgtex_bytes=os.path.getsize(tex_dgtex)),
        donor=donor_of(),
    )
    print(f"OK {name}: zdr {os.path.getsize(zdr)} B, ztyp {os.path.getsize(ztyp)} B, dgtex {os.path.getsize(tex_dgtex)} B")


def donor_of():
    return dict(dr="Prop_Am_Camera_Action_01a.#dr", typ="am_electronics.#typ", model=DONOR_MODEL,
                dr_flags=DR_FLAGS, typ_flags=TYP_FLAGS)


def main():
    names = sys.argv[1:] or list(LANDMARKS)
    report_path = os.path.join(BUILD, "landmarks_build.json")
    report = {}
    if os.path.exists(report_path):
        try:
            report = json.load(open(report_path, encoding="utf-8"))
        except Exception:
            report = {}
    for n in names:
        build_one(n, report)
    json.dump(report, open(report_path, "w", encoding="utf-8"), indent=2)
    print("\nreport:", report_path)


if __name__ == "__main__":
    main()
