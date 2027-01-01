#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for the RFO real-apps textures NOT yet replaced by RCO phone:
   - WhatsApp -> Viber, Uber -> Bolt, Zillow -> Njuškalo (icons + in-app marks/splashes)
   - leftover Cash App in-app screens -> ZABA (bankomat, check, glow, lock)
   - leftover Coinbase in-app screens -> HNB (blocked, founder, gradient, splash)
Writes PNGs to build/pngs_map_phone2/phone2 and tools/hr/manifest_phone2.json.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
import common as C  # noqa: E402

S = 4
OUT_PNG = C.ROOT / "build" / "pngs_map_phone2" / "phone2"

PURPLE1, PURPLE2 = (123, 92, 245), (91, 63, 224)
VIBER = (115, 96, 242, 255)
BOLT1, BOLT2 = (59, 214, 140), (28, 170, 104)
GREEN1, GREEN2 = (140, 198, 63), (95, 165, 46)
ZABA_BLUE = (27, 79, 160)
ZABA_BLUE2 = (21, 98, 209)
HNB_RED = (215, 25, 32)
HNB_RED_D = (165, 14, 28)


def _new(size):
    return Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))


def _done(im, size):
    return im.resize((size, size), Image.Resampling.LANCZOS)


def _rounded_grad(size, c1, c2, radius_frac=0.22, inset=0, horizontal=False, big=4):
    S_ = big
    D = size * S_
    g = C.gradient(D, D, c1, c2, horizontal=horizontal)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((inset * S_, inset * S_, D - inset * S_ - 1, D - inset * S_ - 1),
                                        radius=int((D - 2 * inset * S_) * radius_frac), fill=255)
    g.putalpha(m)
    return g.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
# Viber
def _handset_mask(D, cx, cy, unit, angle=38.0):
    """Classic phone receiver in a D x D 'L' mask: thick arc with two rounded ends, rotated."""
    lay = Image.new("L", (D, D), 0)
    dl = ImageDraw.Draw(lay)
    r = unit * 0.5
    w = int(unit * 0.3)
    dl.arc((cx - r, cy - r * 0.82, cx + r, cy + r * 0.82), 178, 362, fill=255, width=w)
    for ang in (182, 358):
        a = math.radians(ang)
        ex, ey = cx + r * math.cos(a), cy + r * 0.82 * math.sin(a)
        rr = w * 0.72
        dl.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=255)
    return lay.rotate(angle, resample=Image.Resampling.BICUBIC, center=(cx, cy))


def viber_icon(size):
    D = size * 4
    grd = C.gradient(D, D, PURPLE1, PURPLE2, horizontal=True)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=255)
    grd.putalpha(m)
    im = grd
    d = ImageDraw.Draw(im)
    # white speech bubble
    bx0, by0, bx1, by1 = int(D * 0.15), int(D * 0.13), int(D * 0.85), int(D * 0.79)
    d.ellipse((bx0, by0, bx1, by1), fill=(255, 255, 255, 255))
    d.polygon([(int(D * 0.24), int(D * 0.66)), (int(D * 0.17), int(D * 0.9)), (int(D * 0.46), int(D * 0.75))],
              fill=(255, 255, 255, 255))
    # purple handset inside bubble
    hm = _handset_mask(D, D * 0.5, D * 0.45, D * 0.45, angle=38.0)
    col = Image.new("RGBA", (D, D), (PURPLE2[0], PURPLE2[1], PURPLE2[2], 255))
    col.putalpha(hm)
    im.alpha_composite(col)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def viber_mark(size):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    bub = Image.new("L", (D, D), 0)
    db = ImageDraw.Draw(bub)
    db.ellipse((int(D * 0.12), int(D * 0.08), int(D * 0.88), int(D * 0.78)), fill=255)
    db.polygon([(int(D * 0.24), int(D * 0.64)), (int(D * 0.14), int(D * 0.94)), (int(D * 0.46), int(D * 0.75))], fill=255)
    hand = _handset_mask(D, D * 0.5, D * 0.43, D * 0.47, angle=38.0)
    alpha = Image.composite(Image.new("L", (D, D), 0), bub, hand)
    white = Image.new("RGBA", (D, D), (255, 255, 255, 255))
    white.putalpha(alpha)
    return white.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
