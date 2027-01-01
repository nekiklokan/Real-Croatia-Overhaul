#!/usr/bin/env python3
"""Zagrebacka katedrala (Zagreb Cathedral, neo-gothic) - twin spires, west facade with rose window
and portal, gabled nave with buttresses, side aisles, octagonal apse.

Scale: towers 11 x 11 m at x=+-15.5, y=-11..0; masonry to 58 m, spires to 108 m (+ gold cross).
Nave 21 m wide, 48 m long; ridge 40.5 m. Origin: between the towers at ground level, +Y = west front.
"""
import math
from PIL import Image
from kit import Atlas, Mesh, tiled_quad, wall, box, lathe
import texutil as T

NAME = "zagreb_katedrala"
SIZE = 1024

REG = {
    "stone":       (0, 0, 512, 512),
    "stone_dark":  (512, 0, 768, 256),
    "trim":        (768, 0, 1024, 256),
    "spire":       (512, 256, 768, 768),
    "roof":        (0, 512, 512, 768),
    "glass":       (768, 256, 896, 384),
    "dark":        (896, 256, 1024, 384),
    "gold":        (768, 384, 896, 448),
    "paving":      (0, 768, 512, 1024),
    "stone_block": (512, 768, 1024, 1024),
}

UP = (0.0, 0.0, 1.0)


def atlas():
    return Atlas(SIZE, SIZE, REG)


def _fnorm(n):
    l = math.hypot(n[0], n[1])
    return (n[0] / l, n[1] / l, 0.0)


def face_poly(mesh, at, n, origin, pts, region, sub=(0.0, 0.0, 1.0, 1.0), offset=0.06, w=None, h=None):
    """Vertical polygon on a wall with outward normal n. pts = [(s, t), ...] in metres from `origin`,
    s to the viewer's right (R = up x n), t up, CCW seen from outside. Mapped into region sub-rect."""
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
    # polygon is CCW from outside in (s,t) -> fan
    for i in range(1, len(P3) - 1):
        mesh.tri(P3[0], P3[i], P3[i + 1], UV[0], UV[i], UV[i + 1], n)


def face_rect(mesh, at, n, origin, s0, s1, t0, t1, region, sub=(0.0, 0.0, 1.0, 1.0), offset=0.06):
    face_poly(mesh, at, n, origin, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)], region, sub, offset, w=abs(s1 - s0), h=abs(t1 - t0))


def lancet_pts(w, h, spring=0.62, shoulder=0.16):
    """Pointed (ogive) gothic window outline, bottom-centre at (0, 0), CCW from bottom-left."""
    return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h * spring), (w * shoulder, h * spring + (h - h * spring) * 0.55),
            (0.0, h), (-w * shoulder, h * spring + (h - h * spring) * 0.55), (-w / 2, h * spring)]


def lancet(mesh, at, n, origin, w, h, glass_region="glass", frame=True, offset=0.06):
    """Gothic window centred horizontally at origin[0..1] on the wall plane, base at origin[2]."""
    if frame:
        fw, fh = w + 0.7, h + 0.6
        pts = [(p[0], p[1]) for p in lancet_pts(fw, fh)]
        face_poly(mesh, at, n, (origin[0], origin[1], origin[2] - 0.25), pts, "trim", (0.1, 0.2, 0.9, 0.8), offset + 0.02)
    pts = lancet_pts(w, h)
    face_poly(mesh, at, n, origin, pts, glass_region, (0.05, 0.05, 0.95, 0.95), offset + 0.07)


