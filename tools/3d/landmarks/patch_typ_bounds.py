#!/usr/bin/env python3
"""Patch the archetype bounds / LOD distance of an addon .ztyp written by stream_prop.py.

stream_prop copies the donor archetype whole, so with the camera donor every landmark would inherit
the camera's 8 cm bounds and 100 m lodDist. This rewrites bbMin/bbMax/bsCentre/bsRadius/lodDist/
hdTextureDist of the new archetype to match the real model so culling/streaming use its true size.

Usage:
  python -I patch_typ_bounds.py <addon.ztyp> --bbmin x,y,z --bbmax x,y,z --lod-dist 600 [--hd-dist 120]
                                [--model <name>]
"""
import argparse
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "stream-prop"))
import map_types as mt  # noqa: E402
import rsc8  # noqa: E402
from rhash import joaat  # noqa: E402


def patch(path, bbmin, bbmax, lod_dist, hd_dist=None, model=None, pad=4.0):
    data = open(path, "rb").read()
    magic, ver, sysf, gfxf = struct.unpack_from("<4I", data, 0)
    if magic != rsc8.MAGIC:
        raise SystemExit(f"{path}: not an RSC8 .ztyp (magic 0x{magic:08X})")
    body = data[16:]
    m = mt.Meta(body)
    arr, ptrs = mt._archetypes(m)
    size = m.structs[mt.meta_hash("CBaseArchetypeDef")][0]
    f = lambda n: m.field("CBaseArchetypeDef", n)
    want = joaat(model) if model else None
    picked = []
    for p in ptrs:
        at = m.where(p)
        nh = struct.unpack_from("<I", m.s, at + f("name"))[0]
        if want is None or nh == want:
            picked.append((p, at, nh))
    if not picked:
        raise SystemExit(f"{path}: no archetype with joaat 0x{want:08X}")
    # expand bounds on the negative side too, for the drawable radius / streaming
    x0, y0, z0 = bbmin
    x1, y1, z1 = bbmax
    ex0, ey0, ez0 = x0 - pad, y0 - pad, min(0.0, z0)
    ex1, ey1, ez1 = x1 + pad, y1 + pad, z1 + pad
    cx, cy, cz = (ex0 + ex1) / 2, (ey0 + ey1) / 2, (ez0 + ez1) / 2
    rad = 0.5 * math.sqrt((ex1 - ex0) ** 2 + (ey1 - ey0) ** 2 + (ez1 - ez0) ** 2)
    for (p, at, nh) in picked:
        struct.pack_into("<3f", m.s, at + f("bbMin"), ex0, ey0, ez0)
        struct.pack_into("<3f", m.s, at + f("bbMax"), ex1, ey1, ez1)
        struct.pack_into("<3f", m.s, at + f("bsCentre"), cx, cy, cz)
        struct.pack_into("<f", m.s, at + f("bsRadius"), rad)
        struct.pack_into("<f", m.s, at + f("lodDist"), float(lod_dist))
        if hd_dist is not None:
            struct.pack_into("<f", m.s, at + f("hdTextureDist"), float(hd_dist))
        print(f"patched 0x{nh:08X}: bbMin ({ex0:.2f},{ey0:.2f},{ez0:.2f}) bbMax ({ex1:.2f},{ey1:.2f},{ez1:.2f}) "
              f"radius {rad:.2f} lodDist {lod_dist} hdDist {hd_dist if hd_dist is not None else 'keep'}")
    # re-pad and rebuild the RSC8 header exactly like stream_prop/map_types.resource did
    out = mt.resource(bytes(m.s), sysf, gfxf)
    with open(path, "wb") as fh:
        fh.write(out)
    print(f"wrote {path}: {len(out)} bytes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ztyp")
    ap.add_argument("--bbmin", required=True, help="x,y,z")
    ap.add_argument("--bbmax", required=True, help="x,y,z")
    ap.add_argument("--lod-dist", type=float, required=True)
    ap.add_argument("--hd-dist", type=float, default=None)
    ap.add_argument("--model", default=None)
    ap.add_argument("--pad", type=float, default=4.0)
    a = ap.parse_args()
    bbmin = tuple(float(x) for x in a.bbmin.split(","))
    bbmax = tuple(float(x) for x in a.bbmax.split(","))
    patch(a.ztyp, bbmin, bbmax, a.lod_dist, a.hd_dist, a.model, a.pad)


if __name__ == "__main__":
    main()
