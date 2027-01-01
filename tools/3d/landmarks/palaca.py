#!/usr/bin/env python3
"""Dioklecijanova palaca (Diocletian's Palace, Split) - fortified rectangular Roman palace:
perimeter walls with four gates and towers, peristyle courtyard with colonnade and prothyron,
Vestibule rotunda, octagonal Mausoleum (cathedral), Jupiter temple, red-roofed inner houses.

Scale (slightly compacted to fit the +-128 m prop budget): 120 x 100 m walls, 16 m high, 2.6 m thick.
Origin: centre of the peristyle. +Y = north (Golden Gate), -Y = south (Brass Gate toward the sea),
+X = east (Silver Gate), -X = west (Iron Gate).
"""
import math
from PIL import Image, ImageDraw
from kit import Atlas, Mesh, tiled_quad, wall, box, lathe
import texutil as T

NAME = "dioklecijanova_palaca"
SIZE = 1024

REG = {
    "stone":      (0, 0, 512, 512),
    "stone_dark": (512, 0, 768, 256),
    "trim":       (768, 0, 1024, 256),
    "roof":       (512, 256, 1024, 512),
    "arch":       (0, 512, 256, 768),
    "shadow":     (256, 512, 512, 640),
    "marble":     (256, 640, 512, 768),
    "paving":     (512, 512, 1024, 768),
    "courtyard":  (0, 768, 512, 1024),
    "ground":     (512, 768, 1024, 1024),
}

HX, HY = 60.0, 50.0
WALL_T = 2.6
Z_WALL = 16.0


def atlas():
    return Atlas(SIZE, SIZE, REG)


# ---------------------------------------------------------------------------
# generic helpers
# ---------------------------------------------------------------------------

