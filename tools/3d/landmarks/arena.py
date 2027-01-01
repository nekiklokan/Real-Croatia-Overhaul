#!/usr/bin/env python3
"""Arena Pula (Pulska arena) - Roman amphitheatre, elliptical outer wall with two tiers of arches
and an attic, inner cavea (stepped seating) and arena floor.

Scale: outer ellipse 132 x 104 m (a=66, b=52), wall 29.5 m high, 72 arches per tier (LOD0).
Origin: centre of the arena floor. +Z up. +Y = long-axis side toward the harbour.
"""
import math
from PIL import Image
from kit import Atlas, Mesh, tiled_quad, wall, lathe, decal_quad
import texutil as T

NAME = "arena_pula"
SIZE = 2048

REG = {
    "stone":       (0, 0, 512, 512),        # sunlit limestone ashlar (photo tile)
    "stone2":      (512, 0, 1024, 512),     # warm limestone variant (photo tile)
    "stone_dark":  (1024, 0, 1536, 512),    # shadowed stone (jambs, inner wall)
    "stone_light": (1536, 0, 2048, 512),    # cornices / attic / top
    "base":        (0, 512, 512, 1024),     # rough plinth stone
    "cavea":       (512, 512, 1024, 1024),  # seating steps
    "ground":      (1024, 512, 1536, 1024), # arena floor
    "soffit":      (1536, 512, 2048, 1024), # dark arch intrados
    "bay_far":     (0, 1024, 256, 2048),    # painted bay for LOD2/3
    "bay_far2":    (256, 1024, 512, 2048),  # painted bay variant
}

A_OUT, B_OUT = 66.0, 52.0
WALL_T = 2.4
A_IN, B_IN = A_OUT - WALL_T, B_OUT - WALL_T
Z_C1 = 10.8          # top of tier 1
Z_C2 = 20.2          # top of tier 2 (attic starts)
Z_TOP = 29.5
ARCH1 = dict(z_bot=0.9, z_spring=5.2, z_top=Z_C1, s0=0.165)
ARCH2 = dict(z_bot=Z_C1, z_spring=14.7, z_top=Z_C2, s0=0.175)
ATTIC = dict(z_bot=Z_C2, z_top=Z_TOP, wz0=23.0, wz1=26.4, wf=0.40)


def atlas():
    return Atlas(SIZE, SIZE, REG)


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------

def _ell(t, a, b):
    return (a * math.cos(t), b * math.sin(t))


def _ell_n(t, a, b):
    nx, ny = b * math.cos(t), a * math.sin(t)
    l = math.hypot(nx, ny)
    return (nx / l, ny / l, 0.0)


