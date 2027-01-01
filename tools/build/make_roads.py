#!/usr/bin/env python3
"""Build Croatian road / highway / town sign .dgtex replacements for RFO slots.

Stage 1: compose PNGs into build/pngs_roads/<out>.png (exact RFO dims, RGB or RGBA)
Stage 2: encode .dgtex into mod/mods/textures/real-croatia/roads/<out>.dgtex (Replace, same key/pool)

Run:  python build/make_roads.py [--only name ...] [--png-only] [--force]
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import random
import sys
import time
import traceback

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
BUILD = ROOT / "build"
TOOLS = ROOT / "tools" / "vise_stream"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(BUILD))
sys.path.insert(0, str(ROOT / "tools"))

import dgtex  # noqa: E402
import ttpf  # noqa: E402
import roads_lib as L  # noqa: E402
import roads_preview as RP  # noqa: E402
from roads_lib import (hexrgb, text_layer, fit_text, fit_text_h, paste_center, paste_at, arc_text,  # noqa: E402
                       load_photo, load_symbol, gradient_h, gradient_horizontal, fill_gradient_text,
                       add_noise_layer, add_scratches, add_specks, concrete, downsample, crop_circle,
                       rounded_mask, with_rounded_alpha, checker_shield, make_palm, wear_text, CRO_RED,
                       CRO_BLUE, CRO_GOLD)

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
PNG_DIR = BUILD / "pngs_roads"
OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "roads"
RESULT = BUILD / "roads_result.json"
GFONT = "georgia_b"


# =====================================================================================  helpers

def star_points(cx, cy, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_star(canvas, cx, cy, r_out, fill, r_in=None):
    r_in = r_in or r_out * 0.42
    ImageDraw.Draw(canvas).polygon(star_points(cx, cy, r_out, r_in), fill=fill)


def paste_masked(canvas: Image.Image, layer: Image.Image, mask: Image.Image):
    """Composite layer (RGBA, same size as canvas) through an L mask (same size)."""
    lay = layer.convert("RGBA").copy()
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
    canvas.alpha_composite(lay)


def text_on_canvas(size, text, font_name, font_size, pos, fill, stroke_width=0, stroke_fill=None,
                   anchor="mm", tracking=0.0, vary=None, shear=0.0, alpha=None):
    """Draw text centered/anchor on an RGBA canvas of `size` (returns new RGBA)."""
    layer = text_layer(text, font_name, font_size, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill,
                       tracking=tracking, vary=vary, shear=shear)
    if alpha is not None:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    return layer


# =====================================================================================  highways

def c_turnpike_atlas(W, H):
    """512x512 opaque white-on-black glyph/shape atlas. Glyph cells stay byte-identical so the
    game's UV lookup keeps working; only the Florida silhouette cell is replaced by Croatia."""
    src = RP.decode_dgtex_any(RP.find_rfo("highways/fl_turnpike_shield_atlas.dgtex")).convert("RGB")
    assert src.size == (W, H) == (512, 512)
    S = 4
    # 1) Florida silhouette cell -> black
    cell = (362, 360, 512, 512)
    src.paste((0, 0, 0), cell)
    # 2) draw Croatia silhouette (white, soft edge) into same cell, supersampled
    cw, ch = cell[2] - cell[0], cell[3] - cell[1]
    mask = Image.new("L", (cw * S, ch * S), 0)
    # polygon in normalised coords of the country bounding box (x right, y down)
    poly = [
        (0.02, 0.47), (0.00, 0.60), (0.08, 0.74), (0.17, 0.63), (0.21, 0.50), (0.26, 0.43),
        (0.33, 0.33), (0.42, 0.24), (0.50, 0.17), (0.55, 0.11), (0.60, 0.17), (0.63, 0.22),
        (0.72, 0.22), (0.86, 0.20), (0.985, 0.25), (0.95, 0.33), (0.80, 0.36), (0.68, 0.36),
        (0.60, 0.43), (0.52, 0.47), (0.46, 0.47), (0.40, 0.45), (0.36, 0.52), (0.42, 0.60),
        (0.50, 0.70), (0.58, 0.78), (0.65, 0.84), (0.72, 0.90), (0.75, 0.925), (0.83, 0.985),
        (0.86, 0.93), (0.78, 0.80), (0.70, 0.70), (0.62, 0.62), (0.56, 0.56), (0.50, 0.54),
        (0.44, 0.50),
    ]
    mx, my = 0.09, 0.06  # margins inside the cell
    pts = [((mx + x * (1 - 2 * mx)) * cw * S, (my + y * (1 - 2 * my)) * ch * S) for x, y in poly]
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    # soften like the RFO atlas (its glyphs have a soft blurred edge)
    blur = mask.filter(ImageFilter.GaussianBlur(2.6))
    glow = mask.filter(ImageFilter.GaussianBlur(7.0)).point(lambda v: int(v * 0.55))
    mask_f = ImageChops.lighter(blur, glow)
    white = Image.new("RGB", (cw * S, ch * S), (0, 0, 0))
    wm = Image.new("L", (cw * S, ch * S), 255)
    white = Image.composite(Image.new("RGB", white.size, (255, 255, 255)), white, mask_f)
    white = white.resize((cw, ch), Image.LANCZOS)
    src.paste(white, (cell[0], cell[1]))
    return src


def _arc_rgb(canvas: Image.Image, cx, cy, r, a0, a1, color, width, steps=80):
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ImageDraw.Draw(canvas).line(pts, fill=color, width=int(width), joint="curve")


def c_sunpass_logo(W, H):
    """256x256 opaque white-on-black toll logo. SunPass -> AUTOCESTA (HAC) electronic tolling."""
    S = 4
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    d = ImageDraw.Draw(canvas)
    WH = (255, 255, 255, 255)

    def X(v):
        return v * S

    # --- sweeping toll-road arc behind the wordmark (like SunPass's loop) ---
    arc_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc_layer)
    n = 120

    def arc_y(t):
        return X(108) - X(86) * math.sin(math.pi * t) ** 0.85

    pts = [(X(4) + (i / n) * X(244), arc_y(i / n)) for i in range(n + 1)]
    ad.line(pts, fill=WH, width=int(X(5.2)), joint="curve")
    # dashed centre line inside the ribbon (road markings)
    for i in range(0, n, 3):
        t = (i + 0.5) / n
        x = X(4) + t * X(244)
        y = arc_y(t)
        ad.ellipse([x - X(1.4), y - X(1.4), x + X(1.4), y + X(1.4)], fill=(0, 0, 0, 255))
    canvas.alpha_composite(arc_layer)

    # --- arched wordmark "AUTOCESTA" (letters follow the arc and nearly touch) ---
    word = "AUTOCESTA"
    word_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    probe = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    font = L.get_font("bahn", int(X(44)), "Bold Condensed")
    advs = [probe.textlength(ch, font=font) for ch in word]
    target_w = X(242)
    advs = [a * target_w / sum(advs) for a in advs]
    x = X(7)
    for ch, a in zip(word, advs):
        cx = x + a / 2
        t = (cx - X(6)) / target_w
        lift = X(15) * math.sin(math.pi * t)
        tilt = (0.5 - t) * 9.0  # deg, positive = counter-clockwise
        tile = text_layer(ch, "bahn", int(X(46)), fill=WH, stroke_width=int(X(2.6)), stroke_fill=(0, 0, 0, 255),
                          vary="Bold Condensed", pad=6)
        nw = int(a + X(6.5))
        tile = tile.resize((max(1, nw), int(tile.height * nw / tile.width)), Image.LANCZOS)
        tile = tile.rotate(tilt, resample=Image.BICUBIC, expand=True)
        paste_center(word_layer, tile, cx, X(58) - lift)
        x += a
    canvas.alpha_composite(word_layer)

    # --- subtitle ---
    sub, _ = fit_text("ELEKTRONIČNA NAPLATA CESTARINE", "arial_b", X(212), X(13), tracking=0.04, fill=(236, 236, 236, 255))
    paste_center(canvas, sub, X(128), X(104))

    # --- bottom-left pictograms: car, toll gantry, tag ---
    ic = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    idr = ImageDraw.Draw(ic)
    # car front (x 14..78, y 205..248)
    x0, x1, yb, yt = X(16), X(78), X(247), X(212)
    idr.rounded_rectangle([x0 + X(4), yt, x1 - X(4), yb], radius=X(9), fill=WH)
    idr.polygon([(x0 + X(8), yt + X(2)), (x0 + X(14), X(197)), (x1 - X(14), X(197)), (x1 - X(8), yt + X(2))], fill=WH)
    idr.rounded_rectangle([x0, yb - X(12), x1, yb], radius=X(5), fill=WH)
    # windscreen + lights cut out
    idr.polygon([(x0 + X(15), X(203)), (x0 + X(14), yt + X(2)), (x1 - X(14), yt + X(2)), (x1 - X(15), X(203))], fill=(0, 0, 0, 255))
    idr.ellipse([x0 + X(5), yb - X(11), x0 + X(15), yb - X(3)], fill=(0, 0, 0, 255))
    idr.ellipse([x1 - X(15), yb - X(11), x1 - X(5), yb - X(3)], fill=(0, 0, 0, 255))
    # gantry (x 88..112, y 198..247)
    gx = X(100)
    idr.rectangle([X(86), X(196), X(114), X(203)], fill=WH)
    idr.rectangle([X(87), X(200), X(92), X(247)], fill=WH)
    idr.rectangle([X(108), X(200), X(113), X(247)], fill=WH)
    for k in range(3):
        idr.ellipse([X(92 + k * 7), X(203), X(96 + k * 7), X(207)], fill=(0, 0, 0, 255))
    # transponder tag (x 126..160, y 198..247)
    idr.rounded_rectangle([X(126), X(197), X(160), X(247)], radius=X(5), outline=WH, width=int(X(4)))
    idr.rounded_rectangle([X(133), X(206), X(153), X(230)], radius=X(3), fill=WH)
    idr.rectangle([X(140), X(232), X(146), X(240)], fill=WH)
    for rr in (X(14), X(21)):
        idr.arc([X(143) - rr, X(218) - rr, X(143) + rr, X(218) + rr], 200, 340, fill=WH, width=int(X(3)))
    canvas.alpha_composite(ic)

    # soft glow like the printed RFO artwork
    canvas = L.soft_glow_layer(canvas, blur=X(1.1), boost=1.05)
    # keep pure black background (glow adds alpha everywhere)
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    bg.alpha_composite(canvas)
    out = bg.convert("RGB").resize((W, H), Image.LANCZOS)
    return out


