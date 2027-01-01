#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for ALL RFO 'real-miami/police-cars' livery mask slots.

RFO police-car textures are 1-3 channel masks (R/G/B = ink layers, alpha 255). For each
layer we detect the shape kind (text / stripes / seal) and its bounding box, then draw a
Croatian replacement in the same location and channel: POLICIJA / city name / emblem.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "vise_stream"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import common as C  # noqa: E402
import dgtex_preview as dp  # noqa: E402

PC = pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\police-cars")

PREFIX = {
    "miami_police_car": ("MUP RH", "POLICIJA", "HRVATSKA"),
    "miami_dade_car": ("POLICIJA", "ZAGREB", "HRVATSKA"),
    "miami_beach_police_car": ("POLICIJA", "SPLIT", "HRVATSKA"),
    "broward_car": ("POLICIJA", "RIJEKA", "HRVATSKA"),
    "collier_car": ("POLICIJA", "PULA", "HRVATSKA"),
    "clewiston_car": ("POLICIJA", "VUKOVAR", "HRVATSKA"),
    "fort_myers_car": ("POLICIJA", "ZADAR", "HRVATSKA"),
    "fort_lauderdale_police_car": ("POLICIJA", "OSIJEK", "HRVATSKA"),
    "homestead_car": ("POLICIJA", "BROD", "HRVATSKA"),
    "key_largo_car": ("POLICIJA", "MAKARSKA", "HRVATSKA"),
    "marion_car": ("POLICIJA", "KARLOVAC", "HRVATSKA"),
    "monroe_car": ("POLICIJA", "DUBROVNIK", "HRVATSKA"),
    "naples_car": ("POLICIJA", "ŠIBENIK", "HRVATSKA"),
    "ocala_car": ("POLICIJA", "VARAŽDIN", "HRVATSKA"),
    "florida_state_car": ("HRVATSKA POLICIJA", "MUP RH", "HRVATSKA"),
    "civic_car": ("KOMUNALNO", "REDARSTVO", "GRAD"),
}

# per-file overrides: hash -> (R, G, B)
OVERRIDES = {
    "miami_dade_car_5c8b5e": ("VATROGASCI", "HRVATSKA", "VATRA"),
    "miami_dade_car_ee0290": ("HGSS", "SPASILAČKA", "HRVATSKA"),
    "miami_dade_car_ed7c15": ("POLICIJA", "ZAGREB", "HRVATSKA"),
    "miami_dade_car_fa855d": ("POLICIJA", "ZAGREB", "HRVATSKA"),
    "florida_state_car_5f755a": ("ZATVORSKA POLICIJA", "PRAVOSUĐE", "HRVATSKA"),
    "florida_state_car_945998": ("ZATVORSKA POLICIJA", "PRAVOSUĐE", "HRVATSKA"),
    "florida_state_car_736e95": ("PROMETNA POLICIJA", "MUP RH", "HRVATSKA"),
    "florida_state_car_3a24c1": ("HRVATSKA POLICIJA", "MUP RH", "HRVATSKA"),
    "florida_state_car_b16b71": ("HRVATSKA POLICIJA", "MUP RH", "HRVATSKA"),
    "broward_car_45960a": ("SUDSKA MEDICINA", "ŽUPANIJA", "RIJEKA"),
    "broward_car_a02828": ("SUDSKA MEDICINA", "ŽUPANIJA", "RIJEKA"),
    "broward_car_b9883a": ("SUDSKA MEDICINA", "ŽUPANIJA", "RIJEKA"),
    "broward_car_cde43e": ("SUDSKA MEDICINA", "ŽUPANIJA", "RIJEKA"),
    "broward_car_e6cf18": ("SUDSKA MEDICINA", "ŽUPANIJA", "RIJEKA"),
    "marion_car_0b0466": ("HITNA POMOĆ", "KARLOVAC", "ŽUPANIJA"),
    "civic_car_45f810": ("HEP", "STRUJA", "HRVATSKA"),
    "civic_car_5c7c14": ("ZRAČNA LUKA", "ZAGREB", "HRVATSKA"),
    "civic_car_6444f3": ("ZRAČNA LUKA", "ZAGREB", "HRVATSKA"),
    "civic_car_853d98": ("KB ZAGREB", "BOLNICA", "HRVATSKA"),
    "civic_car_910b30": ("ZET", "ZAGREB", "HRVATSKA"),
    "civic_car_eb3415": ("TAXI", "ZAGREB", "HRVATSKA"),
}
# some civic_car files have B stripes etc; default mapping handles others.

_EMBLEMS: dict[str, Image.Image] = {}