def _arcade_panel(mesh, at, tA, tB, a, b, sign, thick, z_bot, z_spring, z_top, s0, nseg,
                  front_regions, bay_seed):
    """One tier panel between ellipse angles tA->tB on the face whose visible normal is
    sign * outward (sign=+1 outer face, -1 inner face; inner is called with reversed angles)."""
    A = _ell(tA, a, b)
    B = _ell(tB, a, b)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy)

    def P(s, z):
        return (A[0] + dx * s, A[1] + dy * s, z)

    def N(s):
        n = _ell_n(tA + (tB - tA) * s, a, b)
        return (n[0] * sign, n[1] * sign, 0.0)

    def Bk(s, z):  # back point = P - N*thick
        n = N(s)
        return (A[0] + dx * s - n[0] * thick, A[1] + dy * s - n[1] * thick, z)

    s1 = 1.0 - s0
    # piers (left / right), tiled with stone regions
    for (sa, sb, sd) in ((0.0, s0, 1), (s1, 1.0, 2)):
        length = (sb - sa) * L
        zspan = z_top - z_bot
        nu = max(1, int(round(length / 2.2)))
        nv = max(1, int(round(zspan / 3.2)))
        n_a, n_b = N(sa), N(sb)
        sq = lambda s, z: P(s, z)
        tiled_quad(mesh, front_regions,
                   sq(sa, z_bot), sq(sb, z_bot), sq(sb, z_top), sq(sa, z_top),
                   nu, nv, seed=bay_seed * 7 + sd,
                   normals=(n_a, n_b, n_b, n_a))
    # arch curve
    sc = 0.5
    hw = 0.5 - s0
    r = (s1 - s0) * L * 0.5
    curve = []
    for j in range(nseg + 1):
        ph = math.pi * (1.0 - j / nseg)
        sj = sc + hw * math.cos(ph)
        zj = z_spring + r * math.sin(ph)
        curve.append((sj, zj))
    # spandrel (front face above the arch curve)
    for j in range(nseg):
        (sa, za), (sb, zb) = curve[j], curve[j + 1]
        na, nb = N(sa), N(sb)
        bl, br, tr, tl = at.rect(front_regions[(bay_seed + j) % len(front_regions)])
        mesh.quad((P(sa, za), P(sb, zb), P(sb, z_top), P(sa, z_top)), (bl, br, tr, tl), (na, nb, nb, na))
    # soffit (intrados)
    for j in range(nseg):
        (sa, za), (sb, zb) = curve[j], curve[j + 1]
        na, nb = N(sa), N(sb)
        # inward-facing; compute normal as face flat (intrados is shadowed)
        bl, br, tr, tl = at.rect("soffit")
        mesh.quad((P(sa, za), P(sb, zb), Bk(sb, zb), Bk(sa, za)), (bl, br, tr, tl), None)
    # jambs
    for (s_j, left) in ((s0, True), (s1, False)):
        bl, br, tr, tl = at.rect("stone_dark")
        if left:
            q = (Bk(s_j, z_bot), P(s_j, z_bot), P(s_j, z_spring), Bk(s_j, z_spring))
        else:
            q = (P(s_j, z_bot), Bk(s_j, z_bot), Bk(s_j, z_spring), P(s_j, z_spring))
        mesh.quad(q, (bl, br, tr, tl), None)


def _attic_panel(mesh, at, tA, tB, a, b, sign, thick, seed, decal=True, reveals=True, inner=False):
    A = _ell(tA, a, b)
    B = _ell(tB, a, b)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy)

    def P(s, z):
        return (A[0] + dx * s, A[1] + dy * s, z)

    def N(s):
        n = _ell_n(tA + (tB - tA) * s, a, b)
        return (n[0] * sign, n[1] * sign, 0.0)

    def Bk(s, z):
        n = N(s)
        return (P(s, z)[0] - n[0] * thick, P(s, z)[1] - n[1] * thick, z)

    zb, zt, wz0, wz1, wf = ATTIC["z_bot"], ATTIC["z_top"], ATTIC["wz0"], ATTIC["wz1"], ATTIC["wf"]
    sl, sr = 0.5 - wf / 2, 0.5 + wf / 2
    regs = ["stone_light", "stone"]
    seed = 900 + seed

    def strip(sa, sb, za, zb_, sd, nv=None):
        length = (sb - sa) * L
        nu = max(1, int(round(length / 3.0)))
        if nv is None:
            nv = max(1, int(round((zb_ - za) / 3.2)))
        na, nb = N(sa), N(sb)
        tiled_quad(mesh, regs, P(sa, za), P(sb, za), P(sb, zb_), P(sa, zb_), nu, nv, seed=seed + sd, normals=(na, nb, nb, na))

    strip(0.0, 1.0, zb, wz0, 1)             # sill band
    strip(0.0, 1.0, wz1, zt, 2)             # lintel band
    strip(0.0, sl, wz0, wz1, 3, nv=1)       # left of window
    strip(sr, 1.0, wz0, wz1, 4, nv=1)       # right of window
    # recessed dark window
    if decal:
        if reveals:
            # reveals: sill (top-facing), lintel underside, left, right
            bl, br, tr, tl = at.rect("stone_dark")
            mesh.quad((P(sl, wz0), P(sr, wz0), Bk(sr, wz0), Bk(sl, wz0)), (bl, br, tr, tl), None)   # sill top (+z)
            mesh.quad((Bk(sl, wz1), Bk(sr, wz1), P(sr, wz1), P(sl, wz1)), (bl, br, tr, tl), None)   # lintel underside (-z)
            mesh.quad((Bk(sl, wz0), P(sl, wz0), P(sl, wz1), Bk(sl, wz1)), (bl, br, tr, tl), None)   # left reveal (+s)
            mesh.quad((P(sr, wz0), Bk(sr, wz0), Bk(sr, wz1), P(sr, wz1)), (bl, br, tr, tl), None)   # right reveal (-s)
            bl, br, tr, tl = at.rect("soffit")
            mesh.quad((Bk(sl, wz0), Bk(sr, wz0), Bk(sr, wz1), Bk(sl, wz1)), (bl, br, tr, tl), None)
        else:
            bl, br, tr, tl = at.rect("soffit")
            na, nb = N(sl), N(sr)
            off = 0.05 * sign
            n_mid = N(0.5)
            mesh.quad((P(sl, wz0), P(sr, wz0), P(sr, wz1), P(sl, wz1)), (bl, br, tr, tl),
                      (na, nb, nb, na))
    if not inner:
        pass


