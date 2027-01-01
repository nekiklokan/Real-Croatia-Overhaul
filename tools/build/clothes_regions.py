#!/usr/bin/env python3
"""Region analysis of RFO clothes print sheets: background colour + merged ink boxes."""
from __future__ import annotations

import numpy as np
from PIL import Image


def analyse(img, thr=38, dil=2, min_frac=0.0015, small=160):
    """Return dict(bg=(r,g,b), boxes=[(x0,y0,x1,y1) normalized 0..1, area_frac, aspect]).
    img: PIL RGBA/RGB image (any size). Works on a `small`px wide copy."""
    im = img.convert("RGBA")
    w, h = im.size
    sw = small
    sh = max(8, round(small * h / w))
    a = np.asarray(im.resize((sw, sh), Image.BILINEAR), dtype=np.int16)
    rgb, al = a[..., :3], a[..., 3]
    opaque = al > 128
    # background colour = median of opaque border pixels (or of transparent texels' neighbourhood)
    border = np.concatenate([rgb[0, opaque[0]], rgb[-1, opaque[-1]], rgb[opaque[:, 0], 0], rgb[opaque[:, -1], -1]]) \
        if opaque.any() else rgb.reshape(-1, 3)
    if len(border) == 0:
        border = rgb.reshape(-1, 3)
    bg = tuple(int(v) for v in np.median(border, axis=0))
    diff = np.abs(rgb - np.array(bg, dtype=np.int16)).max(axis=2)
    ink = opaque & (diff > thr)
    # dilate to merge letters / nearby strokes (alternating sweeps)
    m = ink.copy()
    for _ in range(dil):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    # connected components (BFS)
    lab = np.zeros(m.shape, dtype=np.int32)
    boxes = []
    cur = 0
    ys, xs = np.nonzero(m)
    H, W = m.shape
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if lab[y0, x0]:
            continue
        cur += 1
        stack = [(y0, x0)]
        lab[y0, x0] = cur
        minx = maxx = x0
        miny = maxy = y0
        n = 0
        while stack:
            y, x = stack.pop()
            n += 1
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        # ink pixels actually inside box (undo dilation growth by 1)
        gx0, gy0 = minx + 1, miny + 1
        gx1, gy1 = maxx, maxy
        area = max(0, (gx1 - gx0)) * max(0, (gy1 - gy0))
        if area / (W * H) >= min_frac and n >= 12:
            boxes.append((gx0 / W, gy0 / H, (gx1 + 1) / W, (gy1 + 1) / H, area / (W * H)))
    boxes.sort(key=lambda b: -b[4])
    out = []
    for x0, y0, x1, y1, af in boxes:
        x0 = max(0.0, x0 - 0.01); y0 = max(0.0, y0 - 0.01)
        x1 = min(1.0, x1 + 0.01); y1 = min(1.0, y1 + 0.01)
        bw, bh = (x1 - x0) * w, (y1 - y0) * h
        out.append(dict(box=(x0, y0, x1, y1), frac=round(float(af), 4), aspect=round(bw / max(1.0, bh), 2)))
    return dict(bg=bg, boxes=out, transparent=float((al <= 128).mean()))


if __name__ == "__main__":
    import pathlib
    import sys
    from PIL import Image

    root = pathlib.Path(r"E:\real_croatia_overhaul\build\preview_clothes")
    for arg in sys.argv[1:]:
        p = pathlib.Path(arg)
        if not p.is_file():
            cat, name = arg.split(":")
            p = root / cat / (name + ".png")
        r = analyse(Image.open(p))
        print(p.stem, "bg", r["bg"], "trans", round(r["transparent"], 2), "boxes", len(r["boxes"]))
        for b in r["boxes"]:
            print("   ", [round(v, 3) for v in b["box"]], "frac", b["frac"], "aspect", b["aspect"])
