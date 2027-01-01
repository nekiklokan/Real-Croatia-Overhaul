#!/usr/bin/env python3
"""Build Croatian clothes .dgtex replacements for RFO jerseys / streetwear / shoes.

Stage 1: compose PNGs into build/pngs_clothes/<cat>/<out>.png (exact RFO dims)
Stage 2: encode .dgtex into mod/mods/textures/real-croatia/clothes/ (same key/pool/dims/format as RFO)
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import random
import re
import sys
import time
import traceback

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "tools"))

import dgtex  # noqa: E402
import ttpf  # noqa: E402
import stream_texture  # noqa: E402
import clothes_art as A  # noqa: E402
import clothes_regions as R  # noqa: E402
from dgtex_preview import decode_dgtex  # noqa: E402

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
RFO_SRC = {
    "jerseys": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\jerseys"),
    "streetwear": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\streetwear"),
    "shoes": pathlib.Path(r"E:\suspect\native\mods\textures\real-brands\shoes"),
}
OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "clothes"
PNG_DIR = ROOT / "build" / "pngs_clothes"
PREV_DIR = ROOT / "build" / "preview_clothes"
RESULT_PATH = ROOT / "build" / "clothes_result.json"

INV = {}
for _cat in RFO_SRC:
    for _r in json.load(open(ROOT / "build" / f"inv_rfo_{_cat}.json", encoding="utf-8")):
        _r["cat"] = _cat
        _r["name"] = _r["rel"].split("/")[-1][:-6]
        INV[(_cat, _r["name"])] = _r
STATS = {(_r["cat"], _r["name"]): _r for _r in json.load(open(ROOT / "build" / "clothes_stats.json", encoding="utf-8"))}

# =====================================================================================================
# background / op helpers
# =====================================================================================================


def auto_bg(src: Image.Image, an: dict, t: dict, override=None):
    W, H = src.size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    transparent = an["transparent"] > 0.3
    if override == "transparent":
        return canvas, True
    if override is None:
        if transparent:
            return canvas, True
        L = A.lum(an["bg"])
        if 40 <= L <= 228:
            return canvas, A.fill_fullbleed(canvas, t)
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(an["bg"])), (0, 0))
        return canvas, L < 40
    if override == "white":
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(A.WHITE)), (0, 0)); return canvas, False
    if override == "black":
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(A.BLACK)), (0, 0)); return canvas, True
    if override == "keep":
        bg = an["bg"]
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(bg)), (0, 0)); return canvas, A.lum(bg) < 110
    if override == "fill":
        return canvas, A.fill_fullbleed(canvas, t)
    if override == "fill_dark":
        return canvas, A.fill_fullbleed(canvas, t, "solid_dark")
    if override == "fill_checkers":
        return canvas, A.fill_fullbleed(canvas, t, "checkers")
    if isinstance(override, tuple):
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(override)), (0, 0)); return canvas, A.lum(override) < 110
    if isinstance(override, str) and override.startswith("#"):
        c = tuple(int(override[i:i + 2], 16) for i in (1, 3, 5))
        canvas.paste(Image.new("RGBA", (W, H), A.rgba(c)), (0, 0)); return canvas, A.lum(c) < 110
    raise ValueError(f"bad bg override {override!r}")


def apply_ops(canvas: Image.Image, ops: list, t: dict, rng: random.Random, dark: bool):
    W, H = canvas.size
    for role, nb, kw in ops:
        kw = dict(kw or {})
        box = (nb[0] * W, nb[1] * H, nb[2] * W, nb[3] * H)
        if role == "number":
            A.paint_number(canvas, box, t, rng, dark, text=kw.get("text"))
        elif role == "numtext":
            fill = kw.get("fill") or (A.WHITE if dark else t["num_fill"])
            stroke = kw.get("stroke")
            if stroke is None:
                stroke = (A.shade(t["p1"], 0.50) if t["patch"] == "checkers" else A.shade(t["p1"], 0.55)) if dark else t["num_stroke"]
            A.fit_text(canvas, kw.get("text") or rng.choice(t["numbers"]), box, kw.get("font", A.F_IMPACT), A.rgba(fill),
                       stroke_fill=A.rgba(stroke), stroke_frac=kw.get("stroke_frac", 0.055), pad=kw.get("pad", 0.05))
        elif role == "crest":
            A.paint_crest(canvas, box, t, rng, dark, which=kw.get("which"), pad=kw.get("pad", 0.04))
        elif role == "wordmark":
            if kw.get("fill") is not None:
                A.fit_text(canvas, kw["text"], box, kw.get("font", A.F_IMPACT), A.rgba(kw["fill"]),
                           tracking=kw.get("tracking", 0.06), pad=kw.get("pad", 0.05),
                           stroke_fill=A.rgba(kw["stroke"]) if kw.get("stroke") else None,
                           stroke_frac=kw.get("stroke_frac", 0.0))
            else:
                A.paint_wordmark(canvas, box, t, rng, dark, text=kw.get("text"), font=kw.get("font"),
                                 tracking=kw.get("tracking"), accent_bar=kw.get("accent_bar", False))
        elif role == "vwordmark":
            fill = kw.get("fill") or (A.WHITE if dark else t["ink_light"])
            stroke = kw.get("stroke")
            if stroke is None and dark:
                stroke = A.shade(t["p1"], 0.48) if t["patch"] == "checkers" else A.shade(t["p1"], 0.42)
            A.fit_text_vertical(canvas, kw["text"], box, kw.get("font", A.F_IMPACT), A.rgba(fill),
                                stroke_fill=A.rgba(stroke) if stroke else None,
                                stroke_frac=kw.get("stroke_frac", 0.035 if stroke else 0.0),
                                tracking=kw.get("tracking", 0.05), down=kw.get("down", False))
        elif role == "sponsor":
            A.paint_sponsor(canvas, box, t, rng, dark, key=kw.get("key"), pad=kw.get("pad", 0.07))
        elif role == "band":
            A.paint_band(canvas, box, t, rng, dark, style=kw.get("style"))
        elif role == "stripe":
            A.paint_stripe(canvas, box, t, rng, dark)
        elif role == "emblem":
            A.paint_emblem(canvas, box, t, rng, dark, word=kw.get("text"), which=kw.get("which"))
        elif role == "checkers":
            A.draw_checkers(canvas, A.clamp_box(box, W, H, 0), kw.get("cols", 4), kw.get("rows", 4),
                            kw.get("c1", t["p1"]), kw.get("c2", t["p2"]))
        elif role == "logo":
            A.paste_fit(canvas, A.asset(kw["key"]), box, pad=kw.get("pad", 0.04))
        elif role == "bar":
            d = ImageDraw.Draw(canvas)
            x0, y0, x1, y1 = [int(round(v)) for v in box]
            d.rectangle([x0, y0, x1, y1], fill=A.rgba(kw.get("color", A.RED)))
        elif role == "brand":
            A.paint_brand(canvas, box, t, rng, dark, kw["brand"])
        elif role == "city":
            A.paint_city(canvas, box, t, rng, dark, city=kw.get("city"), font=kw.get("font"))
        elif role == "badge":
            A.paint_badge(canvas, box, t, rng, dark)
        elif role == "none":
            pass
        else:
            raise KeyError(role)


# =====================================================================================================
# custom compositions
# =====================================================================================================


def fn_sunset(canvas: Image.Image, src, an, t, rng, dark):
    """Full-bleed Jadran sunset tee (replaces miami_palm_sunset_tee)."""
    W, H = canvas.size
    stops = [(0.0, (36, 84, 138)), (0.20, (82, 136, 186)), (0.38, (244, 170, 98)), (0.52, (255, 212, 138)),
             (0.552, (255, 238, 196)), (0.575, (30, 122, 182)), (0.76, (16, 90, 150)), (1.0, (8, 50, 96))]
    grad = Image.new("RGBA", (1, H))
    px = grad.load()
    for y in range(H):
        f = y / max(1, H - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= f <= stops[i + 1][0]:
                f0, c0 = stops[i]
                f1, c1 = stops[i + 1]
                k = (f - f0) / max(1e-6, f1 - f0)
                px[0, y] = tuple(int(round(c0[j] + (c1[j] - c0[j]) * k)) for j in range(3)) + (255,)
                break
    canvas.paste(grad.resize((W, H), Image.BILINEAR), (0, 0))
    d = ImageDraw.Draw(canvas)
    # sun + reflection
    cx, cy, rad = W * 0.5, H * 0.555, H * 0.095
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=A.rgba((255, 240, 190)))
    for i in range(5):
        yy = cy + rad * 0.3 + i * H * 0.018
        ww = rad * (1.4 - i * 0.18)
        d.rectangle([cx - ww, yy, cx + ww, yy + H * 0.006], fill=A.rgba((255, 226, 160)))
    A.draw_checkers(canvas, (0, H * 0.585, W, H * 0.665), 16, 2, t["p1"], t["p2"])
    d.rectangle([0, H * 0.578, W, H * 0.585], fill=A.rgba(A.NAVY))
    d.rectangle([0, H * 0.665, W, H * 0.672], fill=A.rgba(A.NAVY))
    A.fit_text(canvas, "HRVATSKA", (W * 0.07, H * 0.085, W * 0.93, H * 0.275), A.F_IMPACT, A.rgba(A.WHITE),
               stroke_fill=A.rgba(A.NAVY), stroke_frac=0.05, tracking=0.12, pad=0.02)
    A.paste_fit(canvas, A.asset("flags:hns_grb.png"), (W * 0.39, H * 0.305, W * 0.61, H * 0.562), pad=0.0)
    A.fit_text(canvas, "JADRAN", (W * 0.14, H * 0.70, W * 0.86, H * 0.82), A.F_IMPACT, A.rgba(A.WHITE),
               stroke_fill=A.rgba((8, 50, 96)), stroke_frac=0.04, tracking=0.34, pad=0.02)
    A.fit_text(canvas, "CROATIA", (W * 0.24, H * 0.845, W * 0.76, H * 0.925), A.F_BOLD, A.rgba((255, 228, 165)),
               tracking=0.36, pad=0.02)


def tile_canvas(W, H, cols, rows, c1, c2, bg=None, line=None):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0) if bg is None else A.rgba(bg))
    A.draw_checkers(canvas, (0, 0, W, H), cols, rows, c1, c2)
    if line is not None:
        d = ImageDraw.Draw(canvas)
        cw, ch = W / cols, H / rows
        for i in range(cols + 1):
            d.line([(i * cw, 0), (i * cw, H)], fill=A.rgba(line), width=max(1, int(W / 256)))
        for j in range(rows + 1):
            d.line([(0, j * ch), (W, j * ch)], fill=A.rgba(line), width=max(1, int(W / 256)))
    return canvas


def monogram_tile(W, H):
    """Croatian 'HR' monogram tile (replaces louis_vuitton_monogram_tile)."""
    bgc, gold = (56, 40, 26), (214, 178, 92)
    canvas = Image.new("RGBA", (W, H), A.rgba(bgc))
    hw, hh = W // 2, H // 2
    A.fit_text(canvas, "HR", (0, 0, hw, hh), A.F_SERIF_B, A.rgba(gold), pad=0.12)
    A.fit_text(canvas, "HR", (hw, hh, W, H), A.F_SERIF_B, A.rgba(gold), pad=0.12)
    for (ox, oy) in ((hw, 0), (0, hh)):
        s = hw * 0.56
        x0 = ox + (hw - s) / 2
        y0 = oy + (hh - s) / 2
        A.draw_checkers(canvas, (x0, y0, x0 + s, y0 + s), 3, 3, gold, bgc)
        ImageDraw.Draw(canvas).rectangle([x0, y0, x0 + s, y0 + s], outline=A.rgba(gold), width=max(2, W // 100))
    # small diamonds between cells
    d = ImageDraw.Draw(canvas)
    for (cx, cy) in ((hw, hh), (0, 0), (W, 0), (0, H), (W, H)):
        rr = W * 0.035
        d.polygon([(cx, cy - rr), (cx + rr, cy), (cx, cy + rr), (cx - rr, cy)], fill=A.rgba(gold))
    return canvas


# ---- sneaker recolours (shoes, pixel-level) ---------------------------------------------------------

def _sneaker_base(src_img: Image.Image, mode: str, checker_cols: int = 8, checker_h: int | None = None):
    a = np.asarray(src_img.convert("RGBA")).astype(np.float32)
    H, W = a.shape[:2]
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    mx = a[..., :3].max(-1)
    mn = a[..., :3].min(-1)
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    sat = mx - mn
    yy, xx = np.mgrid[0:H, 0:W]
    cw = W / checker_cols
    chh = (checker_h or W) / checker_cols
    chk = ((xx // cw).astype(int) + (yy // chh).astype(int)) % 2 == 1
    out = a.copy()
    red = np.array([227, 6, 19], np.float32)
    white = np.array([255, 255, 255], np.float32)
    blue = np.array([16, 58, 140], np.float32)
    navy_dark = np.array([22, 34, 66], np.float32)
    chk_rw = np.where(chk[..., None], red, white)
    chk_bw = np.where(chk[..., None], blue, white)
    if mode == "croatia":  # white panels -> red/white checkers, darks -> navy
        white_m = (luma > 188) & (sat < 50) & (al > 128)
        out[white_m, :3] = chk_rw[white_m]
        dark_m = (luma < 64) & (al > 128)
        out[dark_m, :3] = np.clip((luma / 64.0)[dark_m, None] * np.array([46, 78, 140], np.float32) + 8, 0, 255)
    elif mode == "croatia_blue":  # white -> blue/white checkers, darks -> dark navy
        white_m = (luma > 188) & (sat < 50) & (al > 128)
        out[white_m, :3] = chk_bw[white_m]
        dark_m = (luma < 64) & (al > 128)
        out[dark_m, :3] = np.clip((luma / 64.0)[dark_m, None] * np.array([30, 52, 104], np.float32) + 6, 0, 255)
    elif mode == "chicago":  # red stays red, white -> red/white checkers, darks -> navy
        red_m = (r > 115) & (r - g > 50) & (r - b > 50) & (al > 128)
        out[red_m, :3] = np.clip((0.45 + 0.55 * np.clip(luma / 190.0, 0, 1))[red_m, None] * red, 0, 255)
        white_m = (~red_m) & (luma > 200) & (sat < 42) & (al > 128)
        out[white_m, :3] = chk_rw[white_m]
        dark_m = (~red_m) & (luma < 64) & (al > 128)
        out[dark_m, :3] = np.clip((luma / 64.0)[dark_m, None] * np.array([46, 78, 140], np.float32) + 8, 0, 255)
    elif mode == "hightop":  # white -> checkers (theme decides), purple sole -> navy
        purple = (b > r + 22) & (b > 85) & (al > 128)
        out[purple, :3] = np.clip((0.40 + 0.60 * np.clip(luma / 190.0, 0, 1))[purple, None] * blue, 0, 255)
        pink = (~purple) & (r > b + 25) & (r > g + 40) & (luma < 170) & (luma > 70) & (al > 128)
        out[pink, :3] = np.clip((0.55 + 0.45 * luma / 190.0)[pink, None] * red, 0, 255)
        white_m = (~purple) & (~pink) & (luma > 196) & (sat < 48) & (al > 128)
        out[white_m, :3] = chk_rw[white_m] if checker_cols >= 0 else chk_bw[white_m]
        dark_m = (~purple) & (~pink) & (luma < 75) & (sat < 70) & (al > 128)
        out[dark_m, :3] = navy_dark
    elif mode == "red_gold":  # black/yellow sneaker -> navy/red
        yel = (r > 150) & (g > 125) & (b < 130) & (r - b > 60) & (al > 128)
        out[yel, :3] = np.clip((0.55 + 0.45 * np.clip(luma / 200.0, 0, 1))[yel, None] * red, 0, 255)
        dark_m = (~yel) & (luma < 85) & (al > 128)
        out[dark_m, :3] = np.clip((0.5 + 0.5 * (luma / 85.0))[dark_m, None] * np.array([40, 56, 100], np.float32), 0, 255)
    elif mode == "grayscale_blue":  # white sneaker poster: only whites -> checkers
        white_m = (luma > 224) & (sat < 26) & (al > 128)
        out[white_m, :3] = chk_rw[white_m]
    elif mode == "white_keep":  # keep white sneaker, only darks -> soft navy
        dark_m = (luma < 70) & (sat < 80) & (al > 128)
        out[dark_m, :3] = np.clip((luma / 70.0)[dark_m, None] * np.array([44, 58, 100], np.float32) + 8, 0, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def _patch_box(canvas: Image.Image, nb, color, text=None, font=None, vtext=False, tcol=A.WHITE, pad=0.12):
    W, H = canvas.size
    box = (nb[0] * W, nb[1] * H, nb[2] * W, nb[3] * H)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=max(2, int(min(x1 - x0, y1 - y0) * 0.14)),
                                             fill=A.rgba(color))
    if text:
        if vtext:
            A.fit_text_vertical(canvas, text, box, font or A.F_IMPACT, A.rgba(tcol), tracking=0.04, pad=pad)
        else:
            A.fit_text(canvas, text, box, font or A.F_IMPACT, A.rgba(tcol), tracking=0.05, pad=pad)


def shoe_057(canvas, src, an, t, rng, dark):
    """White canvas STARTAS sneaker: keep white upper, replace swooshes with checker side stripe + STARTAS wordmark,
    swap the three NIKE labels for STARTAS labels."""
    base = _sneaker_base(src, "white_keep")
    canvas.paste(base, (0, 0))
    W, H = canvas.size
    d = ImageDraw.Draw(canvas)
    panel = (242, 242, 242, 255)
    # erase big vertical swoosh -> checkered side stripe
    d.rectangle([int(0.146 * W), int(0.235 * H), int(0.286 * W), int(0.535 * H)], fill=panel)
    sb = (0.158 * W, 0.250 * H, 0.276 * W, 0.520 * H)
    A.draw_checkers(canvas, sb, 2, 4, A.RED, A.WHITE)
    d.rectangle([sb[0], sb[1], sb[2] - 1, sb[3] - 1], outline=A.rgba((22, 34, 66)), width=max(2, W // 200))
    # erase bottom swoosh -> red STARTAS wordmark print
    d.rectangle([int(0.474 * W), int(0.742 * H), int(0.806 * W), int(0.884 * H)], fill=panel)
    A.fit_text(canvas, "STARTAS", (0.486 * W, 0.752 * H, 0.794 * W, 0.872 * H), A.F_IMPACT, A.rgba(A.RED),
               tracking=0.06, pad=0.04)
    dark_fill = (44, 44, 46)
    _patch_box(canvas, (0.762, 0.296, 0.888, 0.460), dark_fill, "STARTAS", vtext=True, pad=0.06)
    _patch_box(canvas, (0.572, 0.452, 0.682, 0.538), dark_fill, "STARTAS", pad=0.05)
    _patch_box(canvas, (0.662, 0.570, 0.820, 0.695), dark_fill, "STARTAS", pad=0.08)


def shoe_050_chicago(canvas, src, an, t, rng, dark):
    canvas.paste(_sneaker_base(src, "chicago", checker_cols=10), (0, 0))


def shoe_033(canvas, src, an, t, rng, dark, blue=False):
    canvas.paste(_sneaker_base(src, "hightop", checker_cols=(-8 if blue else 8)), (0, 0))


def shoe_050_black_yellow(canvas, src, an, t, rng, dark):
    base = _sneaker_base(src, "red_gold")
    canvas.paste(base, (0, 0))
    _patch_box(canvas, (0.535, 0.055, 0.622, 0.152), (26, 26, 28), "BOROVO", font=A.F_BLACK, pad=0.08)


def shoe_050_wall_prop(canvas, src, an, t, rng, dark):
    base = _sneaker_base(src, "grayscale_blue", checker_cols=14)
    canvas.paste(base, (0, 0))
    _patch_box(canvas, (0.538, 0.078, 0.615, 0.140), (26, 26, 28), "STARTAS", pad=0.08)


# =====================================================================================================
# JERSEYS
# =====================================================================================================

JERSEY_SKIP = {
    "league_2a9efa_relief": "BC5 normal map (relief)",
    "dolphins_hang_jersey_f_relief": "normal map (relief)",
    "dolphins_hang_jersey_m_relief": "normal map (relief)",
    "miami_heat_4aa07d_relief": "BC5 normal map (relief)",
    "miami_heat_4aa07d_gloss": "gloss map (non-colour)",
    "miami_heat_667c12_relief": "BC5 normal map (relief)",
    "miami_heat_7bade5_relief": "BC5 normal map (relief)",
    "miami_marlins_090a71_relief": "normal map (relief, BC7)",
    "miami_marlins_2e0d11_relief": "BC5 normal map (relief)",
    "miami_marlins_6e60e7_relief": "BC5 normal map (relief)",
    "miami_marlins_700240_relief": "BC5 normal map (relief)",
    "miami_marlins_c0f89d_relief": "BC5 normal map (relief)",
    "miami_marlins_jersey_chest_relief": "BC5 normal map (relief)",
    "instagram_dont_follow_tee_gloss": "gloss map (non-colour)",
}

JERSEY_SPECIAL = {
    "heat_hang_jersey": dict(theme="CROATIA", bg="white", design="Hrvatska domaća: MODRIĆ 10 na šahovnici, grb HNS, CROATIA, Croatia osiguranje", ops=[
        ("wordmark", (0.025, 0.05, 0.565, 0.165), dict(text="MODRIĆ", tracking=0.12)),
        ("checkers", (0.04, 0.22, 0.59, 0.765), dict(cols=4, rows=4)),
        ("numtext", (0.105, 0.265, 0.525, 0.72), dict(text="10")),
        ("vwordmark", (0.61, 0.03, 0.885, 0.60), dict(text="CROATIA")),
        ("crest", (0.625, 0.615, 0.885, 0.845), dict(which=0)),
        ("sponsor", (0.585, 0.845, 1.0, 0.975), dict(key="brands:osiguranje/croatia_osiguranje.jpg", pad=0.02)),
        ("crest", (0.03, 0.795, 0.175, 0.98), dict(which=2)),
        ("wordmark", (0.185, 0.83, 0.59, 0.965), dict(text="HRVATSKA", tracking=0.10)),
    ]),
    "dolphins_hang_jersey_m": dict(theme="DINAMO", bg="white", design="Dinamo Zagreb: PETKOVIĆ 9, grb GNK Dinamo, DINAMO ZAGREB + karo trake", ops=[
        ("checkers", (0.02, 0.03, 0.16, 0.50), dict(cols=2, rows=10)),
        ("crest", (0.012, 0.03, 0.168, 0.215), dict(which=0)),
        ("vwordmark", (0.25, 0.02, 0.57, 0.985), dict(text="DINAMO ZAGREB", tracking=0.04)),
        ("wordmark", (0.61, 0.105, 0.975, 0.25), dict(text="PETKOVIĆ", tracking=0.10)),
        ("number", (0.635, 0.30, 0.955, 0.90), dict(text="9")),
        ("checkers", (0.02, 0.56, 0.16, 0.98), dict(cols=2, rows=10)),
    ]),
    "dolphins_hang_a": dict(theme="HAJDUK", bg="white", design="Hajduk Split: LIVAJA 9, grb HNK Hajduk, HAJDUK SPLIT", ops=[
        ("crest", (0.13, 0.24, 0.37, 0.48), dict(which=0)),
        ("number", (0.055, 0.44, 0.445, 0.975), dict(text="9")),
        ("vwordmark", (0.495, 0.185, 0.74, 0.995), dict(text="HAJDUK SPLIT", tracking=0.04)),
    ]),
    "dolphins_hang_b": dict(theme="RIJEKA", bg="white", design="Rijeka: KOVAČIĆ 10, grb HNK Rijeka, HNK RIJEKA", ops=[
        ("crest", (0.13, 0.24, 0.37, 0.48), dict(which=0)),
        ("number", (0.055, 0.44, 0.445, 0.975), dict(text="10")),
        ("vwordmark", (0.495, 0.185, 0.74, 0.995), dict(text="HNK RIJEKA", tracking=0.04)),
    ]),
    "dolphins_hang_jersey_w": dict(theme="CROATIA", bg="white", design="Hrvatska ženska: HRVATSKA + šahovnica 07 + CROATIA", ops=[
        ("band", (0.0, 0.0, 1.0, 0.095), dict(style="checkers", cols=16, rows=2)),
        ("wordmark", (0.05, 0.10, 0.95, 0.37), dict(text="HRVATSKA", tracking=0.08)),
        ("checkers", (0.11, 0.40, 0.89, 0.80), dict(cols=6, rows=3)),
        ("numtext", (0.17, 0.43, 0.83, 0.77), dict(text="07")),
        ("wordmark", (0.05, 0.84, 0.95, 0.98), dict(text="CROATIA", tracking=0.25)),
    ]),
    "marlins_hang_jersey": dict(theme="HAJDUK", bg="fill", design="Hajduk Split plava varijanta: grb, HAJDUK, 10 i 9", ops=[
        ("band", (0.0, 0.0, 1.0, 0.028), dict(style="checkers", cols=16, rows=1)),
        ("crest", (0.05, 0.05, 0.37, 0.42), dict(which=0)),
        ("wordmark", (0.39, 0.09, 0.96, 0.37), dict(text="HAJDUK", tracking=0.08)),
        ("band", (0.0, 0.445, 1.0, 0.490), dict(style="checkers", cols=20, rows=1)),
        ("numtext", (0.08, 0.52, 0.46, 0.965), dict(text="10")),
        ("numtext", (0.52, 0.52, 0.90, 0.965), dict(text="9")),
    ]),
    "inter_miami_messi10_kit": dict(theme="CROATIA", bg="black", design="Crna majica MODRIĆ 10 + grb HNS, šahovnica, INA", ops=[
        ("wordmark", (0.02, 0.375, 0.375, 0.46), dict(text="MODRIĆ", tracking=0.10)),
        ("numtext", (0.02, 0.47, 0.375, 0.74), dict(text="10")),
        ("crest", (0.765, 0.115, 0.905, 0.255), dict(which=0)),
        ("logo", (0.245, 0.27, 0.38, 0.41), dict(key="flags:sahovnica.png")),
        ("sponsor", (0.012, 0.29, 0.155, 0.37), dict(key="brands:gorivo/ina.svg")),
    ]),
    "harley_davidson_florida_jacket": dict(theme="CROATIA", bg="black", design="Bikerska jakna: HRVATSKA, grb RH, CROATIA, pleter", ops=[
        ("wordmark", (0.08, 0.09, 0.92, 0.235), dict(text="HRVATSKA", tracking=0.14)),
        ("logo", (0.29, 0.26, 0.71, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.14, 0.67, 0.86, 0.81), dict(text="CROATIA", tracking=0.30)),
        ("band", (0.12, 0.845, 0.88, 0.925), dict(style="pleter")),
    ]),
    "heat_hang_tank": dict(theme="CROATIA", bg="white", design="Bijela tank majica: HRVATSKA, šahovnica, grb HNS, Jamnica", ops=[
        ("wordmark", (0.07, 0.09, 0.93, 0.30), dict(text="HRVATSKA", tracking=0.12)),
        ("band", (0.07, 0.345, 0.93, 0.425), dict(style="checkers", cols=12, rows=2)),
        ("crest", (0.35, 0.49, 0.65, 0.83), dict(which=0)),
        ("sponsor", (0.22, 0.865, 0.78, 0.965), dict(key="brands:hrana_pice/jamnica.png")),
    ]),
    "heat_hang_flame": dict(theme="CROATIA", bg="white", design="HRVATSKA + grb HNS + šahovnica", ops=[
        ("wordmark", (0.07, 0.04, 0.93, 0.22), dict(text="HRVATSKA", tracking=0.12)),
        ("crest", (0.24, 0.25, 0.76, 0.74), dict(which=0)),
        ("band", (0.08, 0.82, 0.92, 0.94), dict(style="checkers", cols=12, rows=2)),
    ]),
    "dolphins_cap": dict(theme="DINAMO", bg="white", design="Dinamo kapa: grb + DINAMO ZAGREB + karo traka", ops=[
        ("crest", (0.545, 0.11, 0.985, 0.86), dict(which=0)),
        ("wordmark", (0.025, 0.15, 0.575, 0.43), dict(text="DINAMO", tracking=0.06)),
        ("wordmark", (0.025, 0.55, 0.575, 0.80), dict(text="ZAGREB", tracking=0.10)),
        ("band", (0.0, 0.90, 0.57, 0.995), dict(style="checkers", cols=8, rows=2)),
    ]),
    "marlins_script": dict(theme="CROATIA", bg="white", design="Script 'Croatia' + grb HNS", ops=[
        ("wordmark", (0.09, 0.07, 0.91, 0.68), dict(text="Croatia", font=A.F_SCRIPT, tracking=0.0, accent_bar=True)),
        ("crest", (0.375, 0.64, 0.625, 0.975), dict(which=0)),
    ]),
    "miami_marlins_beckett21_back": dict(theme="CROATIA", bg="white", design="Leđa: KOVAČIĆ 21 na šahovnici + Croatia osiguranje", ops=[
        ("checkers", (0.015, 0.11, 0.43, 0.985), dict(cols=3, rows=6)),
        ("wordmark", (0.55, 0.105, 1.0, 0.30), dict(text="KOVAČIĆ", tracking=0.10)),
        ("checkers", (0.575, 0.325, 0.985, 0.66), dict(cols=3, rows=3)),
        ("numtext", (0.61, 0.35, 0.95, 0.635), dict(text="21")),
        ("sponsor", (0.55, 0.72, 0.99, 0.80), dict(key="brands:osiguranje/croatia_osiguranje.jpg")),
        ("band", (0.38, 0.845, 0.62, 0.93), dict(style="checkers", cols=4, rows=2)),
    ]),
    "nike_basketball_print": dict(theme="CROATIA", bg="white", design="HRVATSKA KOŠARKA: grb HNS na šahovnici, pleter", ops=[
        ("wordmark", (0.07, 0.045, 0.93, 0.27), dict(text="HRVATSKA", tracking=0.12)),
        ("checkers", (0.28, 0.30, 0.72, 0.68), dict(cols=4, rows=4)),
        ("crest", (0.365, 0.345, 0.635, 0.635), dict(which=0)),
        ("wordmark", (0.10, 0.715, 0.90, 0.82), dict(text="KOŠARKA", tracking=0.22)),
        ("band", (0.10, 0.86, 0.90, 0.935), dict(style="pleter")),
    ]),
    "adidas_originals_print": dict(theme="CROATA", bg="white", design="CROATA tonalni print (sivo na bijelo)", ops=[
        ("wordmark", (0.10, 0.30, 0.90, 0.60), dict(text="CROATA", font=A.F_BOOK, tracking=0.16, fill=(203, 203, 203))),
        ("wordmark", (0.26, 0.62, 0.74, 0.72), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.35, fill=(212, 212, 212))),
    ]),
    "adidas_tee_print_1": dict(theme="CROATA", bg="white", design="CROATA tonalni print", ops=[
        ("wordmark", (0.10, 0.35, 0.90, 0.63), dict(text="CROATA", font=A.F_BOOK, tracking=0.12, fill=(205, 205, 205))),
    ]),
    "adidas_tee_print_2": dict(theme="CROATA", bg="white", design="ARENA tonalni print", ops=[
        ("wordmark", (0.10, 0.36, 0.90, 0.62), dict(text="ARENA", font=A.F_BLACK, tracking=0.14, fill=(208, 208, 208))),
    ]),
    "adidas_tee_print_3": dict(theme="CROATA", bg="white", design="HRVATSKA tonalni print", ops=[
        ("wordmark", (0.08, 0.36, 0.92, 0.62), dict(text="HRVATSKA", font=A.F_IMPACT, tracking=0.08, fill=(205, 205, 205))),
    ]),
    "uniqlo_label": dict(theme="CROATA", bg="white", design="CROATA crvena etiketa (umjesto UNIQLO)", ops=[
        ("bar", (0.22, 0.11, 0.78, 0.89), dict(color=(200, 16, 46))),
        ("wordmark", (0.235, 0.36, 0.765, 0.64), dict(text="CROATA", font=A.F_BOOK_BI, tracking=0.04, fill=(255, 255, 255))),
    ]),
    "inter_miami_heron_tee": dict(theme="RIJEKA", bg="black", design="HNK Rijeka grb + HNK RIJEKA", ops=[
        ("crest", (0.13, 0.06, 0.87, 0.77), dict(which=0)),
        ("wordmark", (0.14, 0.80, 0.86, 0.94), dict(text="HNK RIJEKA", tracking=0.14)),
    ]),
    "um_hurricanes_tee": dict(theme="CROATIA", bg="black", design="HRVATSKA + šahovnica + CROATIA", ops=[
        ("wordmark", (0.07, 0.13, 0.93, 0.34), dict(text="HRVATSKA", tracking=0.14)),
        ("logo", (0.29, 0.37, 0.71, 0.71), dict(key="flags:sahovnica.png")),
        ("wordmark", (0.05, 0.75, 0.95, 0.88), dict(text="CROATIA", tracking=0.16)),
        ("band", (0.20, 0.895, 0.80, 0.95), dict(style="checkers", cols=8, rows=1)),
    ]),
    "instagram_dont_follow_tee": dict(theme="CROATIA", bg="black", design="VOLIM Hrvatsku + šahovnica (5 kockica)", ops=[
        ("wordmark", (0.18, 0.20, 0.82, 0.32), dict(text="VOLIM", tracking=0.22)),
        ("wordmark", (0.07, 0.345, 0.93, 0.56), dict(text="Hrvatsku", font=A.F_SCRIPT, tracking=0.0, fill=(255, 77, 109))),
        ("band", (0.09, 0.572, 0.91, 0.60), dict(style="checkers", cols=16, rows=1)),
        ("checkers", (0.105, 0.60, 0.245, 0.745), dict(cols=2, rows=2)),
        ("checkers", (0.267, 0.60, 0.407, 0.745), dict(cols=2, rows=2)),
        ("checkers", (0.436, 0.60, 0.570, 0.745), dict(cols=2, rows=2)),
        ("checkers", (0.599, 0.60, 0.739, 0.745), dict(cols=2, rows=2)),
        ("checkers", (0.761, 0.60, 0.901, 0.745), dict(cols=2, rows=2)),
    ]),
    "miami_heat_basketball_tee": dict(theme="CIBONA", bg="black", design="CIBONA ZAGREB košarkaška majica (roundel)", ops=[
        ("wordmark", (0.10, 0.09, 0.90, 0.25), dict(text="CIBONA", tracking=0.14)),
        ("crest", (0.20, 0.27, 0.80, 0.83), dict(which=0)),
        ("wordmark", (0.13, 0.84, 0.87, 0.94), dict(text="ZAGREB", tracking=0.28)),
    ]),
    "nike_hang_jacket_print": dict(theme="DINAMO", bg="fill", design="Dinamo jakna: grb + DINAMO", ops=[
        ("crest", (0.22, 0.09, 0.78, 0.63), dict(which=0)),
        ("wordmark", (0.07, 0.68, 0.93, 0.87), dict(text="DINAMO", tracking=0.12)),
    ]),
    "league_02574e": dict(theme="CROATIA", bg="black", design="HNL logo: grb HNS + HNL + šahovnica", ops=[
        ("crest", (0.295, 0.04, 0.72, 0.56), dict(which=0)),
        ("wordmark", (0.285, 0.585, 0.725, 0.80), dict(text="HNL", tracking=0.16)),
        ("band", (0.29, 0.835, 0.72, 0.95), dict(style="checkers", cols=4, rows=2)),
    ]),
    "miami_palm_sunset_tee": dict(theme="CROATIA", bg="custom", fn="sunset", design="Jadranski sunset: HRVATSKA, grb HNS, šahovnica, JADRAN"),
}

# tile specs: (theme, cols, rows, optional bg)
JERSEY_TILES = {
    "dolphins_hang_far_m": dict(theme="CROATIA", cols=2, rows=4, design="CROATIA šahovnica (far LOD)"),
    "dolphins_hang_far_w": dict(theme="CROATIA", cols=4, rows=4, design="CROATIA šahovnica (far LOD)"),
    "marlins_hang_pinstripes": dict(theme="CROATIA", cols=4, rows=4, design="Šahovnica tile 4x4 (umjesto pinstripes)"),
    "marlins_hang_pinstripes_b": dict(theme="DINAMO", cols=4, rows=4, design="Dinamo plavo-bijela karo tile 4x4"),
    "heat_hang_side_panel": dict(theme="CROATIA", cols=2, rows=4, design="Šahovnica bočni panel"),
    "miami_marlins_allover_black": dict(theme="DINAMO", cols=4, rows=4, c1=A.NAVY, c2=(6, 10, 24), design="Tamna plavo-crna karo allover"),
    "miami_marlins_allover_white": dict(theme="CROATIA", cols=4, rows=4, design="Crveno-bijela šahovnica allover"),
}

HEAT_CYCLE = ["CROATIA", "CIBONA", "VATRENI", "CROATIA", "DINAMO", "KK_SPLIT"]
DOLPH_CYCLE = ["DINAMO", "HAJDUK", "RIJEKA", "OSIJEK"]
MARLINS_CYCLE = ["HAJDUK", "RIJEKA", "OSIJEK", "DINAMO"]


def build_jersey_plan():
    plan = []
    names = sorted(n for (c, n) in INV if c == "jerseys")
    counters = {}
    for name in names:
        if name in JERSEY_SKIP:
            continue
        row = INV[("jerseys", name)]
        if name in JERSEY_TILES:
            sp = dict(JERSEY_TILES[name]); sp.update(cat="jerseys", name=name, mode="tile", rfo=row["file"])
            plan.append(sp); continue
        if name in JERSEY_SPECIAL:
            sp = dict(JERSEY_SPECIAL[name]); sp.update(cat="jerseys", name=name, rfo=row["file"])
            sp["mode"] = "custom" if sp.get("bg") == "custom" else "explicit"
            plan.append(sp); continue
        # generic
        fam = "other"
        for pre in ("miami_heat_", "miami_dolphins_", "miami_marlins_", "inter_miami_", "league_", "jersey_numbers", "jersey_words"):
            if name.startswith(pre):
                fam = pre
                break
        idx = counters.get(fam, 0)
        counters[fam] = idx + 1
        if fam == "miami_heat_":
            th = HEAT_CYCLE[idx % len(HEAT_CYCLE)]
        elif fam == "miami_dolphins_":
            th = DOLPH_CYCLE[idx % len(DOLPH_CYCLE)]
        elif fam == "miami_marlins_":
            th = MARLINS_CYCLE[idx % len(MARLINS_CYCLE)]
        elif fam == "inter_miami_":
            th = ["RIJEKA", "OSIJEK", "HAJDUK"][idx % 3]
        elif fam == "league_":
            th = ["CROATIA", "DINAMO", "VATRENI"][idx % 3]
        elif fam == "jersey_numbers":
            th = ["CROATIA", "DINAMO", "HAJDUK"][idx % 3]
        elif fam == "jersey_words":
            th = ["CROATIA", "DINAMO"][idx % 2]
        else:
            th = ["CROATIA", "DINAMO", "HAJDUK", "RIJEKA", "OSIJEK", "VATRENI", "CIBONA", "KK_SPLIT"][idx % 8]
        plan.append(dict(cat="jerseys", name=name, mode="generic", theme=th, rfo=row["file"], prefer_numbers=1,
                         design=None, fam=fam))
    return plan


# =====================================================================================================
# STREETWEAR
# =====================================================================================================


def _b(brand, box=(0.14, 0.30, 0.86, 0.70)):
    return [("brand", box, dict(brand=brand))]


def _generic_sw(theme, bg=None, **kw):
    d = dict(mode="generic", theme=theme)
    if bg:
        d["bg"] = bg
    d.update(kw)
    return d


def _explicit_sw(theme, bg, ops, design="", **kw):
    d = dict(mode="explicit", theme=theme, bg=bg, ops=ops, design=design)
    d.update(kw)
    return d


GOLD = (232, 196, 106)


def _jadro_ops(box=(0.06, 0.28, 0.94, 0.56), sub=None):
    ops = [("wordmark", box, dict(text="JADROLINJA", tracking=0.04))]
    if sub:
        ops.append(("wordmark", (box[0] + 0.08, 0.58, box[2] - 0.08, 0.68), dict(text=sub, tracking=0.22)))
        ops.append(("band", (box[0] + 0.12, 0.72, box[2] - 0.12, 0.80), dict(style="checkers", cols=8, rows=2)))
    else:
        ops.append(("band", (box[0] + 0.10, 0.64, box[2] - 0.10, 0.74), dict(style="checkers", cols=8, rows=2)))
    return ops


# --- named sports / US-college prints replaced by Croatian club prints (generic sheet engine)
SW_GENERIC = {
    "inter_miami_crest": ("HAJDUK", None),
    "miami_dolphins_player_tee": ("DINAMO", "black"),
    "miami_florida_tee": ("CROATIA", "black"),
    "miami_heat_champions_tee": ("CIBONA", "black"),
    "los_angeles_lakers_1": ("CIBONA", "black"), "los_angeles_lakers_2": ("CIBONA", "black"),
    "los_angeles_lakers_3": ("CIBONA", "black"), "los_angeles_lakers_back": ("CIBONA", "black"),
    "los_angeles_lakers_cap": ("CIBONA", "black"),
    "los_angeles_dodgers_1": ("KK_SPLIT", "black"), "los_angeles_dodgers_2": ("KK_SPLIT", "black"),
    "los_angeles_dodgers_3": ("KK_SPLIT", "black"), "los_angeles_dodgers_4": ("KK_SPLIT", "black"),
    "new_york_mets_1": ("DINAMO", "black"), "new_york_mets_2": ("DINAMO", "black"), "new_york_mets_3": ("DINAMO", "black"),
    "new_york_mets_4": ("DINAMO", "black"), "new_york_mets_5": ("DINAMO", "black"), "new_york_giants": ("DINAMO", "black"),
    "florida_state_seminoles_1": ("OSIJEK", "black"), "florida_state_seminoles_2": ("OSIJEK", "black"),
    "florida_state_university": ("OSIJEK", "black"),
    "university_of_miami_tee": ("CROATIA", "black"),
    "brooklyn_varsity": ("DINAMO", "black"),
    "fubu_five_star": ("VATRENI", "black"), "fubu_front": ("VATRENI", "black"), "fubu_jersey_19": ("CROATIA", "black"),
    "fubu_label": ("VATRENI", "black"), "fubu_label_navy": ("VATRENI", "black"), "fubu_navy": ("VATRENI", "black"),
    "fubu_red": ("VATRENI", "black"),
    "tommy_hilfiger_flag": ("VATRENI", "black"), "tommy_hilfiger_flag_patch": ("VATRENI", "black"),
    "tommy_hilfiger_line": ("CROATIA", "black"), "tommy_hilfiger_new_york": ("CROATIA", "black"),
    "tommy_hilfiger_small": ("CROATIA", "black"), "tommy_hilfiger_tags": ("CROATIA", "black"),
    "tommy_jeans_flag": ("VATRENI", "black"),
    "white_castle_tee": ("CROATIA", "black"), "white_castle_tee_2": ("CROATIA", "black"),
    "checkers_tee": ("VATRENI", "black"),
    "harley_davidson_1": ("CROATIA", "black"), "harley_davidson_2": ("CROATIA", "black"),
    "harley_davidson_dark": ("CROATIA", "black"), "harley_davidson_grey": ("CROATIA", "black"),
}

SW_SPECIAL = {
    # ---------------- Croatian clothing / sportswear brands
    "adidas_heat_basics": _explicit_sw("CROATA", "black", _b("ARENA", (0.08, 0.30, 0.92, 0.70)), "ARENA sportski print (umjesto adidas)"),
    "supreme_box_logo": _explicit_sw("CROATA", "black", _b("CROATA_BOX", (0.14, 0.32, 0.86, 0.68)), "CROATA box logo (umjesto Supreme)"),
    "supreme_chest_box": _explicit_sw("CROATA", "black", _b("CROATA_BOX", (0.16, 0.40, 0.84, 0.60)), "CROATA box logo na prsima"),
    "supreme_shorts_02": _explicit_sw("CROATA", "black", _b("CROATA_BOX", (0.15, 0.41, 0.85, 0.59)), "CROATA box logo na kratkim hlačama"),
    "stussy_07": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.10, 0.30, 0.90, 0.68)), "Croata script print"),
    "stussy_racer": _explicit_sw("CROATA", "black", _b("RIMAC", (0.10, 0.30, 0.90, 0.70)), "RIMAC AUTOMOBILI print"),
    "stussy_script_7": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.10, 0.32, 0.90, 0.66)), "Croata script print"),
    "stussy_waistband": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.06, 0.38, 0.94, 0.50), dict(text="CROATA", font=A.F_BOOK, tracking=0.30, fill=GOLD)),
        ("band", (0.08, 0.55, 0.92, 0.62), dict(style="checkers", cols=12, rows=2)),
        ("wordmark", (0.06, 0.66, 0.94, 0.76), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.40, fill=GOLD)),
    ], "CROATA pojasni print"),
    "guess_dark": _explicit_sw("CROATA", "black", _b("CROATA", (0.08, 0.32, 0.92, 0.68)), "CROATA wordmark"),
    "guess_light": _explicit_sw("CROATA", "black", _b("CROATA", (0.08, 0.32, 0.92, 0.68)), "CROATA wordmark"),
    "ferragamo_desert_race": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.07, 0.32, 0.93, 0.66)), "Croata script (umjesto Ferragamo)"),
    "ferragamo_desert_race_red": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.07, 0.32, 0.93, 0.66)), "Croata script"),
    "ferragamo_gold": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.08, 0.32, 0.92, 0.66)), "Croata script"),
    "ferragamo_white": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.08, 0.32, 0.92, 0.66)), "Croata script"),
    "salvatore_ferragamo": _explicit_sw("CROATA", "black", _b("CROATA_SCRIPT", (0.07, 0.33, 0.93, 0.65)), "Croata script"),
    "nike_021bed": _explicit_sw("CROATA", "black", _b("STARTAS", (0.13, 0.27, 0.87, 0.73)), "STARTAS print (umjesto Nike)"),
    "nike_26bbe7": _explicit_sw("CROATA", "black", _b("ARENA", (0.14, 0.22, 0.86, 0.55)) + [
        ("band", (0.14, 0.66, 0.86, 0.76), dict(style="checkers", cols=8, rows=2))], "ARENA print + šahovnica"),
    "nike_43cb27": _explicit_sw("CROATA", "black", [
        ("logo", (0.04, 0.28, 0.44, 0.50), dict(key="brands:odjeca_sport/sport_vision.svg")),
        ("logo", (0.56, 0.50, 0.96, 0.74), dict(key="brands:odjeca_sport/sport_vision.svg"))], "Sport Vision logotipi (2x)"),
    "nike_551e53": _explicit_sw("CROATA", "black", _b("ARENA", (0.10, 0.30, 0.90, 0.68)), "ARENA print"),
    "nike_c246cc": _explicit_sw("CROATA", "black", [
        ("checkers", (0.0, 0.08, 1.0, 0.58), dict(cols=6, rows=2)),
        ("wordmark", (0.14, 0.64, 0.86, 0.92), dict(text="CROATIA", tracking=0.18))], "CROATIA sleeve tape + šahovnica"),
    "nike_sleeve_tape": _explicit_sw("CROATA", "black", [
        ("checkers", (0.0, 0.10, 1.0, 0.50), dict(cols=5, rows=2)),
        ("wordmark", (0.08, 0.56, 0.92, 0.88), dict(text="HRVATSKA", tracking=0.12))], "HRVATSKA sleeve tape + šahovnica"),
    "ducati_jacket": _explicit_sw("CROATA", "black", _b("RIMAC", (0.12, 0.26, 0.88, 0.58)) + [
        ("band", (0.18, 0.66, 0.82, 0.78), dict(style="checkers", cols=8, rows=2))], "RIMAC jakna print"),
    "ducati_panigale": _explicit_sw("CROATA", "black", _b("RIMAC_NEVERA", (0.08, 0.26, 0.92, 0.72)), "RIMAC NEVERA print"),
    "harley_davidson_eagle": _explicit_sw("CROATIA", "black", [
        ("logo", (0.22, 0.06, 0.78, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.12, 0.72, 0.88, 0.86), dict(text="CROATIA", tracking=0.25))], "Grb RH + CROATIA (biker print)"),
    # ---------------- luxury prints -> Croata / grb / pleter / HR monogram
    "gucci_gg_crest": _explicit_sw("CROATA", "black", [
        ("logo", (0.24, 0.07, 0.76, 0.56), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.20, 0.60, 0.80, 0.74), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD)),
        ("wordmark", (0.26, 0.76, 0.74, 0.86), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.35, fill=GOLD))], "Grb RH + CROATA ZAGREB zlatni print"),
    "gucci_medallion": _explicit_sw("CROATA", "black", [
        ("logo", (0.22, 0.06, 0.78, 0.62), dict(key="flags:sahovnica.png")),
        ("wordmark", (0.22, 0.66, 0.78, 0.80), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD))], "Šahovnica + CROATA zlatni print"),
    "gucci_tiger": _explicit_sw("CROATA", "black", [
        ("logo", (0.16, 0.07, 0.84, 0.66), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.12, 0.735, 0.88, 0.88), dict(text="HRVATSKA", tracking=0.20, fill=GOLD))], "Grb RH + HRVATSKA zlatni print"),
    "gucci_tiger_medallion": _explicit_sw("CROATA", "black", [
        ("logo", (0.20, 0.06, 0.80, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.20, 0.69, 0.80, 0.83), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD))], "Grb RH + CROATA"),
    "gucci_web_flag": _explicit_sw("CROATA", "black", [
        ("band", (0.06, 0.16, 0.94, 0.28), dict(style="checkers", cols=8, rows=2)),
        ("wordmark", (0.12, 0.38, 0.88, 0.62), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD)),
        ("band", (0.06, 0.72, 0.94, 0.84), dict(style="checkers", cols=8, rows=2))], "CROATA + dvije šahovnica trake"),
    "gucci_wordmark_shirt": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.07, 0.32, 0.93, 0.62), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD)),
        ("band", (0.22, 0.70, 0.78, 0.78), dict(style="checkers", cols=6, rows=2))], "CROATA zlatni wordmark + šahovnica"),
    "chanel_dragon": _explicit_sw("CROATA", "black", [
        ("logo", (0.18, 0.06, 0.82, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.14, 0.71, 0.86, 0.88), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=(255, 255, 255)))], "Grb RH + CROATA bijeli print"),
    "balenciaga_globe": _explicit_sw("CROATIA", "black", [
        ("logo", (0.20, 0.06, 0.80, 0.66), dict(key="flags:sahovnica.png")),
        ("wordmark", (0.10, 0.73, 0.90, 0.89), dict(text="HRVATSKA", tracking=0.18))], "Šahovnica + HRVATSKA"),
    "versace_medusa_gold": _explicit_sw("CROATA", "black", [
        ("logo", (0.18, 0.07, 0.82, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.18, 0.70, 0.82, 0.84), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD)),
        ("wordmark", (0.30, 0.85, 0.70, 0.92), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.40, fill=GOLD))], "Grb RH + CROATA ZAGREB zlatni print"),
    "versace_medusa_pink": _explicit_sw("CROATA", "black", [
        ("logo", (0.18, 0.07, 0.82, 0.64), dict(key="flags:grb_hrvatske.svg")),
        ("wordmark", (0.18, 0.70, 0.82, 0.84), dict(text="CROATA", font=A.F_BOOK, tracking=0.18)),
        ("wordmark", (0.30, 0.85, 0.70, 0.92), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.40, fill=(255, 255, 255)))], "Grb RH + CROATA ZAGREB print"),
    "versace_medusa_coin": _explicit_sw("CROATA", "black", [
        ("logo", (0.20, 0.07, 0.80, 0.64), dict(key="flags:sahovnica.png")),
        ("wordmark", (0.20, 0.69, 0.80, 0.83), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=GOLD))], "Šahovnica + CROATA"),
    "versace_silk_print": _explicit_sw("CROATIA", "black", [
        ("checkers", (0.0, 0.0, 1.0, 1.0), dict(cols=6, rows=6)),
        ("logo", (0.36, 0.36, 0.64, 0.64), dict(key="flags:hns_grb.png"))], "Svila: šahovnica 6x6 + grb HNS"),
    "versace_neck_label": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.14, 0.40, 0.86, 0.60), dict(text="CROATA", font=A.F_BOOK, tracking=0.18)),
        ("wordmark", (0.28, 0.64, 0.72, 0.74), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.40, fill=GOLD))], "CROATA neck label"),
    "louis_vuitton_emblem": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.12, 0.05, 0.88, 0.58), dict(text="HR", font=A.F_SERIF_B, tracking=0.04, fill=GOLD)),
        ("wordmark", (0.22, 0.64, 0.78, 0.80), dict(text="CROATA", font=A.F_BOOK, tracking=0.20, fill=GOLD)),
        ("wordmark", (0.30, 0.82, 0.70, 0.90), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.40, fill=GOLD))], "HR monogram + CROATA (umjesto LV)"),
    "louis_vuitton_monogram": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.12, 0.06, 0.88, 0.56), dict(text="HR", font=A.F_SERIF_B, tracking=0.04, fill=GOLD)),
        ("logo", (0.38, 0.59, 0.62, 0.92), dict(key="flags:sahovnica.png"))], "HR monogram + šahovnica"),
    "louis_vuitton_window": _explicit_sw("CROATA", "white", [
        ("wordmark", (0.06, 0.28, 0.94, 0.56), dict(text="CROATA", font=A.F_BOOK, tracking=0.18, fill=(64, 46, 30))),
        ("wordmark", (0.24, 0.62, 0.76, 0.74), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.35, fill=(120, 92, 60))),
        ("band", (0.16, 0.80, 0.84, 0.86), dict(style="checkers", cols=10, rows=1))], "CROATA izlog (umjesto LV)"),
    "versace_silk_print_dup": None,
    # ---------------- workwear / boots
    "caterpillar_workwear": _explicit_sw("CROATA", "black", [
        ("logo", (0.16, 0.14, 0.84, 0.52), dict(key="brands:gorivo/ina.svg")),
        ("wordmark", (0.12, 0.60, 0.88, 0.76), dict(text="INA WORKWEAR", tracking=0.14)),
        ("band", (0.22, 0.80, 0.78, 0.86), dict(style="checkers", cols=6, rows=1))], "INA radna odjeća (umjesto Caterpillar)"),
    "timberland_camo_word": _explicit_sw("CROATA", "black", _b("BOROVO", (0.12, 0.30, 0.88, 0.70)), "BOROVO VUKOVAR print (umjesto Timberland)"),
    "timberland_script": _explicit_sw("CROATA", "black", _b("BOROVO", (0.10, 0.32, 0.90, 0.68)), "BOROVO VUKOVAR print"),
    "timberland_ship": _explicit_sw("CROATA", "black", _b("BOROVO", (0.12, 0.30, 0.88, 0.70)), "BOROVO VUKOVAR print"),
    "timberland_ship_faded": _explicit_sw("CROATA", "black", _b("BOROVO", (0.12, 0.30, 0.88, 0.70)), "BOROVO VUKOVAR print"),
    "timberland_patch": _explicit_sw("DINAMO", "#C89B5A", _b("BOROVO", (0.12, 0.22, 0.88, 0.78)), "BOROVO kožna zakrpa"),
    "timberland_leather_patch": _explicit_sw("DINAMO", "#C89B5A", _b("BOROVO", (0.12, 0.22, 0.88, 0.78)), "BOROVO kožna zakrpa"),
    "timberland_stitched_patch": _explicit_sw("CROATA", "#6B4A2B", _b("BOROVO", (0.10, 0.22, 0.90, 0.78)), "BOROVO našivena zakrpa"),
    # ---------------- beer / food
    "budweiser_tee": _explicit_sw("CROATA", "black", [("logo", (0.08, 0.24, 0.92, 0.76), dict(key="brands:hrana_pice/ozujsko.svg"))], "OŽUJSKO logo print (umjesto Budweiser)"),
    "budweiser_tee_2": _explicit_sw("CROATA", "black", [("logo", (0.08, 0.26, 0.92, 0.74), dict(key="brands:hrana_pice/ozujsko.svg"))], "OŽUJSKO logo print"),
    "coors_light_tee": _explicit_sw("CROATA", "black", [("logo", (0.08, 0.26, 0.92, 0.74), dict(key="brands:hrana_pice/karlovacko.png"))], "KARLOVAČKO logo print (umjesto Coors)"),
    "coors_light_tee_2": _explicit_sw("CROATA", "black", [("logo", (0.08, 0.28, 0.92, 0.72), dict(key="brands:hrana_pice/karlovacko.png"))], "KARLOVAČKO logo print"),
    "taco_bell_tee": _explicit_sw("CROATA", "black", [
        ("logo", (0.14, 0.26, 0.86, 0.62), dict(key="brands:hrana_pice/kras_2.png")),
        ("wordmark", (0.22, 0.66, 0.78, 0.80), dict(text="KRAŠ", tracking=0.30))], "KRAŠ print (umjesto Taco Bell)"),
    "taco_bell_uniform": _explicit_sw("CROATA", "black", [
        ("logo", (0.20, 0.26, 0.80, 0.60), dict(key="brands:hrana_pice/kras_2.png")),
        ("band", (0.08, 0.64, 0.92, 0.74), dict(style="checkers", cols=8, rows=2)),
        ("wordmark", (0.20, 0.78, 0.80, 0.90), dict(text="KRAŠ", tracking=0.30))], "KRAŠ uniforma"),
    "pollo_tropical_tee": _explicit_sw("CROATA", "black", [
        ("logo", (0.08, 0.26, 0.92, 0.60), dict(key="brands:hrana_pice/podravka.svg")),
        ("wordmark", (0.24, 0.66, 0.76, 0.80), dict(text="OD 1934.", tracking=0.30))], "PODRAVKA print"),
    "seven_eleven_photo_tee": _explicit_sw("CROATA", "white", [
        ("logo", (0.08, 0.22, 0.92, 0.58), dict(key="brands:trgovine/konzum_2.png")),
        ("band", (0.08, 0.64, 0.92, 0.74), dict(style="checkers", cols=8, rows=2)),
        ("wordmark", (0.16, 0.78, 0.84, 0.92), dict(text="KONZUM", tracking=0.20))], "KONZUM majica (umjesto 7-Eleven)"),
    "wrangler_rodeo": _explicit_sw("CROATA", "white", _b("CROATA", (0.07, 0.24, 0.93, 0.66)) + [
        ("band", (0.14, 0.74, 0.86, 0.82), dict(style="checkers", cols=8, rows=2))], "CROATA print na bijeloj majici"),
    "wrangler_label": _explicit_sw("CROATA", "black", [
        ("wordmark", (0.14, 0.34, 0.86, 0.56), dict(text="CROATA", font=A.F_BOOK, tracking=0.18)),
        ("wordmark", (0.26, 0.60, 0.74, 0.74), dict(text="ZAGREB", font=A.F_BOLD, tracking=0.38, fill=GOLD)),
        ("band", (0.16, 0.78, 0.84, 0.84), dict(style="checkers", cols=6, rows=1))], "CROATA ZAGREB label"),
    # ---------------- nautical -> Jadrolinija / ACI
    "nautica_sail": _explicit_sw("RIJEKA", "black", _jadro_ops(), "JADROLINJA print"),
    "nautica_sail_navy": _explicit_sw("RIJEKA", "fill", _jadro_ops(), "JADROLINJA na plavoj podlozi"),
    "nautica_script": _explicit_sw("RIJEKA", "black", _jadro_ops(), "JADROLINJA print"),
    "nautica_varsity": _explicit_sw("RIJEKA", "black", _jadro_ops(), "JADROLINJA print"),
    "nautica_sailing_dept": _explicit_sw("RIJEKA", "black", _jadro_ops(sub="SAILING DEPT."), "JADROLINJA SAILING DEPT."),
    "nautica_competition_dark": _explicit_sw("RIJEKA", "black", _jadro_ops(sub="COMPETITION"), "JADROLINJA COMPETITION"),
    "nautica_competition_light": _explicit_sw("RIJEKA", "black", _jadro_ops(sub="COMPETITION"), "JADROLINJA COMPETITION"),
    "nautica_small_light": _explicit_sw("RIJEKA", "black", _jadro_ops(box=(0.14, 0.34, 0.86, 0.66)), "JADROLINJA mali print"),
    "nautica_small_navy": _explicit_sw("RIJEKA", "black", _jadro_ops(box=(0.14, 0.34, 0.86, 0.66)), "JADROLINJA mali print"),
    "nautica_small_red": _explicit_sw("RIJEKA", "black", _jadro_ops(box=(0.14, 0.34, 0.86, 0.66)), "JADROLINJA mali print"),
    "nautica_small_dark": _explicit_sw("RIJEKA", "black", _jadro_ops(box=(0.14, 0.34, 0.86, 0.66)), "JADROLINJA mali print"),
    "nautica_chest_label": _explicit_sw("RIJEKA", "black", _jadro_ops(box=(0.10, 0.36, 0.90, 0.64)), "JADROLINJA chest label"),
    "nautica_ball_gold": _explicit_sw("JADRO", "black", [("crest", (0.08, 0.04, 0.92, 0.88), dict(which=0))], "ACI MARINA roundel (umjesto Nautica lopte)"),
    "nautica_ball_red": _explicit_sw("JADRO", "keep", [("crest", (0.08, 0.04, 0.92, 0.88), dict(which=0))], "ACI MARINA roundel na lopti"),
    "nautica_crest_patch": _explicit_sw("JADRO", "white", [("crest", (0.14, 0.10, 0.86, 0.90), dict(which=0))], "ACI MARINA zakrpa"),
}

# keep the replacement subset focused (target 40-120 streetwear slots): drop near-duplicate variants
for _k in ("ferragamo_desert_race_red", "ferragamo_gold", "ferragamo_white", "nike_43cb27", "nike_551e53",
           "gucci_tiger_medallion", "gucci_web_flag", "versace_medusa_pink", "versace_medusa_coin", "versace_neck_label",
           "timberland_ship_faded", "timberland_leather_patch", "timberland_script", "nautica_script", "nautica_varsity",
           "nautica_competition_light", "nautica_small_navy", "nautica_small_red", "nautica_small_dark", "nautica_ball_red",
           "guess_light", "stussy_07", "stussy_script_7", "coors_light_tee_2", "budweiser_tee_2", "taco_bell_uniform",
           "supreme_shorts_02", "versace_silk_print_dup"):
    SW_SPECIAL.pop(_k, None)
for _k in ("los_angeles_lakers_3", "los_angeles_lakers_cap", "los_angeles_dodgers_3", "los_angeles_dodgers_4",
           "new_york_mets_3", "new_york_mets_4", "new_york_mets_5", "florida_state_seminoles_2", "fubu_label_navy",
           "fubu_navy", "fubu_red", "tommy_hilfiger_line", "tommy_hilfiger_small", "tommy_hilfiger_tags", "tommy_jeans_flag",
           "harley_davidson_dark", "harley_davidson_grey", "white_castle_tee_2"):
    SW_GENERIC.pop(_k, None)


# --- print_* selection: split into Croatian club prints (generic) and brand/city/food prints (explicit)
SW_PRINT_GENERIC_THEMES = ["CROATIA", "VATRENI", "DINAMO", "HAJDUK", "RIJEKA", "OSIJEK", "CIBONA", "KK_SPLIT"]
SW_PRINT_BRAND_CYCLE = ["CROATA", "CROATA_BOX", "ARENA", "STARTAS", "BOROVO", "RIMAC", "CROATA_SCRIPT", "ARENA",
                        "CROATA", "STARTAS", "RIMAC", "ARENA"]

SW_SKIP_REASONS = {
    "rolex_daytona_bronze": "sat (dijal) - nije odjevni print", "rolex_daytona_champagne": "sat (dijal)",
    "rolex_daytona_gold": "sat (dijal)", "rolex_daytona_panda": "sat (dijal)", "rolex_daytona_silver": "sat (dijal)",
    "rolex_dial_blue": "sat (dijal)", "rolex_dial_index": "sat (dijal)",
    "audemars_piguet_chrono": "sat (dijal)", "audemars_piguet_dial_green": "sat (dijal)",
    "audemars_piguet_skeleton": "sat (dijal)",
    "crocs": "alpha cutout print crocs logotipa (obrada alpha)", "ferrari_shield": "alpha cutout print",
    "kawasaki_racing": "foto print motocikla", "kawasaki_racing_relief": "relief mapa",
    "suzuki_sport_bike": "foto print motocikla", "ducati_panigale_photo": "foto print motocikla",
    "playstation_tee": "gaming brand print (izvan opsega)", "playstation_tee_relief": "relief mapa",
    "louis_vuitton_luggage": "kofer/pattern (nije odjevni predmet)", "michael_kors_plate": "pločica torbice (nije odjeća)",
    "michael_kors_plate_relief": "relief mapa",
    "print_55d96cb1": "maska / non-colour pattern",
}

SW_TILES = {
    "louis_vuitton_monogram_tile": dict(theme="CROATA", fn="monogram", design="HR monogram tile u zlatu (umjesto LV monograma)"),
    "trim_1dbd5769": dict(theme="CROATIA", cols=4, rows=4, design="Šahovnica trim tile 4x4"),
    "trim_34d2a87c": dict(theme="DINAMO", cols=4, rows=4, design="Dinamo plavo-bijeli karo trim tile"),
    "trim_38ad5dae": dict(theme="HAJDUK", cols=4, rows=4, design="Hajduk plavo-bijeli karo trim tile"),
    "trim_4ef988cf": dict(theme="RIJEKA", cols=4, rows=4, design="Rijeka plavo-bijeli karo trim tile"),
    "trim_94606a24": dict(theme="OSIJEK", cols=4, rows=4, design="Osijek plavo-bijeli karo trim tile"),
}


def _sw_noncolour(name: str):
    """Return skip reason for non-colour maps (normal / gloss / relief), else None."""
    st = STATS.get(("streetwear", name))
    row = INV.get(("streetwear", name))
    if name in SW_SKIP_REASONS:
        return SW_SKIP_REASONS[name]
    if row and row["fmt"] in ("BC5_UNORM", "BC4_UNORM"):
        return "normal map (BC5)"
    if "_relief" in name:
        return "relief mapa"
    if "_gloss" in name:
        return "gloss mapa"
    if st and st["fmt"] == "BC1_UNORM" and st["mean"] > 150 and st["black"] == 0 and st["white"] == 0 and st["trans"] == 0:
        return "relief mapa"
    if st and st["fmt"] == "BC7_UNORM" and 160 <= st["mean"] <= 180 and st["black"] < 0.03 and st["white"] < 0.03 and st["trans"] < 0.05 and ("_relief" in name or name in ("print_46ad33c2", "print_6cfcd8e1", "print_745d0ddc", "print_9245fd2a", "print_a6a5d844")):
        return "relief mapa"
    return None


def build_streetwear_plan():
    plan = []
    names = sorted(n for (c, n) in INV if c == "streetwear")
    # selected print_* files
    prints = [n for n in names if n.startswith("print_") and _sw_noncolour(n) is None and n not in SW_SPECIAL and n not in SW_GENERIC]
    # prefer square 512 print_* (they are all 512x512 prints)
    prints = [n for n in prints if INV[("streetwear", n)]["w"] == 512]
    sel = prints[:16]
    gen_print = set(sel[0::2])
    brand_print = sel[1::2]
    # city / food prints among brand_print
    city_cycle = ["ZAGREB", "SPLIT", "RIJEKA", "OSIJEK", "DUBROVNIK", "VUKOVAR", "ZADAR", "PULA", "ŠIBENIK", "VARAŽDIN",
                  "KARLOVAC", "HVAR", "ROVINJ", "SAMOBOR"]
    food_cycle = [
        ("logo", "brands:hrana_pice/cockta.svg"), ("logo", "brands:hrana_pice/cedevita.png"),
        ("logo", "brands:hrana_pice/jamnica.png"), ("logo", "brands:trgovine/studenac.svg"),
        ("logo", "brands:hrana_pice/vegeta_2.png"), ("logo", "brands:hrana_pice/ledo.png"),
        ("logo", "brands:trgovine/plodine.png"), ("logo", "brands:telekom_energija_posta/zet_zagreb.png"),
        ("logo", "brands:ostalo/htz.png"), ("logo", "brands:telekom_energija_posta/croatia_airlines.png"),
    ]
    special_brand = {}
    for i, n in enumerate(brand_print):
        fmt = INV[("streetwear", n)]["fmt"]
        tbg = "transparent" if fmt in ("BC7_UNORM", "BC7_UNORM_SRGB", "BC3_UNORM_SRGB", "BC3_UNORM") else "black"
        if i % 3 == 0:
            br = SW_PRINT_BRAND_CYCLE[(i // 3) % len(SW_PRINT_BRAND_CYCLE)]
            special_brand[n] = _explicit_sw("CROATA", tbg, _b(br, (0.14, 0.28, 0.86, 0.72)), f"print: {br} brand print")
        elif i % 3 == 1:
            city = city_cycle[(i // 3) % len(city_cycle)]
            special_brand[n] = _explicit_sw("CROATIA", tbg, [("city", (0.08, 0.22, 0.92, 0.78), dict(city=city))], f"print: grad {city} + šahovnica")
        else:
            kind, key = food_cycle[(i // 3) % len(food_cycle)]
            special_brand[n] = _explicit_sw("CROATA", tbg, [("logo", (0.14, 0.26, 0.86, 0.72), dict(key=key))], f"print: {key.split('/')[-1]} logo")
    gp_i = 0
    for name in names:
        row = INV[("streetwear", name)]
        if name in SW_TILES:
            sp = dict(SW_TILES[name]); sp.update(cat="streetwear", name=name, rfo=row["file"], mode="tile")
            plan.append(sp); continue
        if name in SW_SPECIAL and SW_SPECIAL[name] is not None:
            sp = dict(SW_SPECIAL[name]); sp.update(cat="streetwear", name=name, rfo=row["file"])
            if sp.get("design") is None:
                sp["design"] = "Croatian print"
            plan.append(sp); continue
        if name in SW_GENERIC:
            th, bg = SW_GENERIC[name]
            plan.append(dict(cat="streetwear", name=name, mode="generic", theme=th, bg=bg, rfo=row["file"],
                             design=f"{A.theme(th)['label']} print (crna podloga)"))
            continue
        if name in special_brand:
            sp = dict(special_brand[name]); sp.update(cat="streetwear", name=name, rfo=row["file"])
            plan.append(sp); continue
        if name in gen_print:
            th = SW_PRINT_GENERIC_THEMES[gp_i % len(SW_PRINT_GENERIC_THEMES)]
            gp_i += 1
            plan.append(dict(cat="streetwear", name=name, mode="generic", theme=th, rfo=row["file"],
                             design=f"{A.theme(th)['label']} print"))
            continue
    return plan


def build_shoe_plan():
    F = "custom"
    return [
        dict(cat="shoes", name="shoe_057_basic_white_diff", mode="custom", fn="shoe_057", theme="CROATIA",
             bg="keep", design="STARTAS tenisica: crveno-bijela šahovnica na bijelim panelima, STARTAS na jeziku"),
        dict(cat="shoes", name="shoe_050_chicago_diff", mode="custom", fn="shoe_050_chicago", theme="CROATIA",
             bg="keep", design="Crveno-bijela šahovnica tenisica (STARTAS/CROATIA stil)"),
        dict(cat="shoes", name="shoe_033_custom_diff_a", mode="custom", fn="shoe_033", theme="CROATIA",
             bg="keep", design="Visoka tenisica: šahovnica + plavi potplat"),
        dict(cat="shoes", name="shoe_033_custom_diff_b", mode="custom", fn="shoe_033_blue", theme="DINAMO",
             bg="keep", design="Visoka tenisica: plavo-bijela karo + plavi potplat"),
        dict(cat="shoes", name="shoe_050_black_yellow_diff", mode="custom", fn="shoe_050_black_yellow", theme="CROATIA",
             bg="keep", design="BOROVO tenisica: tamna gornja + crveni akcenti, BOROVO na jeziku"),
        dict(cat="shoes", name="shoe_050_wall_prop_diff", mode="custom", fn="shoe_050_wall_prop", theme="CROATIA",
             bg="keep", design="Zidni poster: STARTAS tenisica sa šahovnicom"),
    ]


# =====================================================================================================
# encoding: mirror RFO's own dgtex record (RFO changes the pool texture's descriptor for some slots)
# =====================================================================================================

_POOLS: dict = {}


def pool_dir(pool_rel: str) -> dict:
    if pool_rel not in _POOLS:
        _POOLS[pool_rel] = ttpf.read_pool_directory(GAME / pool_rel.replace("\\", "/"))
    return _POOLS[pool_rel]


def encode_from_rfo(rfo_path: str, png_path: str, out_path: str):
    """Encode png as a Replace .dgtex using the RFO source's own record (key/pool/dims/format/mips/mode)."""
    rd = dgtex.read_dgtex(pathlib.Path(rfo_path))
    info = ttpf.descriptor_fields(rd["record"])
    fmt, mips, mode = info["format"], info["mips"], info["mode"]
    tile = ttpf.tile_for_mode(mode)
    w, h, used_mips, used_fmt, raw, layout = ttpf.encode_png(
        pathlib.Path(png_path), fmt, mips, tile, size=(info["width"], info["height"]), normal_map=False)
    pool = pool_dir(rd["pool_rel"])
    pieces = ttpf.template_pieces(pool, rd["record"], len(raw)) or ttpf.level_pieces(layout)
    if len(pieces) > 32 or sum(pieces) != len(raw):
        raise RuntimeError(f"could not split {len(raw)} bytes into <=32 pieces (got {len(pieces)})")
    dgtex.write_dgtex(pathlib.Path(out_path), action=dgtex.REPLACE, key=rd["key"], record=rd["record"],
                      align=tile, pool_rel=rd["pool_rel"], data=raw, pieces=pieces)
    return rd, len(pieces)