def _ring_wall(mesh, regions, a, b, z0, z1, segs, sign=1, seed=0, rscale=1.0, tile=4.0, smooth=True):
    """Plain elliptical wall band, normals sign*outward (walk t increasing for +1, decreasing for -1)."""
    at = mesh.atlas
    for k in range(segs):
        if sign > 0:
            tA = 2 * math.pi * k / segs
            tB = 2 * math.pi * (k + 1) / segs
        else:
            tA = -2 * math.pi * k / segs
            tB = -2 * math.pi * (k + 1) / segs
        A = _ell(tA, a * rscale, b * rscale)
        B = _ell(tB, a * rscale, b * rscale)
        L = math.hypot(B[0] - A[0], B[1] - A[1])
        nu = max(1, int(round(L / tile)))
        nv = max(1, int(round((z1 - z0) / tile)))
        na = _ell_n(tA, a, b)
        nb = _ell_n(tB, a, b)
        na = (na[0] * sign, na[1] * sign, 0.0)
        nb = (nb[0] * sign, nb[1] * sign, 0.0)
        tiled_quad(mesh, regions, (A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1), (A[0], A[1], z1),
                   nu, nv, seed=seed + k, normals=(na, nb, nb, na) if smooth else None)


def _cornice(mesh, at, a, b, z0, z1, out, segs, region="stone_light", seed=0):
    """Protruding ring band around an ellipse: outer face + underside + top."""
    for k in range(segs):
        tA = 2 * math.pi * k / segs
        tB = 2 * math.pi * (k + 1) / segs
        A = _ell(tA, a, b)
        B = _ell(tB, a, b)
        Ao = _ell(tA, a + out, b + out)
        Bo = _ell(tB, a + out, b + out)
        nA = _ell_n(tA, a + out, b + out)
        nB = _ell_n(tB, a + out, b + out)
        bl, br, tr, tl = at.rect(region)
        # outer face
        mesh.quad(((Ao[0], Ao[1], z0), (Bo[0], Bo[1], z0), (Bo[0], Bo[1], z1), (Ao[0], Ao[1], z1)),
                  (bl, br, tr, tl), (nA, nB, nB, nA))
        # underside (faces down): from wall to outer edge
        mesh.quad(((A[0], A[1], z0), (Ao[0], Ao[1], z0), (Bo[0], Bo[1], z0), (B[0], B[1], z0)),
                  (bl, br, tr, tl), (0.0, 0.0, -1.0))
        # top
        mesh.quad(((B[0], B[1], z1), (Bo[0], Bo[1], z1), (Ao[0], Ao[1], z1), (A[0], A[1], z1)),
                  (bl, br, tr, tl), (0.0, 0.0, 1.0))