def c_road_digits(W, H):
    """1024x2048 RGBA road-paint digit atlas: four tall cells [5][8][9][0], worn white paint."""
    S = 2
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = np.random.default_rng(95)
    cells = [(12, 243), (256, 487), (510, 743), (764, 1008)]
    digits = "5890"
    y0, y1 = 30, 2014
    for (cx0, cx1), ch in zip(cells, digits):
        gw, gh = (cx1 - cx0) * S, (y1 - y0) * S
        # start from Impact stretched tall like road paint stencils
        layer = text_layer(ch, "impact", 400, fill=(255, 255, 255, 255), pad=20)
        layer = layer.resize((int(gw * 0.97), int(gh * 0.985)), Image.LANCZOS)
        m = Image.new("L", (gw, gh), 0)
        m.paste(layer.getchannel("A"), ((gw - layer.width) // 2, (gh - layer.height) // 2))
        a = np.asarray(m).astype(np.float32) / 255.0
        # paint wear: vertical brush striations + blotchy worn patches + chipped edges
        col_noise = rng.normal(0, 1, (1, gw // 3 * 1 + 1)).astype(np.float32)
        col_noise = np.asarray(Image.fromarray(((col_noise - col_noise.min()) / (col_noise.max() - col_noise.min() + 1e-6) * 255).astype(np.uint8)).resize((gw, 1), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
        streak = col_noise[0][None, :]
        low = rng.normal(0, 1, (gh // 60 + 2, gw // 60 + 2)).astype(np.float32)
        low = np.asarray(Image.fromarray(((low - low.min()) / (low.max() - low.min() + 1e-6) * 255).astype(np.uint8)).resize((gw, gh), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
        fine = rng.normal(0, 1, (gh // 4 + 2, gw // 4 + 2)).astype(np.float32)
        fine = np.asarray(Image.fromarray(((fine - fine.min()) / (fine.max() - fine.min() + 1e-6) * 255).astype(np.uint8)).resize((gw, gh), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
        # brightness of paint
        bright = 0.855 + streak * 0.10 + low * 0.14 + fine * 0.07
        bright = np.clip(bright, 0.62, 1.0)
        # worn-out holes / thin wear (alpha erosion), stronger near edges
        blur = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255.0
        edge = np.clip(1.0 - blur * 1.6, 0, 1)  # 1 near edges
        hole_noise = low * 0.9 + fine * 0.6 + streak * 0.55
        holes = np.clip((hole_noise - (0.26 - edge * 0.30)) * 6.0, 0.0, 1.0)
        alpha = a * (1.0 - holes * 0.92)
        # a few large chips
        chip = (low > 0.36).astype(np.float32) * edge * 0.85
        alpha = alpha * (1.0 - chip)
        alpha = np.clip(alpha, 0, 1)
        rgb = np.clip(bright * 255.0, 0, 255)
        arr = np.zeros((gh, gw, 4), dtype=np.uint8)
        arr[..., 0] = arr[..., 1] = arr[..., 2] = rgb.astype(np.uint8)
        arr[..., 3] = (alpha * 255).astype(np.uint8)
        cell_img = Image.fromarray(arr, "RGBA")
        canvas.alpha_composite(cell_img, (cx0 * S, y0 * S))
    return downsample(canvas, (W, H))


# =====================================================================================  towns

def _clewiston_seal(canvas, S, cx, cy, r):
    """Round municipal seal at (cx,cy) radius r (1x units)."""
    def X(v):
        return v * S
    ccx, ccy, R = X(cx), X(cy), X(r)
    d = ImageDraw.Draw(canvas)
    d.ellipse([ccx - R, ccy - R, ccx + R, ccy + R], fill=hexrgb("e8c74a") + (255,))
    d.ellipse([ccx - R * 0.98, ccy - R * 0.98, ccx + R * 0.98, ccy + R * 0.98], outline=hexrgb("7a5a14") + (255,), width=int(X(1.4)))
    r_in = R * 0.78
    d.ellipse([ccx - r_in, ccy - r_in, ccx + r_in, ccy + r_in], fill=(245, 240, 220, 255), outline=hexrgb("1d3f7a") + (255,), width=int(X(2.0)))
    # ring texts
    arc_text(canvas, "GRAD VINKOVCI", "arial_b", int(X(10.5)), ccx, ccy, R * 0.865, fill=hexrgb("1d2f66") + (255,), top=True, track_deg=0.8)
    arc_text(canvas, "NAJSLAĐI GRAD HRVATSKE", "arial_b", int(X(7.2)), ccx, ccy, R * 0.88, fill=hexrgb("1d2f66") + (255,), top=False, track_deg=0.35)
    # side dots
    for ang in (90, 270):
        a = math.radians(ang)
        px, py = ccx + R * 0.875 * math.sin(a), ccy - R * 0.875 * math.cos(a)
        rr = X(2.2)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=hexrgb("1d2f66") + (255,))
    # checkerboard shield in the middle
    sh = checker_shield((int(X(34)), int(X(39))))
    paste_center(canvas, sh, ccx, ccy - X(2))
    # small gold ribbon under the shield
    rw, rh = X(44), X(9)
    d.rounded_rectangle([ccx - rw / 2, ccy + X(17), ccx + rw / 2, ccy + X(17) + rh], radius=X(2), fill=hexrgb("c8102e") + (255,))
    txt = text_layer("VINKOVCI", "arial_b", int(X(7.5)), fill=(255, 255, 255, 255), pad=2)
    paste_center(canvas, txt, ccx, ccy + X(17) + rh / 2)


def c_clewiston(W, H):
    """clewiston_welcome_sign (1024x512 opaque) -> DOBRO DOŠLI U VINKOVCE (blue arched board, concrete wall)."""
    S = 3
    w, h = W * S, H * S
    canvas = concrete((w, h), seed=101)

    def X(v):
        return v * S

    # --- blue board silhouette (arched top) ---
    def top_y(x):  # 1x units
        dx = x - 512.0
        drop = 62 * math.exp(-(dx / 170.0) ** 2) + 66 * math.exp(-(abs(dx) / 300.0) ** 1.5)
        return 167.0 - drop

    xs = [5 + i * 4 for i in range(0, (1019 - 5) // 4 + 1)]
    top_pts = [(X(x), X(top_y(x))) for x in xs]
    board_poly = top_pts + [(X(1019), X(467)), (X(5), X(467))]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(board_poly, fill=255)
    board = gradient_h(w, h, hexrgb("3c3970"), hexrgb("302f5c")).convert("RGBA")
    board = add_noise_layer(board, 102, amp=0.07, blur=18)
    board = add_scratches(board, 103, n=70, length=(X(18), X(150)), alpha=(14, 52), color=(210, 208, 220), width=(1, 2))
    board = add_scratches(board, 104, n=40, length=(X(10), X(90)), alpha=(20, 60), color=(20, 20, 40), width=(1, 3))
    board = add_specks(board, 105, n=260, color=(190, 185, 160), alpha=(12, 45), r=(0.5, 2.2))
    board = add_specks(board, 106, n=200, color=(20, 20, 35), alpha=(15, 50), r=(0.5, 2.6))
    paste_masked(canvas, board, mask)

    d = ImageDraw.Draw(canvas)
    # outer light rim line along the arch and inside border
    rim_col = (214, 208, 184, 255)
    d.line([(X(x), X(top_y(x) - 1.5)) for x in xs], fill=rim_col, width=int(X(5)))
    # inner cream border line
    inset = 14
    border_pts = [(X(x), X(top_y(x) + inset)) for x in xs if 5 + inset <= x <= 1019 - inset]
    d.line(border_pts, fill=rim_col, width=int(X(4)))
    d.line([(X(5 + inset), X(top_y(5 + inset) + inset)), (X(5 + inset), X(467 - inset)), (X(1019 - inset), X(467 - inset)), (X(1019 - inset), X(top_y(1019 - inset) + inset))],
           fill=rim_col, width=int(X(4)), joint="curve")
    # subtle outer dark edge under the rim
    d.line([(X(x), X(top_y(x) + 2.5)) for x in xs], fill=(22, 22, 44, 150), width=int(X(2)))

    # --- cream oval + seal ---
    oval_box = [X(366), X(80), X(662), X(208)]
    d.ellipse(oval_box, fill=hexrgb("e7dfbd") + (255,))
    d.ellipse(oval_box, outline=hexrgb("b7a67c") + (255,), width=int(X(3)))
    d.ellipse([X(372), X(85), X(656), X(203)], outline=(250, 246, 228, 180), width=int(X(2)))
    _clewiston_seal(canvas, S, 514, 144, 62)

    # --- main line: script "Dobro došli" + "U" + "VINKOVCE" ---
    RED = hexrgb("c22a17") + (255,)
    CREAM = hexrgb("e9e0c4") + (255,)
    script, _ = fit_text_h("Dobro došli", "script_b", X(126), X(365), squeeze=True, fill=RED, stroke_width=int(X(5.5)), stroke_fill=CREAM)
    paste_center(canvas, script, X(206), X(278))
    u, _ = fit_text_h("U", GFONT, X(62), X(60), squeeze=True, fill=RED, stroke_width=int(X(5)), stroke_fill=CREAM)
    paste_center(canvas, u, X(508), X(287))
    town, _ = fit_text_h("VINKOVCE", GFONT, X(112), X(432), squeeze=True, fill=RED, stroke_width=int(X(5.5)), stroke_fill=CREAM)
    paste_center(canvas, town, X(766), X(287))
    # inner highlight line on letters (thin cream inner edge feel) skipped; add slight worn darkening on text area
    # --- tagline ---
    tag, _ = fit_text_h("Najslađi grad Hrvatske", "georgia_bi", X(54), X(760), squeeze=True, fill=hexrgb("e4d9b8") + (255,))
    paste_center(canvas, tag, X(512), X(412))

    # overall wear on the whole sign (scuffs on lettering too)
    canvas = add_specks(canvas, 120, n=160, color=(60, 50, 40), alpha=(12, 40), r=(0.5, 2.0), area=(X(10), X(170), X(1014), X(460)))
    return downsample(canvas, (W, H), opaque=True)


def _town_plaque(canvas, S, cx, top, photo_rel, header, year, line1, line2, w=303, h=366, photo_focus=(0.5, 0.5)):
    """Croatian town plaque in the RFO Homestead layout: arched plaque, green header band,
    photo, gold year ribbon, dark panel with 'GRAD / KARLOVAC'."""
    def X(v):
        return v * S
    x0, x1 = X(cx - w / 2), X(cx + w / 2)
    y0, y1 = X(top), X(top + h)
    Wc, Hc = canvas.size

    def arch_shape(xa, xb, ya, yb, r=None):
        """Arch: semicircle on top (radius = half width) + rectangle body to yb."""
        m = Image.new("L", (Wc, Hc), 0)
        r = r if r is not None else (xb - xa) / 2
        dr = ImageDraw.Draw(m)
        dr.ellipse([xa, ya, xb, ya + 2 * r], fill=255)
        dr.rectangle([xa, ya + r, xb, yb], fill=255)
        return m

    # shadow under plaque
    sh = arch_shape(x0 - X(6), x1 + X(6), y0 + X(4), y1 + X(8))
    sh = sh.filter(ImageFilter.GaussianBlur(X(5))).point(lambda v: int(v * 0.45))
    shadow_layer = Image.new("RGBA", (Wc, Hc), (20, 30, 10, 255))
    paste_masked(canvas, shadow_layer, sh)

    # outer cream frame
    frame_m = arch_shape(x0, x1, y0, y1)
    frame = Image.new("RGBA", (Wc, Hc), hexrgb("efe9d6") + (255,))
    paste_masked(canvas, frame, frame_m)
    # gold trim line
    d = ImageDraw.Draw(canvas)
    trim = arch_shape(x0 + X(5), x1 - X(5), y0 + X(5), y1 - X(5))
    # draw trim as difference between two masks -> outline
    trim_in = arch_shape(x0 + X(8.5), x1 - X(8.5), y0 + X(8.5), y1 - X(8.5))
    trim_band = ImageChops.subtract(trim, trim_in)
    paste_masked(canvas, Image.new("RGBA", (Wc, Hc), hexrgb("c79b45") + (255,)), trim_band)
    # inner white
    inner_m = arch_shape(x0 + X(17), x1 - X(17), y0 + X(17), y1 - X(17))
    paste_masked(canvas, Image.new("RGBA", (Wc, Hc), (246, 244, 236, 255)), inner_m)

    # content arch (inset 25)
    c_xa, c_xb = x0 + X(25), x1 - X(25)
    c_ya, c_yb = y0 + X(25), y1 - X(27)
    content_m = arch_shape(c_xa, c_xb, c_ya, c_yb)
    # ---- photo: arch mask sitting below header band ----
    photo_xa, photo_xb = c_xa + X(8), c_xb - X(8)
    r_ph = (photo_xb - photo_xa) / 2
    ph_top = c_ya + X(20)
    ph_bot = y0 + X(262)
    photo_m = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(photo_m).ellipse([photo_xa, ph_top, photo_xb, ph_top + 2 * r_ph], fill=255)
    ImageDraw.Draw(photo_m).rectangle([photo_xa, ph_top + r_ph, photo_xb, ph_bot], fill=255)
    ph_w, ph_h = int(photo_xb - photo_xa), int(ph_bot - ph_top)
    ph_im = load_photo(photo_rel, (ph_w, ph_h), focus=photo_focus).convert("RGBA")
    ph_layer = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    ph_layer.paste(ph_im, (int(photo_xa), int(ph_top)))
    paste_masked(canvas, ph_layer, photo_m)
    # header band = content arch upper rim above the photo arch
    photo_arch_full = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(photo_arch_full).ellipse([photo_xa, ph_top, photo_xb, ph_top + 2 * r_ph], fill=255)
    band_m = ImageChops.subtract(content_m, photo_arch_full)
    band_m = ImageChops.multiply(band_m, inner_m)
    paste_masked(canvas, Image.new("RGBA", (Wc, Hc), hexrgb("1c7a3c") + (255,)), band_m)
    # curved header text
    arc_text(canvas, header, GFONT, int(X(21)), (c_xa + c_xb) / 2, ph_top + r_ph, r_ph + X(2), fill=(246, 246, 240, 255), top=True, track_deg=1.6)
    # thin gold outline around photo
    d = ImageDraw.Draw(canvas)
    d.arc([photo_xa, ph_top, photo_xb, ph_top + 2 * r_ph], 180, 360, fill=hexrgb("c79b45") + (255,), width=int(X(3)))
    d.line([(photo_xa, ph_top + r_ph), (photo_xa, ph_bot)], fill=hexrgb("c79b45") + (255,), width=int(X(3)))
    d.line([(photo_xb, ph_top + r_ph), (photo_xb, ph_bot)], fill=hexrgb("c79b45") + (255,), width=int(X(3)))

    # ---- bottom dark panel ----
    pan_xa, pan_xb = photo_xa, photo_xb
    pan_ya, pan_yb = y0 + X(246), c_yb - X(2)
    pan = gradient_h(int(pan_xb - pan_xa), int(pan_yb - pan_ya), hexrgb("1f5a34"), hexrgb("184a2b")).convert("RGBA")
    pan_layer = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    pan_layer.paste(pan, (int(pan_xa), int(pan_ya)))
    pan_m = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(pan_m).rectangle([pan_xa, pan_ya, pan_xb, pan_yb], fill=255)
    paste_masked(canvas, pan_layer, pan_m)
    d = ImageDraw.Draw(canvas)
    d.rectangle([pan_xa, pan_ya, pan_xb, pan_yb], outline=hexrgb("c79b45") + (255,), width=int(X(2.5)))

    # ---- gold year ribbon overlapping photo/panel boundary ----
    ry0, ry1 = y0 + X(232), y0 + X(262)
    ribbon = gradient_h(int(X(196)), int(ry1 - ry0), hexrgb("e6bd6a"), hexrgb("c7953e")).convert("RGBA")
    rx0 = X(cx) - X(98)
    rl = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    rl.paste(ribbon, (int(rx0), int(ry0)))
    rmask = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(rmask).rectangle([rx0, ry0, rx0 + X(196), ry1], fill=255)
    paste_masked(canvas, rl, rmask)
    d = ImageDraw.Draw(canvas)
    # ribbon end tabs
    for sx, sw in ((rx0 - X(20), X(20)), (rx0 + X(196), X(20))):
        tab = arch_shape(sx, sx + sw, ry0, ry1, r=0)
        # plain rect tabs slightly narrower
        tm = Image.new("L", (Wc, Hc), 0)
        ImageDraw.Draw(tm).rectangle([sx, ry0 + X(4), sx + sw, ry1 - X(4)], fill=255)
        paste_masked(canvas, Image.new("RGBA", (Wc, Hc), hexrgb("b8862f") + (255,)), tm)
        d.rectangle([sx, ry0 + X(4), sx + sw, ry1 - X(4)], outline=hexrgb("8a6420") + (255,), width=int(X(1.5)))
    yr, _ = fit_text_h(year, GFONT, X(20), X(84), squeeze=True, fill=(46, 34, 16, 255))
    paste_center(canvas, yr, X(cx), (ry0 + ry1) / 2)
    for rx in (rx0 + X(14), rx0 + X(182)):
        d.ellipse([rx - X(3.2), (ry0 + ry1) / 2 - X(3.2), rx + X(3.2), (ry0 + ry1) / 2 + X(3.2)], fill=hexrgb("f3e2a8") + (255,), outline=hexrgb("8a6420") + (255,), width=int(X(1.2)))

    # ---- panel text ----
    l1, _ = fit_text_h(line1, "arial_b", X(21), X(150), squeeze=True, fill=(245, 245, 238, 255))
    paste_center(canvas, l1, X(cx), y0 + X(282))
    l2, _ = fit_text_h(line2, "arial_b", X(31), X(226), squeeze=True, fill=(250, 250, 245, 255))
    paste_center(canvas, l2, X(cx), y0 + X(312))
    # subtle weathering on plaque area
    return


def c_homestead_welcome_sign(W, H):
    """homestead_welcome_sign (1024x1024 opaque) -> Karlovac: yellow wall, green arch + field + planks, plaque."""
    S = 2
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S

    # --- yellow wall ---
    wall = gradient_h(w, h, hexrgb("f0dc36"), hexrgb("e6d12b")).convert("RGBA")
    wall = add_noise_layer(wall, 201, amp=0.035, blur=10)
    wall = add_scratches(wall, 202, n=46, length=(X(15), X(110)), alpha=(14, 46), color=(140, 120, 20), width=(1, 2))
    wall = add_specks(wall, 203, n=240, color=(120, 105, 25), alpha=(10, 38), r=(0.5, 2.0))
    canvas.alpha_composite(wall)

    # --- green arch + field ---
    arch = Image.new("L", (w, h), 0)
    ad = ImageDraw.Draw(arch)
    ad.ellipse([X(512 - 292), X(30), X(512 + 292), X(30 + 584)], fill=255)
    ad.rectangle([X(24), X(366), X(1000), X(832)], fill=255)
    green = gradient_h(w, h, hexrgb("356d34"), hexrgb("406b30")).convert("RGBA")
    green = add_noise_layer(green, 210, amp=0.10, blur=16)
    # big worn pale patches
    rng = random.Random(211)
    wear = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wear)
    for _ in range(46):
        px, py = rng.uniform(0, w), rng.uniform(X(40), X(830))
        pw, ph = rng.uniform(X(20), X(150)), rng.uniform(X(4), X(26))
        wd.rounded_rectangle([px, py, px + pw, py + ph], radius=X(8), fill=(132, 134, 112, rng.randint(12, 30)))
    wear = wear.filter(ImageFilter.GaussianBlur(X(2.5)))
    green.alpha_composite(wear)
    green = add_scratches(green, 212, n=80, length=(X(20), X(160)), alpha=(16, 50), color=(150, 150, 125), width=(1, 3))
    green = add_scratches(green, 213, n=45, length=(X(20), X(120)), alpha=(16, 46), color=(24, 44, 20), width=(1, 3))
    green = add_specks(green, 214, n=360, color=(160, 160, 140), alpha=(10, 36), r=(0.5, 2.4))
    green = add_specks(green, 215, n=260, color=(20, 40, 18), alpha=(12, 40), r=(0.5, 2.6))
    paste_masked(canvas, green, arch)

    # worn yellow edges on top of arch/field boundary (paint chipped along border)
    edge_wear = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge_wear)
    rng = random.Random(216)
    # along the arch rim
    for i in range(70):
        t = rng.uniform(0.03, 0.97)
        ang = math.pi * (1 - t)  # top half from left to right
        px = X(512) + X(292) * math.cos(ang) + rng.uniform(-X(5), X(5))
        py = X(322) - X(292) * math.sin(ang) + rng.uniform(-X(4), X(4))
        rr = rng.uniform(X(1.5), X(5.5))
        ed.ellipse([px - rr, py - rr * 1.4, px + rr, py + rr * 1.4], fill=(232, 214, 48, rng.randint(120, 220)))
    # along field rectangle border
    for i in range(90):
        side = rng.choice(["t", "l", "r", "b"])
        if side == "t":
            px, py = rng.uniform(X(26), X(998)), X(366) + rng.uniform(-X(4), X(4))
        elif side == "b":
            px, py = rng.uniform(X(26), X(998)), X(832) + rng.uniform(-X(4), X(4))
        elif side == "l":
            px, py = X(24) + rng.uniform(-X(4), X(4)), rng.uniform(X(370), X(828))
        else:
            px, py = X(1000) + rng.uniform(-X(4), X(4)), rng.uniform(X(370), X(828))
        rr = rng.uniform(X(1.5), X(5.5))
        col = (232, 214, 48, rng.randint(110, 210))
        ed.ellipse([px - rr, py - rr * 1.3, px + rr, py + rr * 1.3], fill=col)
    edge_wear = edge_wear.filter(ImageFilter.GaussianBlur(X(0.8)))
    canvas.alpha_composite(edge_wear)

    # --- yellow frame band + green wooden planks ---
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, X(832), X(1024), X(862)], fill=hexrgb("efdc3c") + (255,))
    planks = gradient_h(w, h, hexrgb("316012"), hexrgb("2f5a10")).convert("RGBA")
    # plank panels (painted lighter green rectangles)
    pd = ImageDraw.Draw(planks)
    panel_col = (84, 108, 58, 255)
    panels = [(X(72), X(866), X(185), X(988)), (X(196), X(866), X(398), X(988)), (X(414), X(866), X(508), X(988)), (X(524), X(866), X(634), X(988)), (X(704), X(972), X(910), X(982))]
    for (px0, py0, px1, py1) in panels:
        pd.rounded_rectangle([px0, py0, px1, py1], radius=X(5), fill=panel_col)
    # slats on the left
    for k in range(6):
        sx = X(10 + k * 9)
        pd.rectangle([sx, X(866), sx + X(4), X(988)], fill=(74, 98, 50, 255))
    # horizontal plank seams
    for yy in (X(900), X(936)):
        pd.line([(0, yy), (w, yy)], fill=(30, 62, 12, 180), width=int(X(1.6)))
    # shadows below top edge of plank strip
    pd.rectangle([0, X(862), w, X(869)], fill=(26, 52, 10, 200))
    planks = add_noise_layer(planks, 221, amp=0.09, blur=8)
    planks = add_scratches(planks, 222, n=70, length=(X(12), X(80)), alpha=(14, 44), color=(140, 150, 110), width=(1, 2), area=(0, X(862), w, X(990)))
    planks = add_specks(planks, 223, n=420, color=(160, 165, 130), alpha=(12, 40), r=(0.5, 2.2), area=(0, X(862), w, X(990)))
    pm = Image.new("L", (w, h), 0)
    ImageDraw.Draw(pm).rectangle([0, X(862), w, X(990)], fill=255)
    paste_masked(canvas, planks, pm)

    # bottom yellow strip with heavy wear
    strip = gradient_h(w, int(X(34)), hexrgb("eedb3a"), hexrgb("e8d232")).convert("RGBA")
    strip = add_noise_layer(strip, 231, amp=0.05, blur=3)
    strip = add_scratches(strip, 232, n=30, length=(X(20), X(140)), alpha=(20, 60), color=(150, 135, 40), width=(1, 2))
    canvas.alpha_composite(strip, (0, X(990)))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, X(990), w, X(993)], fill=(180, 160, 40, 200))

    # --- plaque ---
    _town_plaque(canvas, S, 512, 96, "gradovi/karlovac_grad_1.jpg", "HRVATSKA", "1579", "GRAD", "KARLOVAC", photo_focus=(0.5, 0.62))
    # scratches on top of plaque for cohesion
    canvas = add_scratches(canvas, 240, n=14, length=(X(10), X(60)), alpha=(10, 34), color=(240, 240, 230), width=(1, 1), area=(X(360), X(96), X(665), X(462)))
    return downsample(canvas, (W, H), opaque=True)


def c_homestead_welcome_letters(W, H):
    """homestead_welcome_letters (1024x512 RGBA) -> KARLOVAC wall letters: 'NAPUŠTATE GRAD / DOBRO DOŠLI U / —— / KARLOVAC'."""
    S = 3
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S
    WHITE = (236, 236, 232, 255)

    def add_row(text, font, box, idx, squeeze=False, shear=0.0, stroke=0):
        x0, y0, x1, y1 = [X(v) for v in box]
        bw, bh = x1 - x0, y1 - y0
        if squeeze:
            layer, _ = fit_text_h(text, font, bh, bw, squeeze=True, fill=WHITE, stroke_width=int(X(stroke)), stroke_fill=WHITE, shear=shear)
        else:
            layer, _ = fit_text(text, font, bw, bh, fill=WHITE, stroke_width=int(X(stroke)), stroke_fill=WHITE, shear=shear)
        # drop shadow
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.putalpha(layer.getchannel("A").point(lambda v: int(v * 0.55)))
        sh_rgb = Image.new("RGBA", layer.size, (42, 44, 46, 0))
        sh_rgb.putalpha(sh.getchannel("A"))
        sh_rgb = sh_rgb.filter(ImageFilter.GaussianBlur(X(1.3)))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        paste_center(canvas, sh_rgb, cx + X(4.5), cy + X(6))
        worn = wear_text(layer, 300 + idx, cracks=10, mottle=0.07)
        paste_center(canvas, worn, cx, cy)

    add_row("NAPUŠTATE GRAD", "arial_bi", (28, 44, 996, 152), 0, squeeze=True, shear=0.16)
    add_row("DOBRO DOŠLI U", "arial_i", (62, 180, 962, 286), 1, squeeze=False, shear=0.16)
    # rule line
    line_y0, line_y1 = X(306), X(318)
    line = Image.new("RGBA", (int(X(1006)), int(line_y1 - line_y0)), (236, 236, 232, 255))
    line = add_noise_layer(line, 311, amp=0.06, blur=2)
    line = add_scratches(line, 312, n=14, length=(X(8), X(50)), alpha=(40, 120), color=(120, 120, 116), width=(1, 2))
    canvas.alpha_composite(line, (int(X(9)), int(line_y0)))
    add_row("KARLOVAC", "book_b", (36, 336, 990, 466), 2, squeeze=True)
    return downsample(canvas, (W, H))


def c_homestead_shopping_plaza(W, H):
    """homestead_shopping_plaza (512x128 RGBA) -> KARLOVAC / SHOPPING CENTAR (red display caps)."""
    S = 4
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S

    def row(text, box, font="impact"):
        x0, y0, x1, y1 = [X(v) for v in box]
        layer, _ = fit_text_h(text, font, y1 - y0, x1 - x0, squeeze=True, fill=(255, 255, 255, 255))
        grad = gradient_h(layer.width, layer.height, hexrgb("e8403c"), hexrgb("9c1220")).convert("RGBA")
        grad.putalpha(layer.getchannel("A"))
        # dark outline via stroke layer below
        stroke_l, _ = fit_text_h(text, font, y1 - y0, x1 - x0, squeeze=True, fill=hexrgb("6b0a12") + (255,),
                                 stroke_width=int(X(2.4)), stroke_fill=hexrgb("6b0a12") + (255,))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        # soft shadow
        sh = Image.new("RGBA", stroke_l.size, (40, 0, 4, 0))
        sh.putalpha(stroke_l.getchannel("A").point(lambda v: int(v * 0.5)))
        sh = sh.filter(ImageFilter.GaussianBlur(X(1.0)))
        paste_center(canvas, sh, cx + X(1.5), cy + X(2.2))
        paste_center(canvas, stroke_l, cx, cy)
        paste_center(canvas, grad, cx, cy)
        # top gloss highlight: thin lighter band inside letters
        hl = grad.copy()
        hl_arr = np.asarray(hl).astype(np.float32)
        yy = np.linspace(0, 1, hl.height)[:, None, None]
        hl_arr[..., :3] = np.clip(hl_arr[..., :3] + (0.20 * np.exp(-((yy - 0.22) / 0.12) ** 2)) * 255, 0, 255)
        hl_arr[..., :3] = np.clip(hl_arr[..., :3] + (0.12 * np.exp(-((yy - 0.93) / 0.07) ** 2)) * 255, 0, 255)
        paste_center(canvas, Image.fromarray(hl_arr.astype(np.uint8), "RGBA"), cx, cy)

    row("KARLOVAC", (8, 3, 504, 64))
    row("SHOPPING CENTAR", (8, 66, 504, 123))
    return downsample(canvas, (W, H))


def c_hollywood_beach(W, H):
    """hollywood_beach_welcome_sign (1024x1024 RGBA) -> OPATIJA painted mural: blue serif lettering,
    golden city seal, palm tree, yellow brush swashes, script welcome."""
    S = 2
    w, h = W * S, H * S

    def X(v):
        return v * S

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    BLUE = hexrgb("1b7cc0") + (255,)
    BLUE_D = hexrgb("166aa8") + (255,)
    YEL = hexrgb("e6b421") + (255,)

    # ---------- yellow brush swashes (top + bottom-left) ----------
    def swash(x0, y0, x1, y1, seed, thick_edge=0.5):
        rng = random.Random(seed)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        top = []
        bot = []
        n = 26
        for i in range(n + 1):
            t = i / n
            x = x0 + (x1 - x0) * t
            ragged_t = rng.uniform(-1, 1) * (y1 - y0) * 0.10
            ragged_b = rng.uniform(-1, 1) * (y1 - y0) * 0.10
            top.append((x, y0 + ragged_t * (0.4 + 0.6 * abs(t - 0.5))))
            bot.append((x, y1 + ragged_b * (0.4 + 0.6 * abs(t - 0.5))))
        poly = top + list(reversed(bot))
        ld.polygon(poly, fill=YEL)
        # brush streaks: darker/lighter thin horizontal lines inside
        for _ in range(26):
            t = rng.uniform(0.05, 0.95)
            yy = y0 + (y1 - y0) * t
            xa = x0 + rng.uniform(0, 0.3) * (x1 - x0)
            xb = x0 + rng.uniform(0.55, 1.0) * (x1 - x0)
            col = rng.choice([(196, 148, 20, 150), (246, 204, 60, 170), (170, 126, 16, 130)])
            ld.line([(xa, yy), (xb, yy)], fill=col, width=int(X(rng.uniform(1.2, 3.2))))
        return layer

    top_sw = swash(X(0), X(6), X(1004), X(34), 401)
    bot_sw = swash(X(8), X(948), X(790), X(1014), 402)
    canvas.alpha_composite(top_sw)
    canvas.alpha_composite(bot_sw)

    # ---------- big blue slab-serif name "OPA / TIJA" ----------
    def blue_word(text, box, seed, font="book_b", squeeze=True):
        x0, y0, x1, y1 = [X(v) for v in box]
        layer, _ = fit_text_h(text, font, y1 - y0, x1 - x0, squeeze=squeeze, fill=BLUE)
        layer = add_noise_layer(layer, seed, amp=0.06, blur=X(3))
        # painted brush texture: horizontal darker streaks inside letters
        arr = np.asarray(layer).astype(np.float32)
        rng = np.random.default_rng(seed)
        streak = rng.normal(0, 1, (layer.height, 1)).astype(np.float32)
        streak = np.repeat(streak, layer.width, axis=1)
        arr[..., :3] = np.clip(arr[..., :3] * (1.0 + streak[..., None] * 0.035), 0, 255)
        layer = Image.fromarray(arr.astype(np.uint8), "RGBA")
        paste_center(canvas, layer, (x0 + x1) / 2, (y0 + y1) / 2)

    blue_word("OPA", (26, 82, 545, 252), 411)
    blue_word("TIJA", (26, 276, 545, 446), 412)

    # script lines (blue brush script)
    def script_line(text, box, seed, font="script_b", squeeze=True):
        x0, y0, x1, y1 = [X(v) for v in box]
        layer, _ = fit_text_h(text, font, y1 - y0, x1 - x0, squeeze=squeeze, fill=BLUE)
        layer = add_noise_layer(layer, seed, amp=0.06, blur=X(2))
        paste_center(canvas, layer, (x0 + x1) / 2, (y0 + y1) / 2)

    script_line("dobro došli", (52, 462, 486, 552), 421)
    script_line("u našu", (112, 570, 420, 648), 422)
    script_line("Opatiju!", (70, 654, 600, 788), 423, squeeze=False)
    # exclamation + small accent dots like the original brush marks
    script_line("rado Vas", (48, 812, 356, 880), 424)
    script_line("vidimo!", (44, 872, 340, 934), 425)

    # ---------- city seal top-right ----------
    def opatija_seal(cx, cy, R):
        ccx, ccy, RR = X(cx), X(cy), X(R)
        # drop shadow ring (soft)
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([ccx - RR - X(3), ccy - RR - X(3), ccx + RR + X(3), ccy + RR + X(3)], fill=(60, 44, 10, 150))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(X(5))))
        d.ellipse([ccx - RR, ccy - RR, ccx + RR, ccy + RR], fill=hexrgb("f2b41f") + (255,), outline=hexrgb("a87a12") + (255,), width=int(X(3)))
        d.ellipse([ccx - RR * 0.955, ccy - RR * 0.955, ccx + RR * 0.955, ccy + RR * 0.955], outline=hexrgb("f8d055") + (255,), width=int(X(3)))
        r_ring_out = RR * 0.90
        r_ring_in = RR * 0.70
        # blue band
        d.ellipse([ccx - r_ring_out, ccy - r_ring_out, ccx + r_ring_out, ccy + r_ring_out], fill=hexrgb("1c56a8") + (255,))
        d.ellipse([ccx - r_ring_in, ccy - r_ring_in, ccx + r_ring_in, ccy + r_ring_in], fill=hexrgb("bfe3ef") + (255,))
        d.ellipse([ccx - r_ring_in, ccy - r_ring_in, ccx + r_ring_in, ccy + r_ring_in], outline=hexrgb("f2b41f") + (255,), width=int(X(4)))
        r_text = (r_ring_out + r_ring_in) / 2
        arc_text(canvas, "GRAD OPATIJA", "arial_b", int(X(24)), ccx, ccy, r_text, fill=hexrgb("f8c82a") + (255,), top=True, track_deg=1.3)
        arc_text(canvas, "HRVATSKA · 1844", "arial_b", int(X(18)), ccx, ccy, r_text, fill=hexrgb("f8c82a") + (255,), top=False, track_deg=1.0)
        for ang in (90, 270):
            a = math.radians(ang)
            px, py = ccx + r_text * math.sin(a), ccy - r_text * math.cos(a)
            draw_star(canvas, px, py, X(9), hexrgb("f8c82a") + (255,))
        # inner disc art: sun rays, sea, checkerboard shield, motto
        inner = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ind = ImageDraw.Draw(inner)
        # sun
        sun_c = (ccx, ccy - r_ring_in * 0.10)
        for k in range(24):
            a0 = math.radians(k * 15 - 3.2)
            a1 = math.radians(k * 15 + 3.2)
            Rr = r_ring_in * 1.4
            ind.polygon([sun_c, (sun_c[0] + Rr * math.cos(a0), sun_c[1] + Rr * math.sin(a0)), (sun_c[0] + Rr * math.cos(a1), sun_c[1] + Rr * math.sin(a1))],
                        fill=(250, 214, 92, 190))
        ind.ellipse([sun_c[0] - X(26), sun_c[1] - X(26), sun_c[0] + X(26), sun_c[1] + X(26)], fill=(250, 205, 60, 255))
        # sea waves at bottom
        for k, yy in enumerate((0.42, 0.56, 0.70)):
            pts = []
            for i in range(0, 41):
                t = i / 40
                px = ccx - r_ring_in + t * 2 * r_ring_in
                py = ccy + r_ring_in * yy + math.sin(t * math.pi * 6 + k) * X(5)
                pts.append((px, py))
            ind.line(pts, fill=(30, 110, 175, 230), width=int(X(4)))
        clip = Image.new("L", (w, h), 0)
        ImageDraw.Draw(clip).ellipse([ccx - r_ring_in + X(3), ccy - r_ring_in + X(3), ccx + r_ring_in - X(3), ccy + r_ring_in - X(3)], fill=255)
        paste_masked(canvas, inner, clip)
        # checkerboard shield + motto
        sh = checker_shield((int(X(92)), int(X(104))))
        paste_center(canvas, sh, ccx, ccy - X(32))
        moto, _ = fit_text_h("BISER KVARNERA", "georgia_b", X(21), X(180), squeeze=True, fill=hexrgb("123a78") + (255,))
        paste_center(canvas, moto, ccx, ccy + X(42))

    opatija_seal(791, 284, 232)

    # ---------- palm tree bottom-right ----------
    palm = make_palm(int(X(470)), seed=5)
    # place: trunk bottom at (868, 986)
    paste_at(canvas, palm, X(868) - palm.width * 0.52, X(986) - palm.height)

    # painted wear / mottling over all painted layers, plus light scratches
    arr = np.asarray(canvas).astype(np.float32)
    rng = np.random.default_rng(430)
    low = rng.normal(0, 1, (h // 90 + 2, w // 90 + 2)).astype(np.float32)
    low = np.asarray(Image.fromarray(((low - low.min()) / (low.max() - low.min() + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
    arr[..., :3] = np.clip(arr[..., :3] * (1.0 + low[..., None] * 0.13), 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return downsample(out, (W, H))


def c_pahokee(W, H):
    """pahokee_welcome_sign (1024x512 RGBA) -> POŽEGA / GRAD / dobro došli / u Požegu! + oval fortress photo."""
    S = 2
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S

    CREAM_T = hexrgb("f2ecdc")
    CREAM_B = hexrgb("ddd3bd")
    OUTL = hexrgb("c46a1e") + (255,)

    def big_word(text, box, seed, font="book_b"):
        x0, y0, x1, y1 = [X(v) for v in box]
        bw, bh = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        outline, _ = fit_text_h(text, font, bh, bw, squeeze=True, fill=OUTL, stroke_width=int(X(5.5)), stroke_fill=OUTL)
        inner, _ = fit_text_h(text, font, bh - X(11), bw - X(11), squeeze=True, fill=(255, 255, 255, 255))
        paste_center(canvas, outline, cx, cy)
        gcol = gradient_h(inner.width, inner.height, CREAM_T, CREAM_B).convert("RGBA")
        gcol.putalpha(inner.getchannel("A"))
        # cracks (thin dark lines across letters), masked to the inner fill
        crack = Image.new("RGBA", inner.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(crack)
        rng = random.Random(seed)
        for _ in range(9):
            px, py = rng.uniform(0, inner.width), rng.uniform(0, inner.height)
            ang = rng.uniform(1.2, 2.0)
            Ln = rng.uniform(0.15, 0.5) * inner.width
            pts = [(px, py)]
            for _k in range(3):
                ang += rng.uniform(-0.5, 0.5)
                px, py = px + Ln / 3 * math.cos(ang), py + Ln / 3 * math.sin(ang)
                pts.append((px, py))
            cd.line(pts, fill=(120, 110, 96, rng.randint(70, 140)), width=int(X(1.1)))
        cam = crack.getchannel("A")
        crack.putalpha(ImageChops.multiply(cam, gcol.getchannel("A")))
        gcol.alpha_composite(crack)
        paste_center(canvas, gcol, cx, cy)

    CREAM_T = hexrgb("f4efe2")
    big_word("POŽEGA", (16, 22, 800, 196), 501)
    big_word("GRAD", (22, 222, 420, 390), 502)

    # "&" script between GRAD and oval
    amp, _ = fit_text_h("&", "georgia_bi", X(84), X(74), squeeze=True, fill=OUTL)
    paste_center(canvas, amp, X(434), X(286))
    # small "u" under & like the original's little mark
    # script top-right: "Dobro" / "došli"
    def script(text, box, seed, font="georgia_bi"):
        x0, y0, x1, y1 = [X(v) for v in box]
        layer, _ = fit_text_h(text, font, y1 - y0, x1 - x0, squeeze=True, fill=hexrgb("e9e3d4") + (255,), stroke_width=int(X(1.2)), stroke_fill=hexrgb("c46a1e") + (160,))
        layer = add_noise_layer(layer, seed, amp=0.05, blur=X(1.5))
        paste_center(canvas, layer, (x0 + x1) / 2, (y0 + y1) / 2)

    script("Dobro", (812, 14, 1016, 112), 511)
    script("došli", (800, 118, 1016, 204), 512)
    script("u Požegu!", (14, 406, 432, 506), 513, font="georgia_bi")

    # ---------- oval painterly photo ----------
    ocx, ocy, orx, ory = X(722), X(344), X(268), X(140)
    # green rough outer ring
    ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([ocx - orx - X(12), ocy - ory - X(12), ocx + orx + X(12), ocy + ory + X(12)], fill=hexrgb("5d8a3a") + (255,))
    ring = add_noise_layer(ring, 521, amp=0.14, blur=X(6))
    ring = add_scratches(ring, 522, n=40, length=(X(20), X(120)), alpha=(30, 110), color=(40, 66, 30), width=(1, 3))
    ring = add_specks(ring, 523, n=260, color=(180, 200, 150), alpha=(20, 80), r=(0.6, 2.8))
    ring_m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(ring_m).ellipse([ocx - orx - X(12), ocy - ory - X(12), ocx + orx + X(12), ocy + ory + X(12)], fill=255)
    paste_masked(canvas, ring, ring_m)

    # photo
    pw, ph = int(2 * orx), int(2 * ory)
    ph_im = load_photo("gradovi/osijek_tvrda_1.jpg", (pw, ph), focus=(0.48, 0.45)).convert("RGBA")
    # painterly distress: blur + noise + horizontal streaks + pale wash
    ph_im = ph_im.filter(ImageFilter.GaussianBlur(X(0.8)))
    ph_im = add_noise_layer(ph_im, 531, amp=0.10, blur=X(4))
    ph_im = add_scratches(ph_im, 532, n=45, length=(X(40), X(240)), alpha=(30, 110), color=(220, 230, 235), width=(2, 5), angle=(-8, 8))
    ph_im = add_scratches(ph_im, 533, n=28, length=(X(30), X(160)), alpha=(26, 90), color=(40, 70, 90), width=(2, 6), angle=(-6, 6))
    ph_im = add_specks(ph_im, 534, n=300, color=(240, 240, 235), alpha=(20, 70), r=(0.6, 2.6))
    # draw oval mask: photo layer centered
    oval_l = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    oval_l.paste(ph_im, (int(ocx - orx), int(ocy - ory)))
    oval_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(oval_mask).ellipse([ocx - orx, ocy - ory, ocx + orx, ocy + ory], fill=255)
    # rough edge: erode mask with noise
    edge_noise = np.asarray(oval_mask.filter(ImageFilter.GaussianBlur(X(2)))).astype(np.float32) / 255
    rng2 = np.random.default_rng(535)
    n = np.asarray(Image.fromarray((rng2.uniform(0, 255, (h // 8, w // 8))).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    edge_m = ((edge_noise + (n - 0.5) * 0.55) > 0.52).astype(np.uint8) * 255
    edge_img = Image.fromarray(edge_m, "L").filter(ImageFilter.GaussianBlur(X(0.6)))
    oval_mask = ImageChops.multiply(oval_mask, edge_img)
    paste_masked(canvas, oval_l, oval_mask)
    # white inner outline hint
    d = ImageDraw.Draw(canvas)
    d.ellipse([ocx - orx + X(12), ocy - ory + X(12), ocx + orx - X(12), ocy + ory - X(12)], outline=(235, 238, 225, 90), width=int(X(3)))
    return downsample(canvas, (W, H))


def _draw_family(canvas_rgba, cx, base_y, sc, fill):
    """Stylised family silhouette (father, mother with raised arms, boy, girl) in solid fill."""
    d = ImageDraw.Draw(canvas_rgba)

    def P(dx, dy):
        return (cx + dx * sc, base_y + dy * sc)

    def limb(p0, p1, w0, w1):
        d.line([P(*p0), P(*p1)], fill=fill, width=int(sc * (w0 + w1) / 2))
        for p, w in ((p0, w0), (p1, w1)):
            x, y = P(*p)
            r = sc * w / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    # father
    fx = -48
    r = 27 * sc
    x, y = P(fx, -292)
    d.ellipse([x - r, y - r * 1.1, x + r, y + r * 1.1], fill=fill)
    d.polygon([P(fx - 36, -262), P(fx + 36, -262), P(fx + 28, -120), P(fx - 28, -120)], fill=fill)
    limb((fx - 34, -252), (fx - 48, -170), 22, 17)
    limb((fx - 48, -170), (fx - 74, -128), 17, 14)   # arm reaching down to boy
    limb((fx + 32, -252), (fx + 44, -150), 22, 16)
    limb((fx - 16, -122), (fx - 20, -30), 26, 20)
    limb((fx - 20, -30), (fx - 22, 0), 20, 18)
    limb((fx + 14, -122), (fx + 18, -30), 26, 20)
    limb((fx + 18, -30), (fx + 20, 0), 20, 18)
    # boy (left, holding father's hand)
    bx = -128
    r = 19 * sc
    x, y = P(bx, -176)
    d.ellipse([x - r, y - r * 1.1, x + r, y + r * 1.1], fill=fill)
    d.polygon([P(bx - 22, -154), P(bx + 22, -154), P(bx + 18, -86), P(bx - 18, -86)], fill=fill)
    limb((bx + 18, -148), (bx + 44, -132), 13, 11)   # hand into father's
    limb((bx - 20, -148), (bx - 28, -96), 13, 11)
    limb((bx - 10, -88), (bx - 11, 0), 16, 13)
    limb((bx + 9, -88), (bx + 10, 0), 16, 13)
    # mother with raised arms
    mx = 22
    r = 25 * sc
    x, y = P(mx, -288)
    d.ellipse([x - r, y - r * 1.1, x + r, y + r * 1.15], fill=fill)
    # hair bun
    r2 = 10 * sc
    x, y = P(mx + 18, -304)
    d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=fill)
    d.polygon([P(mx - 28, -262), P(mx + 28, -262), P(mx + 46, -96), P(mx - 46, -96)], fill=fill)  # dress
    limb((mx - 24, -256), (mx - 60, -318), 17, 12)
    limb((mx - 60, -318), (mx - 74, -366), 12, 9)
    limb((mx + 24, -256), (mx + 60, -318), 17, 12)
    limb((mx + 60, -318), (mx + 76, -366), 12, 9)
    limb((mx - 20, -100), (mx - 22, -30), 20, 15)
    limb((mx - 22, -30), (mx - 22, 0), 15, 14)
    limb((mx + 20, -100), (mx + 24, -30), 20, 15)
    limb((mx + 24, -30), (mx + 24, 0), 15, 14)
    # girl (right)
    gx = 98
    r = 18 * sc
    x, y = P(gx, -158)
    d.ellipse([x - r, y - r * 1.1, x + r, y + r * 1.1], fill=fill)
    for sgn in (-1, 1):
        r3 = 8 * sc
        x2, y2 = P(gx + sgn * 19, -170)
        d.ellipse([x2 - r3, y2 - r3, x2 + r3, y2 + r3], fill=fill)
    d.polygon([P(gx - 17, -136), P(gx + 17, -136), P(gx + 30, -74), P(gx - 30, -74)], fill=fill)
    limb((gx - 17, -132), (gx - 30, -96), 11, 9)
    limb((gx + 17, -132), (gx + 30, -96), 11, 9)
    limb((gx - 12, -76), (gx - 13, 0), 14, 12)
    limb((gx + 12, -76), (gx + 13, 0), 14, 12)


def c_ocala_seal(W, H):
    """ocala_town_seal (1024x1024 RGBA gold seal) -> GRAD OSIJEK / OSJEČKO-BARANJSKA ŽUPANIJA golden seal."""
    S = 2
    w, h = W * S, H * S
    GOLD = hexrgb("e8c165") + (255,)

    def X(v):
        return v * S

    cx = cy = X(512)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # rings
    def ring(r, width, col=GOLD):
        rr = X(r)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=int(X(width)))

    ring(494, 5.5)
    ring(469, 13)
    ring(437, 3.5)

    # arc texts
    arc_text(canvas, "GRAD OSIJEK", "georgia_b", int(X(80)), cx, cy, X(392), fill=GOLD, top=True, track_deg=3.0)
    arc_text(canvas, "OSJEČKO-BARANJSKA ŽUPANIJA", "georgia_b", int(X(45)), cx, cy, X(392), fill=GOLD, top=False, track_deg=1.6)
    # side stars/dots
    for ang in (90, 270):
        a = math.radians(ang)
        px, py = cx + X(390) * math.sin(a), cy - X(392) * math.cos(a)
        rr = X(15)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=GOLD)
    # decorative ticks between text and inner ring
    for k in range(-4, 5):
        if k == 0:
            continue
        for sgn in (1,):
            ang = math.radians(90 + k * 11.0)
            px, py = cx + X(372) * math.sin(ang), cy - X(372) * math.cos(ang)
            rr = X(6)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=GOLD)

    # inner circle clip
    r_in = X(342)
    inner = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    # sun rays fanning upward from behind the horizon (upper half only)
    sun_c = (cx - X(92), cy - X(34))
    for k in range(13):
        a_mid = math.radians(-168 + k * 12.5)
        half = math.radians(3.9)
        Rr = X(640)
        p1 = (sun_c[0] + Rr * math.cos(a_mid - half), sun_c[1] + Rr * math.sin(a_mid - half))
        p2 = (sun_c[0] + Rr * math.cos(a_mid + half), sun_c[1] + Rr * math.sin(a_mid + half))
        idr.polygon([sun_c, p1, p2], fill=GOLD)
    # horizon slab on the right with thin transparent stripes (fields / sky)
    idr.polygon([(cx + X(66), cy - X(80)), (cx + X(330), cy - X(98)), (cx + X(330), cy + X(18)), (cx + X(210), cy + X(46)), (cx + X(66), cy + X(12))], fill=GOLD)
    # cut transparent stripes in the slab
    for k in range(5):
        yy = cy - X(60) + X(k * 14)
        idr.line([(cx + X(86), yy), (cx + X(318 - k * 16), yy - X(k * 2))], fill=(0, 0, 0, 0), width=int(X(4.5)))
    # second lower slab (fields) on the right, clear of the family silhouette
    idr.polygon([(cx + X(150), cy + X(58)), (cx + X(330), cy + X(44)), (cx + X(330), cy + X(176)), (cx + X(150), cy + X(176))], fill=GOLD)
    for k in range(3):
        yy = cy + X(78) + X(k * 22)
        idr.line([(cx + X(164), yy), (cx + X(310 - k * 24), yy + X(k * 3))], fill=(0, 0, 0, 0), width=int(X(4.5)))

    # ground steps (horizontal gold stripes)
    base_y = cy + X(264)
    steps = [
        (base_y, X(252), 13), (base_y + X(16), X(242), 10), (base_y + X(29), X(230), 9),
        (base_y + X(40), X(216), 8), (base_y + X(50), X(198), 7), (base_y + X(59), X(170), 6), (base_y + X(67), X(132), 5),
    ]
    for yy, hw, th in steps:
        idr.rounded_rectangle([cx - hw, yy, cx + hw, yy + X(th)], radius=X(2), fill=GOLD)

    # family silhouette standing on the steps
    _draw_family(inner, cx - X(6), base_y + X(2), X(1.0), GOLD)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=255)
    paste_masked(canvas, inner, mask)
    ring(342, 8.5)
    ring(330, 3)

    # golden worn texture / scratches
    rng = np.random.default_rng(601)
    low = rng.normal(0, 1, (h // 80 + 2, w // 80 + 2)).astype(np.float32)
    low = np.asarray(Image.fromarray(((low - low.min()) / (low.max() - low.min() + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
    arr = np.asarray(canvas).astype(np.float32)
    arr[..., :3] = np.clip(arr[..., :3] * (1.0 + low[..., None] * 0.16), 0, 255)
    canvas = Image.fromarray(arr.astype(np.uint8), "RGBA")
    # scratches cut slightly into gold (darken) and pale scuffs
    canvas = add_scratches(canvas, 602, n=130, length=(X(12), X(80)), alpha=(20, 60), color=(150, 120, 55), width=(1, 2))
    canvas = add_scratches(canvas, 603, n=80, length=(X(10), X(60)), alpha=(20, 55), color=(250, 232, 180), width=(1, 2))
    canvas = add_specks(canvas, 604, n=340, color=(140, 112, 55), alpha=(20, 60), r=(0.5, 2.4))
    return downsample(canvas, (W, H))


def c_key_largo_sponsor(W, H):
    """key_largo_sponsor_line (256x128 RGBA) -> Korčula sponsor credit (white condensed sans on transparent)."""
    S = 4
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S
    lines = [("Pokrovitelji:", 26), ("Grad Korčula", 28), ("Turistička zajednica", 27), ("grada Korčule", 28)]
    y = X(5)
    for text, size in lines:
        layer, _ = fit_text_h(text, "arialn_b", X(size), X(236), squeeze=True, fill=(244, 244, 242, 242))
        # soft drop shadow
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.putalpha(layer.getchannel("A").point(lambda v: int(v * 0.55)))
        sh = sh.filter(ImageFilter.GaussianBlur(X(0.8)))
        paste_at(canvas, sh, X(9), y + X(2))
        paste_at(canvas, layer, X(8), y)
        y += layer.height + X(5)
    return downsample(canvas, (W, H))


# =====================================================================================  landmark road / place signs

def c_everglades(W, H):
    """everglades_welcome_sign (512x256 opaque) -> PLITVIČKA JEZERA / DOBRO DOŠLI · INFO CENTAR + waterfall icon."""
    S = 4
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 255))

    def X(v):
        return v * S

    GREEN = hexrgb("1f7a3e") + (255,)
    DARK = hexrgb("14562c") + (255,)
    WHITE = (247, 247, 243, 255)
    d = ImageDraw.Draw(canvas)
    # background white
    d.rectangle([0, 0, w, h], fill=WHITE)
    # header band
    d.rectangle([0, 0, w, X(88)], fill=GREEN)
    # header text
    head, _ = fit_text_h("PLITVIČKA JEZERA", "georgia_b", X(56), X(478), squeeze=True, fill=(250, 250, 246, 255))
    paste_center(canvas, head, X(256), X(44))
    # lower white panel with green border
    d.rectangle([X(3), X(88), X(509), X(253)], outline=GREEN, width=int(X(4)))

    # --- waterfall pictogram (x 16..222, y 132..238) ---
    ic = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    idr = ImageDraw.Draw(ic)
    ICO = hexrgb("2f8c4a") + (255,)
    OUTL = hexrgb("14562c") + (255,)
    # top plateau (upper lake cliff)
    plateau = [(X(28), X(146)), (X(118), X(136)), (X(205), X(144)), (X(214), X(168)), (X(120), X(170)), (X(34), X(176))]
    # left forested slope
    slope = [(X(22), X(232)), (X(26), X(174)), (X(40), X(172)), (X(52), X(188)), (X(66), X(190)), (X(72), X(204)), (X(92), X(208)), (X(96), X(226)), (X(104), X(236)), (X(60), X(240))]
    # right rock wall
    cliff = [(X(104), X(176)), (X(120), X(168)), (X(206), X(166)), (X(218), X(190)), (X(224), X(238)), (X(190), X(240)), (X(180), X(210)), (X(160), X(204)), (X(146), X(214)), (X(128), X(206)), (X(112), X(214)), (X(104), X(206))]
    for poly in (plateau, slope, cliff):
        idr.polygon(poly, fill=ICO)
        idr.line(poly + [poly[0]], fill=OUTL, width=int(X(5)), joint="curve")
    # waterfall streams: white wavy bands falling from plateau into the basin
    for k, xx in enumerate((120, 146, 172)):
        pts = []
        for i in range(9):
            t = i / 8
            px = X(xx) + math.sin(t * math.pi * 2 + k) * X(4)
            py = X(176) + t * X(50)
            pts.append((px, py))
        idr.line(pts, fill=WHITE, width=int(X(11)), joint="curve")
        idr.line([(px + X(5), py) for px, py in pts], fill=(214, 236, 220, 255), width=int(X(3)))
    # lower basin lake with wave lines
    idr.ellipse([X(18), X(216), X(226), X(248)], fill=ICO)
    idr.ellipse([X(18), X(216), X(226), X(248)], outline=OUTL, width=int(X(5)))
    for k in range(3):
        yy = X(226 + k * 7)
        xs0, xs1 = X(46 + k * 14), X(200 - k * 12)
        pts = []
        for i in range(11):
            t = i / 10
            pts.append((xs0 + t * (xs1 - xs0), yy + math.sin(t * math.pi * 4 + k) * X(3)))
        idr.line(pts, fill=WHITE, width=int(X(4)), joint="curve")
    # clip icon above y=253 & inside panel: fine as drawn
    canvas.alpha_composite(ic)

    # --- text: DOBRO DOŠLI / INFO CENTAR ---
    t1, _ = fit_text_h("DOBRO DOŠLI", "arial_b", X(42), X(262), squeeze=False, fill=GREEN, tracking=0.03)
    paste_center(canvas, t1, X(366), X(147))
    t2, _ = fit_text_h("INFO CENTAR", "arial_b", X(44), X(258), squeeze=False, fill=GREEN, tracking=0.03)
    paste_center(canvas, t2, X(364), X(207))
    # subtle print noise
    canvas = add_noise_layer(canvas.convert("RGB").convert("RGBA"), 701, amp=0.02, blur=2)
    return downsample(canvas, (W, H), opaque=True)


def c_riverwalk(W, H):
    """miami_riverwalk_scenic_sign (512x256 opaque teal) -> SPLIT / RIVA / HRVATSKA · JADRANSKA MAGISTRALA."""
    S = 4
    w, h = W * S, H * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def X(v):
        return v * S

    TEAL_T = hexrgb("1aa0ae")
    TEAL_B = hexrgb("128b99")
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=X(26), fill=(244, 244, 240, 255))
    # teal fill with gradient
    teal = gradient_h(w, h, TEAL_T, TEAL_B).convert("RGBA")
    m = rounded_mask(w, h, X(26), ss=1)
    m_in = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m_in).rounded_rectangle([X(10), X(10), w - X(10) - 1, h - X(10) - 1], radius=X(18), fill=255)
    paste_masked(canvas, teal, m_in)
    d = ImageDraw.Draw(canvas)

    def vert(text, box, font="arial_b", squeeze=True, fill=(250, 250, 248, 255), tracking=0.0):
        """Vertical (rotated 90° clockwise, reads top->bottom) text fitted into box (x0,y0,x1,y1)."""
        x0, y0, x1, y1 = [X(v) for v in box]
        max_len, max_thick = y1 - y0, x1 - x0
        if squeeze:
            layer, _ = fit_text_h(text, font, max_thick, max_len, squeeze=True, fill=fill, tracking=tracking)
        else:
            layer, _ = fit_text(text, font, max_len, max_thick, fill=fill, tracking=tracking)
        rot = layer.rotate(-90, expand=True, resample=Image.BICUBIC)
        paste_center(canvas, rot, (x0 + x1) / 2, (y0 + y1) / 2)

    # separator line
    d.rectangle([X(253), X(20), X(258), X(236)], fill=(244, 246, 244, 255))
    # left column
    vert("RIVA", (96, 24, 142, 232))
    # arrow down (drawn as glyph in Arial)
    arrow = text_layer("↓", "arial_b", int(X(56)), fill=(250, 250, 248, 255))
    paste_center(canvas, arrow, X(58), X(128))
    # centre big
    vert("SPLIT", (160, 18, 236, 238))
    # right columns
    vert("JADRANSKA MAGISTRALA", (348, 20, 400, 236), squeeze=False)
    vert("HRVATSKA", (412, 18, 468, 236), squeeze=True)
    return downsample(canvas, (W, H), opaque=True)


def _split_parking_image(W, H):
    S = 3
    w, h = W * S, H * S

    def X(v):
        return v * S
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    YEL = hexrgb("f7c512") + (255,)
    BLU = hexrgb("1c3f9e") + (255,)
    ybg = gradient_h(w, h, hexrgb("f9cb1c"), hexrgb("f3be10")).convert("RGBA")
    ybg = add_noise_layer(ybg, 801, amp=0.025, blur=8)
    ybg = add_scratches(ybg, 802, n=26, length=(X(10), X(70)), alpha=(14, 40), color=(190, 140, 10), width=(1, 2))
    canvas.alpha_composite(ybg)
    cx = cy = X(256)
    R = X(246)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=BLU)
    # yellow ring behind the P
    r_ring = X(168)
    d.ellipse([cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring], outline=YEL, width=int(X(13)))
    # arc texts
    arc_text(canvas, "SPLIT PARKING", "arial_b", int(X(47)), cx, cy, X(204), fill=YEL, top=True, track_deg=2.2)
    arc_text(canvas, "GRAD SPLIT", "arial_b", int(X(45)), cx, cy, X(204), fill=YEL, top=False, track_deg=2.8)
    # stars
    draw_star(canvas, X(54), X(256), X(22), YEL)
    draw_star(canvas, X(458), X(256), X(22), YEL)
    # big P
    p, _ = fit_text_h("P", "arial_b", X(215), X(180), squeeze=True, fill=(252, 252, 248, 255), stroke_width=int(X(11)), stroke_fill=BLU)
    paste_center(canvas, p, cx + X(6), cy - X(2))
    # subtle wear
    canvas = add_specks(canvas, 805, n=70, color=(20, 30, 70), alpha=(10, 34), r=(0.5, 2.0))
    canvas = add_noise_layer(canvas, 806, amp=0.03, blur=6)
    return downsample(canvas, (W, H), opaque=True)


def c_miami_parking_sign(W, H):
    return _split_parking_image(512, 512)


def c_parking_far_2(W, H):
    im = _split_parking_image(512, 512).resize((W, H), Image.LANCZOS)
    # far LODs get a bit of paint wear
    im = add_noise_layer(im.convert("RGBA"), 811, amp=0.04, blur=1).convert("RGB")
    return im


def c_parking_far_1(W, H):
    im = _split_parking_image(512, 512).resize((W, H), Image.LANCZOS)
    return im.convert("RGB")


# =====================================================================================  specs

def specs():
    S = []

    def add(out, rel, desc_hr, desc_en, fn, opaque=True, group="roads"):
        S.append(dict(out=out, rel=rel, desc_hr=desc_hr, desc_en=desc_en, fn=fn, opaque=opaque, group=group))

    # ---- highways
    add("turnpike_shield_atlas_croatia", "highways/fl_turnpike_shield_atlas.dgtex",
        "Atlas glifova za generiranje štitova autocesta (bijelo na crnom); glifovi nepromijenjeni, obris Floride zamijenjen obrisom Hrvatske",
        "Turnpike shield glyph/shape atlas; glyph cells kept, Florida silhouette -> Croatia outline", c_turnpike_atlas, True, "highways")
    add("autocesta_toll_logo", "highways/sunpass_highway_logo.dgtex",
        "Logo elektroničke naplate cestarine: AUTOCESTA / ELEKTRONIČNA NAPLATA CESTARINE + ikone auta, portala i TAG uređaja",
        "SunPass toll logo -> AUTOCESTA electronic toll logo", c_sunpass_logo, True, "highways")
    add("road_digits_croatia", "highways/road_digits_95.dgtex",
        "Četiri visoka broja boje ceste (5 8 9 0) u istim ćelijama, istrošena bijela boja na asfaltu",
        "Road-painted tall digits 5/8/9/0 kept in the same 4 cells, worn white road paint", c_road_digits, False, "highways")
    # ---- towns
    add("vinkovci_welcome_sign", "towns/clewiston_welcome_sign.dgtex",
        "Dobrodošlica 'DOBRO DOŠLI U VINKOVCE — Najslađi grad Hrvatske' (plavo-arkirana ploča na betonu, grb GRAD VINKOVCI)",
        "Clewiston welcome sign -> Vinkovci (blue arched board, concrete wall)", c_clewiston, True, "towns")
    add("karlovac_welcome_sign", "towns/homestead_welcome_sign.dgtex",
        "Zidna dobrodošlica: žuti zid, zeleni luk, ploča 'HRVATSKA / 1579 / GRAD KARLOVAC' s fotografijom Karlovca",
        "Homestead arch wall sign -> Karlovac plaque (yellow wall, green arch, photo)", c_homestead_welcome_sign, True, "towns")
    add("karlovac_welcome_letters", "towns/homestead_welcome_letters.dgtex",
        "Natpisna slova 'NAPUŠTATE GRAD / DOBRO DOŠLI U / KARLOVAC' (istrošena bijela slova, prozirna podloga)",
        "Homestead wall letters -> Karlovac (NAPUŠTATE GRAD / DOBRO DOŠLI U / KARLOVAC)", c_homestead_welcome_letters, False, "towns")
    add("karlovac_shopping_plaza", "towns/homestead_shopping_plaza.dgtex",
        "Crveni natpis 'KARLOVAC / SHOPPING CENTAR' (prozirna podloga)",
        "Homestead Shopping Plaza -> KARLOVAC SHOPPING CENTAR", c_homestead_shopping_plaza, False, "towns")
    add("opatija_welcome_mural", "towns/hollywood_beach_welcome_sign.dgtex",
        "Zidna slikarija 'OPA TIJA · dobro došli u Opatiju · rado Vas vidimo!' s okruglim grbom GRAD OPATIJA i palmom",
        "Hollywood Beach mural -> Opatija painted mural with seal and palm", c_hollywood_beach, False, "towns")
    add("pozega_welcome_mural", "towns/pahokee_welcome_sign.dgtex",
        "Natpis 'POŽEGA GRAD & dobro došli u Požegu!' s ovalnom slikom osječke Tvrde",
        "Pahokee mural -> Požega welcome mural with oval fortress photo", c_pahokee, False, "towns")
    add("osijek_town_seal", "towns/ocala_town_seal.dgtex",
        "Zlatni gradski pečat 'GRAD OSIJEK / OSJEČKO-BARANJSKA ŽUPANIJA' sa suncem, horizontom i obitelji",
        "Ocala golden town seal -> GRAD OSIJEK / OSJEČKO-BARANJSKA ŽUPANIJA seal", c_ocala_seal, False, "towns")
    add("korcula_sponsor_line", "towns/key_largo_sponsor_line.dgtex",
        "Linija pokrovitelja 'Pokrovitelji: Grad Korčula · Turistička zajednica grada Korčule'",
        "Key Largo sponsor line -> Korčula sponsor credit", c_key_largo_sponsor, False, "towns")
    # ---- landmark road / place signs (real-miami/landmarks, not covered by brands)
    add("plitvice_welcome_center_sign", "landmarks/everglades_welcome_sign.dgtex",
        "Znak ustanove 'PLITVIČKA JEZERA — DOBRO DOŠLI / INFO CENTAR' sa slikovnim znakom slapova",
        "Everglades Welcome Center sign -> Plitvička Jezera welcome/info center sign", c_everglades, True, "landmarks")
    add("jadranska_magistrala_scenic_sign", "landmarks/miami_riverwalk_scenic_sign.dgtex",
        "Tirkizni scenični znak 'SPLIT / RIVA ↓ / HRVATSKA · JADRANSKA MAGISTRALA' (okomiti tekst)",
        "Miami Riverwalk Scenic Highways sign -> Split / Riva / Jadranska magistrala scenic sign", c_riverwalk, True, "landmarks")
    add("split_parking_sign", "landmarks/miami_parking_sign.dgtex",
        "Okrugli znak 'SPLIT PARKING / GRAD SPLIT' sa žutim P na plavoj podlozi",
        "Miami Parking Authority round sign -> SPLIT PARKING / GRAD SPLIT", c_miami_parking_sign, True, "landmarks")
    add("split_parking_sign_far_2", "landmarks/miami_parking_sign_far_2.dgtex",
        "LOD (128x128) znaka Split parking",
        "LOD 128 of Split parking sign", c_parking_far_2, True, "landmarks")
    add("split_parking_sign_far_1", "landmarks/miami_parking_sign_far_1.dgtex",
        "LOD (64x64) znaka Split parking",
        "LOD 64 of Split parking sign", c_parking_far_1, True, "landmarks")
    return S


# =====================================================================================  encoding / pipeline

def encode_rgba8_dgtex(png: pathlib.Path, rec: bytes, key: int, pool_rel: str, pool: dict,
                       width: int, height: int, mips: int, mode: int) -> tuple[int, int, list[int], bytes]:
    """Encode an uncompressed RGBA8 (DXGI 28) texture (format the stock encoder does not cover)."""
    if 28 not in ttpf.ELEMENT_BYTES:
        ttpf.ELEMENT_BYTES[28] = 4
    tile = ttpf.tile_for_mode(mode)
    img = Image.open(png).convert("RGBA")
    if img.size != (width, height):
        img = img.resize((width, height), Image.LANCZOS)
    levels = [img]
    for _ in range(1, mips):
        levels.append(levels[-1].resize((max(1, levels[-1].width // 2), max(1, levels[-1].height // 2)), Image.LANCZOS))
    payloads = [lv.tobytes() for lv in levels]
    layout = ttpf.Layout(width, height, mips, 28, tile)
    raw = layout.tiled(payloads)
    pieces = ttpf.template_pieces(pool, rec, len(raw)) or ttpf.level_pieces(layout)
    return width, height, pieces, raw


def build_dgtex(sp: dict, src_meta: dict, png: pathlib.Path, out: pathlib.Path) -> dict:
    key = int(src_meta["key"], 16)
    pool_rel = src_meta["pool_rel"]
    pool_path = GAME / pool_rel.replace("\\", "/")
    pool = ttpf.read_pool_directory(pool_path)
    if key not in pool["index_of"]:
        raise RuntimeError(f"key {src_meta['key']} not in stock pool {pool_rel}")
    record = pool["records"][pool["index_of"][key]]
    info = ttpf.descriptor_fields(record)
    sfmt = ttpf.format_name(info["format"])
    if (info["width"], info["height"], sfmt, info["mips"]) != (src_meta["w"], src_meta["h"], src_meta["fmt"], src_meta["mips"]):
        raise RuntimeError(f"pool descriptor mismatch for {sp['out']}: {info} vs {src_meta}")
    fmt = info["format"]
    tile = ttpf.tile_for_mode(info["mode"])
    if fmt == 28:
        _w, _h, pieces, raw = encode_rgba8_dgtex(png, record, key, pool_rel, pool, info["width"], info["height"], info["mips"], info["mode"])
    else:
        w, h, used_mips, used_fmt, raw, layout = ttpf.encode_png(png, fmt, info["mips"], tile, size=(info["width"], info["height"]))
        pieces = ttpf.template_pieces(pool, record, len(raw)) or ttpf.level_pieces(layout)
    if len(pieces) > 32 or sum(pieces) != len(raw):
        raise RuntimeError(f"bad piece split ({len(pieces)})")
    dgtex.write_dgtex(out, action=dgtex.REPLACE, key=key, record=record, align=tile, pool_rel=pool_rel, data=raw, pieces=pieces)
    return dict(tile=tile, pieces=len(pieces), raw_bytes=len(raw), fmt=sfmt, mips=info["mips"])


def source_meta(rel: str) -> dict:
    f = RP.find_rfo(rel)
    d = dgtex.read_dgtex(f)
    info = ttpf.descriptor_fields(d["record"])
    return dict(file=str(f), rel=rel, name=f.stem, key=f"0x{d['key']:016X}", pool_rel=d["pool_rel"], action=d["action"],
                w=info["width"], h=info["height"], fmt=ttpf.format_name(info["format"]), fmt_num=info["format"],
                mips=info["mips"], mode=info["mode"], align=d["align"], src_bytes=f.stat().st_size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--png-only", action="store_true")
    ap.add_argument("--dgtex-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    PNG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    L_ = specs()
    outs = [s["out"] for s in L_]
    assert len(outs) == len(set(outs)), "duplicate out names"
    if args.only:
        L_ = [s for s in L_ if s["out"] in args.only]
    results = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.is_file() else {}
    print(f"{len(L_)} spec(s)")
    for i, sp in enumerate(L_, 1):
        name = sp["out"]
        try:
            sm = source_meta(sp["rel"])
        except Exception as e:
            print(f"[{i}] {name}: SOURCE ERROR {e}")
            continue
        key = sm["key"]
        png = PNG_DIR / f"{name}.png"
        out = OUT_DIR / f"{name}.dgtex"
        rec = dict(out=name, out_file=str(out), rel=sm["rel"], rfo_name=sm["name"], key=key, pool_rel=sm["pool_rel"],
                   width=sm["w"], height=sm["h"], format=sm["fmt"], mips=sm["mips"], mode=sm["mode"],
                   desc_hr=sp["desc_hr"], desc_en=sp["desc_en"], group=sp["group"], composer=sp["fn"].__name__)
        if not args.dgtex_only:
            try:
                t0 = time.time()
                img = sp["fn"](sm["w"], sm["h"])
                assert img.size == (sm["w"], sm["h"]), f"composer size {img.size}"
                want_mode = "RGB" if sp["opaque"] else "RGBA"
                if img.mode != want_mode:
                    img = img.convert(want_mode)
                if sp["opaque"]:
                    # sanity: opaque formats must not keep meaningful alpha
                    pass
                img.save(png, "PNG", optimize=True)
                rec.update(png=str(png), png_bytes=png.stat().st_size, compose_seconds=round(time.time() - t0, 2))
                print(f"[{i}/{len(L_)}] {name}: PNG {img.size} {img.mode} {png.stat().st_size // 1024}KB")
            except Exception as e:
                print(f"[{i}] {name}: PNG ERROR {e}")
                traceback.print_exc()
                rec["png_error"] = str(e)
                results[name] = rec
                continue
        if args.png_only:
            results[name] = rec
            continue
        if not png.is_file():
            print(f"[{i}] {name}: PNG missing")
            continue
        if out.is_file() and not args.force and results.get(name, {}).get("verified"):
            print(f"[{i}/{len(L_)}] {name}: dgtex exists, skip (use --force)")
            continue
        t0 = time.time()
        try:
            enc = build_dgtex(sp, sm, png, out)
        except Exception as e:
            print(f"[{i}] {name}: ENCODE ERROR {e}")
            traceback.print_exc()
            rec["dgtex_error"] = str(e)
            results[name] = rec
            continue
        dt = time.time() - t0
        # verification
        try:
            rd = dgtex.read_dgtex(out)
            ri = ttpf.descriptor_fields(rd["record"])
            ok = (rd["key"] == int(key, 16) and rd["pool_rel"] == sm["pool_rel"] and rd["action"] == dgtex.REPLACE
                  and rd["key"] != 0 and ri["width"] == sm["w"] and ri["height"] == sm["h"]
                  and ri["format"] == sm["fmt_num"] and ri["mips"] == sm["mips"] and ri["mode"] == sm["mode"]
                  and out.stat().st_size > 1024 and rd["align"] == sm["align"])
            rec.update(dgtex=str(out), dgtex_bytes=out.stat().st_size, verified=bool(ok), encode_seconds=round(dt, 2),
                       pieces=enc["pieces"], align=enc["tile"])
            print(f"[{i}/{len(L_)}] {name}: dgtex {out.stat().st_size // 1024}KB in {dt:.1f}s verified={ok}")
            if not ok:
                rec["dgtex_error"] = "verification mismatch"
                print("   src:", sm, "\n   out:", rd["key"], rd["pool_rel"], rd["action"], ri, rd["align"])
        except Exception as e:
            print(f"[{i}] {name}: VERIFY ERROR {e}")
            rec["dgtex_error"] = f"verify: {e}"
        results[name] = rec
        RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    done = [k for k, v in results.items() if v.get("verified")]
    print(f"TOTAL verified: {len(done)}")


if __name__ == "__main__":
    main()