# =====================================================================================================
# rendering
# =====================================================================================================


def render(sp, src):
    an = R.analyse(src)
    t = A.theme(sp.get("theme", "CROATIA"))
    rng = random.Random(A.seed_for(sp["name"]))
    mode = sp["mode"]
    if mode == "tile":
        spc = sp
        c1 = spc.get("c1") or t["p1"]
        c2 = spc.get("c2") or t["p2"]
        return tile_canvas(src.width, src.height, spc.get("cols", 4), spc.get("rows", 4), c1, c2, bg=spc.get("bg_tile"))
    if mode == "custom" and sp.get("bg") == "custom":
        canvas = Image.new("RGBA", src.size, (0, 0, 0, 0))
        fn = sp.get("fn") or "sunset"
        if fn == "sunset":
            fn_sunset(canvas, src, an, t, rng, True)
        else:
            raise KeyError(fn)
        return canvas
    if mode == "custom":  # shoes & others with pre-rendered base bg
        canvas = Image.new("RGBA", src.size, (0, 0, 0, 0))
        fn = sp["fn"]
        if fn == "shoe_057":
            shoe_057(canvas, src, an, t, rng, False)
        elif fn == "shoe_050_chicago":
            shoe_050_chicago(canvas, src, an, t, rng, False)
        elif fn == "shoe_033":
            shoe_033(canvas, src, an, t, rng, False, blue=False)
        elif fn == "shoe_033_blue":
            shoe_033(canvas, src, an, t, rng, False, blue=True)
        elif fn == "shoe_050_black_yellow":
            shoe_050_black_yellow(canvas, src, an, t, rng, False)
        elif fn == "shoe_050_wall_prop":
            shoe_050_wall_prop(canvas, src, an, t, rng, False)
        else:
            raise KeyError(fn)
        return canvas
    if mode == "generic":
        canvas, dark = auto_bg(src, an, t, sp.get("bg"))
        transparent = (an["transparent"] > 0.3 and sp.get("bg") in (None, "transparent"))
        A.paint_generic(canvas, [b["box"] for b in an["boxes"]], t, rng, dark=dark, transparent=transparent,
                        prefer_numbers=sp.get("prefer_numbers", 0))
        return canvas
    if mode == "explicit":
        canvas, dark = auto_bg(src, an, t, sp.get("bg"))
        apply_ops(canvas, sp["ops"], t, rng, dark)
        return canvas
    raise KeyError(mode)


