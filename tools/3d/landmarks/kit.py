#!/usr/bin/env python3
"""Small procedural-mesh toolkit for RCO landmark props.

Coordinates: metres, +Z up, +Y front, origin where the model stands (same as stream_prop.py).
UVs: atlas regions are rectangles in PIXELS (top-left origin) of an atlas image.
     Atlas.rect(name) returns OBJ UVs in (bottom-left, bottom-right, top-right, top-left) order,
     already converted for the OBJ vt convention that stream_prop flips (vt v = 1 - image_y).
Winding: quads/tris are given CCW seen from outside; face normals use (p1-p0) x (p2-p1).
"""
import math
import os
import random
import zlib


class Atlas:
    def __init__(self, width, height, regions):
        self.w, self.h = width, height
        # regions: name -> (x0, y0, x1, y1) pixels, top-left origin
        self.regions = dict(regions)

    def region_uv(self, name, a, b, flip_u=False, flip_v=False):
        """(a, b) in [0,1]^2 measured from the region's top-left -> atlas uv (image coords)."""
        x0, y0, x1, y1 = self.regions[name]
        if flip_u:
            a = 1.0 - a
        if flip_v:
            b = 1.0 - b
        u = (x0 + (x1 - x0) * a) / self.w
        v = (y0 + (y1 - y0) * b) / self.h
        return (u, v)

    def rect(self, name, u0=0.0, v0=0.0, u1=1.0, v1=1.0, flip_u=False):
        """UV tuple (bottom-left, bottom-right, top-right, top-left) of a sub-rect of a region.
        u0..u1, v0..v1 are fractions from the region's top-left (v0=top)."""
        def P(a, b):
            return self.region_uv(name, a, b, flip_u=flip_u)
        return (P(u0, v1), P(u1, v1), P(u1, v0), P(u0, v0))


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    l = math.sqrt(_dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def _lerp(a, b, t):
    return a + (b - a) * t


class Mesh:
    """Collects triangles of one OBJ material with per-corner UVs and optional normals."""

    def __init__(self, atlas, material="surf"):
        self.atlas = atlas
        self.material = material
        self.tris = []  # (p0,p1,p2, uv0,uv1,uv2, n0,n1,n2 or n)

    # ---- primitives -------------------------------------------------------
    def tri(self, p0, p1, p2, uv0, uv1, uv2, n=None):
        self.tris.append((tuple(p0), tuple(p1), tuple(p2), uv0, uv1, uv2, n))

    def quad(self, pts, uvs, n=None):
        """pts/uvs in CCW order seen from outside. n: None (flat), a 3-tuple (smooth), or 4-tuple list."""
        p0, p1, p2, p3 = pts
        u0, u1, u2, u3 = uvs
        if n is None or (len(n) == 3 and isinstance(n[0], (int, float))):
            self.tri(p0, p1, p2, u0, u1, u2, n)
            self.tri(p0, p2, p3, u0, u2, u3, n)
        else:
            n0, n1, n2, n3 = n
            self.tri(p0, p1, p2, u0, u1, u2, (n0, n1, n2))
            self.tri(p0, p2, p3, u0, u2, u3, (n0, n2, n3))

    def poly(self, pts, uvs, n=None):
        """Convex polygon fan (pts CCW from outside)."""
        for i in range(1, len(pts) - 1):
            nn = n
            if n is not None and not (len(n) == 3 and isinstance(n[0], (int, float))):
                nn = (n[0], n[i], n[i + 1])
            self.tri(pts[0], pts[i], pts[i + 1], uvs[0], uvs[i], uvs[i + 1], nn)

    # ---- stats ------------------------------------------------------------
    def tri_count(self):
        return len(self.tris)

    def bounds(self):
        xs = [p[0] for t in self.tris for p in t[:3]]
        ys = [p[1] for t in self.tris for p in t[:3]]
        zs = [p[2] for t in self.tris for p in t[:3]]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def tiled_quad(mesh, regions, p0, p1, p2, p3, nu=1, nv=1, seed=0, normals=None, uv_rot=False):
    """Quad p0->p1 (u direction) and p0->p3 (v direction), split into nu x nv cells; each cell maps
    to the full region picked from `regions` (list of region names, deterministic by seed).
    p0..p3 CCW from outside. normals: None (flat), 3-tuple, or 4 corners."""
    if isinstance(regions, str):
        regions = [regions]
    at = mesh.atlas
    for iv in range(nv):
        for iu in range(nu):
            s0, s1 = iu / nu, (iu + 1) / nu
            t0, t1 = iv / nv, (iv + 1) / nv
            def P(s, t):
                # true bilinear interpolation of the quad: p0 (0,0), p1 (1,0), p2 (1,1), p3 (0,1)
                e0 = (p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s, p0[2] + (p1[2] - p0[2]) * s)
                e1 = (p3[0] + (p2[0] - p3[0]) * s, p3[1] + (p2[1] - p3[1]) * s, p3[2] + (p2[2] - p3[2]) * s)
                return (e0[0] + (e1[0] - e0[0]) * t, e0[1] + (e1[1] - e0[1]) * t, e0[2] + (e1[2] - e0[2]) * t)
            q0, q1, q2, q3 = P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)
            rng = random.Random(zlib.crc32(f"{seed}:{iu}:{iv}".encode()))
            name = regions[rng.randrange(len(regions))]
            fu = rng.random() < 0.5
            if uv_rot := (rng.random() < 0.5):
                # rotate 90 degrees: swap axes of the cell mapping
                a = (0, 0); b = (0, 1); c = (1, 1); d = (1, 0)
                if fu:
                    a, b, c, d = b, c, d, a
                uvs = (at.region_uv(name, *a), at.region_uv(name, *b), at.region_uv(name, *c), at.region_uv(name, *d))
            else:
                bl, br, tr, tl = at.rect(name, flip_u=fu)
                uvs = (bl, br, tr, tl)
            if normals is None:
                nn = None
            elif len(normals) == 3 and isinstance(normals[0], (int, float)):
                nn = normals
            else:
                # interpolate corner normals bilinearly? simple: use nearest corner
                nn = normals[0] if (iu == 0 and iv == 0) else normals[1] if (iu == nu - 1 and iv == 0) else normals[2] if (iu == nu - 1 and iv == nv - 1) else normals[3]
            mesh.quad((q0, q1, q2, q3), uvs, nn)