def rose(mesh, at, n, centre, r, segs=16, offset=0.06):
    """Circular rose window: trim ring (bigger disc) + glass disc."""
    n = _fnorm(n)
    R = (-n[1], n[0], 0.0)

    def disc(radius, region, off, sub):
        c = (centre[0] + n[0] * off, centre[1] + n[1] * off, centre[2])
        u0, v0, u1, v1 = sub
        uc = at.region_uv(region, (u0 + u1) / 2, (v0 + v1) / 2)
        for k in range(segs):
            a0 = 2 * math.pi * k / segs
            a1 = 2 * math.pi * (k + 1) / segs
            p0 = (c[0] + R[0] * radius * math.cos(a0), c[1] + R[1] * radius * math.cos(a0), c[2] + radius * math.sin(a0))
            p1 = (c[0] + R[0] * radius * math.cos(a1), c[1] + R[1] * radius * math.cos(a1), c[2] + radius * math.sin(a1))
            uv0 = at.region_uv(region, (u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(a0), (v0 + v1) / 2 - (v1 - v0) / 2 * math.sin(a0))
            uv1 = at.region_uv(region, (u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(a1), (v0 + v1) / 2 - (v1 - v0) / 2 * math.sin(a1))
            mesh.tri(c, p0, p1, uc, uv0, uv1, n)

    disc(r * 1.2, "trim", offset + 0.00, (0.1, 0.1, 0.9, 0.9))
    disc(r, "glass", offset + 0.06, (0.08, 0.08, 0.92, 0.92))


def band(mesh, at, lo, hi, region="trim", tiles=(4.0, 4.0)):
    """Protruding string course box around a tower (top visible)."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    box(mesh, [region], (x0, y0, z0), (x1, y1, z1), tiles=tiles, skip=("bottom",), seed=int(z0 * 13))


def tower(mesh, at, cx, cy, level=0):
    """One west tower: masonry 11x11 to z=58, octagonal spire to z=108, corner pinnacles, windows."""
    hw, hd = 5.5, 5.5
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    Z_M = 58.0
    if level <= 1:
        tw = 3.4 if level == 0 else 7.0
        th = 3.0 if level == 0 else 9.0
        # masonry shaft (CCW walk seen from above -> outward faces)
        wall(mesh, ["stone_block" if level == 0 else "stone"], (x1, y1), (x0, y1), 0, Z_M, tw, th, seed=31)       # front +y
        wall(mesh, ["stone"], (x1, y0), (x1, y1), 0, Z_M, tw, th, seed=32)       # outer side +x
        wall(mesh, ["stone"], (x0, y0), (x1, y0), 0, Z_M, tw, th, seed=33)       # back -y
        wall(mesh, ["stone"], (x0, y1), (x0, y0), 0, Z_M, tw, th, seed=34)       # inner side -x
        # corner buttresses / pilasters (protrude 0.45 m beyond both tower faces)
        if level == 0:
            for bx in (x0, x1):
                for by in (y0, y1):
                    sx = 1 if bx == x0 else -1
                    sy = 1 if by == y0 else -1
                    ax0, ax1 = (bx - 1.6, bx + 0.35) if sx > 0 else (bx - 0.35, bx + 1.6)
                    ay0, ay1 = (by - 1.6, by + 0.35) if sy > 0 else (by - 0.35, by + 1.6)
                    box(mesh, ["stone_dark"], (ax0, ay0, 0.0), (ax1, ay1, 54.0), tiles=(2.0, 4.5), skip=("bottom", "top"), seed=40 + int(ax0 + ay0) % 7)
        # string courses
        for zb in ((30.0, 44.0, 54.0) if level == 0 else (30.0, 54.0)):
            band(mesh, at, (x0 - 0.38, y0 - 0.38, zb), (x1 + 0.38, y1 + 0.38, zb + 0.8))
        # windows (front + outer side)
        for n, ox, oy, xr in (((0, 1, 0), cx, y1, (x1, y1)), ((1 if cx > 0 else -1, 0, 0), x1 if cx > 0 else x0, cy, None)):
            side_x = xr[0] if xr else None
            if level == 0:
                # belfry: pair of tall lancets with louvre look
                for s in (-1.55, 1.55):
                    origin = (ox + s, oy, 39.0) if n[1] else (ox, oy + s, 39.0)
                    lancet(mesh, at, n, origin, 2.1, 13.5)
                origin = (ox, oy, 21.0) if n[1] else (ox, oy, 21.0)
                lancet(mesh, at, n, origin, 2.4, 10.5)
                for s in (-2.9, 0.0, 2.9):
                    origin = (ox + s, oy, 4.5) if n[1] else (ox, oy + s, 4.5)
                    lancet(mesh, at, n, origin, 1.25, 9.0, frame=False)
            else:
                origin = (ox, oy, 39.0) if n[1] else (ox, oy, 39.0)
                lancet(mesh, at, n, origin, 3.0, 14.0)
                lancet(mesh, at, n, origin=(ox, oy, 5.0), w=1.8, h=9.0, frame=False)
    else:
        # far LODs: plain shaft
        box(mesh, ["stone_block" if level == 2 else "stone"], (x0, y0, 0.0), (x1, y1, Z_M), tiles=(12.0, 29.0), skip=("bottom", "top"), seed=31 + int(cx))
        if level == 2:
            band(mesh, at, (x0 - 0.38, y0 - 0.38, 54.0), (x1 + 0.38, y1 + 0.38, 54.8))

    # spire
    if level == 0:
        rings = [(Z_M, 5.95), (60.5, 5.6), (66.0, 4.9), (76.0, 3.8), (88.0, 2.5), (99.0, 1.25), (105.0, 0.45), (108.2, 0.04)]
        segs = 8
    elif level == 1:
        rings = [(Z_M, 5.95), (66.0, 4.9), (82.0, 3.2), (99.0, 1.25), (108.2, 0.04)]
        segs = 8
    elif level == 2:
        rings = [(Z_M, 5.95), (80.0, 3.4), (108.2, 0.04)]
        segs = 6
    else:
        rings = [(Z_M, 5.95), (108.2, 0.04)]
        segs = 4
    lathe(mesh, "spire", cx, cy, rings, segs, u_tiles=1, seed=77, rot=math.pi / 8, smooth=True)

    # corner pinnacles
    if level <= 1:
        for bx in (x0 + 0.5, x1 - 0.5):
            for by in (y0 + 0.5, y1 - 0.5):
                if level == 0:
                    prings = [(54.8, 1.05), (56.5, 0.9), (62.0, 0.55), (69.0, 0.04)]
                else:
                    prings = [(54.8, 1.05), (62.0, 0.55), (69.0, 0.04)]
                lathe(mesh, "trim", bx, by, prings, 6 if level == 0 else 4, u_tiles=1, seed=78, smooth=True)

    # gold cross on top
    if level <= 1:
        if level == 0:
            box(mesh, ["gold"], (cx - 0.14, cy - 0.14, 108.0), (cx + 0.14, cy + 0.14, 113.4), tiles=(1, 2), skip=("bottom",), seed=79)
            box(mesh, ["gold"], (cx - 0.9, cy - 0.11, 110.9), (cx + 0.9, cy + 0.11, 111.15), tiles=(1, 1), skip=(), seed=80)
            lathe(mesh, "gold", cx, cy, [(106.8, 0.42), (108.2, 0.34), (109.4, 0.08)], 6, u_tiles=1, seed=81, smooth=True)
        else:
            box(mesh, ["gold"], (cx - 0.16, cy - 0.16, 108.0), (cx + 0.16, cy + 0.16, 113.2), tiles=(1, 3), skip=("bottom",), seed=79)


def build(level=0):
    at = atlas()
    mesh = Mesh(at)
    # ---------------- towers ----------------
    tower(mesh, at, -15.5, -5.5, level)
    tower(mesh, at, +15.5, -5.5, level)

    if level >= 2:
        # ---------- far LODs: simple masses ----------
        # nave
        box(mesh, ["stone_block" if level == 2 else "stone"], (-10.5, -58.0, 0.0), (10.5, -10.0, 27.0), tiles=(7.0, 13.5), skip=("bottom", "top"), seed=101)
        nt = 3 if level == 2 else 1
        # nave roof (two slopes)
        tiled_quad(mesh, ["roof"], (0, -59.8, 40.5), (11.3, -59.8, 26.3), (11.3, -9.0, 26.3), (0, -9.0, 40.5), nt, nt * 2, seed=102)
        tiled_quad(mesh, ["roof"], (0, -9.0, 40.5), (-11.3, -9.0, 26.3), (-11.3, -59.8, 26.3), (0, -59.8, 40.5), nt, nt * 2, seed=103)
        if level == 2:
            # west facade + gable between towers
            wall(mesh, ["stone"], (-10.0, -8.0), (10.0, -8.0), 0, 31.0, 3.4, 3.2, seed=104)
            mesh.tri((-10.0, -8.0, 31.0), (10.0, -8.0, 31.0), (0.0, -8.0, 47.0), at.region_uv("stone", 0.05, 0.7), at.region_uv("stone", 0.95, 0.7), at.region_uv("stone", 0.5, 0.1), (0, 1, 0))
            # rose window disc (8 seg)
            rose(mesh, at, (0, 1, 0), (0.0, -8.0, 23.0), 3.4, segs=8, offset=0.05)
            # aisles
            for sg in (-1, 1):
                xa, xb = (10.5, 17.0) if sg > 0 else (-17.0, -10.5)
                box(mesh, ["stone"], (xa, -52.0, 0.0), (xb, -12.0, 14.5), tiles=(6.0, 9.0), skip=("bottom", "top"), seed=105 + sg)
                if sg > 0:
                    tiled_quad(mesh, ["roof"], (10.5, -52, 17.8), (17.6, -52, 14.0), (17.6, -12, 14.0), (10.5, -12, 17.8), 1, nt, seed=106)
                else:
                    tiled_quad(mesh, ["roof"], (10.5, -12, 17.8), (17.6, -12, 14.0), (17.6, -52, 14.0), (10.5, -52, 17.8), 1, nt, seed=107) if False else None
                    tiled_quad(mesh, ["roof"], (-10.5, -12, 17.8), (-17.6, -12, 14.0), (-17.6, -52, 14.0), (-10.5, -52, 17.8), 1, nt, seed=107)
            # apse
            lathe(mesh, "stone", 0.0, -58.0, [(0.0, 9.5), (24.0, 9.5)], 6, u_tiles=2, seed=108, smooth=False, rot=math.pi / 8)
            lathe(mesh, "roof", 0.0, -58.0, [(24.0, 10.2), (34.0, 0.4)], 6, u_tiles=2, seed=109, smooth=False, rot=math.pi / 8, cap_top=None)
            # paving in front
            if level == 2:
                bl, br, tr, tl = at.rect("paving")
                mesh.quad(((-26, 0.3, 0.04), (26, 0.3, 0.04), (26, 16, 0.04), (-26, 16, 0.04)), (bl, br, tr, tl), (0, 0, 1))
        return mesh

    # ---------------- LOD0 / LOD1 ---------------
    # west facade block between the towers (recessed 3 m behind their front)
    FY = -8.0
    wall(mesh, ["stone"], (10.0, FY), (-10.0, FY), 0.0, 31.0, 3.4, 3.2, seed=104)
    # gable above the facade (faces +Y)
    g_uv = (at.region_uv("stone", 0.05, 0.9), at.region_uv("stone", 0.95, 0.9), at.region_uv("stone", 0.5, 0.15))
    mesh.tri((10.0, FY, 31.0), (-10.0, FY, 31.0), (0.0, FY, 47.0), g_uv[0], g_uv[1], g_uv[2], (0, 1, 0))
    # rose window + gable oculus + portal + side lancets
    rose(mesh, at, (0, 1, 0), (0.0, FY, 23.2), 3.5 if level == 0 else 3.2, segs=16 if level == 0 else 8, offset=0.05)
    if level == 0:
        rose(mesh, at, (0, 1, 0), (0.0, FY, 36.5), 1.5, segs=12, offset=0.05)
        # main portal (pointed doorway with trim)
        pts = lancet_pts(5.4, 10.2, spring=0.55, shoulder=0.14)
        face_poly(mesh, at, (0, 1, 0), (-0.0, FY, 0.0), [(p[0] * 1.24, p[1] * 1.08) for p in pts], "trim", (0.1, 0.1, 0.9, 0.9), 0.06)
        face_poly(mesh, at, (0, 1, 0), (0.0, FY, 0.0), pts, "dark", (0.05, 0.05, 0.95, 0.95), 0.10)
        # gable portal (small pointed hood above)
        for sx in (-6.8, 6.8):
            lancet(mesh, at, (0, 1, 0), (sx, FY, 9.0), 1.9, 11.0)
    else:
        face_rect(mesh, at, (0, 1, 0), (0.0, FY, 0.0), -2.8, 2.8, 0.0, 8.0, "dark", offset=0.08)

    # nave walls: left / right (x = +-10.5), back
    for sg in (-1, 1):
        x = 10.5 * sg
        # right side (sg=+1) faces +X: walk (x, y0)->(x, y1) has right-hand normal (dy,-dx)=(+1,0) when going +y? dy>0 -> (dy, 0) = +X ✓
        if sg > 0:
            wall(mesh, ["stone"], (x, -58.0), (x, -10.5), 0.0, 27.0, 3.4, 3.2, seed=110)
        else:
            wall(mesh, ["stone"], (x, -10.5), (x, -58.0), 0.0, 27.0, 3.4, 3.2, seed=111)
    # nave back wall
    wall(mesh, ["stone"], (-10.5, -58.0), (-10.5, -58.0), 0, 0, 1, 1) if False else None

    # nave roof
    if level == 0:
        nslope, nlen = 4, 12
    else:
        nslope, nlen = 2, 6
    tiled_quad(mesh, ["roof"], (0, -59.8, 40.5), (11.3, -59.8, 26.3), (11.3, -9.0, 26.3), (0, -9.0, 40.5), nslope, nlen, seed=102)
    tiled_quad(mesh, ["roof"], (0, -9.0, 40.5), (-11.3, -9.0, 26.3), (-11.3, -59.8, 26.3), (0, -59.8, 40.5), nslope, nlen, seed=103)
    # ridge cap
    box(mesh, ["trim"], (-0.3, -60.0, 40.2), (0.3, -8.8, 40.9), tiles=(1, 6), skip=("bottom",), seed=112)
    # gable ends of the roof (back) - triangle at y=-58
    if level == 0:
        mesh.tri((-10.5, -58.0, 27.0), (10.5, -58.0, 27.0), (0.0, -58.0, 40.5),
                 at.region_uv("stone", 0.05, 0.9), at.region_uv("stone", 0.95, 0.9), at.region_uv("stone", 0.5, 0.15), (0, -1, 0))

    # side aisles + lean-to roofs + aisle windows + nave buttresses
    for sg in (-1, 1):
        xa, xb = (10.5, 17.0) if sg > 0 else (-17.0, -10.5)
        if level == 0:
            box(mesh, ["stone"], (xa, -52.0, 0.0), (xb, -12.0, 14.5), tiles=(3.4, 3.2), skip=("bottom", "top"), seed=105 + sg)
        else:
            box(mesh, ["stone"], (xa, -52.0, 0.0), (xb, -12.0, 14.5), tiles=(12.0, 7.0), skip=("bottom", "top", "top"), seed=105 + sg)
        if sg > 0:
            tiled_quad(mesh, ["roof"], (10.5, -52, 17.8), (17.6, -52, 14.0), (17.6, -12, 14.0), (10.5, -12, 17.8), 2 if level == 0 else 1, 8 if level == 0 else 4, seed=106)
        else:
            tiled_quad(mesh, ["roof"], (-10.5, -12, 17.8), (-17.6, -12, 14.0), (-17.6, -52, 14.0), (-10.5, -52, 17.8), 2 if level == 0 else 1, 8 if level == 0 else 4, seed=107)
        # aisle end wall facing front (+Y) gets a small lancet
        if level == 0:
            ys = -12.0
            for yw in (-18.0, -25.0, -32.0, -39.0, -46.0):
                # window on the outer aisle wall
                xo = 17.0 * sg
                n = (sg, 0, 0)
                lancet(mesh, at, n, (xo, yw, 4.5), 2.2, 8.0)
            # buttresses on the nave above the aisle roof
            for yb in (-16.0, -23.0, -30.0, -37.0, -44.0, -51.0):
                if sg > 0:
                    box(mesh, ["stone_dark"], (10.5, yb - 0.65, 14.5), (11.5, yb + 0.65, 27.8), tiles=(2, 4), skip=("bottom", "top"), seed=120 + int(yb))
                else:
                    box(mesh, ["stone_dark"], (-11.5, yb - 0.65, 14.5), (-10.5, yb + 0.65, 27.8), tiles=(2, 4), skip=("bottom", "top"), seed=120 + int(yb))
            # clerestory lancets between buttresses on the nave wall
            for yb in (-19.5, -26.5, -33.5, -40.5, -47.5):
                lancet(mesh, at, (sg, 0, 0), (10.5 * sg, yb, 15.8), 2.2, 8.5, frame=False)

    # apse (octagonal) + conical roof
    if level == 0:
        lathe(mesh, "stone", 0.0, -58.0, [(0.0, 9.6), (12.0, 9.6), (24.0, 9.6)], 8, u_tiles=3, seed=108, smooth=False, rot=math.pi / 8)
        for k in range(3):
            ang = math.pi / 2 + (k - 1) * math.pi / 4 * 1.0
            # lancet on the apse faces is skipped (inside the roof line); keep the geometry simple
        lathe(mesh, "roof", 0.0, -58.0, [(24.0, 10.4), (29.0, 6.0), (34.5, 0.4)], 8, u_tiles=2, seed=109, smooth=False, rot=math.pi / 8)
    else:
        lathe(mesh, "stone", 0.0, -58.0, [(0.0, 9.6), (24.0, 9.6)], 6, u_tiles=2, seed=108, smooth=False, rot=math.pi / 8)
        lathe(mesh, "roof", 0.0, -58.0, [(24.0, 10.4), (34.5, 0.4)], 6, u_tiles=2, seed=109, smooth=False, rot=math.pi / 8)

    # paving apron in front of the west door
    if level == 0:
        bl, br, tr, tl = at.rect("paving")
        # tiled 3 x 2 cells
        x0, x1, y0, y1 = -26.0, 26.0, 0.4, 16.0
        nx, ny = 5, 2
        for iy in range(ny):
            for ix in range(nx):
                ax0, ax1 = x0 + (x1 - x0) * ix / nx, x0 + (x1 - x0) * (ix + 1) / nx
                ay0, ay1 = y0 + (y1 - y0) * iy / ny, y0 + (y1 - y0) * (iy + 1) / ny
                mesh.quad(((ax0, ay0, 0.03), (ax1, ay0, 0.03), (ax1, ay1, 0.03), (ax0, ay1, 0.03)),
                          (bl, br, tr, tl), (0, 0, 1))
    return mesh


# ---------------------------------------------------------------------------
# atlas
# ---------------------------------------------------------------------------

def make_atlas():
    im2 = T.photo("zagreb_katedrala_2.jpg")
    im1 = T.photo("zagreb_katedrala_1.jpg")
    at = T.new_atlas(SIZE, SIZE, (120, 112, 98))
    ph_tower = im1.crop((790, 300, 900, 470))     # limestone tower masonry
    ph_tower2 = im2.crop((560, 440, 660, 560))

    stone = T.stone_wall(512, 512, base=(206, 198, 180), seed=21, courses=8, mortar=(156, 146, 128), mortar_px=1,
                         jitter=0.05, warm=0.10, base_warm=(204, 186, 156), block_w=(1.0, 2.2), block_h_var=0.15,
                         rough=0.07, stain=0.22, photo=ph_tower, photo_mix=0.18)
    T.paste(at, stone, REG["stone"])
    sd = T.stone_wall(256, 256, base=(150, 142, 126), seed=22, courses=5, mortar=(96, 88, 74), mortar_px=1,
                      jitter=0.06, warm=0.08, block_w=(1.0, 2.0), rough=0.08, stain=0.3, photo=ph_tower2, photo_mix=0.18)
    T.paste(at, sd, REG["stone_dark"])
    trim = T.stone_wall(256, 256, base=(226, 218, 200), seed=23, courses=4, mortar=(170, 160, 140), mortar_px=1,
                        jitter=0.04, warm=0.08, base_warm=(222, 204, 172), block_w=(1.2, 2.4), rough=0.06, stain=0.15)
    T.paste(at, trim, REG["trim"])
    block = T.stone_wall(512, 256, base=(204, 196, 178), seed=24, courses=4, mortar=(146, 136, 118), mortar_px=2,
                         jitter=0.06, warm=0.10, base_warm=(198, 180, 150), block_w=(1.0, 1.8), rough=0.08, stain=0.25,
                         photo=ph_tower, photo_mix=0.2)
    T.paste(at, block, REG["stone_block"])

    # ornate spire stone: light limestone with gothic ribs / blind tracery
    sp = T.stone_wall(256, 512, base=(212, 204, 188), seed=25, courses=14, mortar=(150, 140, 122), mortar_px=1,
                      jitter=0.05, warm=0.08, base_warm=(206, 190, 162), block_w=(1.4, 2.6), block_h_var=0.1,
                      rough=0.07, stain=0.2)
    from PIL import ImageDraw, ImageFilter
    d = ImageDraw.Draw(sp, "RGBA")
    # vertical ribs (pinnacle strips)
    for x in (10, 250):
        d.rectangle([x - 5, 0, x + 5, 512], fill=(236, 228, 208, 130))
        d.rectangle([x - 6, 0, x - 4, 512], fill=(92, 82, 68, 130))
    for x in (128,):
        d.rectangle([x - 3, 0, x + 3, 512], fill=(236, 228, 208, 90))
    # rows of dark tracery openings
    for r in range(11):
        y = 30 + r * 44
        for x in (64, 128, 192):
            d.polygon([(x - 9, y + 14), (x + 9, y + 14), (x + 5, y - 8), (x, y - 16), (x - 5, y - 8)], fill=(72, 64, 54, 150))
        d.line([(0, y + 22), (256, y + 22)], fill=(110, 98, 82, 120), width=2)
    sp = sp.filter(ImageFilter.GaussianBlur(0.6))
    T.paste(at, sp, REG["spire"])

    # roof: aged copper / slate green-grey tiles (luminance overlay from St Mark's glazed roof photo)
    roof_ph = T.photo("zagreb_gornji_grad_1.jpg").crop((100, 60, 900, 460))
    roof = T.roof_tiles(512, 256, base=(104, 116, 106), seed=31, rows=6, cols=9, jitter=0.10, gap=(46, 52, 46),
                        highlight=1.22, moss=0.35, photo=roof_ph, photo_mix=0.18)
    T.paste(at, roof, REG["roof"])

    # stained glass (dark with leading)
    import numpy as np
    g = Image.new("RGB", (128, 128), (34, 46, 66))
    dg = ImageDraw.Draw(g, "RGBA")
    rng = np.random.default_rng(5)
    cols = [(52, 78, 128), (120, 44, 44), (176, 140, 60), (48, 104, 92), (28, 34, 56), (140, 86, 130)]
    for yy in range(4):
        for xx in range(4):
            c = cols[rng.integers(0, len(cols))]
            dg.rectangle([xx * 32 + 2, yy * 32 + 2, xx * 32 + 30, yy * 32 + 30], fill=c + (200,))
            dg.ellipse([xx * 32 + 8, yy * 32 + 8, xx * 32 + 24, yy * 32 + 24], fill=tuple(min(255, v + 40) for v in c) + (190,))
    dg.line([(0, 0), (128, 128)], fill=(16, 14, 12, 255), width=3)
    dg.line([(128, 0), (0, 128)], fill=(16, 14, 12, 255), width=3)
    T.paste(at, g, REG["glass"])
    T.paste(at, T.add_noise(Image.new("RGB", (128, 128), (24, 19, 16)), 3, 3), REG["dark"])
    # gold gradient
    gold = Image.new("RGB", (128, 64))
    ga = np.zeros((64, 128, 3), dtype=np.float32)
    for y in range(64):
        t = y / 63.0
        ga[y, :] = (238 - 60 * t, 190 - 80 * t, 74 - 50 * t)
    gold = Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8))
    T.paste(at, gold, REG["gold"])

    # paving: cobbles / stone slabs from the cathedral square photo
    pav_src = im2.crop((700, 1180, 1200, 1380))
    pav = T.tile_paving(512, 256, base=(176, 168, 154), seed=41, cells_x=10, cells_y=5, photo=im1.crop((300, 1080, 700, 1240)), photo_mix=0.25)
    T.paste(at, pav, REG["paving"])
    return at


if __name__ == "__main__":
    import sys
    lvl = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    m = build(lvl)
    print(NAME, "LOD", lvl, "tris", m.tri_count(), m.bounds())