def _top_cap(mesh, at, a_out, b_out, a_in, b_in, z, segs, region="stone_light"):
    for k in range(segs):
        tA = 2 * math.pi * k / segs
        tB = 2 * math.pi * (k + 1) / segs
        Oa = _ell(tA, a_out, b_out)
        Ob = _ell(tB, a_out, b_out)
        Ia = _ell(tA, a_in, b_in)
        Ib = _ell(tB, a_in, b_in)
        bl, br, tr, tl = at.rect(region)
        # CCW seen from above: outer at t, outer at t+dt, inner at t+dt, inner at t
        mesh.quad(((Oa[0], Oa[1], z), (Ob[0], Ob[1], z), (Ib[0], Ib[1], z), (Ia[0], Ia[1], z)),
                  (bl, br, tr, tl), (0.0, 0.0, 1.0))


def _ring_disc(mesh, at, a, b, z, segs, region, up=True):
    """Ellipse disc at height z, triangulated as a fan."""
    c = (0.0, 0.0, z)
    n = (0.0, 0.0, 1.0 if up else -1.0)
    pts = [_ell(2 * math.pi * k / segs, a, b) for k in range(segs)]
    for k in range(segs):
        A, B = pts[k], pts[(k + 1) % segs]
        bl, br, tr, tl = at.rect(region)
        # triangle uv: centre, perimeter
        uvc = at.region_uv(region, 0.5, 0.5)
        uva = at.region_uv(region, 0.5 + 0.5 * math.cos(2 * math.pi * k / segs), 0.5 - 0.5 * math.sin(2 * math.pi * k / segs))
        uvb = at.region_uv(region, 0.5 + 0.5 * math.cos(2 * math.pi * (k + 1) / segs), 0.5 - 0.5 * math.sin(2 * math.pi * (k + 1) / segs))
        if up:
            mesh.tri(c, (A[0], A[1], z), (B[0], B[1], z), uvc, uva, uvb, n)
        else:
            mesh.tri(c, (B[0], B[1], z), (A[0], A[1], z), uvc, uvb, uva, n)


