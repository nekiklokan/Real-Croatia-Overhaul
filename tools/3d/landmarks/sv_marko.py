#!/usr/bin/env python3
"""Crkva sv. Marka (St. Mark's Church, Zagreb) - gothic parish church with the famous glazed-tile
roof (Croatian + Zagreb coats of arms from the photo), bell tower with pyramid spire, octagonal apse.

Scale: nave 15 x 28 m, eaves 12 m, ridge 19 m; bell tower 6.2 x 6.2 m to 26 m + spire to 36 m.
Origin: centre of the nave at ground level. +Y = south side (main portal, roof coats of arms facing +Y/+X).
"""
import math
from PIL import Image
from kit import Atlas, Mesh, tiled_quad, wall, box, lathe
import texutil as T

NAME = "sv_marko"
SIZE = 1024

REG = {
    "stone":      (0, 0, 512, 512),
    "stone_dark": (512, 0, 768, 256),
    "trim":       (768, 0, 1024, 256),
    "glass":      (512, 256, 640, 384),
    "dark":       (640, 256, 768, 384),
    "gold":       (768, 256, 896, 320),
    "clock":      (896, 256, 1024, 384),
    "roof_tiles": (512, 384, 1024, 512),
    "roof_art":   (0, 512, 512, 768),
    "roof_art2":  (512, 512, 1024, 768),
    "paving":     (0, 768, 512, 1024),
    "plaster":    (512, 768, 1024, 1024),
}


def atlas():
    return Atlas(SIZE, SIZE, REG)


def _fnorm(n):
    l = math.hypot(n[0], n[1])
    return (n[0] / l, n[1] / l, 0.0)


def face_poly(mesh, at, n, origin, pts, region, sub=(0.0, 0.0, 1.0, 1.0), offset=0.06, w=None, h=None):
    n = _fnorm(n)
    R = (-n[1], n[0], 0.0)
    u0, v0, u1, v1 = sub
    sw = w or (max(p[0] for p in pts) - min(p[0] for p in pts)) or 1.0
    sh = h or (max(p[1] for p in pts) - min(p[1] for p in pts)) or 1.0
    smin = min(p[0] for p in pts)
    tmin = min(p[1] for p in pts)
    P3, UV = [], []
    for (s, t) in pts:
        P3.append((origin[0] + R[0] * s + n[0] * offset, origin[1] + R[1] * s + n[1] * offset, origin[2] + t))
        UV.append(at.region_uv(region, u0 + (s - smin) / sw * (u1 - u0), v1 - (t - tmin) / sh * (v1 - v0)))
    for i in range(1, len(P3) - 1):
        mesh.tri(P3[0], P3[i], P3[i + 1], UV[0], UV[i], UV[i + 1], n)


def lancet_pts(w, h, spring=0.6, shoulder=0.16):
    return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h * spring), (w * shoulder, h * spring + (h - h * spring) * 0.55),
            (0.0, h), (-w * shoulder, h * spring + (h - h * spring) * 0.55), (-w / 2, h * spring)]


def lancet(mesh, at, n, origin, w, h, frame=True, offset=0.06):
    if frame:
        pts = lancet_pts(w + 0.6, h + 0.5)
        face_poly(mesh, at, n, (origin[0], origin[1], origin[2] - 0.2), pts, "trim", (0.1, 0.2, 0.9, 0.8), offset + 0.02)
    face_poly(mesh, at, n, origin, lancet_pts(w, h), "glass", (0.05, 0.05, 0.95, 0.95), offset + 0.07)


def rose(mesh, at, n, centre, r, segs=14, offset=0.06):
    n = _fnorm(n)
    R = (-n[1], n[0], 0.0)

    def disc(radius, region, off):
        c = (centre[0] + n[0] * off, centre[1] + n[1] * off, centre[2])
        uc = at.region_uv(region, 0.5, 0.5)
        for k in range(segs):
            a0 = 2 * math.pi * k / segs
            a1 = 2 * math.pi * (k + 1) / segs
            p0 = (c[0] + R[0] * radius * math.cos(a0), c[1] + R[1] * radius * math.cos(a0), c[2] + radius * math.sin(a0))
            p1 = (c[0] + R[0] * radius * math.cos(a1), c[1] + R[1] * radius * math.cos(a1), c[2] + radius * math.sin(a1))
            uv0 = at.region_uv(region, 0.5 + 0.46 * math.cos(a0), 0.5 - 0.46 * math.sin(a0))
            uv1 = at.region_uv(region, 0.5 + 0.46 * math.cos(a1), 0.5 - 0.46 * math.sin(a1))
            mesh.tri(c, p0, p1, uc, uv0, uv1, n)

    disc(r * 1.18, "trim", offset)
    disc(r, "glass", offset + 0.06)