def build_plan():
    return build_jersey_plan() + build_streetwear_plan() + build_shoe_plan()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--cat", choices=["jerseys", "streetwear", "shoes"], default=None)
    ap.add_argument("--png-only", action="store_true")
    ap.add_argument("--dgtex-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--plan", action="store_true", help="print plan summary and exit")
    args = ap.parse_args()

    plan = build_plan()
    keys = [(sp["cat"], sp["name"]) for sp in plan]
    assert len(keys) == len(set(keys)), "duplicate (cat,name) in plan"
    for sp in plan:
        if "rfo" not in sp:
            sp["rfo"] = INV[(sp["cat"], sp["name"])]["file"]
    if args.plan:
        from collections import Counter
        print("plan:", Counter(sp["cat"] for sp in plan), "total", len(plan))
        return
    if args.cat:
        plan = [sp for sp in plan if sp["cat"] == args.cat]
    if args.only:
        plan = [sp for sp in plan if sp["name"] in args.only or sp.get("out") in args.only]

    results = json.loads(RESULT_PATH.read_text(encoding="utf-8")) if RESULT_PATH.is_file() else {}
    print(f"{len(plan)} spec(s)")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for i, sp in enumerate(plan, 1):
        cat, name = sp["cat"], sp["name"]
        inv = INV[(cat, name)]
        # file naming: jerseys/shoes keep the RFO name (no collisions); streetwear gets a sw_ prefix
        out_base = f"sw_{name}" if cat == "streetwear" else name
        png = PNG_DIR / cat / f"{out_base}.png"
        out = OUT_DIR / f"{out_base}.dgtex"
        rec = dict(cat=cat, out=out_base, rfo=inv["file"], rfo_name=name, theme=sp.get("theme"), mode=sp["mode"],
                   design=sp.get("design") or "", key=inv["key"], pool_rel=inv["pool_rel"],
                   width=inv["w"], height=inv["h"], format=inv["fmt"])
        if not args.dgtex_only:
            try:
                if sp.get("mode") == "tile" and sp.get("fn") == "monogram":
                    img = monogram_tile(inv["w"], inv["h"])
                else:
                    src_path = PREV_DIR / cat / f"{name}.png"
                    src = Image.open(src_path).convert("RGBA")
                    if src.size != (inv["w"], inv["h"]):
                        src = src.resize((inv["w"], inv["h"]), Image.LANCZOS)
                    img = render(sp, src)
                    if img.size != (inv["w"], inv["h"]):
                        img = img.resize((inv["w"], inv["h"]), Image.LANCZOS)
                opaque = sp.get("bg") != "transparent" and not str(sp.get("bg", "")).startswith("keep")
                has_alpha = img.getchannel("A").getextrema()[0] < 250
                if sp.get("mode") != "tile" and not has_alpha:
                    img = img.convert("RGB")
                png.parent.mkdir(parents=True, exist_ok=True)
                img.save(png, "PNG", optimize=True)
                rec["png"] = str(png)
                rec["png_bytes"] = png.stat().st_size
                rec["png_size"] = list(img.size)
            except Exception as e:  # noqa: BLE001
                print(f"[{i}] {cat}/{name}: PNG ERROR {e}")
                traceback.print_exc()
                rec["png_error"] = str(e)
                results[f"{cat}/{name}"] = rec
                continue
        if args.png_only:
            results[f"{cat}/{name}"] = rec
            if i % 10 == 0 or i == len(plan):
                print(f"[{i}/{len(plan)}] {cat}/{name}: PNG ok ({rec.get('png_size')})")
            continue
        if not png.is_file():
            print(f"[{i}] {cat}/{name}: PNG missing")
            continue
        if out.is_file() and not args.force and results.get(f"{cat}/{name}", {}).get("verified"):
            print(f"[{i}/{len(plan)}] {cat}/{name}: dgtex exists, skip (use --force)")
            continue
        t0 = time.time()
        try:
            _rd, _np = encode_from_rfo(inv["file"], str(png), str(out))
        except Exception as e:  # noqa: BLE001
            print(f"[{i}] {cat}/{name}: ENCODE ERROR {e}")
            traceback.print_exc()
            rec["dgtex_error"] = str(e)
            results[f"{cat}/{name}"] = rec
            continue
        dt = time.time() - t0
        try:
            rd = dgtex.read_dgtex(out)
            info = ttpf.descriptor_fields(rd["record"])
            ok = (f"0x{rd['key']:016X}" == inv["key"] and rd["pool_rel"] == inv["pool_rel"] and rd["action"] == dgtex.REPLACE
                  and out.stat().st_size > 1024 and info["width"] == inv["w"] and info["height"] == inv["h"]
                  and ttpf.format_name(info["format"]) == inv["fmt"] and info["mips"] == inv["mips"])
            rec.update(dgtex=str(out), dgtex_bytes=out.stat().st_size, key_out=f"0x{rd['key']:016X}",
                       pool_rel_out=rd["pool_rel"], verified=bool(ok), seconds=round(dt, 2))
            if not ok:
                rec["dgtex_error"] = "verification mismatch"
            print(f"[{i}/{len(plan)}] {cat}/{name}: {out.stat().st_size // 1024}KB in {dt:.1f}s verified={ok}")
        except Exception as e:  # noqa: BLE001
            print(f"[{i}] {cat}/{name}: VERIFY ERROR {e}")
            rec["dgtex_error"] = f"verify: {e}"
        results[f"{cat}/{name}"] = rec
        RESULT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    RESULT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    done = [k for k, v in results.items() if v.get("verified") and (not args.cat or v.get("cat") == args.cat)]
    print(f"TOTAL verified: {len(done)}")


if __name__ == "__main__":
    main()