def _cavea(mesh, at, n_steps, segs, z_top=11.4, s_max=0.98, s_min=0.60):
    """Stepped seating ring between the inner wall and the arena floor."""
    for k in range(n_steps):
        sk = s_max - (s_max - s_min) * k / n_steps
        sk1 = s_max - (s_max - s_min) * (k + 1) / n_steps
        z0 = z_top * k / n_steps
        z1 = z_top * (k + 1) / n_steps
        # riser at scale sk (faces inward: walk t decreasing)
        for s in range(segs):
            tA = -2 * math.pi * s / segs
            tB = -2 * math.pi * (s + 1) / segs
            A = _ell(tA, A_IN * sk, B_IN * sk)
            B = _ell(tB, A_IN * sk, B_IN * sk)
            bl, br, tr, tl = at.rect("cavea")
            na = _ell_n(tA, A_IN, B_IN)
            nb = _ell_n(tB, A_IN, B_IN)
            na = (-na[0], -na[1], 0.0)
            nb = (-nb[0], -nb[1], 0.0)
            mesh.quad(((A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1), (A[0], A[1], z1)),
                      (bl, br, tr, tl), None)
        # tread at z1 from scale sk to sk1 (faces up: walk t increasing, outer->inner)
        for s in range(segs):
            tA = 2 * math.pi * s / segs
            tB = 2 * math.pi * (s + 1) / segs
            Oa = _ell(tA, A_IN * sk, B_IN * sk)
            Ob = _ell(tB, A_IN * sk, B_IN * sk)
            Ia = _ell(tA, A_IN * sk1, B_IN * sk1)
            Ib = _ell(tB, A_IN * sk1, B_IN * sk1)
            bl, br, tr, tl = at.rect("cavea")
            # choose uv variant alternating
            if (s + k) % 3 == 0:
                bl, br, tr, tl = at.rect("cavea", flip_u=True)
            mesh.quad(((Oa[0], Oa[1], z1), (Ob[0], Ob[1], z1), (Ib[0], Ib[1], z1), (Ia[0], Ia[1], z1)),
                      (bl, br, tr, tl), (0.0, 0.0, 1.0))
    # inner podium wall from floor (z=0) up to the top of the last riser
    _ring_wall(mesh, ["ground"], A_IN * s_min, B_IN * s_min, 0.0, z_top, max(12, segs // 2), sign=-1, seed=77, tile=5.0)


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def build(level=0):
    at = atlas()
    mesh = Mesh(at)
    if level == 0:
        bays, nseg, segs = 72, 6, 48
        # outer tier 1 + 2
        for k in range(bays):
            tA, tB = 2 * math.pi * k / bays, 2 * math.pi * (k + 1) / bays
            _arcade_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, ARCH1["z_bot"], ARCH1["z_spring"], ARCH1["z_top"], ARCH1["s0"], nseg, ["stone", "stone2"], k * 2 + 1)
            _arcade_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, ARCH2["z_bot"], ARCH2["z_spring"], ARCH2["z_top"], ARCH2["s0"], nseg, ["stone2", "stone"], k * 2 + 1)
            # inner faces (reversed sweep)
            _arcade_panel(mesh, at, tB, tA, A_IN, B_IN, -1, WALL_T, ARCH1["z_bot"], ARCH1["z_spring"], ARCH1["z_top"], ARCH1["s0"], nseg, ["stone_dark", "stone"], k * 2 + 2)
            _arcade_panel(mesh, at, tB, tA, A_IN, B_IN, -1, WALL_T, ARCH2["z_bot"], ARCH2["z_spring"], ARCH2["z_top"], ARCH2["s0"], nseg, ["stone_dark", "stone"], k * 2 + 2)
            _attic_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, seed=k * 2 + 1, decal=True, reveals=True)
            _attic_panel(mesh, at, tB, tA, A_IN, B_IN, -1, WALL_T, seed=k * 2 + 2, decal=True, reveals=True, inner=True)
        _cornice(mesh, at, A_OUT, B_OUT, 0.0, 0.9, 0.22, segs, "base", seed=1)
        _cornice(mesh, at, A_OUT, B_OUT, ARCH1["z_top"] - 0.35, ARCH1["z_top"] + 0.15, 0.30, segs, "stone_light", seed=2)
        _cornice(mesh, at, A_OUT, B_OUT, ARCH2["z_top"] - 0.35, ARCH2["z_top"] + 0.2, 0.35, segs, "stone_light", seed=3)
        _cornice(mesh, at, A_OUT, B_OUT, Z_TOP - 0.45, Z_TOP + 0.15, 0.38, segs, "stone_light", seed=4)
        _cornice(mesh, at, A_IN, B_IN, 10.8 - 0.3, 10.8 + 0.2, 0.25, segs, "stone_light", seed=5)
        _cornice(mesh, at, A_IN, B_IN, 20.2 - 0.3, 20.2 + 0.2, 0.25, segs, "stone_light", seed=6)
        _top_cap(mesh, at, A_OUT + 0.38, B_OUT + 0.38, A_IN - 0.2, B_IN - 0.2, Z_TOP + 0.15, 72, "stone_light")
        _cavea(mesh, at, 10, 40, z_top=11.4)
        _ring_disc(mesh, at, A_IN * 0.60, B_IN * 0.60, 0.05, 40, "ground", up=True)
    elif level == 1:
        bays, nseg, segs = 36, 3, 36
        for k in range(bays):
            tA, tB = 2 * math.pi * k / bays, 2 * math.pi * (k + 1) / bays
            _arcade_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, ARCH1["z_bot"], ARCH1["z_spring"], ARCH1["z_top"], ARCH1["s0"], nseg, ["stone", "stone2"], k * 2 + 1)
            _arcade_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, ARCH2["z_bot"], ARCH2["z_spring"], ARCH2["z_top"], ARCH2["s0"], nseg, ["stone2", "stone"], k * 2 + 1)
            _attic_panel(mesh, at, tA, tB, A_OUT, B_OUT, +1, WALL_T, seed=k * 2 + 1, decal=True, reveals=False)
        _ring_wall(mesh, ["stone_dark"], A_IN, B_IN, 0.0, Z_TOP, segs, sign=-1, seed=50, tile=5.0)
        _cornice(mesh, at, A_OUT, B_OUT, ARCH1["z_top"] - 0.35, ARCH1["z_top"] + 0.15, 0.30, segs, "stone_light", seed=2)
        _cornice(mesh, at, A_OUT, B_OUT, ARCH2["z_top"] - 0.35, ARCH2["z_top"] + 0.2, 0.35, segs, "stone_light", seed=3)
        _cornice(mesh, at, A_OUT, B_OUT, Z_TOP - 0.45, Z_TOP + 0.15, 0.38, segs, "stone_light", seed=4)
        _top_cap(mesh, at, A_OUT + 0.38, B_OUT + 0.38, A_IN, B_IN, Z_TOP + 0.15, segs, "stone_light")
        _cavea(mesh, at, 5, 24, z_top=11.4)
        _ring_disc(mesh, at, A_IN * 0.60, B_IN * 0.60, 0.05, 24, "ground", up=True)
    else:
        bays = 36 if level == 2 else 24
        segs = 24
        for k in range(bays):
            tA, tB = 2 * math.pi * k / bays, 2 * math.pi * (k + 1) / bays
            A = _ell(tA, A_OUT, B_OUT)
            B = _ell(tB, A_OUT, B_OUT)
            na, nb = _ell_n(tA, A_OUT, B_OUT), _ell_n(tB, A_OUT, B_OUT)
            region = "bay_far" if k % 2 == 0 else "bay_far2"
            bl, br, tr, tl = at.rect(region)
            mesh.quad(((A[0], A[1], 0.0), (B[0], B[1], 0.0), (B[0], B[1], Z_TOP + 0.15), (A[0], A[1], Z_TOP + 0.15)),
                      (bl, br, tr, tl), (na, nb, nb, na))
        if level == 2:
            _ring_wall(mesh, ["stone_dark"], A_IN, B_IN, 0.0, 20.2, segs, sign=-1, seed=50, tile=8.0)
            _ring_disc(mesh, at, A_IN * 0.60, B_IN * 0.60, 0.05, segs, "cavea", up=True)
            # rough top cap
            for k in range(bays):
                tA, tB = 2 * math.pi * k / bays, 2 * math.pi * (k + 1) / bays
                Oa, Ob = _ell(tA, A_OUT, B_OUT), _ell(tB, A_OUT, B_OUT)
                Ia, Ib = _ell(tA, A_IN, B_IN), _ell(tB, A_IN, B_IN)
                bl, br, tr, tl = at.rect("stone_light")
                mesh.quad(((Oa[0], Oa[1], Z_TOP + 0.15), (Ob[0], Ob[1], Z_TOP + 0.15), (Ib[0], Ib[1], Z_TOP + 0.15), (Ia[0], Ia[1], Z_TOP + 0.15)),
                          (bl, br, tr, tl), (0.0, 0.0, 1.0))
    return mesh


