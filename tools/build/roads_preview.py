#!/usr/bin/env python3
"""Decode RFO road/highway/town/sign .dgtex to PNG previews (read-only)."""
from __future__ import annotations

import io
import pathlib
import struct
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
sys.path.insert(0, str(ROOT / "tools"))
import dgtex  # noqa: E402
import ttpf  # noqa: E402
import dgtex_preview as P  # noqa: E402

RFO = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami")
MIR = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami")
RFO_SF = pathlib.Path(r"E:\suspect\native\mods\textures\real-south-florida")
MIR_SF = pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-south-florida")


def find_rfo(rel: str) -> pathlib.Path:
    for base in (RFO, MIR, RFO_SF, MIR_SF):
        p = base / rel
        if p.is_file():
            return p
    raise FileNotFoundError(rel)


def level0_linear_any(info: dict, data: bytes) -> bytes:
    fmt = info["format"]
    tile = ttpf.tile_for_mode(info["mode"])
    if fmt == 28:
        # RGBA8 UNORM, element = 4 bytes. Patch element table and use ttpf.Layout.
        if 28 not in ttpf.ELEMENT_BYTES:
            ttpf.ELEMENT_BYTES[28] = 4
        lay = ttpf.Layout(info["width"], info["height"], info["mips"], fmt, tile)
        level = lay.levels[0]
    else:
        lay = ttpf.Layout(info["width"], info["height"], info["mips"], fmt, tile)
        level = lay.levels[0]
    element = lay.element
    pattern = ttpf.PATTERNS_4K if tile == 4096 else ttpf.PATTERNS_64K
    pat = pattern[element.bit_length() - 1]
    tiles_across = level.stored_across // lay.tile_across
    xparts = [ttpf._part(pat, x + level.tile_x, True) for x in range(level.across)]
    out = bytearray(level.across * level.down * element)
    src = 0
    for y in range(level.down):
        row = (y // lay.tile_down) * tiles_across
        ypart = ttpf._part(pat, y + level.tile_y, False)
        for x in range(level.across):
            at = level.offset + (row + x // lay.tile_across) * tile + (xparts[x] | ypart)
            out[src:src + element] = data[at:at + element]
            src += element
    return bytes(out)


def decode_dgtex_any(path: pathlib.Path) -> Image.Image:
    d = dgtex.read_dgtex(path)
    info = ttpf.descriptor_fields(d["record"])
    if info["format"] == 28:
        lin = level0_linear_any(info, d["data"])
        im = Image.frombytes("RGBA", (info["width"], info["height"]), lin)
        return im
    return P.decode_dgtex(path)


def decode_file(path: pathlib.Path, out_png: pathlib.Path | None = None):
    im = decode_dgtex_any(path)
    if out_png is not None:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_png)
    return im


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1])
    dst = pathlib.Path(sys.argv[2])
    im = decode_file(src, dst)
    print("wrote", dst, im.size)