def emblem_mask(which: str) -> Image.Image:
    if which not in _EMBLEMS:
        if which == "mup":
            m = C.trim(C.flag("mup_rh.png")).split()[3]
        elif which == "grb":
            m = C.trim(C.flag("grb_hrvatske.png")).split()[3]
        elif which == "policija":
            m = C.trim(C.flag("policija_rh.png")).split()[3]
        elif which == "checker":
            m = C.trim(C.flag("sahovnica.png")).split()[3]
        else:
            m = C.trim(C.flag("grb_hrvatske.png")).split()[3]
        _EMBLEMS[which] = m
    return _EMBLEMS[which]


def classify(ink: np.ndarray):
    H, W = ink.shape
    ys, xs = np.where(ink)
    if len(xs) == 0:
        return None
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    bw, bh = x1 - x0, y1 - y0
    frac = float(ink.mean())
    kind = "text"
    if bw / max(1, bh) > 6.0 and bh <= 0.32 * H and ink[y0:y1, x0:x1].sum(axis=1).mean() > 0.55 * bw:
        kind = "stripes"
    elif bw / max(1, bh) > 4.0 and ink[y0:y1, x0:x1].mean() > 0.35:
        kind = "stripes"
    elif bw / max(1, bh) < 1.45 and bh / max(1, bw) < 1.45 and bh > 0.35 * H and frac > 0.06:
        kind = "seal"
    return {"kind": kind, "bbox": (x0, y0, x1, y1), "ink": ink}


def render_text(bbox, text: str, W: int, H: int, stroke_frac: float = 0.035) -> Image.Image:
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    # render at 2x for quality
    S = 2 if W <= 1024 else 1
    layer = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(layer)
    text = text.strip()
    if not text:
        return layer.resize((W, H), Image.Resampling.LANCZOS)
    # try single line, then two words on two lines if too squat
    def fit(s, box_w, box_h):
        size = max(8, int(box_h))
        while size > 6:
            f = C.font(C.F_BOLD, size)
            l, t, r, b = d.textbbox((0, 0), s, font=f)
            if (r - l) <= box_w and (b - t) <= box_h:
                return f
            size -= 2
        return C.font(C.F_BOLD, 6)

    def draw_centered(s, fnt, cx, cy):
        l, t, r, b = d.textbbox((0, 0), s, font=fnt)
        d.text((cx - (l + r) / 2, cy - (t + b) / 2), s, font=fnt, fill=255)

    f = fit(text, bw * S * 0.98, bh * S * 0.98)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    # if the fitted text is tiny relative to height and there are spaces, use two lines
    if (b - t) < bh * S * 0.42 and " " in text:
        words = text.split()
        mid = len(words) // 2
        l1, l2 = " ".join(words[:mid]), " ".join(words[mid:])
        gap = bh * S * 0.06
        f1 = fit(l1, bw * S * 0.98, (bh * S - gap) / 2)
        f2 = fit(l2, bw * S * 0.98, (bh * S - gap) / 2)
        f = f1 if f1.size <= f2.size else f2
        b1 = d.textbbox((0, 0), l1, font=f)
        b2 = d.textbbox((0, 0), l2, font=f)
        h1, h2 = b1[3] - b1[1], b2[3] - b2[1]
        tot = h1 + gap + h2
        top = (y0 + y1) / 2 * S - tot / 2
        cx = (x0 + x1) / 2 * S
        draw_centered(l1, f, cx, top + h1 / 2)
        draw_centered(l2, f, cx, top + h1 + gap + h2 / 2)
    else:
        cx, cy = (x0 + x1) / 2 * S, (y0 + y1) / 2 * S
        draw_centered(text, f, cx, cy)
    return layer.resize((W, H), Image.Resampling.LANCZOS)


def render_stripes(ink: np.ndarray, bbox, W: int, H: int) -> Image.Image:
    x0, y0, x1, y1 = bbox
    src = ink[y0:y1, x0:x1]
    rows = src.any(axis=1)
    # contiguous row runs
    runs = []
    start = None
    for i, v in enumerate(rows):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(rows)))
    # merge tiny gaps
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= 2:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(list(r))
    layer = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(layer)
    for a, b in merged:
        ya, yb = y0 + a, y0 + b
        if yb - ya < max(2, H // 160):
            mid = (ya + yb) / 2
            hh = max(2, H // 160) / 2
            ya, yb = int(mid - hh), int(mid + hh + 0.5)
        d.rectangle((x0, ya, x1 - 1, max(ya, yb - 1)), fill=255)
    return layer


_SEALS: dict[str, Image.Image] = {}


def seal_mask(which: str, D: int = 1024) -> Image.Image:
    """White-on-transparent circular seal: ring + arc text + centre emblem (for livery masks)."""
    key = which
    if key in _SEALS:
        return _SEALS[key]
    S = 2
    N = D * S
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = N / 2
    R = N * 0.485
    W = (255, 255, 255, 255)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=W, width=int(N * 0.030))
    r2 = R - N * 0.052
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), outline=W, width=int(N * 0.014))
    r_t = R - N * 0.027
    for txt, bottom in (("POLICIJA", False), ("REPUBLIKA HRVATSKA", True)):
        fs = int(N * 0.075)
        f = C.font(C.F_BOLD, fs)
        while fs > 8:
            f = C.font(C.F_BOLD, fs)
            w = sum(d.textlength(ch, font=f) for ch in txt)
            if w / r_t <= math.radians(150):
                break
            fs -= 2
        C.arc_text(im, txt, cx, cy, r_t, C.font(C.F_BOLD, fs), W, bottom=bottom)
    r_in = r2 - N * 0.055
    d.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=W)
    r_in2 = r_in - N * 0.016
    d.ellipse((cx - r_in2, cy - r_in2, cx + r_in2, cy + r_in2), fill=(0, 0, 0, 0))
    emb = C.contain(emblem_mask(which), int(r_in2 * 2 * 0.94), int(r_in2 * 2 * 0.94))
    white = Image.new("RGBA", emb.size, (255, 255, 255, 0))
    white.putalpha(emb)
    im.alpha_composite(white, (int(cx - emb.width / 2), int(cy - emb.height / 2)))
    # keep only the white ink: alpha channel defines the mask
    out = im.getchannel("A").resize((D, D), Image.Resampling.LANCZOS)
    _SEALS[key] = out
    return out