# Bolt
def bolt_icon(size):
    D = size * 4
    grd = C.gradient(D, D, BOLT1, BOLT2, horizontal=True)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=255)
    grd.putalpha(m)
    im = grd
    C.put_text(im, "Bolt", (D * 0.07, D * 0.16, D * 0.93, D * 0.84), C.F_BOLD, fill=(255, 255, 255, 255), start=int(D * 0.5))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def bolt_splash(size=512):
    D = size * 2
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    grd = C.gradient(D, D, BOLT1, BOLT2, horizontal=False)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((int(D * 0.03), int(D * 0.03), D - int(D * 0.03) - 1, D - int(D * 0.03) - 1),
                                        radius=int(D * 0.19), fill=255)
    grd.putalpha(m)
    im = grd
    C.put_text(im, "Bolt", (D * 0.08, D * 0.18, D * 0.92, D * 0.82), C.F_BOLD, fill=(255, 255, 255, 255), start=int(D * 0.48))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
# Njuškalo
def _house(d, box, fill, door=None):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.polygon([(x0, y0 + h * 0.5), (x0 + w * 0.5, y0), (x1, y0 + h * 0.5)], fill=fill)
    d.rectangle((x0 + w * 0.12, y0 + h * 0.48, x1 - w * 0.12, y1), fill=fill)
    if door:
        d.rounded_rectangle((x0 + w * 0.40, y0 + h * 0.62, x1 - w * 0.40, y1), radius=max(2, int(w * 0.05)), fill=door)


def njuskalo_icon(size):
    D = size * 4
    grd = C.gradient(D, D, GREEN1, GREEN2, horizontal=True)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=255)
    grd.putalpha(m)
    im = grd
    d = ImageDraw.Draw(im)
    _house(d, (int(D * 0.30), int(D * 0.14), int(D * 0.70), int(D * 0.56)), (255, 255, 255, 255), door=(GREEN2[0], GREEN2[1], GREEN2[2], 255))
    C.put_text(im, "NJUŠKALO", (D * 0.07, D * 0.62, D * 0.93, D * 0.84), C.F_BOLD, fill=(255, 255, 255, 255), start=int(D * 0.19))
    if size >= 96:
        C.put_text(im, "NEKRETNINE", (D * 0.2, D * 0.84, D * 0.8, D * 0.94), C.F_BOLD, fill=(230, 245, 205, 255), start=int(D * 0.08))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def njuskalo_mark(size):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = (GREEN2[0], GREEN2[1], GREEN2[2], 255)
    _house(d, (int(D * 0.08), int(D * 0.08), int(D * 0.92), int(D * 0.92)), g)
    C.put_text(im, "N", (D * 0.22, D * 0.42, D * 0.78, D * 0.86), C.F_IMPACT, fill=(255, 255, 255, 255), start=int(D * 0.5))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def njuskalo_splash(size=512):
    D = size * 2
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    grd = C.gradient(D, D, GREEN1, GREEN2, horizontal=False)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).rounded_rectangle((int(D * 0.04), int(D * 0.04), D - int(D * 0.04) - 1, D - int(D * 0.04) - 1),
                                        radius=int(D * 0.17), fill=255)
    grd.putalpha(m)
    im = grd
    d = ImageDraw.Draw(im)
    _house(d, (int(D * 0.33), int(D * 0.13), int(D * 0.67), int(D * 0.5)), (255, 255, 255, 255), door=(GREEN2[0], GREEN2[1], GREEN2[2], 255))
    C.put_text(im, "NJUŠKALO", (D * 0.07, D * 0.55, D * 0.93, D * 0.76), C.F_BOLD, fill=(255, 255, 255, 255), start=int(D * 0.2))
    C.put_text(im, "NEKRETNINE I OGLASI", (D * 0.10, D * 0.80, D * 0.90, D * 0.92), C.F_BOLD,
               fill=(235, 248, 214, 255), start=int(D * 0.09))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
# ZABA (Cash App leftovers)
def _circle(size, r_frac, fill=None, outline=None, width_frac=0.0):
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = D / 2
    r = D * r_frac
    d.ellipse((c - r, c - r, c + r, c + r), fill=fill, outline=outline, width=int(D * width_frac))
    return im, d