def build(level=0):
    at = atlas()
    mesh = Mesh(at)
    fine = level == 0
    mid = level <= 1

    X0, X1 = -7.5, 7.5
    Y0, Y1 = -14.0, 14.0
    ZE, ZR = 12.0, 19.0          # eaves, ridge

    # ---------------- nave walls ----------------
    tw, th = (3.0, 3.0) if fine else (9.0, 8.0)
    # +Y (south, portal side) wall faces +Y: walk x1->x0
    wall(mesh, ["stone"], (X1, Y1), (X0, Y1), 0, ZE, tw, th, seed=11)
    # -Y wall faces -Y: walk x0->x1
    wall(mesh, ["stone"], (X0, Y0), (X1, Y0), 0, ZE, tw, th, seed=12)
    # +X wall faces +X: walk y0->y1
    wall(mesh, ["stone"], (X1, Y0), (X1, Y1), 0, ZE, tw, th, seed=13)
    # -X wall faces -X: walk y1->y0
    wall(mesh, ["stone"], (X0, Y1), (X0, Y0), 0, ZE, tw, th, seed=14)

    # ---------------- roof with the painted glazed tiles ----------------
    ov = 0.5
    if fine:
        # each slope: 2 cells along the ridge x 1 down the slope, mapped to roof_art / roof_art2
        bl, br, tr, tl = at.rect("roof_art")
        bl2, br2, tr2, tl2 = at.rect("roof_art2")
        # right slope (+X): p0 ridge far (y0-ov) -> eave far -> eave near -> ridge near; split along y in 2
        ym = 0.0
        for (ya, yb, uvset) in ((Y0 - ov, ym, (bl, br, tr, tl)), (ym, Y1 + ov, (bl2, br2, tr2, tl2))):
            mesh.quad(((0.0, ya, ZR), (X1 + ov, ya, ZE - 0.25), (X1 + ov, yb, ZE - 0.25), (0.0, yb, ZR)), uvset, None)
            # left slope (-X): p0 ridge near -> eave near -> eave far -> ridge far; split same way
            mesh.quad(((0.0, yb, ZR), (X0 - ov, yb, ZE - 0.25), (X0 - ov, ya, ZE - 0.25), (0.0, ya, ZR)), uvset, None)
    else:
        bl, br, tr, tl = at.rect("roof_art")
        mesh.quad(((0.0, Y0 - ov, ZR), (X1 + ov, Y0 - ov, ZE - 0.25), (X1 + ov, Y1 + ov, ZE - 0.25), (0.0, Y1 + ov, ZR)), (bl, br, tr, tl), None)
        mesh.quad(((0.0, Y1 + ov, ZR), (X0 - ov, Y1 + ov, ZE - 0.25), (X0 - ov, Y0 - ov, ZE - 0.25), (0.0, Y0 - ov, ZR)), (bl, br, tr, tl), None)
    # ridge cap
    box(mesh, ["roof_tiles"], (-0.28, Y0 - 0.6, ZR - 0.2), (0.28, Y1 + 0.6, ZR + 0.45), tiles=(1, 4), skip=("bottom",), seed=15)
    # gable triangles (+Y and -Y ends)
    guv = (at.region_uv("stone", 0.05, 0.9), at.region_uv("stone", 0.95, 0.9), at.region_uv("stone", 0.5, 0.12))
    # +Y gable faces +Y: CCW from outside starts at +X side? (R = -X) -> bottom-left = +X
    mesh.tri((X1, Y1, ZE), (X0, Y1, ZE), (0.0, Y1, ZR), guv[0], guv[1], guv[2], (0, 1, 0))
    mesh.tri((X0, Y0, ZE), (X1, Y0, ZE), (0.0, Y0, ZR), guv[0], guv[1], guv[2], (0, -1, 0))

    # ---------------- gothic details ----------------
    if mid:
        # buttresses along both side walls
        if fine:
            for sg in (-1, 1):
                for yb in (-10.5, -5.0, 0.5, 6.0):
                    xo = 7.5 * sg
                    x0, x1 = (xo, xo + 0.85) if sg > 0 else (xo - 0.85, xo)
                    box(mesh, ["stone_dark"], (x0, yb - 0.55, 0.0), (x1, yb + 0.55, ZE - 0.4), tiles=(2.0, 4.0), skip=("bottom", "top"), seed=20 + int(yb + 30))
            # lancet windows on the side walls between buttresses
            for sg in (-1, 1):
                for yw in (-7.8, -2.2, 3.4, 8.8):
                    lancet(mesh, at, (sg, 0, 0), (7.5 * sg, yw, 4.2), 1.7, 6.2, frame=fine)
        # rose window on the +Y gable
        rose(mesh, at, (0, 1, 0), (0.0, Y1, 14.8), 2.1 if fine else 1.9, segs=14 if fine else 8)
        # south portal with pointed arch + gable hood
        if fine:
            pts = lancet_pts(2.9, 5.2, spring=0.62, shoulder=0.15)
            face_poly(mesh, at, (0, 1, 0), (0.0, Y1, 0.0), [(p[0] * 1.28, p[1] * 1.12) for p in pts], "trim", (0.1, 0.1, 0.9, 0.9), 0.06)
            face_poly(mesh, at, (0, 1, 0), (0.0, Y1, 0.0), pts, "dark", (0.05, 0.05, 0.95, 0.95), 0.10)
            for sx in (-4.6, 4.6):
                lancet(mesh, at, (0, 1, 0), (sx, Y1, 4.0), 1.5, 5.4, frame=True)
        else:
            face_poly(mesh, at, (0, 1, 0), (0.0, Y1, 0.0), lancet_pts(3.0, 5.4), "dark", offset=0.08)

    # ---------------- apse (octagonal, at the back -Y) ----------------
    if mid:
        segs = 8
        lathe(mesh, "stone", 0.0, Y0, [(0.0, 4.8), (8.5, 4.8), (11.0, 4.8)], segs, u_tiles=2, seed=30, smooth=False, rot=math.pi / 8)
        lathe(mesh, "roof_tiles", 0.0, Y0, [(11.0, 5.3), (14.2, 0.25)], segs, u_tiles=2, seed=31, smooth=False, rot=math.pi / 8)
        if fine:
            for k in (-1, 0, 1):
                a = -math.pi / 2 + k * math.pi / 4
                nx, ny = math.cos(a), math.sin(a)
                fx, fy = 4.82 * nx, Y0 + 4.82 * ny
                # window on each apse face (faces -Y half)
                if ny < 0.1:
                    lancet(mesh, at, (nx, ny), (fx, fy, 3.2), 1.3, 5.2, frame=False, offset=0.05)

    # ---------------- bell tower (south-west corner) ----------------
    TX0, TX1, TY0, TY1 = -14.2, -8.0, 8.0, 14.2
    ZT = 26.0
    if mid:
        twb, thb = (2.8, 3.6) if fine else (9.0, 9.0)
        wall(mesh, ["stone_dark" if fine else "stone"], (TX1, TY1), (TX0, TY1), 0, ZT, twb, thb, seed=41)   # +Y
        wall(mesh, ["stone"], (TX1, TY0), (TX1, TY1), 0, ZT, twb, thb, seed=42)                           # +X
        wall(mesh, ["stone"], (TX0, TY0), (TX1, TY0), 0, ZT, twb, thb, seed=43)                           # -Y
        wall(mesh, ["stone_dark" if fine else "stone"], (TX0, TY1), (TX0, TY0), 0, ZT, twb, thb, seed=44)  # -X
        # string course + cornice
        box(mesh, ["trim"], (TX0 - 0.35, TY0 - 0.35, 18.6), (TX1 + 0.35, TY1 + 0.35, 19.4), tiles=(4, 1), skip=("bottom",), seed=45)
        box(mesh, ["trim"], (TX0 - 0.45, TY0 - 0.45, ZT - 0.8), (TX1 + 0.45, TY1 + 0.45, ZT), tiles=(4, 1), skip=("bottom",), seed=46)
        # belfry openings (pairs of lancets) and clock on the +Y face
        if fine:
            for s in (-1.25, 1.25):
                lancet(mesh, at, (0, 1, 0), (-11.1 + s, TY1, 20.2), 1.5, 4.8, frame=True)
                lancet(mesh, at, (1, 0, 0), (TX1, 11.1 + s, 20.2), 1.5, 4.8, frame=True)
            lancet(mesh, at, (0, 1, 0), (-11.1, TY1, 5.2), 1.6, 4.6, frame=True)
            lancet(mesh, at, (0, 1, 0), (-11.1, TY1, 11.8), 1.6, 4.2, frame=True)
            rose(mesh, at, (0, 1, 0), (-11.1, TY1, 16.6), 1.25, segs=12)
            rose(mesh, at, (1, 0, 0), (TX1, 11.1, 16.6), 1.25, segs=12)
        else:
            lancet(mesh, at, (0, 1, 0), (-11.1, TY1, 19.5), 2.4, 5.4, frame=False)
            lancet(mesh, at, (1, 0, 0), (TX1, 11.1, 19.5), 2.4, 5.4, frame=False)
    # spire (steep pyramid with glazed tiles)
    if fine:
        rings = [(ZT, 4.6), (ZT + 1.2, 4.2), (ZT + 5.0, 2.9), (ZT + 9.0, 1.3), (ZT + 11.2, 0.05)]
        ssegs = 4
    elif level == 1:
        rings = [(ZT, 4.6), (ZT + 5.0, 2.9), (ZT + 11.2, 0.05)]
        ssegs = 4
    elif level == 2:
        rings = [(ZT, 4.6), (ZT + 11.2, 0.05)]
        ssegs = 4
    else:
        rings = [(ZT, 4.6), (ZT + 11.2, 0.05)]
        ssegs = 4
    lathe(mesh, "roof_tiles", -11.1, 11.1, rings, ssegs, u_tiles=1, seed=47, rot=math.pi / 4, smooth=False)
    # corner pinnacles on the tower
    if fine:
        for px, py in ((TX0 + 0.4, TY0 + 0.4), (TX1 - 0.4, TY0 + 0.4), (TX0 + 0.4, TY1 - 0.4), (TX1 - 0.4, TY1 - 0.4)):
            lathe(mesh, "trim", px, py, [(ZT - 0.2, 0.55), (ZT + 2.2, 0.35), (ZT + 4.0, 0.04)], 4, u_tiles=1, seed=48, smooth=False)
    # gold cross
    if level <= 1:
        if fine:
            box(mesh, ["gold"], (-11.2, 11.0, ZT + 11.0), (-10.96, 11.24, ZT + 15.4), tiles=(1, 2), skip=("bottom",), seed=49)
            box(mesh, ["gold"], (-12.0, 11.0, ZT + 13.4), (-10.2, 11.22, ZT + 13.65), tiles=(2, 1), skip=(), seed=50)
        else:
            box(mesh, ["gold"], (-11.18, 11.02, ZT + 11.0), (-11.0, 11.2, ZT + 15.0), tiles=(1, 3), skip=("bottom",), seed=49)

    # ---------------- paving apron (south square / Marko's trg) ----------------
    if fine:
        nx, ny = 4, 2
        for iy in range(ny):
            for ix in range(nx):
                x0, x1 = -18 + 9 * ix, -18 + 9 * (ix + 1)
                y0, y1 = Y1 + 0.4 + 5 * iy, Y1 + 0.4 + 5 * (iy + 1)
                bl, br, tr, tl = at.rect("paving", flip_u=(ix + iy) % 2 == 1)
                mesh.quad(((x0, y0, 0.03), (x1, y0, 0.03), (x1, y1, 0.03), (x0, y1, 0.03)), (bl, br, tr, tl), (0, 0, 1))
    return mesh