def render_seal(bbox, which: str, W: int, H: int) -> Image.Image:
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    D = max(bw, bh)
    m = C.contain(seal_mask(which, 1024), bw, bh)
    layer = Image.new("L", (W, H), 0)
    layer.paste(m, (x0 + (bw - m.width) // 2, y0 + (bh - m.height) // 2))
    return layer


def prefix_of(name: str) -> str:
    for p in sorted(PREFIX, key=len, reverse=True):
        if name.startswith(p + "_"):
            return p
    return "civic_car"


def main():
    manifest = []
    files = sorted(PC.glob("*.dgtex"))
    for idx, f in enumerate(files):
        name = f.stem
        im = np.array(dp.decode_dgtex(f))
        H, W = im.shape[:2]
        pre = prefix_of(name)
        texts = OVERRIDES.get(name, PREFIX[pre])
        channel_kinds = {}
        for ci, cname in enumerate("RGB"):
            ink = im[:, :, ci] > 48
            if ink.mean() > 0.0015:
                channel_kinds[cname] = classify(ink)
        out_ch = {c: Image.new("L", (W, H), 0) for c in "RGB"}

        def iou(a, b):
            ix0, iy0 = max(a[0], b[0]), max(a[1], b[1])
            ix1, iy1 = min(a[2], b[2]), min(a[3], b[3])
            iw, ih = max(0, ix1 - ix0), max(0, iy1 - iy0)
            inter = iw * ih
            ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
            return inter / max(1, ua)

        # channels whose artwork is identical (same kind + near-identical bbox) reuse channel R's design
        src_of = {}
        for ci, cname in enumerate("RGB"):
            info = channel_kinds.get(cname)
            if not info:
                continue
            clone = None
            for prev in ("R", "G"):
                if prev == cname or prev not in channel_kinds or prev in src_of:
                    continue
                pinfo = channel_kinds[prev]
                if pinfo["kind"] == info["kind"] and iou(pinfo["bbox"], info["bbox"]) > 0.80:
                    clone = prev
                    break
            src_of[cname] = clone or cname
        for ci, cname in enumerate("RGB"):
            info = channel_kinds.get(cname)
            if not info:
                continue
            kind = info["kind"]
            if kind == "stripes":
                out_ch[cname] = render_stripes(info["ink"], info["bbox"], W, H)
            elif kind == "seal":
                which = {"R": "mup", "G": "grb", "B": "policija"}[src_of[cname]]
                out_ch[cname] = render_seal(info["bbox"], which, W, H)
            else:
                txt = texts[ci] if ci < len(texts) else texts[0]
                out_ch[cname] = render_text(info["bbox"], txt, W, H)
            if src_of[cname] != cname and kind == "text":
                out_ch[cname] = out_ch[src_of[cname]].copy()
        rgba = Image.merge("RGBA", (out_ch["R"], out_ch["G"], out_ch["B"], Image.new("L", (W, H), 255)))
        p = C.save(rgba, "police-cars", f"hr_{name}.png")
        label = f"{pre}: " + " / ".join(f"{c}={channel_kinds[c]['kind']}" for c in "RGB" if c in channel_kinds)
        manifest.append({"src": f"real-miami/police-cars/{name}.dgtex", "png": str(p),
                         "out": f"hr_{name}.dgtex", "cat": "police-cars", "label": label})
        if (idx + 1) % 25 == 0:
            print(f"  {idx + 1}/{len(files)}")
    (HERE / "manifest_police-cars.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False),
                                                     encoding="utf-8")
    print(f"generated {len(manifest)} police-cars PNGs")


if __name__ == "__main__":
    main()