# ---------------------------------------------------------------------------
# atlas
# ---------------------------------------------------------------------------

def make_atlas():
    im = T.photo("pula_arena_2.jpg")
    at = T.new_atlas(SIZE, SIZE, (86, 78, 64))
    # clean stone crops from the photo (luminance source + colour reference)
    ph_cool = im.crop((648, 128, 762, 198))     # cool grey ashlar, no sky
    ph_grey = im.crop((1140, 500, 1260, 620))   # shaded grey blocks
    ph_warm = im.crop((1600, 380, 1710, 470))   # warm sunset-lit blocks

    stone = T.stone_wall(512, 512, base=(182, 172, 154), seed=101, courses=6, mortar=(84, 76, 64), jitter=0.07, warm=0.12,
                         base_warm=(196, 168, 134), block_w=(0.9, 1.9), rough=0.09, stain=0.30,
                         photo=ph_cool, photo_mix=0.16)
    T.paste(at, stone, REG["stone"])
    stone2 = T.stone_wall(512, 512, base=(192, 168, 134), seed=202, courses=5, mortar=(88, 74, 58), jitter=0.08, warm=0.22,
                          base_warm=(182, 140, 104), block_w=(0.8, 2.2), rough=0.10, stain=0.38,
                          photo=ph_warm, photo_mix=0.15)
    T.paste(at, stone2, REG["stone2"])
    dark = T.stone_wall(512, 512, base=(104, 102, 98), seed=303, courses=7, mortar=(52, 48, 42), jitter=0.07,
                        warm=0.06, base_warm=(112, 100, 86), block_w=(1.0, 2.0), rough=0.08, stain=0.25,
                        photo=ph_grey, photo_mix=0.16)
    T.paste(at, dark, REG["stone_dark"])
    light = T.stone_wall(512, 512, base=(208, 194, 166), seed=404, courses=5, mortar=(130, 118, 98), jitter=0.05,
                         warm=0.10, base_warm=(214, 190, 150), block_w=(1.0, 2.0), rough=0.07, stain=0.2,
                         photo=ph_cool, photo_mix=0.14)
    T.paste(at, light, REG["stone_light"])
    base = T.stone_wall(512, 512, base=(138, 128, 112), seed=505, courses=3, mortar=(62, 56, 46), jitter=0.09,
                        warm=0.10, block_w=(0.7, 1.6), rough=0.14, stain=0.4, photo=ph_grey, photo_mix=0.14)
    T.paste(at, base, REG["base"])
    cavea = T.stone_wall(512, 512, base=(140, 126, 104), seed=606, courses=9, mortar=(62, 54, 44), jitter=0.07,
                         warm=0.25, base_warm=(150, 118, 86), block_w=(1.5, 3.0), rough=0.08, stain=0.3, block_h_var=0.1)
    T.paste(at, cavea, REG["cavea"])
    ground = T.add_noise(T.tint(
        T.stone_wall(512, 512, base=(182, 156, 116), seed=707, courses=4, mortar=(120, 100, 74), jitter=0.06,
                     warm=0.3, base_warm=(170, 134, 92), block_w=(1.2, 2.6), rough=0.10, stain=0.3),
        (150, 122, 86), 0.25), 3.0, 12)
    T.paste(at, ground, REG["ground"])
    soffit = T.stone_wall(512, 512, base=(58, 52, 46), seed=808, courses=5, mortar=(30, 26, 22), jitter=0.10,
                          warm=0.1, block_w=(1.0, 2.0), rough=0.10, stain=0.2)
    T.paste(at, soffit, REG["soffit"])

    # painted bays for far LODs (256 x 1024 px = one 5.2 m bay x 29.5 m height)
    bg = T.tint(stone.resize((256, 512), Image.LANCZOS), (206, 186, 154), 0.18)
    bg = bg.resize((256, 1024), Image.LANCZOS)
    y_str = (5.2 / 256.0) / (29.5 / 1024.0)   # px per m horizontal / vertical = 0.705
    tiers = [
        (0.100, 0.223, 1, 0.42, "rect"),    # attic windows
        (0.448, 0.598, 1, 0.60, "arch"),    # tier 2 arches
        (0.650, 0.870, 1, 0.62, "arch"),    # tier 1 arches
    ]
    bay1 = T.painted_bay(256, 1024, bg, tiers, shadow_rgb=(36, 32, 28), y_stretch=y_str, blur=1.3, depth_light=3)
    T.paste(at, bay1, REG["bay_far"])
    bay2 = T.painted_bay(256, 1024, T.tint(bg, (220, 196, 156), 0.14), tiers, shadow_rgb=(32, 29, 26), y_stretch=y_str, blur=1.3, depth_light=3)
    T.paste(at, bay2, REG["bay_far2"])
    return at


if __name__ == "__main__":
    import sys
    lvl = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    m = build(lvl)
    print(NAME, "LOD", lvl, "tris", m.tri_count(), m.bounds())