# ---------------------------------------------------------------------------
# atlas
# ---------------------------------------------------------------------------

def make_atlas():
    im_roof = T.photo("zagreb_gornji_grad_1.jpg")
    im_k = T.photo("zagreb_katedrala_2.jpg")
    at = T.new_atlas(SIZE, SIZE, (112, 104, 90))
    ph_stone = im_k.crop((560, 440, 660, 560))
    stone = T.stone_wall(512, 512, base=(212, 202, 184), seed=501, courses=8, mortar=(158, 148, 130), mortar_px=1,
                         jitter=0.05, warm=0.12, base_warm=(212, 190, 158), block_w=(1.0, 1.9), block_h_var=0.15,
                         rough=0.08, stain=0.25, photo=ph_stone, photo_mix=0.16)
    T.paste(at, stone, REG["stone"])
    sd = T.stone_wall(256, 256, base=(160, 150, 132), seed=502, courses=5, mortar=(98, 88, 72), mortar_px=1,
                      jitter=0.06, warm=0.12, block_w=(1.0, 2.0), rough=0.08, stain=0.3)
    T.paste(at, sd, REG["stone_dark"])
    trim = T.stone_wall(256, 256, base=(228, 220, 202), seed=503, courses=4, mortar=(172, 162, 142), mortar_px=1,
                        jitter=0.04, warm=0.08, rough=0.06, stain=0.18)
    T.paste(at, trim, REG["trim"])

    # the famous roof: direct photo crops (both coats of arms + wavy red/white/blue glazed tiles)
    art1 = im_roof.crop((0, 40, 1920, 1000))
    art2 = im_roof.crop((0, 40, 1920, 1000)).transpose(Image.FLIP_LEFT_RIGHT)
    T.paste(at, art1, REG["roof_art"])
    T.paste(at, art2, REG["roof_art2"])
    tiles = T.roof_tiles(512, 128, base=(150, 70, 58), seed=510, rows=4, cols=14, jitter=0.16, gap=(44, 28, 26),
                         highlight=1.25, photo=im_roof.crop((0, 0, 900, 90)), photo_mix=0.15)
    T.paste(at, tiles, REG["roof_tiles"])
    # stained glass / dark / gold / clock
    glass = Image.new("RGB", (128, 128), (36, 48, 66))
    from PIL import ImageDraw
    dg = ImageDraw.Draw(glass, "RGBA")
    for yy in range(4):
        for xx in range(4):
            c = [(60, 84, 130), (128, 52, 48), (176, 144, 70), (52, 100, 90)][(xx + yy * 3) % 4]
            dg.rectangle([xx * 32 + 3, yy * 32 + 3, xx * 32 + 29, yy * 32 + 29], fill=c + (210,))
    T.paste(at, glass, REG["glass"])
    T.paste(at, T.add_noise(Image.new("RGB", (128, 128), (26, 21, 18)), 3, 4), REG["dark"])
    import numpy as np
    ga = np.zeros((64, 128, 3), dtype=np.float32)
    for y in range(64):
        t = y / 63.0
        ga[y, :] = (240 - 54 * t, 196 - 76 * t, 84 - 54 * t)
    T.paste(at, Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8)), REG["gold"])
    # clock face: white disc with roman tick marks
    clk = Image.new("RGB", (128, 128), (40, 36, 30))
    dc = ImageDraw.Draw(clk, "RGBA")
    dc.ellipse([6, 6, 122, 122], fill=(236, 226, 200, 255), outline=(60, 50, 38, 255), width=6)
    for k in range(12):
        a = k * math.pi / 6
        dc.line([(64 + 42 * math.sin(a), 64 - 42 * math.cos(a)), (64 + 52 * math.sin(a), 64 - 52 * math.cos(a))], fill=(40, 32, 26, 255), width=4)
    dc.line([(64, 64), (64 + 26 * math.sin(1.1), 64 - 26 * math.cos(1.1))], fill=(40, 32, 26, 255), width=5)
    dc.line([(64, 64), (64 + 38 * math.sin(4.2), 64 - 38 * math.cos(4.2))], fill=(40, 32, 26, 255), width=4)
    T.paste(at, clk, REG["clock"])
    # paving (cobbles of Marko's square, from the cathedral photo foreground)
    ph_pav = im_k.crop((640, 1180, 1340, 1400))
    pav = T.tile_paving(512, 256, base=(178, 170, 156), seed=520, cells_x=12, cells_y=6, jitter=0.07,
                        joint=(96, 88, 76), joint_px=2, rough=0.08, stain=0.3, photo=ph_pav, photo_mix=0.35)
    T.paste(at, pav, REG["paving"])
    plaster = T.stone_wall(512, 256, base=(206, 196, 176), seed=521, courses=4, mortar=(150, 138, 118), mortar_px=1,
                           jitter=0.04, warm=0.12, base_warm=(200, 180, 148), block_w=(1.4, 2.6), rough=0.07, stain=0.25)
    T.paste(at, plaster, REG["plaster"])
    return at


if __name__ == "__main__":
    import sys
    lvl = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    m = build(lvl)
    print(NAME, "LOD", lvl, "tris", m.tri_count(), m.bounds())