def wall(mesh, regions, a, b, z0, z1, tile_w=4.0, tile_h=None, seed=0, normals=None, v_frac=(0.0, 1.0)):
    """Vertical wall from 2D a=(x,y) to b=(x,y); quad [a,z0],[b,z0],[b,z1],[a,z1] (CCW seen from the
    right-hand side of a->b). Subdivides into cells of about tile_w x tile_h metres."""
    if tile_h is None:
        tile_h = tile_w
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    if length < 1e-6 or z1 - z0 < 1e-6:
        return
    nu = max(1, int(round(length / tile_w)))
    nv = max(1, int(round((z1 - z0) / tile_h)))
    p0 = (a[0], a[1], z0)
    p1 = (b[0], b[1], z0)
    p2 = (b[0], b[1], z1)
    p3 = (a[0], a[1], z1)
    if normals is not None:
        # normals along the vertical: horizontal vector + z
        nh = normals
        normals = (nh, nh, nh, nh)
    tiled_quad(mesh, regions, p0, p1, p2, p3, nu, nv, seed=seed, normals=normals)


def box(mesh, regions, lo, hi, tiles=(4.0, 4.0), skip=("bottom",), seed=0, region_top=None, region_bottom=None):
    """Axis-aligned box lo..hi; walls mapped with `regions`; top/bottom usually single-cell."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    tw, th = tiles
    s = seed
    # CCW walk seen from above = outward faces: south (-y) x0->x1, east (+x) y0->y1,
    # north (+y) x1->x0, west (-x) y1->y0.
    if not ({"front", "pos_y", "back"} & set(skip)):    # +y
        wall(mesh, regions, (x1, y1), (x0, y1), z0, z1, tw, th, seed=s + 11)
    if not ({"right", "pos_x"} & set(skip)):            # +x
        wall(mesh, regions, (x1, y0), (x1, y1), z0, z1, tw, th, seed=s + 12)
    if not ({"back", "neg_y", "front"} & set(skip)):    # -y
        wall(mesh, regions, (x0, y0), (x1, y0), z0, z1, tw, th, seed=s + 13)
    if not ({"left", "neg_x"} & set(skip)):             # -x
        wall(mesh, regions, (x0, y1), (x0, y0), z0, z1, tw, th, seed=s + 14)
    at = mesh.atlas
    if "top" not in skip:
        rt = region_top or (regions if isinstance(regions, str) else regions[0])
        tiled_quad(mesh, [rt], (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), 1, 1, seed=s + 15)
    if "bottom" not in skip:
        rb = region_bottom or (regions if isinstance(regions, str) else regions[0])
        tiled_quad(mesh, [rb], (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), 1, 1, seed=s + 16)


def lathe(mesh, region, cx, cy, rings, segs, u_tiles=1, seed=0, cap_top=None, cap_bottom=False,
          smooth=True, rot=0.0, region_cap=None, u_offset=0.0):
    """Surface of revolution around a vertical axis through (cx, cy).
    rings: list of (z, radius) from bottom to top. Exterior faces CCW seen from outside."""
    at = mesh.atlas
    n = len(rings)
    for i in range(n - 1):
        z0, r0 = rings[i]
        z1, r1 = rings[i + 1]
        if r0 <= 1e-6 and r1 <= 1e-6:
            continue
        for s in range(segs):
            a0 = rot + 2 * math.pi * s / segs
            a1 = rot + 2 * math.pi * (s + 1) / segs
            # ring point: angle measured CCW from +x; walking increasing angle is CCW seen from +z,
            # so for outward faces the quad is (p(a0,z0) bottom-right? ) -> use order p(a1,z0), p(a0,z0), ...
            # We want normal outward: d = d/dangle. For a vertical cylinder, quad (a1,z0)->(a0,z0)->(a0,z1)->(a1,z1)
            # gives normal = (p(a0)-p(a1)) x up = ... let's just compute: tangent t=(-sin,cos) at a; t x z = (cos, sin) = outward
            # walk from a1 to a0 means direction -t; (-t) x up = -outward -> wrong. Use a0->a1 with up: t x up = outward? t x z = (ty*1-0, 0-tx*1, 0)= (cos, sin) yes outward.
            # so order p(a0,z0), p(a1,z0), p(a1,z1), p(a0,z1)
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            q0 = (cx + r0 * c0, cy + r0 * s0, z0)
            q1 = (cx + r0 * c1, cy + r0 * s1, z0)
            q2 = (cx + r1 * c1, cy + r1 * s1, z1)
            q3 = (cx + r1 * c0, cy + r1 * s0, z1)
            if smooth:
                # outward normals include slope of the ring
                def nrm(r0_, r1_, z0_, z1_, c, s_):
                    if r0_ <= 1e-6:
                        slope = 10.0  # apex: point roughly upward
                    elif r1_ <= 1e-6:
                        slope = 10.0
                    else:
                        slope = (r0_ - r1_) / max(z1_ - z0_, 1e-6)
                    return _norm((c, s_, max(-4.0, min(4.0, slope))))
                n0 = nrm(r0, r1, z0, z1, c0, s0)
                n1 = nrm(r0, r1, z0, z1, c1, s1)
                if r0 <= 1e-6:
                    n0 = (0.0, 0.0, 1.0)
                if r1 <= 1e-6:
                    n1 = (0.0, 0.0, 1.0)
                # for a cone, the slope of the surface: dz/dr; outward normal = (cos, sin, dr/dz) normalized
                def nrm2(r0_, r1_, z0_, z1_, c, s_):
                    if r1_ <= 1e-6 or r0_ <= 1e-6:
                        return (0.0, 0.0, 1.0)
                    drdz = (r1_ - r0_) / (z1_ - z0_)
                    return _norm((c, s_, -drdz))
                n0 = nrm2(r0, r1, z0, z1, c0, s0)
                n1 = nrm2(r0, r1, z0, z1, c1, s1)
                nn = (n0, n1, n1, n0)
            else:
                nn = None
            ua = u_offset + u_tiles * s / segs
            ub = u_offset + u_tiles * (s + 1) / segs
            va = 1.0 - i / (n - 1)
            vb = 1.0 - (i + 1) / (n - 1)
            uv = (at.region_uv(region, ua % 1.0 if u_tiles == 1 else ua, va),
                  at.region_uv(region, ub % 1.0 if u_tiles == 1 else ub, va),
                  at.region_uv(region, ub % 1.0 if u_tiles == 1 else ub, vb),
                  at.region_uv(region, ua % 1.0 if u_tiles == 1 else ua, vb))
            mesh.quad((q0, q1, q2, q3), uv, nn)
    # caps
    if cap_top is not None and rings[-1][1] > 1e-6:
        zt, rt = rings[-1]
        rc = cap_top or region
        c = (cx, cy, zt)
        for s in range(segs):
            a0 = rot + 2 * math.pi * s / segs
            a1 = rot + 2 * math.pi * (s + 1) / segs
            p0 = (cx + rt * math.cos(a0), cy + rt * math.sin(a0), zt)
            p1 = (cx + rt * math.cos(a1), cy + rt * math.sin(a1), zt)
            tri_uv = (at.region_uv(rc, 0.5, 0.5), at.region_uv(rc, 0.15, 0.55), at.region_uv(rc, 0.55, 0.15))
            mesh.tri(c, p0, p1, *tri_uv, n=(0.0, 0.0, 1.0))
    if cap_bottom and rings[0][1] > 1e-6:
        zb, rb = rings[0]
        rc = cap_top or region
        c = (cx, cy, zb)
        for s in range(segs):
            a0 = rot + 2 * math.pi * s / segs
            a1 = rot + 2 * math.pi * (s + 1) / segs
            p0 = (cx + rb * math.cos(a0), cy + rb * math.sin(a0), zb)
            p1 = (cx + rb * math.cos(a1), cy + rb * math.sin(a1), zb)
            tri_uv = (at.region_uv(rc, 0.5, 0.5), at.region_uv(rc, 0.55, 0.85), at.region_uv(rc, 0.85, 0.55))
            mesh.tri(c, p1, p0, *tri_uv, n=(0.0, 0.0, -1.0))


def decal_quad(mesh, region, c, right, up, w, h, sub=(0.0, 0.0, 1.0, 1.0), offset=0.0, n=None):
    """Flat rectangle decal centred at c, spanning right*w/2 and up*h/2, mapped to sub-rect of region.
    sub=(u0, v0, u1, v1) fractions from region top-left. Normal = right x up (or n)."""
    at = mesh.atlas
    r = _norm(right)
    u = _norm(up)
    r = _mul(r, w * 0.5)
    u = _mul(u, h * 0.5)
    c2 = _add(c, _mul(_norm(_cross(r, u)), offset)) if offset else c
    p0 = _sub(_sub(c2, r), u)  # bottom-left
    p1 = _sub(_add(c2, r), u)  # bottom-right
    p2 = _add(_add(c2, r), u)  # top-right
    p3 = _add(_sub(c2, r), u)  # top-left
    u0, v0, u1, v1 = sub
    uvs = tuple(at.region_uv(region, a, b) for a, b in ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    mesh.quad((p0, p1, p2, p3), uvs, n)


def poly_uv_rect(at, region, sub=(0.0, 0.0, 1.0, 1.0)):
    u0, v0, u1, v1 = sub
    return tuple(at.region_uv(region, a, b) for a, b in ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))


# ---------------------------------------------------------------------------
# OBJ writer
# ---------------------------------------------------------------------------

def write_obj(path, mesh, name="landmark"):
    vmap, vtmap, vnmap = {}, {}, {}
    vlist, vtlist, vnlist = [], [], []
    faces = []

    def vid(p):
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if k not in vmap:
            vmap[k] = len(vlist) + 1
            vlist.append((p[0], p[1], p[2]))
        return vmap[k]

    def tid(uv):
        k = (round(uv[0], 6), round(1.0 - uv[1], 6))
        if k not in vtmap:
            vtmap[k] = len(vtlist) + 1
            vtlist.append(k)
        return vtmap[k]

    def nid(n):
        k = (round(n[0], 3), round(n[1], 3), round(n[2], 3))
        if k not in vnmap:
            vnmap[k] = len(vnlist) + 1
            vnlist.append(k)
        return vnmap[k]

    for (p0, p1, p2, u0, u1, u2, n) in mesh.tris:
        fn = _norm(_cross(_sub(p1, p0), _sub(p2, p0)))
        if n is None:
            ns = (fn, fn, fn)
        elif len(n) == 3 and isinstance(n[0], (int, float)):
            ns = (n, n, n)
        else:
            ns = (n[0], n[1], n[2])
            # make sure the supplied normals face the same side as the winding
            if _dot(ns[0], fn) < 0 and _dot(ns[1], fn) < 0 and _dot(ns[2], fn) < 0:
                ns = (fn, fn, fn)
        corner = [(vid(p), tid(u), nid(nn)) for p, u, nn in zip((p0, p1, p2), (u0, u1, u2), ns)]
        faces.append(corner)

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"# RCO landmark {name} - generated by tools/3d/landmarks/kit.py\n")
        fh.write("# metres, +z up, +y front, origin where the model stands\n")
        fh.write(f"o {name}\n")
        for x, y, z in vlist:
            fh.write(f"v {x:.4f} {y:.4f} {z:.4f}\n")
        for u, v in vtlist:
            fh.write(f"vt {u:.6f} {v:.6f}\n")
        for x, y, z in vnlist:
            fh.write(f"vn {x:.4f} {y:.4f} {z:.4f}\n")
        fh.write(f"usemtl {mesh.material}\n")
        for corner in faces:
            fh.write("f " + " ".join(f"{a}/{b}/{c}" for a, b, c in corner) + "\n")
    lo, hi = mesh.bounds()
    print(f"{path}: {len(vlist)} v, {len(vtlist)} vt, {len(vnlist)} vn, {len(faces)} tris, "
          f"bounds ({lo[0]:.2f},{lo[1]:.2f},{lo[2]:.2f})..({hi[0]:.2f},{hi[1]:.2f},{hi[2]:.2f})")
    return len(faces), lo, hi
