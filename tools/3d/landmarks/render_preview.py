#!/usr/bin/env python3
"""Tiny software rasterizer to preview landmark OBJ + atlas PNG (z-buffer, textured, flat light).

Usage:
  python render_preview.py <obj> <atlas.png> <out.png> --eye X,Y,Z --look X,Y,Z [--fov 50] [--w 960 --h 540]
                           [--light 0.6,-0.5,0.8] [--exposure 1.0]
"""
import argparse
import math
import sys
import numpy as np
from PIL import Image


def load_obj(path):
    vs, vts, tris = [], [], []
    cur = None
    for line in open(path, encoding="utf-8"):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            vs.append((float(p[1]), float(p[2]), float(p[3])))
        elif p[0] == "vt":
            vts.append((float(p[1]), 1.0 - float(p[2])))  # image coords (v from top)
        elif p[0] == "f":
            corner = []
            for tok in p[1:]:
                a = tok.split("/")
                vi = int(a[0]) - 1
                ti = int(a[1]) - 1 if len(a) > 1 and a[1] else 0
                corner.append((vi, ti))
            for i in range(1, len(corner) - 1):
                tris.append((corner[0], corner[i], corner[i + 1]))
    return np.array(vs, dtype=np.float64), np.array(vts, dtype=np.float64), tris


def look_at(eye, target, up=(0.0, 0.0, 1.0)):
    eye = np.array(eye, dtype=np.float64)
    f = np.array(target, dtype=np.float64) - eye
    f /= np.linalg.norm(f)
    u = np.array(up, dtype=np.float64)
    r = np.cross(f, u)
    r /= np.linalg.norm(r)
    u2 = np.cross(r, f)
    # camera looks along +f; screen x = r, screen y = u2, depth = dot(p-eye, f)
    return eye, r, u2, f


def render(obj_path, atlas_path, out_path, eye, target, fov=50.0, W=960, H=540,
           light=(0.55, -0.45, 0.70), exposure=1.0, sky=(150, 180, 215)):
    vs, vts, tris = load_obj(obj_path)
    tex = np.asarray(Image.open(atlas_path).convert("RGB"), dtype=np.float32) / 255.0
    th, tw = tex.shape[:2]
    eye, r, u2, f = look_at(eye, target)
    fpx = (H / 2.0) / math.tan(math.radians(fov) / 2.0)
    L = np.array(light, dtype=np.float64)
    L /= np.linalg.norm(L)

    # background: vertical gradient
    img = np.zeros((H, W, 3), dtype=np.float32)
    grad = np.linspace(0.0, 1.0, H)[:, None]
    top = np.array([70, 110, 175], dtype=np.float32) / 255.0
    bot = np.array([200, 215, 230], dtype=np.float32) / 255.0
    img[:] = top * (1 - grad[..., None]) + bot * grad[..., None]
    zbuf = np.full((H, W), 1e30, dtype=np.float64)

    rel = vs - eye
    cx = rel @ r
    cy = rel @ u2
    cz = rel @ f
    sx = W / 2.0 + fpx * cx / np.where(np.abs(cz) < 1e-6, 1e-6, cz)
    sy = H / 2.0 - fpx * cy / np.where(np.abs(cz) < 1e-6, 1e-6, cz)
    tri_idx = np.array(tris, dtype=np.int64)
    v0i, v1i, v2i = tri_idx[:, 0, 0], tri_idx[:, 1, 0], tri_idx[:, 2, 0]
    t0i, t1i, t2i = tri_idx[:, 0, 1], tri_idx[:, 1, 1], tri_idx[:, 2, 1]
    # world-space face normals for flat shading
    nrm = np.cross(vs[v1i] - vs[v0i], vs[v2i] - vs[v0i])
    nl = np.linalg.norm(nrm, axis=1)
    nrm[nl < 1e-12] = (0, 0, 1)
    nrm /= np.maximum(nl, 1e-12)[:, None]
    shade = 0.50 + 0.50 * np.clip(nrm @ L, -1.0, 1.0)
    # slightly warmer sun
    shade_c = np.stack([shade * 1.06, shade * 1.0, shade * 0.92], axis=1)

    zmin_clip = 0.5
    xs, ys, zs = sx, sy, cz
    order = np.argsort(-np.abs(cz[v0i]) - np.abs(cz[v1i]) - np.abs(cz[v2i]))  # not needed; z-buffer handles order
    for k in range(len(tri_idx)):
        i0, i1, i2 = v0i[k], v1i[k], v2i[k]
        if cz[i0] < zmin_clip or cz[i1] < zmin_clip or cz[i2] < zmin_clip:
            continue
        x0, y0, x1, y1, x2, y2 = xs[i0], ys[i0], xs[i1], ys[i1], xs[i2], ys[i2]
        minx = int(max(0, math.floor(min(x0, x1, x2))))
        maxx = int(min(W - 1, math.ceil(max(x0, x1, x2))))
        miny = int(max(0, math.floor(min(y0, y1, y2))))
        maxy = int(min(H - 1, math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            continue
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        px = np.arange(minx, maxx + 1) + 0.5
        py = np.arange(miny, maxy + 1) + 0.5
        PX, PY = np.meshgrid(px, py)
        w0 = ((x1 - PX) * (y2 - PY) - (x2 - PX) * (y1 - PY)) / area
        w1 = ((x2 - PX) * (y0 - PY) - (x0 - PX) * (y2 - PY)) / area
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z0, z1, z2 = cz[i0], cz[i1], cz[i2]
        zi = w0 * z0 + w1 * z1 + w2 * z2
        sub_z = zbuf[miny:maxy + 1, minx:maxx + 1]
        mask = inside & (zi < sub_z)
        if not mask.any():
            continue
        # UV interpolation (perspective-correct would need /z; fine for previews)
        t0, t1, t2 = t0i[k], t1i[k], t2i[k]
        u = w0 * vts[t0, 0] + w1 * vts[t1, 0] + w2 * vts[t2, 0]
        v = w0 * vts[t0, 1] + w1 * vts[t1, 1] + w2 * vts[t2, 1]
        tx = np.clip((u % 1.0) * tw, 0, tw - 1).astype(np.int32)
        ty = np.clip((v % 1.0) * th, 0, th - 1).astype(np.int32)
        col = tex[ty, tx] * shade_c[k]
        sub_img = img[miny:maxy + 1, minx:maxx + 1]
        sub_img[mask] = np.clip(col[mask] * exposure, 0.0, 1.0)
        sub_z[mask] = zi[mask]

    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    out.save(out_path)
    print("wrote", out_path, f"({len(tri_idx)} tris, eye={eye}, target={target})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("obj")
    ap.add_argument("atlas")
    ap.add_argument("out")
    ap.add_argument("--eye", required=True)
    ap.add_argument("--look", default="0,0,10")
    ap.add_argument("--fov", type=float, default=50.0)
    ap.add_argument("--w", type=int, default=960)
    ap.add_argument("--h", type=int, default=540)
    ap.add_argument("--exposure", type=float, default=1.0)
    a = ap.parse_args()
    eye = tuple(float(x) for x in a.eye.split(","))
    look = tuple(float(x) for x in a.look.split(","))
    render(a.obj, a.atlas, a.out, eye, look, a.fov, a.w, a.h, exposure=a.exposure)


if __name__ == "__main__":
    main()