def _nrm2(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    return (dx / l, dy / l), l


def gate_wall(mesh, at, a, b, z_top, gate_c, gate_w, z_spring, seed, level=0, regions=("stone", "stone_dark"),
              thick=WALL_T, gate_region="arch"):
    """Wall from a to b (outward on the right-hand walk), with a semicircular arched gate at arc
    fraction gate_c, width gate_w, springing height z_spring. The opening is closed by a dark gate
    quad set back inside the wall thickness."""
    (ux, uy), L = _nrm2(a, b)
    gx, gy = b[0] - a[0], b[1] - a[1]  # same as u*L
    def P(s, z):
        return (a[0] + gx * s, a[1] + gy * s, z)
    s0 = gate_c - gate_w / (2 * L)
    s1 = gate_c + gate_w / (2 * L)
    tw = 3.6 if level == 0 else 8.0
    th = 3.2 if level == 0 else 8.0
    # left / right strips
    for (sa, sb, sd) in ((0.0, s0, 1), (s1, 1.0, 2)):
        ln = (sb - sa) * L
        nu = max(1, int(round(ln / tw)))
        nv = max(1, int(round(z_top / th)))
        tiled_quad(mesh, list(regions), P(sa, 0.0), P(sb, 0.0), P(sb, z_top), P(sa, z_top), nu, nv, seed=seed * 5 + sd)
    # arch spandrel
    r = gate_w * 0.5
    nseg = 6 if level == 0 else 2
    curve = []
    for j in range(nseg + 1):
        ph = math.pi * (1.0 - j / nseg)
        curve.append((gate_c + (r / L) * math.cos(ph), z_spring + r * math.sin(ph)))
    for j in range(nseg):
        (sa, za), (sb, zb) = curve[j], curve[j + 1]
        bl, br, tr, tl = at.rect(regions[(seed + j) % len(regions)])
        mesh.quad((P(sa, za), P(sb, zb), P(sb, z_top), P(sa, z_top)), (bl, br, tr, tl), None)
    # arch soffit + jambs + set-back dark gate
    n = (-uy, ux, 0.0)  # outward normal (right of walk)
    back = 0.55 * thick
    def B(s, z):
        p = P(s, z)
        return (p[0] - n[0] * back, p[1] - n[1] * back, z)
    bl, br, tr, tl = at.rect("stone_dark")
    for j in range(nseg):
        (sa, za), (sb, zb) = curve[j], curve[j + 1]
        mesh.quad((P(sa, za), P(sb, zb), B(sb, zb), B(sa, za)), (bl, br, tr, tl), None)
    for (s_j, left) in ((s0, True), (s1, False)):
        if left:
            mesh.quad((B(s_j, 0.0), P(s_j, 0.0), P(s_j, z_spring), B(s_j, z_spring)), (bl, br, tr, tl), None)
        else:
            mesh.quad((P(s_j, 0.0), B(s_j, 0.0), B(s_j, z_spring), P(s_j, z_spring)), (bl, br, tr, tl), None)
    # dark gate leaf (set back)
    if level <= 1:
        bl, br, tr, tl = at.rect(gate_region)
        mesh.quad((B(s0, 0.0), B(s1, 0.0), B(s1, z_spring), B(s0, z_spring)), (bl, br, tr, tl), n)
        for j in range(nseg):
            (sa, za), (sb, zb) = curve[j], curve[j + 1]
            ua = at.region_uv(gate_region, 0.1 + 0.8 * (sa - s0) / (s1 - s0), 0.9 - 0.5 * (zb - z_spring) / r)
            ub = at.region_uv(gate_region, 0.1 + 0.8 * (sb - s0) / (s1 - s0), 0.9 - 0.5 * (za - z_spring) / r)
            # filled semicircular head: fan from the gate centre at springing level, CCW seen from outside
            c = B(gate_c, z_spring)
            ucen = at.region_uv(gate_region, 0.5, 0.5)
            mesh.tri(c, B(sb, zb), B(sa, za), ucen, ua, ub, n)


def tower_box(mesh, at, cx, cy, hw, hd, z_top, level=0, region="stone", band=True, merlons=False, seed=0):
    """Square wall tower with corner band and optional merlons."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    tw = 3.4 if level == 0 else 9.0
    box(mesh, [region], (x0, y0, 0.0), (x1, y1, z_top), tiles=(tw, 3.6 if level == 0 else 9.0), skip=("bottom", "top"), seed=seed)
    # top cap
    bl, br, tr, tl = at.rect("trim" if level <= 1 else "stone_dark")
    mesh.quad(((x0, y0, z_top), (x1, y0, z_top), (x1, y1, z_top), (x0, y1, z_top)), (bl, br, tr, tl), (0, 0, 1))
    if band and level <= 1:
        bo = 0.35
        box(mesh, ["trim"], (x0 - bo, y0 - bo, z_top - 1.6), (x1 + bo, y1 + bo, z_top - 0.7), tiles=(5, 1), skip=("bottom",), seed=seed + 3)
    if merlons and level == 0:
        # merlons along the four sides
        step = 2.6
        for ((ax, ay), (bx, by)) in (((x0, y1), (x1, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x1, y0)), ((x0, y0), (x0, y1))):
            L = math.hypot(bx - ax, by - ay)
            n = max(2, int(L / step))
            horizontal = abs(bx - ax) > abs(by - ay)
            for k in range(n):
                t = (k + 0.5) / n
                px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                if horizontal:
                    box(mesh, ["trim"], (px - 0.75, py - 0.3, z_top), (px + 0.75, py + 0.3, z_top + 1.1), tiles=(2, 1), skip=("bottom",), seed=seed + k)
                else:
                    box(mesh, ["trim"], (px - 0.3, py - 0.75, z_top), (px + 0.3, py + 0.75, z_top + 1.1), tiles=(2, 1), skip=("bottom",), seed=seed + k)


def column(mesh, at, cx, cy, z0, z1, r=0.5, segs=8, region="marble", plinth=True, level=0):
    """Classical column: plinth box + shaft + capital box."""
    if plinth and level <= 1:
        box(mesh, ["trim"], (cx - r * 1.7, cy - r * 1.7, z0), (cx + r * 1.7, cy + r * 1.7, z0 + 0.45), tiles=(2, 1), skip=("bottom",), seed=int(cx + cy) % 97)
        lathe(mesh, region, cx, cy, [(z0 + 0.45, r), (z1 - 0.55, r * 0.86)], segs, u_tiles=1, seed=1, smooth=True, rot=math.pi / segs)
        box(mesh, ["trim"], (cx - r * 1.5, cy - r * 1.5, z1 - 0.55), (cx + r * 1.5, cy + r * 1.5, z1), tiles=(2, 1), skip=("bottom",), seed=int(cx - cy) % 89)
    else:
        lathe(mesh, region, cx, cy, [(z0, r), (z1, r * 0.86)], max(4, segs // 2 if level >= 2 else segs), u_tiles=1, seed=1, smooth=True, rot=math.pi / max(4, segs))


def gable_house(mesh, at, x0, y0, x1, y1, z_eave, z_ridge, axis="y", level=0, seed=0, wall_regions=("stone",), ov=0.45):
    box(mesh, list(wall_regions), (x0, y0, 0.0), (x1, y1, z_eave), tiles=(3.6, 3.2), skip=("bottom", "top"), seed=seed)
    nslope = 2 if level <= 1 else 1
    nlen = max(1, int(round((y1 - y0) / 4.0))) if level <= 1 else 1
    if axis == "y":
        xm = (x0 + x1) * 0.5
        # right slope (+x): ridge far -> eave far -> eave near -> ridge near
        tiled_quad(mesh, ["roof"], (xm, y0 - ov, z_ridge), (x1 + ov, y0 - ov, z_eave), (x1 + ov, y1 + ov, z_eave), (xm, y1 + ov, z_ridge), nslope, nlen, seed=seed + 1)
        tiled_quad(mesh, ["roof"], (xm, y1 + ov, z_ridge), (x0 - ov, y1 + ov, z_eave), (x0 - ov, y0 - ov, z_eave), (xm, y0 - ov, z_ridge), nslope, nlen, seed=seed + 2)
        gm = at.rect("stone_dark")
        # gable triangles (+y near, -y far)
        mesh.tri((x1, y1, z_eave), (x0, y1, z_eave), (xm, y1, z_ridge), gm[0], gm[1], gm[2], (0, 1, 0))
        mesh.tri((x0, y0, z_eave), (x1, y0, z_eave), (xm, y0, z_ridge), gm[0], gm[1], gm[2], (0, -1, 0))
    else:
        ym = (y0 + y1) * 0.5
        nlen = max(1, int(round((x1 - x0) / 4.0))) if level <= 1 else 1
        # slope facing +y (toward +Y): from ridge at x_far to eave
        # ridge along X at y=ym: near side (+y): quad p0 ridge at x0 (far left?)... use helper: p0=ridge at x0, p1=eave at x0, p2=eave at x1, p3=ridge at x1
        tiled_quad(mesh, ["roof"], (x0 - ov, ym, z_ridge), (x0 - ov, y1 + ov, z_eave), (x1 + ov, y1 + ov, z_eave), (x1 + ov, ym, z_ridge), nslope, nlen, seed=seed + 1)
        tiled_quad(mesh, ["roof"], (x1 + ov, ym, z_ridge), (x1 + ov, y0 - ov, z_eave), (x0 - ov, y0 - ov, z_eave), (x0 - ov, ym, z_ridge), nslope, nlen, seed=seed + 2)
        gm = at.rect("stone_dark")
        # gable triangles at x1 (+X) and x0 (-X)
        mesh.tri((x1, y1, z_eave), (x1, y0, z_eave), (x1, ym, z_ridge), gm[0], gm[1], gm[2], (1, 0, 0))
        mesh.tri((x0, y0, z_eave), (x0, y1, z_eave), (x0, ym, z_ridge), gm[0], gm[1], gm[2], (-1, 0, 0))


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def build(level=0):
    at = atlas()
    mesh = Mesh(at)
    fine = level == 0
    mid = level <= 1

    # ---------------- perimeter walls ----------------
    # north (+Y) with Golden Gate, south (-Y) Brass Gate, east (+X) Silver Gate, west (-X) Iron Gate
    # outward CCW walk: north wall x1->x0 at y=+HY; west wall y+->y- at x=-HX; south x0->x1 at y=-HY; east y-->y+ at x=+HX
    gate_wall(mesh, at, (HX, HY), (-HX, HY), Z_WALL, 0.5, 6.4, 5.2, 11, level)
    gate_wall(mesh, at, (-HX, HY), (-HX, -HY), Z_WALL, 0.5, 5.2, 4.6, 12, level)
    gate_wall(mesh, at, (-HX, -HY), (HX, -HY), Z_WALL, 0.5, 5.2, 4.6, 13, level)
    gate_wall(mesh, at, (HX, -HY), (HX, HY), Z_WALL, 0.5, 5.2, 4.6, 14, level)
    # wall-walk cap (top of walls)
    ix, iy = HX - WALL_T, HY - WALL_T
    cap = at.rect("trim" if mid else "stone_dark")
    zc = Z_WALL
    for quad in (
        ((-HX, iy, zc), (HX, iy, zc), (HX, HY, zc), (-HX, HY, zc)),        # north wall-walk
        ((-HX, -HY, zc), (-ix, -HY, zc), (-ix, HY, zc), (-HX, HY, zc)),    # west
        ((-HX, -HY, zc), (HX, -HY, zc), (HX, -iy, zc), (-HX, -iy, zc)),    # south
        ((ix, -HY, zc), (HX, -HY, zc), (HX, HY, zc), (ix, HY, zc)),        # east
    ):
        mesh.quad(quad, cap, (0, 0, 1))
    # inner faces of the outer walls (seen from inside the palace)
    if mid:
        tw = 3.6 if fine else 9.0
        th = 3.2 if fine else 9.0
        wall(mesh, ["stone_dark"], (-ix, iy), (ix, iy), 0, Z_WALL, tw, th, seed=21)     # north inner faces -Y: walk +x
        wall(mesh, ["stone_dark"], (ix, iy), (ix, -iy), 0, Z_WALL, tw, th, seed=22)     # east inner faces -X: walk -y
        wall(mesh, ["stone_dark"], (ix, -iy), (-ix, -iy), 0, Z_WALL, tw, th, seed=23)   # south inner faces +Y: walk -x? +Y face needs walk -x: from ix->-ix ✓
        wall(mesh, ["stone_dark"], (-ix, -iy), (-ix, iy), 0, Z_WALL, tw, th, seed=24)   # west inner faces +X: walk +y

    # ---------------- towers ----------------
    # corner towers 7x7, 21 m
    for sx in (-1, 1):
        for sy in (-1, 1):
            tower_box(mesh, at, sx * (HX - 1.5), sy * (HY - 1.5), 4.2, 4.2, 21.0, level, region="stone", merlons=fine, seed=30 + sx + sy * 2)
    # wall towers (square)
    towers = [(-26, HY, 3.2, 2.8, 19.0, fine), (26, HY, 3.2, 2.8, 19.0, fine),
              (-24, -HY, 3.2, 2.8, 19.0, False), (24, -HY, 3.2, 2.8, 19.0, False),
              (HX, -25, 2.8, 3.2, 19.0, False), (HX, 25, 2.8, 3.2, 19.0, False),
              (-HX, -25, 2.8, 3.2, 19.0, False), (-HX, 25, 2.8, 3.2, 19.0, False)]
    if mid:
        for i, (tx, ty, hw, hd, zt, merl) in enumerate(towers):
            tower_box(mesh, at, tx, ty, hw, hd, zt, level, region="stone", merlons=(merl and fine), seed=50 + i)
    # octagonal gate towers flanking the Golden Gate (north) and the sea gate (south)
    if mid:
        segs = 8
        for sx in (-1, 1):
            lathe(mesh, "stone", sx * 8.4, HY, [(0.0, 3.3), (18.0, 3.3), (18.6, 3.7), (21.0, 3.7)], segs, u_tiles=2, seed=70, smooth=False, rot=math.pi / 8, cap_top="trim")
            if fine:
                lathe(mesh, "trim", sx * 8.4, HY, [(21.0, 3.5), (22.6, 2.4), (23.6, 0.05)], segs, u_tiles=1, seed=71, smooth=False, rot=math.pi / 8)

    # ---------------- peristyle (centre) ----------------
    # courtyard floor
    if mid:
        nx, ny = (5, 3) if fine else (2, 1)
        tiled_quad(mesh, ["courtyard"], (-14.5, -9.0, 0.16), (14.5, -9.0, 0.16), (14.5, 9.0, 0.16), (-14.5, 9.0, 0.16), nx, ny, seed=80, normals=(0, 0, 1))
    # colonnade: 8 columns along the north side (y=+8.8) and 6 along the south sides of the prothyron
    if mid:
        csegs = 8 if fine else 5
        xs = [-13.3 + i * 3.8 for i in range(8)]
        for i, cx in enumerate(xs):
            column(mesh, at, cx, 8.8, 0.16, 6.8, 0.48, csegs, level=level)
        # entablature above the north colonnade
        box(mesh, ["trim"], (-14.2, 8.2, 6.8), (14.2, 9.6, 8.4), tiles=(5, 2), skip=("bottom",), seed=81)
        # corner pylons
        for sx in (-1, 1):
            box(mesh, ["stone"], (sx * 14.4 - 0.8, 8.1, 0.0), (sx * 14.4 + 0.8, 9.7, 9.2), tiles=(2, 3), skip=("bottom", "top"), seed=82 + sx)

    # prothyron (south side of the peristyle, pediment facing +Y into the courtyard)
    if mid:
        csegs = 8 if fine else 5
        for cx in (-3.9, -1.3, 1.3, 3.9):
            column(mesh, at, cx, -8.6, 0.16, 8.2, 0.55, csegs, level=level)
            if fine:
                # grey granite look: second shaft band is just marble region
                pass
        box(mesh, ["trim"], (-5.4, -9.4, 8.2), (5.4, -7.8, 9.9), tiles=(3, 1), skip=("bottom",), seed=85)
        if fine:
            # pediment (triangular prism): front triangle at y=-7.8 (faces +Y), back at y=-9.4
            gm = at.rect("trim")
            yf, yb = -7.8, -9.4
            p = [(-5.4, yf, 9.9), (5.4, yf, 9.9), (0.0, yf, 12.6)]
            # front face +Y: CCW from outside: bottom-left as seen from +Y = +X side
            mesh.tri((5.4, yf, 9.9), (-5.4, yf, 9.9), (0.0, yf, 12.6), gm[0], gm[1], gm[2], (0, 1, 0))
            # back face -Y
            mesh.tri((-5.4, yb, 9.9), (5.4, yb, 9.9), (0.0, yb, 12.6), gm[1], gm[0], gm[2], (0, -1, 0))
            # sloped roof strips of the pediment (left & right)
            tiled_quad(mesh, ["roof"], (0.0, yb, 12.6), (5.7, yb, 9.8), (5.7, yf, 9.8), (0.0, yf, 12.6), 1, 1, seed=86)
            tiled_quad(mesh, ["roof"], (0.0, yf, 12.6), (-5.7, yf, 9.8), (-5.7, yb, 9.8), (0.0, yb, 12.6), 1, 1, seed=87)
        else:
            mesh.tri((5.4, -7.8, 9.9), (-5.4, -7.8, 9.9), (0.0, -7.8, 12.6), at.region_uv("trim", 0.1, 0.9), at.region_uv("trim", 0.9, 0.9), at.region_uv("trim", 0.5, 0.1), (0, 1, 0))

    # ---------------- Vestibule rotunda (south of the prothyron) ----------------
    if mid:
        segs = 12 if fine else 8
        lathe(mesh, "stone", 0.0, -14.0, [(0.0, 5.4), (10.6, 5.4), (11.2, 5.9)], segs, u_tiles=3, seed=90, smooth=True)
        lathe(mesh, "trim", 0.0, -14.0, [(11.2, 5.9), (11.8, 5.9)], segs, u_tiles=2, seed=91, smooth=True)
        lathe(mesh, "roof" if fine else "stone_dark", 0.0, -14.0, [(11.8, 5.9), (13.6, 4.6), (14.8, 2.4), (15.4, 0.1)], segs, u_tiles=2, seed=92, smooth=True)
        # doorway facing the peristyle (+Y)
        bl, br, tr, tl = at.rect("shadow")
        if fine:
            # arched door dark shape on the drum's north side
            for k in range(-1, 2):
                a0 = math.pi / 2 + k * 0.26
                a1 = math.pi / 2 + (k + 1) * 0.26
                p0 = (5.46 * math.cos(a0), -14.0 + 5.46 * math.sin(a0), 0.2)
                p1 = (5.46 * math.cos(a1), -14.0 + 5.46 * math.sin(a1), 0.2)
                p2 = (p1[0], p1[1], 4.6)
                p3 = (p0[0], p0[1], 4.6)
                n = (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.0)
                mesh.quad((p0, p1, p2, p3), (bl, br, tr, tl), n)
            c = (0.0, -14.0 + 5.46, 4.6)
            for k in range(-1, 2):
                a0 = math.pi / 2 + k * 0.26
                a1 = math.pi / 2 + (k + 1) * 0.26
                q0 = (5.46 * math.cos(a0), -14.0 + 5.46 * math.sin(a0), 4.6)
                q1 = (5.46 * math.cos(a1), -14.0 + 5.46 * math.sin(a1), 4.6)
                mesh.tri(c, q0, q1, bl, br, tr, (0, 1, 0))

    # ---------------- Mausoleum / Cathedral of St. Domnius (east) ----------------
    if mid:
        segs = 8
        mx, my = 20.0, -13.0
        lathe(mesh, "stone", mx, my, [(0.0, 6.6), (12.0, 6.6), (17.0, 6.6), (17.4, 7.1)], segs, u_tiles=2, seed=100, smooth=False, rot=math.pi / 8)
        lathe(mesh, "trim", mx, my, [(17.4, 7.1), (18.0, 7.1)], segs, u_tiles=2, seed=101, smooth=False, rot=math.pi / 8)
        lathe(mesh, "roof" if fine else "stone_dark", mx, my, [(18.0, 6.8), (20.2, 5.2), (21.8, 2.6), (22.6, 0.1)], segs, u_tiles=2, seed=102, smooth=False, rot=math.pi / 8)
        if fine:
            # ring of columns around the octagon
            for k in range(8):
                a = math.pi / 8 + k * math.pi / 4
                cx, cy = mx + 7.9 * math.cos(a), my + 7.9 * math.sin(a)
                column(mesh, at, cx, cy, 0.0, 11.0, 0.36, 6, level=level)
            # dark portal on the octagon's north-west face (toward the peristyle)
            a = math.pi * 0.75
            ang = a + math.pi
            nx, ny = math.cos(ang), math.sin(ang)
            fx, fy = mx + 6.62 * nx, my + 6.62 * ny
            Rx, Ry = -ny, nx
            bl, br, tr, tl = at.rect("shadow")
            for (w, h, off) in ((2.2, 4.6, 0.06),):
                c = (fx + nx * off, fy + ny * off, 0.0)
                p0 = (c[0] - Rx * w / 2, c[1] - Ry * w / 2, 0.0)
                p1 = (c[0] + Rx * w / 2, c[1] + Ry * w / 2, 0.0)
                p2 = (p1[0], p1[1], h)
                p3 = (p0[0], p0[1], h)
                # check winding: with R = up x n = (-ny, nx): p0 = c - R*w/2 = bottom-left from outside ✓
                mesh.quad((p0, p1, p2, p3), (bl, br, tr, tl), (nx, ny, 0.0))

    # ---------------- Jupiter temple (west) ----------------
    if mid:
        tx0, tx1, ty0, ty1 = -23.5, -15.5, -18.0, -5.5
        # cella
        box(mesh, ["stone"], (tx0, ty0, 0.0), (tx1, ty1, 9.0), tiles=(3.2, 3.2), skip=("bottom", "top"), seed=110)
        # gable roof, ridge along Y
        xm = (tx0 + tx1) * 0.5
        tiled_quad(mesh, ["roof"], (xm, ty0 - 0.4, 12.2), (tx1 + 0.45, ty0 - 0.4, 9.0), (tx1 + 0.45, ty1 + 0.4, 9.0), (xm, ty1 + 0.4, 12.2), 1, 2 if fine else 1, seed=111)
        tiled_quad(mesh, ["roof"], (xm, ty1 + 0.4, 12.2), (tx0 - 0.45, ty1 + 0.4, 9.0), (tx0 - 0.45, ty0 - 0.4, 9.0), (xm, ty0 - 0.4, 12.2), 1, 2 if fine else 1, seed=112)
        gm = at.rect("trim" if fine else "stone_dark")
        mesh.tri((tx1, ty1, 9.0), (tx0, ty1, 9.0), (xm, ty1, 12.2), gm[0], gm[1], gm[2], (0, 1, 0))
        mesh.tri((tx0, ty0, 9.0), (tx1, ty0, 9.0), (xm, ty0, 12.2), gm[0], gm[1], gm[2], (0, -1, 0))
        if fine:
            # porch columns + entablature + pediment in front (+Y side, toward the peristyle)
            for cx in (-22.9, -20.6, -18.4, -16.1):
                column(mesh, at, cx, -4.4, 0.0, 8.6, 0.42, 8, level=level)
            box(mesh, ["trim"], (-24.3, -5.2, 8.6), (-14.7, -3.6, 10.0), tiles=(4, 1), skip=("bottom",), seed=114)
            mesh.tri((-14.7, -3.6, 10.0), (-24.3, -3.6, 10.0), (-19.5, -3.6, 12.6), gm[1], gm[0], gm[2], (0, 1, 0))

    # ---------------- inner houses with red tile roofs ----------------
    houses = [(-46, 22, -32, 38, 7.5, 10.2, "y", 0), (28, 20, 44, 36, 8.0, 10.8, "y", 1),
              (-44, -36, -28, -22, 7.0, 9.8, "y", 2), (30, -34, 45, -20, 8.5, 11.4, "x", 3),
              (-12, 26, 8, 38, 7.0, 9.6, "x", 4), (-8, -38, 8, -26, 6.5, 9.2, "x", 5)]
    for i, (x0, y0, x1, y1, ze, zr, ax, sd) in enumerate(houses):
        if level >= 2 and i >= 4:
            continue
        gable_house(mesh, at, x0, y0, x1, y1, ze, zr, axis=ax, level=level, seed=120 + i * 7)

    # ---------------- ground ----------------
    if mid:
        nx, ny = (8, 6) if fine else (3, 2)
        tiled_quad(mesh, ["ground"], (-HX - 6, -HY - 6, 0.02), (HX + 6, -HY - 6, 0.02), (HX + 6, HY + 6, 0.02), (-HX - 6, HY + 6, 0.02), nx, ny, seed=140, normals=(0, 0, 1))
    elif level == 2:
        tiled_quad(mesh, ["ground"], (-HX, -HY, 0.02), (HX, -HY, 0.02), (HX, HY, 0.02), (-HX, HY, 0.02), 2, 2, seed=140, normals=(0, 0, 1))
    return mesh


# ---------------------------------------------------------------------------
# atlas
# ---------------------------------------------------------------------------

def make_atlas():
    im1 = T.photo("split_dioklecijanova_palaca_1.jpg")
    im2 = T.photo("split_dioklecijanova_palaca_2.jpg")
    at = T.new_atlas(SIZE, SIZE, (104, 92, 76))
    ph_stone = im1.crop((60, 420, 420, 780))      # big limestone blocks, shaded side
    ph_stone2 = im1.crop((700, 500, 860, 700))    # warm sunlit blocks

    stone = T.stone_wall(512, 512, base=(198, 186, 162), seed=301, courses=6, mortar=(112, 100, 82), mortar_px=2,
                         jitter=0.07, warm=0.20, base_warm=(204, 176, 136), block_w=(0.9, 2.1), block_h_var=0.2,
                         rough=0.10, stain=0.32, photo=ph_stone, photo_mix=0.16)
    T.paste(at, stone, REG["stone"])
    sd = T.stone_wall(256, 256, base=(150, 140, 120), seed=302, courses=5, mortar=(76, 68, 56), mortar_px=2,
                      jitter=0.07, warm=0.15, base_warm=(158, 134, 104), block_w=(1.0, 2.0), rough=0.09, stain=0.3,
                      photo=ph_stone, photo_mix=0.15)
    T.paste(at, sd, REG["stone_dark"])
    trim = T.stone_wall(256, 256, base=(224, 214, 194), seed=303, courses=4, mortar=(164, 152, 132), mortar_px=1,
                        jitter=0.04, warm=0.10, base_warm=(224, 206, 176), block_w=(1.2, 2.4), rough=0.06, stain=0.18)
    T.paste(at, trim, REG["trim"])
    marble = T.stone_wall(256, 128, base=(234, 226, 210), seed=304, courses=2, mortar=(184, 174, 158), mortar_px=1,
                          jitter=0.03, warm=0.08, base_warm=(230, 214, 188), block_w=(1.0, 1.6), rough=0.06, stain=0.22,
                          photo=ph_stone2, photo_mix=0.14)
    T.paste(at, marble, REG["marble"])

    # dark arched openings / gates (weathered wood + shadow)
    arch = Image.new("RGB", (256, 256), (34, 28, 22))
    da = ImageDraw.Draw(arch, "RGBA")
    for x in range(0, 256, 32):
        da.rectangle([x, 0, x + 2, 256], fill=(18, 14, 10, 220))
        da.rectangle([x + 14, 10, x + 16, 250], fill=(64, 52, 38, 120))
    for y in range(0, 256, 64):
        da.rectangle([0, y, 256, y + 6], fill=(24, 20, 16, 200))
        da.rectangle([0, y + 6, 256, y + 8], fill=(86, 72, 54, 120))
    arch = T.add_noise(arch, 4, 7)
    T.paste(at, arch, REG["arch"])
    T.paste(at, T.add_noise(Image.new("RGB", (256, 128), (22, 18, 14)), 3, 5), REG["shadow"])

    # terracotta roof tiles (luminance overlay from the roof visible in the palace photo)
    roof_ph = im1.crop((1350, 560, 1800, 840))
    roof = T.roof_tiles(512, 256, base=(178, 98, 66), seed=310, rows=6, cols=9, jitter=0.12, gap=(64, 36, 24),
                        highlight=1.22, moss=0.25, photo=roof_ph, photo_mix=0.24)
    T.paste(at, roof, REG["roof"])

    # peristyle paving slabs from the photo (procedural joints + photo surface)
    ph_pav = im2.crop((560, 1080, 1260, 1400))
    pav = T.tile_paving(512, 256, base=(196, 188, 172), seed=320, cells_x=8, cells_y=4, jitter=0.06,
                        joint=(104, 94, 80), joint_px=2, rough=0.08, stain=0.3, photo=ph_pav, photo_mix=0.42)
    T.paste(at, pav, REG["paving"])
    court = T.tile_paving(512, 256, base=(204, 196, 180), seed=321, cells_x=6, cells_y=3, jitter=0.05,
                          joint=(100, 90, 76), joint_px=3, rough=0.07, stain=0.25, photo=ph_pav, photo_mix=0.40)
    T.paste(at, court, REG["courtyard"])
    ground = T.tile_paving(512, 256, base=(168, 152, 124), seed=322, cells_x=10, cells_y=5, jitter=0.08,
                           joint=(92, 82, 66), joint_px=2, rough=0.12, stain=0.4, photo=ph_pav, photo_mix=0.20)
    T.paste(at, ground, REG["ground"])
    return at


if __name__ == "__main__":
    import sys
    lvl = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    m = build(lvl)
    print(NAME, "LOD", lvl, "tris", m.tri_count(), m.bounds())