def zaba_done(size=64):
    D = size * S
    im, d = _circle(size, 0.36, fill=(ZABA_BLUE2[0], ZABA_BLUE2[1], ZABA_BLUE2[2], 255))
    # subtle ring
    c = D / 2
    r = D * 0.36
    d.ellipse((c - r, c - r, c + r, c + r), outline=(90, 150, 235, 255), width=int(D * 0.025))
    pts = [(D * 0.35, D * 0.52), (D * 0.46, D * 0.63), (D * 0.67, D * 0.39)]
    d.line(pts, fill=(255, 255, 255, 255), width=int(D * 0.085), joint="curve")
    for p in pts:
        rr = D * 0.0425
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def zaba_locked(size=64):
    D = size * S
    im, d = _circle(size, 0.36, fill=(255, 255, 255, 255), outline=(ZABA_BLUE2[0], ZABA_BLUE2[1], ZABA_BLUE2[2], 255), width_frac=0.06)
    blue = (ZABA_BLUE2[0], ZABA_BLUE2[1], ZABA_BLUE2[2], 255)
    # shackle
    sw = int(D * 0.055)
    d.arc((D * 0.36, D * 0.22, D * 0.64, D * 0.56), 180, 360, fill=blue, width=sw)
    d.line((D * 0.36 + sw / 2, D * 0.39, D * 0.36 + sw / 2, D * 0.46), fill=blue, width=sw)
    d.line((D * 0.64 - sw / 2, D * 0.39, D * 0.64 - sw / 2, D * 0.46), fill=blue, width=sw)
    d.rounded_rectangle((D * 0.32, D * 0.44, D * 0.68, D * 0.74), radius=int(D * 0.06), fill=blue)
    d.ellipse((D * 0.455, D * 0.53, D * 0.545, D * 0.62), fill=(255, 255, 255, 255))
    d.rectangle((D * 0.482, D * 0.59, D * 0.518, D * 0.68), fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def zaba_atm(size=128):
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blue = (ZABA_BLUE[0], ZABA_BLUE[1], ZABA_BLUE[2], 255)
    blue2 = (ZABA_BLUE2[0], ZABA_BLUE2[1], ZABA_BLUE2[2], 255)
    lw = int(D * 0.042)
    d.rounded_rectangle((D * 0.15, D * 0.12, D * 0.62, D * 0.84), radius=int(D * 0.07), outline=blue, width=lw)
    # screen slot + € coin
    d.line((D * 0.25, D * 0.27, D * 0.52, D * 0.27), fill=blue, width=lw)
    ccx, ccy, cr = D * 0.39, D * 0.55, D * 0.15
    d.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), outline=blue, width=lw)
    C.put_text(im, "€", (D * 0.28, D * 0.42, D * 0.50, D * 0.68), C.F_BOLD, fill=blue2, start=int(D * 0.17))
    # pointer arrow (white with dark outline) at bottom right
    px0, py0, pw = D * 0.53, D * 0.52, D * 0.4
    pts = [(0.0, 0.0), (0.0, 0.62), (0.17, 0.49), (0.30, 0.80), (0.43, 0.74), (0.30, 0.44), (0.52, 0.44)]
    poly = [(px0 + u * pw, py0 + v * pw) for u, v in pts]
    d.polygon(poly, fill=(255, 255, 255, 255), outline=(20, 20, 24, 255))
    d.line(poly + [poly[0]], fill=(20, 20, 24, 255), width=int(D * 0.024), joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)


