#!/usr/bin/env python3
"""Build Croatian shop-brand .dgtex replacements for the remaining RFO storefront store_sign_* slots.

Transparent RFO sources (BC7/BC3 with alpha) become transparent cutout signs with a Croatian brand logo
or wordmark; opaque BC1 sources become opaque Croatian brand panels/posters.
Outputs go to mod/mods/textures/real-croatia/storefronts/ ; PNG previews to build/pngs_storefronts/.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import pathlib
import sys
import time
import traceback
from functools import lru_cache

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
TOOLS = ROOT / "tools" / "vise_stream"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "tools"))

import dgtex  # noqa: E402
import ttpf  # noqa: E402
import stream_texture  # noqa: E402
import dgtex_preview  # noqa: E402
import rco_tex  # noqa: E402
import brand_fonts as bf  # noqa: E402

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
RFO_DIRS = [
    pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\storefronts"),
    pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami\storefronts"),
]
BRANDS = ROOT / "assets_raw" / "brands"
FLAGS = ROOT / "assets_raw" / "flags_symbols"
PNG_DIR = ROOT / "build" / "pngs_storefronts"
OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "storefronts"
INV = ROOT / "build" / "rfo_inventory.csv"
RESULT = ROOT / "build" / "storefronts_result.json"
EXISTING_ROOT = ROOT / "mod" / "mods" / "textures" / "real-croatia"

# legacy font keys -> brand_fonts aliases (any brand_fonts alias can be passed directly too)
FONTS = {
    "bold": "mont_b",
    "italic": "poppins_bi",
    "reg": "mont_m",
    "serif": "bodonimoda_b",
    "serifr": "playfair_r",
    "impact": "anton",
}

ALREADY_DONE = {
    "store_sign_1a8d6c95", "store_sign_2ceab36a", "store_sign_38c74ead", "store_sign_3cfc0e3a",
    "store_sign_4a309136", "store_sign_54224478", "store_sign_0e05ae92", "store_sign_6c085404",
    "store_sign_42d225cd", "store_sign_7501ca9a", "store_sign_841883fb", "store_sign_8e59a0c0",
}


# ------------------------------------------------------------------ colour / image helpers
def hex_rgb(h):
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def scalergb(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def grad_bg(size, top_hex, bottom_hex=None, plain=False):
    w, h = size
    top = hex_rgb(top_hex)
    if plain or not bottom_hex:
        bottom = top
    else:
        bottom = hex_rgb(bottom_hex)
    if plain or top == bottom:
        return Image.new("RGB", (w, h), top)
    grad = Image.new("RGB", (1, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(3))
    return grad.resize((w, h), Image.BILINEAR)


def trim_alpha(img):
    a = img.getchannel("A")
    lo, hi = a.getextrema()
    if lo > 250:
        arr = np.asarray(img.convert("RGB"))
        mask = (arr < 238).any(axis=2)
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return img
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        if (box[2] - box[0]) * (box[3] - box[1]) < 0.995 * img.width * img.height:
            return img.crop(box)
        return img
    bbox = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    return img.crop(bbox) if bbox else img


def strip_white_bg(img):
    """Opaque logo on a white background -> transparent outside (flood fill from border)."""
    rgba = img.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] < 255:
        return rgba
    rgb = rgba.convert("RGB")
    w, h = rgb.size
    work = rgb.copy()
    marker = (255, 0, 255)
    seeds = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1),
             (0, h // 2), (w - 1, h // 2)]
    seeds += [(x, 0) for x in range(0, w, 12)] + [(x, h - 1) for x in range(0, w, 12)]
    seeds += [(0, y) for y in range(0, h, 12)] + [(w - 1, y) for y in range(0, h, 12)]
    for xy in seeds:
        if work.getpixel(xy) != marker:
            ImageDraw.floodfill(work, xy, marker, thresh=42)
    mask = (np.asarray(work) == np.array(marker, dtype=np.uint8)).all(axis=2)
    arr = np.array(rgba)
    arr[mask, 3] = 0
    return Image.fromarray(arr, "RGBA")


@lru_cache(maxsize=None)
def load_asset(rel):
    p = (FLAGS / rel[6:]) if rel.startswith("flags/") else (BRANDS / rel)
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1600)
        return Image.open(io.BytesIO(b)).convert("RGBA")
    return Image.open(p).convert("RGBA")


@lru_cache(maxsize=None)
def logo_img(asset, strip=False, tint=None, trim=True, mode="alpha"):
    if mode != "alpha":
        # extract the real wordmark shape from an opaque logo plate:
        #   mode='light' -> white/yellow lettering on a coloured box (TISAK, PLODINE, PEPCO, HERVIS...)
        #   mode='dark'  -> dark lettering on a white plate (Raiffeisen, ...)
        return rco_tex.get_mark(asset, mode, tint)
    img = load_asset(asset)
    if strip == "all":
        rgba = np.array(img.convert("RGBA"))
        if rgba[..., 3].min() == 255:
            white = (rgba[..., :3].min(axis=2) > 222)
            rgba[white, 3] = 0
            img = Image.fromarray(rgba, "RGBA")
    elif strip:
        img = strip_white_bg(img)
    if trim:
        img = trim_alpha(img)
    if tint:
        img = rco_tex.tint_alpha(img, hex_rgb(tint))
    return img


def _font(key, size):
    alias = FONTS.get(key, key)
    try:
        return bf.font(alias, max(4, int(round(size))))
    except Exception:
        return bf.font(FONTS["bold"], max(4, int(round(size))))


def render_text(text, font_key, fs, color_hex, tracking=0.0, stroke=0, stroke_fill=None):
    font = _font(font_key, fs)
    col = hex_rgb(color_hex) + (255,)
    sfill = (hex_rgb(stroke_fill) + (255,)) if stroke_fill else None
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    pad = max(8, int(fs * 0.6)) + stroke + 2
    if tracking:
        widths = [probe.textlength(ch, font=font) for ch in text]
        asc, desc = font.getmetrics()
        W = int(math.ceil(sum(widths) + tracking * font.size * max(0, len(text) - 1) + 2 * pad))
        H = int(math.ceil(asc + desc + 2 * pad))
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = float(pad)
        for ch, w in zip(text, widths):
            d.text((x, pad), ch, font=font, fill=col, stroke_width=stroke, stroke_fill=sfill)
            x += w + tracking * font.size
    else:
        l, t, r, b = probe.textbbox((0, 0), text, font=font, stroke_width=stroke)
        W = int(math.ceil(r - l)) + 2 * pad
        H = int(math.ceil(b - t)) + 2 * pad
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - l, pad - t), text, font=font, fill=col, stroke_width=stroke, stroke_fill=sfill)
    bb = im.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    return im.crop(bb) if bb else im


def text_est_w(text, font_key, fs, tracking=0.0):
    font = _font(font_key, fs)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    if tracking:
        return sum(probe.textlength(ch, font=font) for ch in text) + tracking * font.size * max(0, len(text) - 1)
    l, t, r, b = probe.textbbox((0, 0), text, font=font)
    return r - l


# ------------------------------------------------------------------ layout elements
def el_logo(asset, rel=1.0, strip=False, tint=None, trim=True, mode="alpha"):
    return dict(kind="logo", asset=asset, rel=rel, strip=strip, tint=tint, trim=trim, mode=mode)


def el_text(text, rel=1.0, font="bold", color="FFFFFF", tracking=0.0, stroke=0, stroke_fill=None):
    return dict(kind="text", text=text, rel=rel, font=font, color=color, tracking=tracking, stroke=stroke, stroke_fill=stroke_fill)


def el_pill(text, bg, fg="FFFFFF", rel=1.0, font="bold", tracking=0.04, pad=0.45, radius=0.30):
    return dict(kind="pill", text=text, bg=bg, fg=fg, rel=rel, font=font, tracking=tracking, pad=pad, radius=radius)


def el_circle(text, bg, fg="FFFFFF", rel=1.0, font="bold", tracking=0.02):
    return dict(kind="circle", text=text, bg=bg, fg=fg, rel=rel, font=font, tracking=tracking)


def el_clogo(asset, bg, rel=1.0, logo_rel=0.62, strip=False, tint=None):
    return dict(kind="clogo", asset=asset, bg=bg, rel=rel, logo_rel=logo_rel, strip=strip, tint=tint)


def el_bar(color, width=0.5, rel=0.05, radius=0.0):
    return dict(kind="bar", color=color, width=width, rel=rel, radius=radius)


def _el_logo_img(el):
    return logo_img(el["asset"], bool(el.get("strip")), el.get("tint"), bool(el.get("trim", True)), el.get("mode", "alpha"))


def _el_est(el, unit, box_w):
    k = el["kind"]
    if k == "logo":
        img = _el_logo_img(el)
        H = el["rel"] * unit
        return H * img.width / img.height, H
    if k == "text":
        fs = el["rel"] * unit
        return text_est_w(el["text"], el.get("font", "bold"), fs, el.get("tracking", 0.0)) + fs * 0.25, fs * 1.05
    if k == "pill":
        H = el["rel"] * unit
        fs = H * 0.5
        return text_est_w(el["text"], el.get("font", "bold"), fs, el.get("tracking", 0.04)) + 2 * H * el.get("pad", 0.45) + H * 0.1, H
    if k in ("circle", "clogo"):
        D = el["rel"] * unit
        return D, D
    if k in ("bar",):
        return el.get("width", 0.5) * box_w, max(2.0, el["rel"] * unit)
    raise ValueError(k)


def _make_el(el, unit, box_w):
    k = el["kind"]
    if k == "logo":
        img = _el_logo_img(el)
        H = max(4, int(round(el["rel"] * unit)))
        W = max(1, int(round(H * img.width / img.height)))
        return img.resize((W, H), Image.LANCZOS)
    if k == "text":
        fs = max(6, int(round(el["rel"] * unit)))
        return render_text(el["text"], el.get("font", "bold"), fs, el["color"], el.get("tracking", 0.0),
                           el.get("stroke", 0), el.get("stroke_fill"))
    if k == "pill":
        H = max(10, int(round(el["rel"] * unit)))
        fs = max(6, int(round(H * 0.5)))
        txt = render_text(el["text"], el.get("font", "bold"), fs, el.get("fg", "FFFFFF"), el.get("tracking", 0.04))
        padx = max(2, int(H * el.get("pad", 0.45)))
        W = txt.width + 2 * padx
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=int(H * el.get("radius", 0.30)), fill=hex_rgb(el["bg"]) + (255,))
        im.alpha_composite(txt, ((W - txt.width) // 2, (H - txt.height) // 2))
        return im
    if k == "circle":
        D = max(12, int(round(el["rel"] * unit)))
        fs = int(D * 0.44)
        txt = None
        while fs > 6:
            txt = render_text(el["text"], el.get("font", "bold"), fs, el.get("fg", "FFFFFF"), el.get("tracking", 0.02))
            if txt.width <= D * 0.74 and txt.height <= D * 0.7:
                break
            fs = int(fs * 0.92)
        im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([0, 0, D - 1, D - 1], fill=hex_rgb(el["bg"]) + (255,))
        im.alpha_composite(txt, ((D - txt.width) // 2, (D - txt.height) // 2))
        return im
    if k == "clogo":
        D = max(12, int(round(el["rel"] * unit)))
        im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([0, 0, D - 1, D - 1], fill=hex_rgb(el["bg"]) + (255,))
        lg = _el_logo_img(el)
        s = el.get("logo_rel", 0.62) * D
        nw, nh = rco_tex.fit_size(lg.width, lg.height, s, s)
        lg = lg.resize((max(1, nw), max(1, nh)), Image.LANCZOS)
        im.alpha_composite(lg, ((D - lg.width) // 2, (D - lg.height) // 2))
        return im
    if k == "bar":
        W = max(2, int(round(el.get("width", 0.5) * box_w)))
        H = max(2, int(round(el["rel"] * unit)))
        if el.get("radius", 0.0) > 0:
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle([0, 0, W - 1, H - 1], radius=int(H * el["radius"]), fill=hex_rgb(el["color"]) + (255,))
            return im
        return Image.new("RGBA", (W, H), hex_rgb(el["color"]) + (255,))
    raise ValueError(k)


def layout_items(canvas, items, box, direction="v", gap=0.12):
    """Fit a list of elements into box (x0,y0,x1,y1) preserving aspect, centred, never clipped."""
    if not items:
        return None
    x0, y0, x1, y1 = [float(v) for v in box]
    bw, bh = max(1.0, x1 - x0), max(1.0, y1 - y0)
    n = len(items)

    def total(unit):
        est = [_el_est(e, unit, bw) for e in items]
        gp = gap * unit
        if direction == "v":
            return max(w for w, h in est), sum(h for w, h in est) + gp * (n - 1), est, gp
        return sum(w for w, h in est) + gp * (n - 1), max(h for w, h in est), est, gp

    lo, hi = 0.5, max(bw, bh) * 4.0
    if direction == "v":
        hi = min(hi, bh * 4.0 + 8)
    else:
        hi = min(hi, bw * 4.0 + 8)
    for _ in range(30):
        mid = (lo + hi) / 2
        tw, th, _, _ = total(mid)
        if tw <= bw and th <= bh:
            lo = mid
        else:
            hi = mid
    unit = lo
    imgs = None
    gp = gap * unit
    tw = th = 0.0
    for _ in range(4):
        imgs = [_make_el(e, unit, bw) for e in items]
        gp = gap * unit
        if direction == "v":
            tw = max(im.width for im in imgs)
            th = sum(im.height for im in imgs) + gp * (n - 1)
        else:
            tw = sum(im.width for im in imgs) + gp * (n - 1)
            th = max(im.height for im in imgs)
        shrink = min(bw / tw, bh / th, 1.0)
        if shrink > 0.99:
            break
        unit *= shrink * 0.985
    if direction == "v":
        y = y0 + (bh - th) / 2.0
        for im in imgs:
            x = x0 + (bw - im.width) / 2.0
            canvas.alpha_composite(im, (int(round(x)), int(round(y))))
            y += im.height + gp
    else:
        x = x0 + (bw - tw) / 2.0
        for im in imgs:
            y = y0 + (bh - im.height) / 2.0
            canvas.alpha_composite(im, (int(round(x)), int(round(y))))
            x += im.width + gp
    return (tw, th)


def draw_collage(canvas, items, box, cols, rows, cell_gap=0.035, direction="v"):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    cw = (W - cell_gap * W * (cols - 1)) / cols
    chh = (H - cell_gap * H * (rows - 1)) / rows
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        if r >= rows:
            break
        cx0 = x0 + c * (cw + cell_gap * W)
        cy0 = y0 + r * (chh + cell_gap * H)
        sub = it if isinstance(it, list) else [it]
        layout_items(canvas, sub, (cx0, cy0, cx0 + cw, cy0 + chh), direction if len(sub) > 1 else "v", 0.08)


def auto_margins(W, H):
    a = W / H
    if a >= 3.0:
        return 0.065, 0.11
    if a >= 1.6:
        return 0.085, 0.10
    if a < 0.75:
        return 0.12, 0.075
    return 0.10, 0.10


def compose(sp, W, H):
    style = sp["style"]
    if style == "cutout":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mx, my = auto_margins(W, H)
        mx = sp.get("mx", mx)
        my = sp.get("my", my)
        layout_items(canvas, sp["items"], (W * mx, H * my, W * (1 - mx), H * (1 - my)), sp.get("dir", "v"), sp.get("gap", 0.12))
        return canvas
    if style == "panel":
        canvas = grad_bg((W, H), sp.get("bg", "FFFFFF"), sp.get("bg2"), bool(sp.get("plain", False))).convert("RGBA")
        d = ImageDraw.Draw(canvas)
        bar_h = int(round(H * sp["bar_h"])) if sp.get("bar") else 0
        sub = sp.get("subtitle")
        sub_h = int(round(H * sp.get("sub_h", 0.13))) if sub else 0
        mx = sp.get("mx", 0.09)
        my = sp.get("my", 0.10)
        if sp.get("frame"):
            fw = max(3, int(round(min(W, H) * sp.get("frame_w", 0.035))))
            d.rectangle([0, 0, W - 1, H - 1], outline=hex_rgb(sp["frame"]) + (255,), width=fw)
        if sp.get("stripe_top"):
            sh = int(round(H * sp.get("stripe_top_h", 0.07)))
            cols_ = sp["stripe_top"] if isinstance(sp["stripe_top"], list) else [sp["stripe_top"]]
            for i in range(40):
                if i % 2 < len(cols_):
                    d.rectangle([i * W / 40, 0, (i + 1) * W / 40 + 1, sh], fill=hex_rgb(cols_[i % 2]) + (255,))
        top_pad = my + (sp.get("stripe_top_h", 0.07) if sp.get("stripe_top") else 0)
        box = (W * mx, H * top_pad, W * (1 - mx), H - bar_h - sub_h - H * (sp.get("my", 0.10) * 0.75))
        layout_items(canvas, sp["items"], box, sp.get("dir", "v"), sp.get("gap", 0.10))
        if sub:
            sb = (W * mx, H - bar_h - sub_h + H * 0.012, W * (1 - mx), H - bar_h - H * 0.012)
            layout_items(canvas, [el_text(sub, 1.0, sp.get("sub_font", "bold"), sp.get("sub_fg", "FFFFFF"), sp.get("sub_tracking", 0.08))], sb, "v", 0.0)
        if bar_h:
            d.rectangle([0, H - bar_h, W, H], fill=hex_rgb(sp["bar"]) + (255,))
        return canvas
    if style == "duo":
        canvas = Image.new("RGBA", (W, H))
        for side, x0, x1 in (("left", 0, W // 2), ("right", W // 2, W)):
            dd = sp[side]
            bg = grad_bg((x1 - x0, H), dd["bg"], dd.get("bg2"), bool(dd.get("plain", False)))
            canvas.paste(bg.convert("RGBA"), (x0, 0))
            mx = dd.get("mx", 0.10)
            my = dd.get("my", 0.12)
            layout_items(canvas, dd["items"], (x0 + (x1 - x0) * mx, H * my, x1 - (x1 - x0) * mx, H * (1 - my)), dd.get("dir", "v"), dd.get("gap", 0.10))
        if sp.get("divider"):
            ImageDraw.Draw(canvas).rectangle([W // 2 - 2, 0, W // 2 + 2, H], fill=hex_rgb(sp["divider"]) + (255,))
        return canvas
    if style == "cards2":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        m = sp.get("m", 0.06)
        g = sp.get("gap_x", 0.035)
        cw = (W * (1 - 2 * m) - W * g) / 2
        chh = H * (1 - 2 * m)
        for i, side in enumerate(("left", "right")):
            x0 = W * m + i * (cw + W * g)
            card = Image.new("RGBA", (max(2, int(round(cw))), max(2, int(round(chh)))), (0, 0, 0, 0))
            dd = sp[side]
            ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=int(min(card.width, card.height) * 0.09), fill=hex_rgb(dd["bg"]) + (255,))
            canvas.alpha_composite(card, (int(round(x0)), int(round(H * m))))
            mx = dd.get("mx", 0.09)
            my = dd.get("my", 0.14)
            layout_items(canvas, dd["items"], (x0 + cw * mx, H * m + chh * my, x0 + cw * (1 - mx), H * m + chh * (1 - my)), dd.get("dir", "v"), dd.get("gap", 0.10))
        return canvas
    if style == "cutout_card":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        m = sp.get("m", 0.065)
        cx0, cy0, cx1, cy1 = int(round(W * m)), int(round(H * m)), int(round(W * (1 - m))), int(round(H * (1 - m)))
        cw_, ch_ = max(2, cx1 - cx0), max(2, cy1 - cy0)
        card = grad_bg((cw_, ch_), sp.get("bg", "FFFFFF"), sp.get("bg2"), bool(sp.get("plain", False))).convert("RGBA")
        mask = Image.new("L", (cw_, ch_), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw_ - 1, ch_ - 1], radius=int(min(cw_, ch_) * sp.get("radius", 0.07)), fill=255)
        card.putalpha(mask)
        canvas.alpha_composite(card, (cx0, cy0))
        d = ImageDraw.Draw(canvas)
        bar_h = int(round(H * sp["bar_h"])) if sp.get("bar") else 0
        sub = sp.get("subtitle")
        sub_h = int(round(H * sp.get("sub_h", 0.12))) if sub else 0
        box = (cx0 + cw_ * 0.10, cy0 + ch_ * sp.get("my", 0.10), cx1 - cw_ * 0.10, cy1 - bar_h - sub_h - ch_ * 0.06)
        layout_items(canvas, sp["items"], box, sp.get("dir", "v"), sp.get("gap", 0.10))
        if sub:
            sb = (cx0 + cw_ * 0.10, cy1 - bar_h - sub_h + H * 0.01, cx1 - cw_ * 0.10, cy1 - bar_h - H * 0.012)
            layout_items(canvas, [el_text(sub, 1.0, sp.get("sub_font", "bold"), sp.get("sub_fg", "FFFFFF"), sp.get("sub_tracking", 0.08))], sb, "v", 0.0)
        if bar_h:
            d.rectangle([cx0 + 1, cy1 - bar_h, cx1 - 1, cy1 - 1], fill=hex_rgb(sp["bar"]) + (255,))
            # re-round bottom corners by compositing the card mask again
            rounded = Image.new("RGBA", (cw_, ch_), (0, 0, 0, 0))
            rounded.paste(canvas.crop((cx0, cy0, cx1, cy1 - bar_h)), (0, 0))
            rounded.paste(canvas.crop((cx0, cy1 - bar_h, cx1, cy1)), (0, ch_ - bar_h))
            rounded.putalpha(mask)
            clear = Image.new("RGBA", (cw_, ch_), (0, 0, 0, 0))
            canvas.paste(clear, (cx0, cy0))
            canvas.alpha_composite(rounded, (cx0, cy0))
        return canvas
    if style == "collage":
        if sp.get("opaque_bg"):
            canvas = grad_bg((W, H), sp.get("bg", "FFFFFF"), sp.get("bg2"), bool(sp.get("plain", False))).convert("RGBA")
        else:
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mx = sp.get("mx", 0.08)
        my = sp.get("my", 0.08)
        draw_collage(canvas, sp["items"], (W * mx, H * my, W * (1 - mx), H * (1 - my)), sp["cols"], sp["rows"], sp.get("cell_gap", 0.04), sp.get("dir", "v"))
        return canvas
    if style == "pattern_text":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rows = sp.get("rows", 6)
        fs = int(round(sp.get("fs", 0.075) * H))
        word = render_text(sp["text"], sp.get("font", "bold"), fs, sp.get("color", "FFFFFF"), sp.get("tracking", 0.12))
        step = H / rows
        wgap = fs * sp.get("word_gap", 0.55)
        for r in range(rows):
            y = step * r + (step - word.height) / 2.0
            x = -word.width * (0.45 if r % 2 else 0.05)
            while x < W:
                if x + word.width > 0:
                    canvas.alpha_composite(word, (int(round(x)), int(round(y))))
                x += word.width + wgap
        if sp.get("items"):
            layout_items(canvas, sp["items"], (W * 0.14, H * 0.2, W * 0.86, H * 0.8), "v", 0.08)
        return canvas
    if style == "pattern_logo":
        # tiled real brand logo (staggered rows) instead of generic text wallpaper
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rows = sp.get("rows", 6)
        el = sp["items"][0]
        lg0 = _el_logo_img(el)
        nh = max(8, int(round(sp.get("fs", 0.075) * H)))
        nw = max(1, int(round(lg0.width * nh / lg0.height)))
        word = lg0.resize((nw, nh), Image.LANCZOS)
        step = H / rows
        wgap = nh * sp.get("word_gap", 0.5)
        n_even = max(1, int(W // (word.width + wgap)))
        n_odd = max(1, n_even - 1) if n_even > 1 else 1
        for r in range(rows):
            y = step * r + (step - word.height) / 2.0
            m = n_even if r % 2 == 0 else n_odd
            for i in range(m):
                cx = (i + 0.5) * W / m
                x = cx - word.width / 2.0
                if x + word.width > 0 and x < W:
                    canvas.alpha_composite(word, (int(round(x)), int(round(y))))
        return canvas
    if style == "pattern_pleter":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lg = logo_img(sp.get("asset", "flags/hrvatski_pleter_11.png"), False, sp.get("tint", "FFFFFF"), True)
        mx = sp.get("mx", 0.08)
        my = sp.get("my", 0.09)
        rx0, ry0, rx1, ry1 = int(W * mx), int(H * my), int(W * (1 - mx)), int(H * (1 - my))
        rw, rh = rx1 - rx0, ry1 - ry0
        rows = sp.get("rows", 1)
        step = rh / rows
        for r in range(rows):
            nh = int(step * sp.get("fill", 0.86))
            nw = int(lg.width * nh / lg.height)
            tile = lg.resize((max(1, nw), max(1, nh)), Image.LANCZOS)
            if tile.width > rw:
                tile = lg.resize((rw, max(1, int(lg.height * rw / lg.width))), Image.LANCZOS)
            y = ry0 + r * step + (step - tile.height) / 2.0
            xoff = rx0 - (tile.width // 3 if r % 2 else 0)
            while xoff < rx1:
                # clip tile at the right edge by cropping
                if xoff + tile.width > rx0:
                    crop_l = max(0, rx0 - xoff)
                    crop_r = max(0, xoff + tile.width - rx1)
                    part = tile.crop((crop_l, 0, tile.width - crop_r, tile.height))
                    if part.width > 0:
                        canvas.alpha_composite(part, (max(rx0, xoff), int(round(y))))
                xoff += tile.width + int(H * 0.02)
        return canvas
    if style == "cutout_stripes":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        col = hex_rgb(sp["color"]) + (255,)
        block_w = int(W * sp.get("block_w", 0.34))
        stripe_zone = int(W * sp.get("stripe_w", 0.64))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rectangle([0, 0, block_w, H], fill=col)
        band = int(H * sp.get("band", 0.045))
        period = int(band * 2.4)
        slash = int(H * 0.55)
        k = -1
        while True:
            x0 = block_w + k * period
            if x0 > stripe_zone + slash:
                break
            pts = [(x0, H), (x0 + band, H), (x0 + band + slash, 0), (x0 + slash, 0)]
            d.polygon(pts, fill=col)
            k += 1
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rectangle([0, 0, stripe_zone, H], fill=255)
        layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), mask))
        canvas.alpha_composite(layer)
        layout_items(canvas, sp["items"], (W * sp.get("ix", 0.47), H * sp.get("iy", 0.07), W * sp.get("ix1", 0.95), H * sp.get("iy1", 0.30)), sp.get("dir", "v"), 0.08)
        return canvas
    if style == "flags":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mx = sp.get("mx", 0.06)
        my = sp.get("my", 0.10)
        layout_items(canvas, sp["items"], (W * mx, H * my, W * (1 - mx), H * (1 - my)), sp.get("dir", "h"), sp.get("gap", 0.08))
        return canvas
    raise ValueError(f"unknown style {style}")


# ------------------------------------------------------------------ specs (brand -> slot mapping)
def lg(asset, rel=1.0, strip=False, tint=None, mode="alpha"):
    return el_logo(asset, rel, strip, tint, True, mode)


def lgw(asset, rel=1.0, mode="light"):
    """White single-colour mark extracted from a real logo (for transparent cutout signs)."""
    return el_logo(asset, rel, False, W, True, mode)


def tx(text, rel=1.0, font="bold", color="FFFFFF", tracking=0.0):
    return el_text(text, rel, font, color, tracking)


def pl(text, bg, fg="FFFFFF", rel=1.0, **kw):
    return el_pill(text, bg, fg, rel, **kw)


def ci(text, bg, fg="FFFFFF", rel=1.0, **kw):
    return el_circle(text, bg, fg, rel, **kw)


def cl(asset, bg, rel=1.0, **kw):
    return el_clogo(asset, bg, rel, **kw)


def br(color, width=0.5, rel=0.05):
    return el_bar(color, width, rel)


W = "FFFFFF"


def specs():
    L = []

    def add(slot, slug, brand, **kw):
        kw.update(slot=slot, out=f"sf_{slot}_{slug}", brand=brand)
        L.append(kw)

    # ---- sheet 1
    add("008d46f3", "dm", "DM", style="cutout", items=[lg("trgovine/dm.png", 1.0)])
    add("040e56ca", "mix_white", "MIX (bijeli logotipi)", style="collage", cols=3, rows=4, items=[
        lg("trgovine/konzum.png", tint=W), lgw("trgovine/tisak.png", 1.0, "light"), lgw("trgovine/dm.png", 1.0, "light"),
        lg("trgovine/studenac_2.svg", tint=W),
        lgw("trgovine/pepco.svg", 1.0, "light"), lg("trgovine/muller.svg", tint=W), lg("trgovine/hm.svg", tint=W),
        lg("trgovine/zara.svg", tint=W),
        lg("trgovine/spar_hrvatska.png", tint=W), lgw("trgovine/plodine.png", 1.0, "light"),
        lgw("trgovine/kaufland_hrvatska.svg", 1.0, "light"), lg("trgovine/nama.png", tint=W)])
    add("09db08bc", "mix_color", "MIX (boje)", style="collage", cols=3, rows=3, items=[
        lg("trgovine/dm.png"), lg("trgovine/tisak.png"), lg("trgovine/studenac_2.svg"),
        lg("trgovine/spar_hrvatska.png"), lg("trgovine/pepco_2.svg"), lg("trgovine/hm.svg"),
        lg("trgovine/zara.svg"), lg("hrana_pice/franck.png"), lg("trgovine/konzum.png")])
    add("15a24578", "sport_collage", "HERVIS · SPORT VISION", style="collage", cols=3, rows=2, items=[
        lg("odjeca_sport/hervis.svg"), lg("odjeca_sport/sport_vision.svg"), lg("odjeca_sport/gnk_dinamo.png"),
        lg("odjeca_sport/hnk_hajduk.png"), lg("odjeca_sport/nike.png", tint=W), lg("odjeca_sport/adidas.png", tint=W)])
    add("15ee8c87", "pepco", "PEPCO", style="cutout", items=[lgw("trgovine/pepco.svg", 1.0, "light")], mx=0.10, my=0.34)
    add("16ce620b", "hm_sale", "H&M", style="cutout", dir="h", gap=0.10, items=[lg("trgovine/hm.svg", 1.0), ci("SALE", "E50010", W, 0.92, font="mont_b")])
    add("1e8571dd", "pepco_2", "PEPCO", style="cutout", dir="h", gap=0.16, items=[lg("trgovine/pepco_2.svg", 1.0), lgw("trgovine/pepco.svg", 1.0, "light")], my=0.22)
    add("1ec6d1c6", "hervis", "HERVIS", style="panel", bg="FFF5F5", bg2="FFE0E0", items=[lg("odjeca_sport/hervis.svg", 1.0)], subtitle="DO -50%", sub_fg="C8102E", sub_font="barlow_c_bi", sub_tracking=0.03, bar="C8102E", bar_h=0.05, mx=0.10, my=0.12)
    add("200b9ca4", "hervis_sv", "HERVIS · SPORT VISION", style="cutout", dir="h", gap=0.12, items=[lg("odjeca_sport/hervis.svg", 1.0), lg("odjeca_sport/sport_vision.svg", 0.95)])
    add("20ad2330", "hm_trending", "H&M", style="cutout", gap=0.08, mx=0.16, my=0.10, items=[
        lg("trgovine/hm.svg", 0.72), tx("TRENDING NOW", 0.22, font="mont_sb", tracking=0.10), tx("TRENDING NOW", 0.13, color="D9D9D9", font="mont_sb", tracking=0.10)])
    add("217855f7", "zara", "ZARA", style="panel", bg="FFFFFF", plain=True, items=[lg("trgovine/zara.svg", 1.0)], mx=0.16, my=0.24)
    add("218ef29b", "food_collage", "HRANA I PIĆE", style="collage", cols=3, rows=3, items=[
        lg("hrana_pice/ledo.png"), lg("hrana_pice/cedevita.png"), lg("hrana_pice/cockta.svg"),
        lg("hrana_pice/jamnica.png"), lg("hrana_pice/kras_2.png"), lg("hrana_pice/franck.png"),
        lg("hrana_pice/jana.png"), lg("hrana_pice/vindija.png"), lg("hrana_pice/podravka.svg")])
    # ---- sheet 2
    add("2231ec4d", "hervis", "HERVIS", style="cutout", items=[lgw("odjeca_sport/hervis.svg", 1.0, "light")], mx=0.07, my=0.18)
    add("26370e63", "jadrolinija", "JADROLINIJA", style="panel", bg="0E4E8A", bg2="3FA7D6", items=[lg("telekom_energija_posta/jadrolinija.svg", 1.0, tint=W)], subtitle="PUTUJTE S NAMA", sub_fg=W, sub_font="outfit_b", sub_tracking=0.16, mx=0.12, my=0.18)
    add("28c1405c", "plodine", "PLODINE", style="cutout", gap=0.08, items=[lg("trgovine/plodine.png", 0.92), tx("DO -40%", 0.36, font="robotoslab_blk", tracking=0.04)], my=0.12)
    add("2912ee44", "zara", "ZARA", style="cutout", items=[lg("trgovine/zara.svg", 1.0, tint=W)], mx=0.10, my=0.20)
    add("2b1dd859", "jadrolinija", "JADROLINIJA", style="panel", bg="082B57", bg2="1868AD", items=[lg("telekom_energija_posta/jadrolinija.svg", 1.0, tint=W)], subtitle="S HRVATSKIH OBALA", sub_fg=W, sub_font="outfit_b", sub_tracking=0.16, mx=0.12, my=0.18)
    add("2e4ab808", "hm_sale", "H&M", style="cutout", gap=0.09, my=0.12, items=[cl("trgovine/hm.svg", "FFFFFF", 0.70, logo_rel=0.60), pl("SALE", "E50010", W, 0.20, font="mont_b", tracking=0.10, pad=0.5)])
    add("3180058f", "mix_color", "MIX (boje)", style="collage", cols=4, rows=2, items=[
        lg("trgovine/dm.png"), lg("trgovine/tisak.png"), lg("trgovine/studenac_2.svg"), lg("trgovine/spar_hrvatska.png"),
        lg("odjeca_sport/hervis.svg"), lg("odjeca_sport/sport_vision.svg"), lg("trgovine/hm.svg"), lg("trgovine/pepco_2.svg")])
    add("31a86e08", "sport_vision", "SPORT VISION", style="cutout_stripes", color="14245C", block_w=0.34, stripe_w=0.64, band=0.045,
        items=[tx("SPORT VISION", 0.36, font="saira_c_blk", tracking=0.06)], ix=0.46, iy=0.07, ix1=0.95, iy1=0.24)
    add("324e25c1", "harvey_norman", "HARVEY NORMAN", style="cutout", items=[lg("trgovine/harvey_norman.svg", 1.0, tint=W)], mx=0.07, my=0.26)
    add("3d7a4b0f", "tommy", "TOMMY", style="cutout", items=[lg("trgovine/tommy.svg", 0.62, tint=W)], mx=0.10, my=0.32)
    add("3de522b3", "telemach", "TELEMACH", style="panel", bg="111111", bg2="2B2B2B", items=[lg("telekom_energija_posta/telemach_hrvatska.svg", 0.9, tint=W)], bar="E6007E", bar_h=0.055, mx=0.11, my=0.28)
    add("4152eca9", "media_white", "MEDIJI I TELEKOM (bijelo)", style="collage", cols=3, rows=3, items=[
        lg("ostalo/hrt.png", tint=W), lg("ostalo/nova_tv.png", tint=W), lg("ostalo/rtl_hrvatska.svg", tint=W),
        lg("telekom_energija_posta/telemach_hrvatska.svg", tint=W), lg("telekom_energija_posta/hrvatski_telekom.png", tint=W), lg("telekom_energija_posta/a1_hrvatska.png", tint=W),
        lgw("trgovine/tisak.png", 1.0, "light"), lg("telekom_energija_posta/hrvatska_posta.svg", tint=W), lg("telekom_energija_posta/hep.svg", tint=W)])
    add("41698751", "muller", "MÜLLER", style="cutout", gap=0.12, my=0.10, items=[lg("trgovine/muller.svg", 0.78, tint=W), tx("DOBRODOŠLI", 0.20, font="outfit_b", color="F39200", tracking=0.25)])
    add("41c92364", "hervis_sv", "HERVIS · SPORT VISION", style="cutout", dir="h", gap=0.12, items=[lg("odjeca_sport/hervis.svg", 1.0), lg("odjeca_sport/sport_vision.svg", 0.92)], mx=0.10, my=0.14)
    add("4476397b", "hervis", "HERVIS", style="cutout", items=[lg("odjeca_sport/hervis.svg", 1.0)], mx=0.08, my=0.14)
    add("44d4238b", "studenac_pattern", "STUDENAC", style="pattern_logo", rows=7, fs=0.064, word_gap=0.55, items=[lg("trgovine/studenac_2.svg", 1.0, tint=W)])
    # ---- sheet 3
    add("463820fc", "sport_vision", "SPORT VISION", style="panel", bg="FFF3E0", bg2="FFD9A8", items=[lg("odjeca_sport/sport_vision.svg", 0.88)], subtitle="TRENIRAJ. POBJEDI.", sub_fg="B0040E", sub_font="saira_c_eb", sub_tracking=0.10, bar="C1121F", bar_h=0.05, mx=0.14, my=0.14)
    add("4c8cae0b", "kras", "KRAŠ", style="cutout", gap=0.08, my=0.20, items=[lg("hrana_pice/kras_2.png", 0.72), tx("SLATKI TRENUTAK", 0.20, font="robotoslab_b", color="F39200", tracking=0.18)])
    add("4cd9fa04", "pepco", "PEPCO", style="cutout", items=[lgw("trgovine/pepco.svg", 1.0, "light")], mx=0.08, my=0.26)
    add("4e0caed4", "harvey_norman", "HARVEY NORMAN", style="panel", bg="FFFFFF", plain=True, items=[lg("trgovine/harvey_norman.svg", 1.0)], mx=0.12, my=0.26)
    add("5198b32f", "reprezentacija", "HRVATSKA REPREZENTACIJA", style="cutout_card", bg="E30613", bg2="A3050F", items=[lg("odjeca_sport/hrvatska_reprezentacija.png", 0.82)], subtitle="NAVIJAJ ZA HRVATSKU", sub_fg=W, sub_font="russo", sub_tracking=0.10, bar=W, bar_h=0.055, mx=0.16, my=0.14)
    add("5357adfe", "mix_white", "MIX (bijeli logotipi)", style="collage", cols=3, rows=4, items=[
        lg("trgovine/zara.svg", tint=W), lg("trgovine/hm.svg", tint=W), lgw("trgovine/pepco.svg", 1.0, "light"),
        lgw("trgovine/dm.png", 1.0, "light"),
        lgw("trgovine/tisak.png", 1.0, "light"), lg("trgovine/studenac_2.svg", tint=W), lg("trgovine/muller.svg", tint=W),
        lg("trgovine/spar_hrvatska.png", tint=W),
        lg("trgovine/nama.png", tint=W), lg("trgovine/konzum.png", tint=W), lgw("trgovine/plodine.png", 1.0, "light"),
        lg("trgovine/harvey_norman.svg", tint=W)])
    # kaufland_hrvatska white variant uses strip='all' to drop the white interior of the K icon too
    add("559d9a75", "nama", "NAMA", style="cutout", items=[lg("trgovine/nama.png", 1.0, tint=W)], mx=0.10, my=0.24)
    add("564f0ab9", "tommy", "TOMMY", style="cutout", my=0.18, items=[lg("trgovine/tommy.svg", 0.75, tint=W)])
    # ---- sheet 4
    add("5995a5cf", "studenac", "STUDENAC", style="cutout", items=[lg("trgovine/studenac_2.svg", 1.0)], mx=0.09, my=0.18)
    add("5a726f1a", "sport_vision", "SPORT VISION", style="cutout", items=[lg("odjeca_sport/sport_vision.svg", 1.0)], mx=0.10, my=0.12)
    add("5becd2aa", "lesnina", "LESNINA", style="cutout", gap=0.12, my=0.18, items=[lgw("trgovine/lesnina.png", 0.70, "light"), tx("NAMJEŠTAJ I DOM", 0.20, font="nunito_b", tracking=0.22)])
    add("5df25694", "konzum_hours", "KONZUM", style="cutout", gap=0.09, mx=0.12, my=0.14, items=[
        lg("trgovine/konzum.png", 0.42, tint=W), tx("RADNO VRIJEME", 0.22, font="poppins_b", tracking=0.12), tx("PON – NED  07 – 22 h", 0.15, font="poppins_sb", tracking=0.06)])
    add("6176576c", "muller", "MÜLLER", style="cutout", gap=0.09, items=[lg("trgovine/muller.svg", 0.70, tint=W)], mx=0.12, my=0.24)
    add("64bb0b17", "adidas", "ADIDAS", style="cutout", gap=0.08, items=[lg("odjeca_sport/adidas.png", 0.72, tint=W), tx("adidas", 0.26, font="poppins_b", tracking=0.0)], mx=0.14, my=0.18)
    add("6701feb6", "hm", "H&M", style="cutout", items=[lg("trgovine/hm.svg", 1.0, tint=W)], mx=0.10, my=0.16)
    add("69d0e760", "franck", "FRANCK", style="cutout", dir="h", gap=0.12, items=[lgw("hrana_pice/franck.png", 1.0, "light"), tx("KAVA I KOLAČI", 0.24, font="playfair_i", tracking=0.08)], mx=0.10, my=0.18)
    add("6c4d5209", "tommy", "TOMMY", style="cutout", gap=0.12, my=0.30, items=[lg("trgovine/tommy.svg", 0.55, tint=W), tx("ODJECA I OBUĆA", 0.16, font="poppins_sb", tracking=0.22)], mx=0.14)
    add("6efe877f", "zara", "ZARA", style="cutout", items=[lg("trgovine/zara.svg", 1.0, tint=W)], mx=0.07, my=0.20)
    add("6fe8436d", "spar", "SPAR", style="cutout", items=[lg("trgovine/spar_hrvatska.png", 1.0)], mx=0.08, my=0.18)
    add("74a0a6a0", "mix_color", "MIX (boje)", style="collage", cols=3, rows=3, items=[
        lg("trgovine/hm.svg"), lg("trgovine/pepco_2.svg"), lg("trgovine/zara.svg"),
        lg("trgovine/dm.png"), lg("trgovine/tisak.png"), lg("trgovine/studenac_2.svg"),
        lg("odjeca_sport/hervis.svg"), lg("odjeca_sport/sport_vision.svg"), lg("hrana_pice/franck.png")])
    # ---- sheet 5
    add("750ebc73", "zara_hm_cards", "ZARA · H&M", style="cards2", m=0.05, gap_x=0.03,
        left=dict(bg="A9D6F5", items=[lg("trgovine/zara.svg", 1.0)]),
        right=dict(bg="F7B8C8", items=[lg("trgovine/hm.svg", 1.0)]))
    add("75c5abb4", "lesnina", "LESNINA", style="panel", bg="5A3A2E", bg2="3A231B", gap=0.09, mx=0.14, my=0.20, items=[
        lgw("trgovine/lesnina.png", 0.44, "light"), br(W, 0.55, 0.035), tx("NAMJEŠTAJ I DOM", 0.14, font="nunito_b", color="F2C230", tracking=0.25)])
    add("7ce65028", "drinks_collage", "PIĆA", style="collage", cols=3, rows=2, items=[
        lg("hrana_pice/ozujsko.svg"), lg("hrana_pice/karlovacko.png"), lg("hrana_pice/cockta.svg"),
        lg("hrana_pice/jamnica.png"), lg("hrana_pice/cedevita.png"), lg("hrana_pice/ledo.png")])
    add("7db955db", "hervis", "HERVIS", style="cutout", items=[lgw("odjeca_sport/hervis.svg", 1.0, "light")], mx=0.07, my=0.20)
    add("7fa7f2da", "pepco", "PEPCO", style="panel", bg="FFFFFF", plain=True, items=[lg("trgovine/pepco.svg", 1.0)], mx=0.14, my=0.30)
    add("80c0866d", "a1", "A1", style="panel", bg="10161D", bg2="28323E", items=[lg("telekom_energija_posta/a1_hrvatska.png", 0.85, tint=W)], subtitle="BUDUĆNOST JE SADA", sub_fg=W, sub_font="rubik_m", sub_tracking=0.14, bar="E30613", bar_h=0.055, mx=0.14, my=0.16)
    add("8282e031", "pepco_2", "PEPCO", style="cutout", dir="h", gap=0.15, items=[lg("trgovine/pepco_2.svg", 1.0), lgw("trgovine/pepco.svg", 1.0, "light")], mx=0.09, my=0.24)
    add("8317c227", "ledo", "LEDO", style="panel", bg="E8F4FB", bg2="BFE3F5", items=[lg("hrana_pice/ledo.png", 0.88)], subtitle="SLADOLED I SMRZNUTA JELA", sub_fg="0B3C6B", sub_font="baloo2_b", sub_tracking=0.06, bar="1E88C7", bar_h=0.05, mx=0.12, my=0.16)
    add("83378e1f", "muller", "MÜLLER", style="cutout", items=[lg("trgovine/muller.svg", 1.0)], mx=0.08, my=0.20)
    add("850c6e69", "harvey_norman", "HARVEY NORMAN", style="cutout", gap=0.12, items=[lg("trgovine/harvey_norman.svg", 0.72, tint=W), tx("TEHNIKA I DOM", 0.16, font="lato_b", tracking=0.22)], mx=0.10, my=0.28)
    add("87e80428", "dm", "DM", style="panel", bg="F2F2F2", bg2="DCDCDC", items=[lg("trgovine/dm.png", 1.0)], mx=0.14, my=0.28)
    add("8d01e144", "studenac", "STUDENAC", style="cutout", gap=0.10, items=[lg("trgovine/studenac_2.svg", 0.62), tx("DOBRODOŠLI", 0.18, font="rubik_sb", tracking=0.22)], mx=0.10, my=0.26)
    # ---- sheet 6
    add("8ef18eb5", "kras", "KRAŠ", style="panel", bg="0F8B8D", bg2="0A6365", items=[lg("hrana_pice/kras_2.png", 0.88)], subtitle="SLATKA TRADICIJA", sub_fg=W, sub_font="robotoslab_b", sub_tracking=0.18, mx=0.18, my=0.16)
    add("8fd25cfd", "hrvatska", "HRVATSKA", style="flags", dir="h", gap=0.08, items=[
        lg("flags/zastava_hrvatske.png", 1.0), lg("flags/grb_hrvatske.png", 1.0), lg("flags/hrvatski_pleter_11.png", 1.0, tint=W)])
    add("938f4ba1", "dm", "DM", style="panel", bg="141414", bg2="333333", items=[lg("trgovine/dm.png", 1.0)], subtitle="LJEPOTA ZA VAS", sub_fg=W, sub_font="nunito_b", sub_tracking=0.18, mx=0.15, my=0.22)
    add("9496a89b", "plodine", "PLODINE", style="panel", bg="1E6FB8", bg2="0E4C86", items=[lg("trgovine/plodine.png", 0.80)], subtitle="-40% NA ODABRANE PROIZVODE", sub_fg=W, sub_font="robotoslab_b", sub_tracking=0.03, bar="FFD100", bar_h=0.045, mx=0.12, my=0.14)
    add("95bd053a", "hm", "H&M", style="panel", bg="FFFFFF", plain=True, items=[lg("trgovine/hm.svg", 1.0)], mx=0.14, my=0.28)
    add("95c2d1b1", "banks_white", "BANKE (bijelo)", style="collage", cols=3, rows=2, items=[
        lg("banke/zaba.png", tint=W), lg("banke/pbz.png", tint=W), lg("banke/otp_banka_2.png", tint=W),
        lg("banke/raiffeisen.png", mode="dark", tint=W), lg("banke/hpb.png", tint=W), lg("banke/addiko_bank_2.png", tint=W)])
    add("9f8470c5", "mix_color", "MIX (boje)", style="collage", cols=3, rows=3, items=[
        lg("trgovine/pepco_2.svg"), lg("trgovine/hm.svg"), lg("trgovine/zara.svg"),
        lg("trgovine/dm.png"), lg("trgovine/tisak.png"), lg("trgovine/studenac_2.svg"),
        lg("trgovine/spar_hrvatska.png"), lg("trgovine/konzum.png"), lg("odjeca_sport/hervis.svg")])
    add("a1cb09fd", "konzum_pattern", "KONZUM", style="pattern_logo", rows=8, fs=0.056, word_gap=0.65, items=[lg("trgovine/konzum.png", 1.0, tint=W)])
    add("a27a91bb", "nama", "NAMA", style="cutout", gap=0.12, items=[lg("trgovine/nama.png", 0.75, tint=W), tx("ROBNA KUĆA", 0.14, font="poppins_sb", tracking=0.28)], mx=0.12, my=0.28)
    add("a966d6a5", "tommy", "TOMMY", style="cutout", items=[lg("trgovine/tommy.svg", 0.40, tint=W)], mx=0.14, my=0.34)
    add("aa143725", "hervis", "HERVIS", style="cutout", gap=0.10, items=[lgw("odjeca_sport/hervis.svg", 0.62, "light"), tx("SPORT I MODA", 0.15, font="barlow_c_bi", tracking=0.25)], mx=0.12, my=0.24)
    add("ab2c9e52", "studenac", "STUDENAC", style="panel", bg="F47B20", bg2="E05A00", items=[lg("trgovine/studenac_2.svg", 0.9, tint=W)], mx=0.07, my=0.14)
    # ---- sheet 7
    add("b081b0cd", "hervis", "HERVIS", style="cutout", items=[lgw("odjeca_sport/hervis.svg", 1.0, "light")], mx=0.07, my=0.22)
    add("b16039ce", "rimac", "RIMAC", style="panel", bg="0E1A1F", bg2="27383F", items=[lg("auto/rimac_automobili.png", 1.0, tint=W)], subtitle="HRVATSKA BUDUĆNOST", sub_fg="D4AF37", sub_font="spacegrotesk_m", sub_tracking=0.22, mx=0.12, my=0.24)
    add("ba9934dc", "hm_sale", "H&M", style="cutout", gap=0.08, items=[tx("DO -60%", 0.42, font="playfair_blk", tracking=0.02), lg("trgovine/hm.svg", 0.42, tint=W)], mx=0.12, my=0.26)
    add("babf7416", "mix_color", "MIX (boje)", style="collage", cols=3, rows=3, items=[
        lg("hrana_pice/franck.png"), lg("trgovine/dm.png"), lg("trgovine/hm.svg"),
        lg("trgovine/pepco_2.svg"), lg("trgovine/tisak.png"), lg("trgovine/studenac_2.svg"),
        lg("trgovine/spar_hrvatska.png"), lg("trgovine/konzum.png"), lg("trgovine/lidl_hrvatska.png")])
    add("bb886f18", "muller", "MÜLLER", style="cutout", items=[lg("trgovine/muller.svg", 0.70)], mx=0.10, my=0.30)
    add("bc3a179f", "sport_vision", "SPORT VISION", style="panel", bg="FFFFFF", plain=True, items=[lg("odjeca_sport/sport_vision.svg", 1.0)], mx=0.14, my=0.12)
    add("bcb3e0e4", "tommy", "TOMMY", style="cutout", gap=0.10, items=[lg("trgovine/tommy.svg", 0.50, tint=W), tx("RADNO VRIJEME", 0.15, font="poppins_sb", tracking=0.18), tx("PON – SUB  09 – 21 h", 0.12, font="poppins_m", tracking=0.06)], mx=0.14, my=0.26)
    add("bf43677b", "emmezeta", "EMMEZETA", style="cutout", items=[lg("trgovine/emmezeta.svg", 1.0)], mx=0.08, my=0.22)
    add("c0cd164f", "hervis", "HERVIS", style="cutout", gap=0.10, items=[tx("UVIJEK NA VRHU", 0.34, font="barlow_c_bi", color="F2C230", tracking=0.04), lg("odjeca_sport/hervis.svg", 0.56)], mx=0.12, my=0.20)
    add("c550ad3d", "sport_duo", "SPORT VISION · HERVIS", style="duo",
        left=dict(bg="2A9D8F", bg2="1F6F78", items=[lg("odjeca_sport/sport_vision.svg", 0.9)], my=0.18),
        right=dict(bg="1F1F1F", bg2="101010", items=[lg("odjeca_sport/hervis.svg", 0.80)], my=0.20))
    add("c6d04bdb", "tommy", "TOMMY", style="panel", bg="E30613", bg2="B0040E", gap=0.09, mx=0.12, my=0.16, items=[lg("trgovine/tommy.svg", 0.62, tint=W)], subtitle="ODJECA I OBUĆA", sub_fg=W, sub_font="poppins_sb", sub_tracking=0.20)
    add("c6f617db", "zara", "ZARA", style="cutout", gap=0.10, items=[lg("trgovine/zara.svg", 0.75, tint=W), tx("NOVA KOLEKCIJA", 0.18, font="playfair_r", tracking=0.26)], mx=0.12, my=0.16)
    # ---- sheet 8
    add("c870d901", "pleter", "HRVATSKI PLETER", style="pattern_pleter", asset="flags/hrvatski_pleter_11.png", rows=3, mx=0.10, my=0.10)
    add("c9c624f5", "a1_duo", "A1", style="duo",
        left=dict(bg="161616", bg2="2A2A2A", items=[lg("telekom_energija_posta/a1_hrvatska.png", 0.72, tint=W), tx("5G", 0.22, font="rubik_blk", color="E30613", tracking=0.1)], my=0.16),
        right=dict(bg="D96CF0", bg2="FF9AD5", items=[tx("SVE U JEDNOM", 0.22, font="rubik_m", tracking=0.08)], my=0.30))
    add("cb653ee6", "nama_duo", "NAMA", style="duo",
        left=dict(bg="2E3B36", bg2="1C2622", items=[lg("trgovine/nama.png", 0.8, tint=W)], my=0.24),
        right=dict(bg="F2A6A6", bg2="E58A8A", items=[lg("trgovine/nama.png", 0.8)], my=0.24))
    add("cbf4b54e", "cockta", "COCKTA", style="cutout", items=[lg("hrana_pice/cockta.svg", 1.0)], mx=0.08, my=0.16)
    add("cc1c6511", "rimac", "RIMAC", style="cutout", items=[lg("auto/rimac_automobili.png", 1.0, tint="D4AF37")], mx=0.08, my=0.22)
    add("d33087c1", "zara", "ZARA", style="cutout", items=[lg("trgovine/zara.svg", 1.0, tint=W)], mx=0.12, my=0.24)
    add("dc8fb254", "dinamo", "GNK DINAMO", style="cutout", gap=0.10, items=[lg("odjeca_sport/gnk_dinamo.png", 0.72), tx("NAVIJAJ ZA DINAMO", 0.15, font="barlow_c_blk", tracking=0.14)], mx=0.12, my=0.20)
    add("e2e414e0", "pepco_2", "PEPCO", style="cutout", dir="h", gap=0.15, items=[lg("trgovine/pepco_2.svg", 1.0), lgw("trgovine/pepco.svg", 1.0, "light")], mx=0.09, my=0.24)
    add("e89ed1a8", "mix_color", "MIX (boje)", style="collage", cols=3, rows=3, items=[
        lg("trgovine/dm.png"), lg("hrana_pice/franck.png"), lg("trgovine/tisak.png"),
        lg("trgovine/studenac_2.svg"), lg("trgovine/spar_hrvatska.png"), lg("trgovine/konzum.png"),
        lg("trgovine/pepco_2.svg"), lg("trgovine/hm.svg"), lg("trgovine/lidl_hrvatska.png")])
    add("ea435270", "sport_vision", "SPORT VISION", style="cutout", gap=0.10, items=[lg("odjeca_sport/sport_vision.svg", 0.72), tx("SPORT VISION", 0.18, font="saira_c_eb", tracking=0.22)], mx=0.12, my=0.16)
    add("eb16d031", "hm_sale", "H&M", style="cutout", gap=0.07, items=[pl("SALE", "E50010", W, 0.42, font="mont_b", tracking=0.08, pad=0.6, radius=0.25), tx("DO -50%", 0.32, font="playfair_blk", tracking=0.02), lg("trgovine/hm.svg", 0.28, tint=W)], mx=0.14, my=0.12)
    add("ef35b188", "pleter", "HRVATSKI PLETER", style="pattern_pleter", asset="flags/hrvatski_pleter_11.png", rows=2, mx=0.07, my=0.12)
    # ---- sheet 9
    add("efb9da6f", "media_telecom", "MEDIJI, TELEKOM, POŠTA", style="collage", cols=3, rows=3, items=[
        lg("ostalo/hrt.png"), lg("ostalo/nova_tv.png"), lg("ostalo/rtl_hrvatska.svg"),
        lg("telekom_energija_posta/telemach_hrvatska.svg"), lg("telekom_energija_posta/hrvatski_telekom.png"), lg("telekom_energija_posta/a1_hrvatska.png"),
        lg("telekom_energija_posta/hrvatska_posta.svg"), lg("telekom_energija_posta/hep.svg"), lg("trgovine/tisak.png")])
    add("f02c8128", "jadrolinija", "JADROLINIJA", style="cutout", items=[lg("telekom_energija_posta/jadrolinija.svg", 1.0)], mx=0.10, my=0.26)
    add("f0c32cd6", "telecom_collage", "TELEKOM I ENERGIJA", style="collage", cols=3, rows=2, items=[
        lg("telekom_energija_posta/hrvatski_telekom.png"), lg("telekom_energija_posta/a1_hrvatska.png"), lg("telekom_energija_posta/telemach_hrvatska.svg"),
        lg("telekom_energija_posta/hep.svg"), lg("telekom_energija_posta/hrvatska_posta.svg"), lg("telekom_energija_posta/croatia_airlines.png")])
    add("f1adb1de", "audi", "AUDI", style="cutout", items=[lg("auto/audi.png", 1.0, tint=W)], mx=0.08, my=0.22)
    add("f39dd0cc", "kras", "KRAŠ", style="panel", bg="3B2A20", bg2="1E1410", items=[lg("hrana_pice/kras_2.png", 0.85)], subtitle="SLATKI UŽITAK", sub_fg=W, sub_font="robotoslab_b", sub_tracking=0.18, mx=0.12, my=0.14)
    add("f39f2a85", "zara", "ZARA", style="cutout", items=[lg("trgovine/zara.svg", 1.0, tint=W)], mx=0.06, my=0.24)
    add("f4fb3eac", "tisak", "TISAK", style="cutout", items=[lgw("trgovine/tisak.png", 1.0, "light")], mx=0.07, my=0.26)
    add("f7c322cc", "tommy", "TOMMY", style="cutout", items=[lg("trgovine/tommy.svg", 0.42, tint=W)], mx=0.14, my=0.34)
    add("f884bf4f", "a1", "A1", style="cutout", items=[lg("telekom_energija_posta/a1_hrvatska.png", 1.0)], mx=0.10, my=0.18)
    add("f9d8eeda", "konzum", "KONZUM", style="panel", bg="D71920", bg2="B01218", gap=0.10, mx=0.14, my=0.20, items=[lg("trgovine/konzum.png", 0.80, tint=W)], subtitle="SVE ZA VAŠ DOM", sub_fg=W, sub_font="poppins_sb", sub_tracking=0.10, sub_h=0.14)
    add("fc8a356d", "mix_white", "MIX (bijeli logotipi)", style="collage", cols=3, rows=4, items=[
        lg("trgovine/zara.svg", tint=W), lg("trgovine/hm.svg", tint=W), lgw("trgovine/pepco.svg", 1.0, "light"),
        lgw("trgovine/dm.png", 1.0, "light"),
        lgw("trgovine/tisak.png", 1.0, "light"), lg("trgovine/studenac_2.svg", tint=W), lg("trgovine/konzum.png", tint=W),
        lg("trgovine/spar_hrvatska.png", tint=W),
        lg("trgovine/nama.png", tint=W), lg("trgovine/harvey_norman.svg", tint=W), lg("trgovine/muller.svg", tint=W),
        lg("trgovine/emmezeta.svg", tint=W)])
    add("fd2b6906", "zara", "ZARA", style="cutout", items=[pl("ZARA", "FFFFFF", "000000", 1.0, font="bodonimoda_b", tracking=0.10, pad=0.45, radius=0.0)], mx=0.10, my=0.20)

    # ---- brand-matched typography for every remaining text element (no single shared Arial)
    def _walk(items):
        for el in items:
            if isinstance(el, list):
                yield from _walk(el)
            elif isinstance(el, dict):
                yield el

    for sp in L:
        style = bf.brand_style(bf.guess_brand_key(sp.get("brand")))
        pools = [sp.get("items", [])]
        for side in ("left", "right"):
            if isinstance(sp.get(side), dict):
                pools.append(sp[side].get("items", []))
        for pool in pools:
            for el in _walk(pool):
                if el.get("kind") != "text":
                    continue
                f = el.get("font", "bold")
                if f in ("bold", None):
                    el["font"] = style["sub"]
                elif f == "reg":
                    el["font"] = style["accent"]
                elif f == "italic":
                    el["font"] = "poppins_bi"
                elif f == "serif":
                    el["font"] = "bodonimoda_b"
        if sp.get("style") == "pattern_text" and sp.get("font", "bold") == "bold":
            sp["font"] = style["head"]
    # drop placeholder rows if any
    return [s for s in L if s.get("style")]


# ------------------------------------------------------------------ encode / verify
def load_inventory():
    rows = list(csv.DictReader(open(INV, encoding="utf-8")))
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    return by


def find_source(name):
    for d in RFO_DIRS:
        p = d / f"{name}.dgtex"
        if p.is_file():
            return p
    return None


def existing_keys():
    keys = set()
    for p in EXISTING_ROOT.rglob("*.dgtex"):
        if OUT_DIR in p.parents:
            continue
        try:
            keys.add(dgtex.read_dgtex(p)["key"])
        except Exception:
            pass
    return keys


def content_margin_check(img, mode):
    """For cutouts: bbox of alpha>8 must sit inside 4.5% margins (when style fills less than full face)."""
    a = np.asarray(img.convert("RGBA"))[..., 3]
    ys, xs = np.where(a > 8)
    if len(xs) == 0:
        return 1.0, "EMPTY"
    W, H = img.size
    m = min(xs.min() / W, (W - 1 - xs.max()) / W, ys.min() / H, (H - 1 - ys.max()) / H)
    return float(m), ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--png-only", action="store_true")
    ap.add_argument("--dgtex-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()

    L = specs()
    outs = [x["out"] for x in L]
    assert len(outs) == len(set(outs)), "duplicate out names"
    slots = [x["slot"] for x in L]
    assert len(slots) == len(set(slots)), "duplicate slots"
    by = load_inventory()
    used = existing_keys()
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.is_file() else {}
    if args.only:
        L = [x for x in L if x["out"] in args.only or x["slot"] in args.only]

    print(f"{len(L)} spec(s)")
    for i, sp in enumerate(L, 1):
        name = sp["out"]
        src_name = "store_sign_" + sp["slot"]
        rfo = by.get(src_name)
        if not rfo:
            print(f"[{i}] {name}: RFO slot {src_name} NOT FOUND in inventory")
            continue
        r = rfo[0]
        w, h = int(r["width"]), int(r["height"])
        key = r["key"]
        pool_rel = r["pool_rel"]
        src = find_source(src_name)
        if src is None:
            print(f"[{i}] {name}: source dgtex for {src_name} not found")
            continue
        png = PNG_DIR / f"{name}.png"
        out = OUT_DIR / f"{name}.dgtex"
        rec = dict(out=name, slot=src_name, brand=sp["brand"], style=sp["style"], key=key, pool_rel=pool_rel,
                   width=w, height=h, format=r["format"])
        try:
            src_dg = dgtex.read_dgtex(src)
            src_prev = dgtex_preview.decode_dgtex(src)
            src_alpha_min = src_prev.convert("RGBA").getchannel("A").getextrema()[0]
        except Exception as e:
            print(f"[{i}] {name}: cannot decode source {src}: {e}")
            rec["error"] = f"source decode: {e}"
            results[name] = rec
            continue
        source_transparent = src_alpha_min < 255
        style_transparent = sp["style"] in ("cutout", "collage", "cards2", "cutout_card", "pattern_text", "pattern_logo", "pattern_pleter", "cutout_stripes", "flags")
        if sp["style"] == "collage" and sp.get("opaque_bg"):
            style_transparent = False
        rec["source_transparent"] = bool(source_transparent)
        if source_transparent != style_transparent:
            print(f"[{i}] {name}: WARNING alpha mode mismatch source_transparent={source_transparent} style_transparent={style_transparent}")
            rec["alpha_mismatch"] = True
        if key in used:
            print(f"[{i}] {name}: SKIP key {key} already used by another RCO dgtex")
            rec["skipped"] = "key already used"
            results[name] = rec
            continue

        if not args.dgtex_only:
            try:
                img = compose(sp, w, h)
                if style_transparent:
                    img = img.convert("RGBA")
                else:
                    img = img.convert("RGB")
                img.save(png, "PNG", optimize=True)
                rec["png"] = str(png)
                rec["png_bytes"] = png.stat().st_size
                if style_transparent:
                    m, err = content_margin_check(img, sp["style"])
                    rec["alpha_margin_min"] = round(m, 3)
                    if sp["style"] in ("cutout", "collage", "cards2", "flags") and m < 0.045:
                        rec["margin_warning"] = f"alpha bbox margin {m:.3f} < 0.045"
                        print(f"[{i}] {name}: WARNING alpha margin {m:.3f}")
                    rec["alpha_coverage"] = round(float((np.asarray(img.convert('RGBA'))[..., 3] > 8).mean()), 3)
            except Exception as e:
                print(f"[{i}] {name}: PNG ERROR {e}")
                traceback.print_exc()
                rec["png_error"] = str(e)
                results[name] = rec
                continue
        if args.png_only:
            results[name] = rec
            print(f"[{i}/{len(L)}] {name}: PNG {w}x{h} ({sp['brand']}) ok")
            continue
        if not png.is_file():
            print(f"[{i}] {name}: PNG missing")
            continue
        if out.is_file() and not args.force and results.get(name, {}).get("dgtex_bytes", 0) > 1024:
            print(f"[{i}/{len(L)}] {name}: dgtex exists, skip (use --force)")
            continue
        t0 = time.time()
        pool_path = GAME / pool_rel.replace("\\", "/")
        ns = argparse.Namespace(pool=str(pool_path), png=str(png), out=str(out), pool_rel=None,
                                normal_map=False, key=key, name=None)
        try:
            stream_texture.cmd_replace(ns)
        except SystemExit as e:
            print(f"[{i}] {name}: REPLACE FAILED {e}")
            rec["dgtex_error"] = str(e)
            results[name] = rec
            RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            continue
        except Exception as e:
            print(f"[{i}] {name}: REPLACE EXC {e}")
            traceback.print_exc()
            rec["dgtex_error"] = str(e)
            results[name] = rec
            RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            continue
        dt = time.time() - t0
        try:
            rd = dgtex.read_dgtex(out)
            src_fields = ttpf.descriptor_fields(src_dg["record"])
            out_fields = ttpf.descriptor_fields(rd["record"])
            dims_ok = (src_fields["width"], src_fields["height"], src_fields["format"]) == (out_fields["width"], out_fields["height"], out_fields["format"])
            ok = (rd["key"] == int(key, 16) and rd["pool_rel"] == pool_rel and rd["action"] == dgtex.REPLACE
                  and out.stat().st_size > 1024 and dims_ok and (w, h) == (out_fields["width"], out_fields["height"]))
            rec.update(dgtex=str(out), dgtex_bytes=out.stat().st_size, key_out=f"0x{rd['key']:016X}",
                       pool_rel_out=rd["pool_rel"], verified=bool(ok), seconds=round(dt, 2))
            if not ok:
                rec["dgtex_error"] = "verification mismatch"
                print(f"[{i}] {name}: VERIFY MISMATCH dims_ok={dims_ok}")
            else:
                used.add(int(key, 16))
                print(f"[{i}/{len(L)}] {name}: dgtex {out.stat().st_size//1024}KB in {dt:.1f}s verified=True ({sp['brand']})")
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