def zaba_glow(w=512, h=1024):
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.37
    dist = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (w * 0.95)) ** 2)
    t = np.clip(1 - dist, 0, 1) ** 1.6
    inner = np.array([30, 96, 214], dtype=np.float32)
    outer = np.array([2, 8, 26], dtype=np.float32)
    arr = outer[None, None, :] + (inner - outer)[None, None, :] * t[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


# ------------------------------------------------------------------------------------------------
# HNB (Coinbase leftovers)
def _hnb_mark(d, cx, cy, unit, color=(255, 255, 255, 255)):
    """Bank-building mark: pediment bar + 4 columns + base, within ~unit x unit."""
    u = unit
    x0 = cx - u * 0.5
    y0 = cy - u * 0.56
    d.rectangle((x0, y0, x0 + u, y0 + u * 0.12), fill=color)
    cw = u * 0.135
    for i in range(4):
        bx = x0 + u * (0.12 + i * 0.215)
        d.rectangle((bx, y0 + u * 0.2, bx + cw, y0 + u * 0.98), fill=color)
    d.rectangle((x0, y0 + u * 1.06, x0 + u, y0 + u * 1.18), fill=color)


def hnb_blocked(w=512, h=1024):
    im = C.gradient(w, h, "#D9192A", "#9E0D1C").convert("RGBA")
    d = ImageDraw.Draw(im)
    _hnb_mark(d, w * 0.5, h * 0.44, w * 0.46)
    return im


def hnb_splash(w=512, h=1024):
    im = C.gradient(w, h, "#D9192A", "#8E0B18").convert("RGBA")
    d = ImageDraw.Draw(im)
    _hnb_mark(d, w * 0.5, h * 0.31, w * 0.36)
    C.put_text(im, "HNB", (w * 0.12, h * 0.44, w * 0.88, h * 0.58), C.F_IMPACT, fill=(255, 255, 255, 255), start=int(h * 0.2))
    C.put_text(im, "HRVATSKA NARODNA BANKA", (w * 0.06, h * 0.60, w * 0.94, h * 0.66), C.F_BOLD,
               fill=(255, 240, 240, 255), start=int(h * 0.07))
    return im


def hnb_gradient(w=256, h=512):
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.15, h * 0.2
    dist = np.sqrt(((xx - cx) / (w * 0.95)) ** 2 + ((yy - cy) / (h * 0.7)) ** 2)
    t = np.clip(1 - dist, 0, 1) ** 1.3
    inner = np.array([120, 14, 24], dtype=np.float32)
    outer = np.array([26, 4, 8], dtype=np.float32)
    arr = outer[None, None, :] + (inner - outer)[None, None, :] * t[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def hnb_founder(size=64):
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = D / 2
    r = D * 0.36
    d.ellipse((c - r, c - r, c + r, c + r), fill=(22, 53, 140, 255))
    d.ellipse((c - r, c - r, c + r, c + r), outline=(70, 110, 210, 255), width=int(D * 0.025))
    # gold diamond
    d.polygon([(D * 0.5, D * 0.2), (D * 0.65, D * 0.35), (D * 0.5, D * 0.56), (D * 0.35, D * 0.35)], fill=(244, 196, 78, 255))
    d.line([(D * 0.35, D * 0.35), (D * 0.65, D * 0.35)], fill=(190, 140, 30, 255), width=int(D * 0.018))
    d.line([(D * 0.5, D * 0.2), (D * 0.44, D * 0.35), (D * 0.5, D * 0.56)], fill=(190, 140, 30, 255), width=int(D * 0.014))
    d.line([(D * 0.5, D * 0.2), (D * 0.56, D * 0.35), (D * 0.5, D * 0.56)], fill=(190, 140, 30, 255), width=int(D * 0.014))
    C.put_text(im, "HNB", (D * 0.32, D * 0.64, D * 0.68, D * 0.8), C.F_BOLD, fill=(255, 255, 255, 255), start=int(D * 0.14))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
# Viber in-app icons
def _plane(d, cx, cy, unit, color=(255, 255, 255, 255)):
    pts = [(0.62, 0.0), (0.10, 0.42), (0.34, 0.50), (0.40, 0.86), (0.52, 0.58)]
    # classic send triangle: nose right, notch bottom-left-ish
    pts = [(0.66, 0.04), (0.04, 0.46), (0.30, 0.54), (0.40, 0.90), (0.52, 0.62)]
    poly = [(cx + (u - 0.35) * unit, cy + (v - 0.47) * unit) for u, v in pts]
    d.polygon(poly, fill=color)


def viber_send(size=64):
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = D * 0.5
    r = D * 0.34
    d.ellipse((c - r, c - r, c + r, c + r), fill=VIBER)
    _plane(d, c + D * 0.01, c, D * 0.56)
    # fold notch cut
    d.line([(D * 0.30, D * 0.53), (D * 0.50, D * 0.60), (D * 0.56, D * 0.64)], fill=VIBER, width=int(D * 0.03))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def _mic(d, cx, cy, unit, color):
    # capsule
    cw, chh = 0.16 * unit, 0.5 * unit
    d.rounded_rectangle((cx - cw / 2, cy - 0.5 * unit, cx + cw / 2, cy - 0.5 * unit + chh), radius=int(cw / 2), fill=color)
    # arc
    r = 0.3 * unit
    d.arc((cx - r, cy - 0.42 * unit, cx + r, cy + 0.18 * unit), 0, 180, fill=color, width=int(0.075 * unit))
    d.line((cx, cy + 0.18 * unit, cx, cy + 0.36 * unit), fill=color, width=int(0.075 * unit))
    d.line((cx - 0.22 * unit, cy + 0.36 * unit, cx + 0.22 * unit, cy + 0.36 * unit), fill=color, width=int(0.075 * unit))


def viber_voice(size=64, light=False):
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = D * 0.5
    r = D * 0.34
    if light:
        d.ellipse((c - r, c - r, c + r, c + r), fill=(252, 252, 255, 255), outline=(226, 220, 255, 255), width=int(D * 0.025))
        _mic(d, c, c, D * 0.62, VIBER)
    else:
        d.ellipse((c - r, c - r, c + r, c + r), fill=VIBER)
        _mic(d, c, c, D * 0.62, (255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# ------------------------------------------------------------------------------------------------
def main():
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    items = []

    def add(src, im, label):
        name = pathlib.Path(src).stem
        p = OUT_PNG / f"hr_{name}.png"
        im.save(p)
        items.append({"src": src, "png": str(p), "out": f"hr_{name}.dgtex", "cat": "phone2", "label": label})

    # --- app icons ---
    add("real-apps/icons/real_apps_vi_whatsapp.dgtex", viber_icon(128), "Viber ikona")
    add("real-apps/icons/real_apps_vi_whatsapp_small.dgtex", viber_icon(64), "Viber ikona (mala)")
    add("real-apps/icons/real_apps_vi_uber.dgtex", bolt_icon(128), "Bolt ikona")
    add("real-apps/icons/real_apps_vi_uber_small.dgtex", bolt_icon(64), "Bolt ikona (mala)")
    add("real-apps/icons/real_apps_vi_zillow.dgtex", njuskalo_icon(128), "Njuškalo ikona")
    add("real-apps/icons/real_apps_vi_zillow_small.dgtex", njuskalo_icon(64), "Njuškalo ikona (mala)")

    # --- Cash App (ZABA) leftovers ---
    add("real-apps/inapp/real_apps_vi_cashapp_atm.dgtex", zaba_atm(128), "ZABA bankomat ikona")
    add("real-apps/inapp/real_apps_vi_cashapp_done.dgtex", zaba_done(64), "ZABA potvrda (kvačica)")
    add("real-apps/inapp/real_apps_vi_cashapp_glow.dgtex", zaba_glow(512, 1024), "ZABA plavi sjaj (pozadina)")
    add("real-apps/inapp/real_apps_vi_cashapp_locked.dgtex", zaba_locked(64), "ZABA zaključano (lokot)")

    # --- Coinbase (HNB) leftovers ---
    add("real-apps/inapp/real_apps_vi_coinbase_blocked.dgtex", hnb_blocked(512, 1024), "HNB blokirano (crvena ploha)")
    add("real-apps/inapp/real_apps_vi_coinbase_founder.dgtex", hnb_founder(64), "HNB osnivačka značka (dijamant)")
    add("real-apps/inapp/real_apps_vi_coinbase_gradient.dgtex", hnb_gradient(256, 512), "HNB tamni gradijent")
    add("real-apps/inapp/real_apps_vi_coinbase_splash.dgtex", hnb_splash(512, 1024), "HNB splash")

    # --- WhatsApp (Viber) leftovers ---
    add("real-apps/inapp/real_apps_vi_whatsapp_mark.dgtex", viber_mark(32), "Viber znak (bijeli)")
    add("real-apps/inapp/real_apps_vi_whatsapp_send.dgtex", viber_send(64), "Viber pošalji (papirnati avion)")
    add("real-apps/inapp/real_apps_vi_whatsapp_voice.dgtex", viber_voice(64), "Viber glasovna poruka (mikrofon)")
    add("real-apps/inapp/real_apps_vi_whatsapp_voice_light.dgtex", viber_voice(64, light=True), "Viber glasovna poruka svijetla")

    # --- Zillow (Njuškalo) leftovers ---
    add("real-apps/inapp/real_apps_vi_zillow_mark.dgtex", njuskalo_mark(64), "Njuškalo znak (kuća)")
    add("real-apps/inapp/real_apps_vi_zillow_splash.dgtex", njuskalo_splash(512), "Njuškalo splash")

    # --- Uber (Bolt) leftovers ---
    add("real-apps/inapp/real_apps_vi_uber_splash.dgtex", bolt_splash(512), "Bolt splash")

    (HERE / "manifest_phone2.json").write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"generated {len(items)} phone2 PNGs")


if __name__ == "__main__":
    main()
