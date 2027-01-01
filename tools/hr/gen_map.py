#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for RFO real-south-florida:
   - 10 blips (map pins/avatars) -> Croatian venues / services
   - 96 district banners (48 names + 48 glow) -> Croatian place names (RCO map naming)
Outputs PNGs to build/pngs_map_phone2/map and tools/hr/manifest_map.json.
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

S = 3
W, H = 512, 128
F_DARK = str(C.FONT_DIR / "ariblk.ttf") if (C.FONT_DIR / "ariblk.ttf").is_file() else C.F_BOLD
F_IMPACT = C.F_IMPACT
F_BOLD = C.F_BOLD
F_GEORGIA = str(C.FONT_DIR / "georgiab.ttf")
F_GEORGIABI = str(C.FONT_DIR / "georgiaz.ttf")
F_SCRIPT = str(C.FONT_DIR / "segoescb.ttf")
F_BOOK = str(C.FONT_DIR / "BOOKOSB.TTF")
F_BRUSH = str(C.FONT_DIR / "segoeprb.ttf")
F_SERIF = str(C.FONT_DIR / "timesbd.ttf")

WHITE = "#FFFFFF"
RED = "#E1252B"
BLUE = "#1B4FA8"
NAVY = "#12306E"
TEAL = "#0F8B8D"
CYAN = "#29B6D8"
GREEN = "#1F8A4C"
GOLD = "#F2B632"
ORANGE = "#F26B21"
PURPLE = "#6B3FA0"
PINK = "#E23B8E"
DARK = "#141820"

C_ = lambda h: C.rgb(h) + (255,)


# ------------------------------------------------------------------------------------------------
# text helpers (logical 512x128 coords; canvas is S times larger)
def _fit_size(text, font_path, max_w, max_h, stroke=0, lo=6, hi=320):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    best = lo
    while lo <= hi:
        mid = (lo + hi) // 2
        f = C.font(font_path, mid)
        l, t, r, b = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
        if (r - l) <= max_w and (b - t) <= max_h:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def _text_layer(text, font_path, size, colors, stroke=0, stroke_fill=None, pad=12):
    """Render text into its own RGBA layer. colors: hex/tuple (solid) or [c1, c2] vertical gradient."""
    f = C.font(font_path, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = (r - l) + 2 * pad, (b - t) + 2 * pad
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    ox, oy = pad - l, pad - t
    if stroke and stroke_fill is not None:
        sf = C.rgb(stroke_fill) + (255,)
        dl.text((ox, oy), text, font=f, fill=sf, stroke_width=stroke, stroke_fill=sf)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((ox, oy), text, font=f, fill=255)
    grad = isinstance(colors, (list, tuple)) and len(colors) == 2 and isinstance(colors[0], (str, tuple, list))
    if grad:
        c1, c2 = C.rgb(colors[0]), C.rgb(colors[1])
        g = Image.new("RGBA", (w, h))
        gp = g.load()
        y0, y1 = pad, h - pad
        for y in range(h):
            tt = min(1.0, max(0.0, (y - y0) / max(1, y1 - y0 - 1)))
            col = tuple(round(c1[k] + (c2[k] - c1[k]) * tt) for k in range(3)) + (255,)
            for x in range(w):
                gp[x, y] = col
    else:
        g = Image.new("RGBA", (w, h), C.rgb(colors) + (255,))
    g.putalpha(mask)
    layer.alpha_composite(g)
    return layer


def add_text(canvas, text, font_path, colors, box, stroke=0, stroke_fill=None, shadow=None,
             max_size=140, pad=0.0):
    """Fit text into logical box (x0,y0,x1,y1) on S-scaled canvas, centered."""
    x0, y0, x1, y1 = [v * S for v in box]
    bw, bh = (x1 - x0) - 2 * pad * S, (y1 - y0) - 2 * pad * S
    size = _fit_size(text, font_path, bw, bh, stroke=stroke * S, lo=8, hi=max_size * S)
    layer = _text_layer(text, font_path, size, colors, stroke=stroke * S, stroke_fill=stroke_fill,
                        pad=max(8, stroke * S + 6))
    if layer.width > bw + 2 * S and layer.width > 0:
        # antialias rounding can overshoot by a pixel or two; shrink once
        layer = layer.resize((int(bw), max(1, int(layer.height * bw / layer.width))), Image.Resampling.LANCZOS)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    px, py = cx - layer.width // 2, cy - layer.height // 2
    if shadow:
        dx, dy, alpha = shadow
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        sh.putalpha(a)
        canvas.alpha_composite(sh, (px + dx * S, py + dy * S))
    canvas.alpha_composite(layer, (px, py))
    return (px, py, layer.width, layer.height)


# ------------------------------------------------------------------------------------------------
# glyphs
def _wave(d, x0, y0, x1, y1, color, width, amp=0.22, freq=1.4, phase=0.0):
    pts = []
    n = 40
    for i in range(n + 1):
        u = i / n
        pts.append((x0 + u * (x1 - x0), (y0 + y1) / 2 + amp * (y1 - y0) / 2 * math.sin(u * 2 * math.pi * freq + phase)))
    d.line(pts, fill=color, width=width, joint="curve")
    r = width / 2
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=color)


def draw_glyph(im, kind, box, c1, c2=None):
    x0, y0, x1, y1 = [v * S for v in box]
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(im, "RGBA")
    col1 = C.rgb(c1) + (255,)
    col2 = (C.rgb(c2) + (255,)) if c2 else col1
    px = lambda u: x0 + u * w
    py = lambda v: y0 + v * h
    if kind == "wave":
        lw = max(2, int(w * 0.085))
        for k in range(3):
            _wave(d, px(0.0), py(0.08 + 0.28 * k), px(1.0), py(0.36 + 0.28 * k), col1 if k != 1 else col2, lw, freq=1.2, phase=k * 1.2)
    elif kind == "sun":
        cx, cy, r = px(0.5), py(0.5), w * 0.2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col1)
        lw = max(2, int(w * 0.075))
        for k in range(10):
            a = k * math.pi / 5
            r1, r2 = w * 0.3, w * 0.47
            d.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)), fill=col2, width=lw)
    elif kind == "mountain":
        d.polygon([(px(0.02), py(0.9)), (px(0.34), py(0.16)), (px(0.56), py(0.56)), (px(0.72), py(0.28)), (px(0.98), py(0.9))], fill=col1)
        d.polygon([(px(0.34), py(0.16)), (px(0.24), py(0.4)), (px(0.31), py(0.34)), (px(0.37), py(0.41)), (px(0.45), py(0.35))], fill=col2)
        d.polygon([(px(0.72), py(0.28)), (px(0.65), py(0.44)), (px(0.72), py(0.39)), (px(0.79), py(0.44))], fill=col2)
        d.rectangle((px(0.0), py(0.88), px(1.0), py(0.94)), fill=col2)
    elif kind == "leaf":
        pts_t, pts_b = [], []
        n = 24
        for i in range(n + 1):
            u = i / n
            t = 0.3 * math.sin(math.pi * u) ** 0.8
            pts_t.append((px(0.06 + 0.88 * u), py(0.5 - t)))
            pts_b.append((px(0.06 + 0.88 * u), py(0.5 + t)))
        d.polygon(pts_t + pts_b[::-1], fill=col1)
        d.line((px(0.08), py(0.5), px(0.95), py(0.5)), fill=col2, width=max(2, int(w * 0.05)))
        for k in range(3):
            xx = 0.3 + k * 0.18
            d.line((px(xx), py(0.5), px(xx + 0.1), py(0.5 - 0.16)), fill=col2, width=max(1, int(w * 0.03)))
            d.line((px(xx), py(0.5), px(xx + 0.1), py(0.5 + 0.16)), fill=col2, width=max(1, int(w * 0.03)))
    elif kind == "palm":
        lw = max(3, int(w * 0.085))
        d.line([(px(0.38), py(0.96)), (px(0.46), py(0.62)), (px(0.54), py(0.36))], fill=col2, width=lw, joint="curve")
        tx, ty = px(0.54), py(0.36)
        for ang, ln in [(-2.9, 0.55), (-2.2, 0.62), (-1.5, 0.55), (-0.9, 0.6), (-0.25, 0.52), (0.35, 0.42)]:
            pts = []
            for i in range(11):
                u = i / 10
                pts.append((tx + math.cos(ang) * ln * w * u + math.cos(ang + 1.57) * 0.12 * w * u * u,
                            ty + math.sin(ang) * ln * w * u + math.sin(ang + 1.57) * 0.12 * w * u * u + 0.12 * w * u * u))
            d.line(pts, fill=col1, width=lw, joint="curve")
    elif kind == "star":
        C.draw_star(d, px(0.5), py(0.5), w * 0.46, col1)
        C.draw_star(d, px(0.5), py(0.5), w * 0.2, col2)
    elif kind == "checker":
        sw, sh = int(w), int(h)
        mask = Image.new("L", (sw, sh), 0)
        dm = ImageDraw.Draw(mask)
        dm.polygon([(0.14 * w, 0.06 * h), (0.86 * w, 0.06 * h), (0.86 * w, 0.56 * h), (0.5 * w, 0.95 * h), (0.14 * w, 0.56 * h)], fill=255)
        pat = Image.new("RGBA", (sw, sh), (255, 255, 255, 255))
        dp = ImageDraw.Draw(pat)
        n = 5
        cell = max(1, int(0.72 * w / n))
        ox, oy = int(0.14 * w), int(0.08 * h)
        for i in range(n + 1):
            for j in range(n + 1):
                if (i + j) % 2 == 0:
                    dp.rectangle((ox + i * cell, oy + j * cell, ox + (i + 1) * cell, oy + (j + 1) * cell), fill=C.rgb(RED) + (255,))
        tile = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        tile.paste(pat, (0, 0), mask)
        im.alpha_composite(tile, (x0, y0))
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(0.14 * w, 0.06 * h), (0.86 * w, 0.06 * h), (0.86 * w, 0.56 * h), (0.5 * w, 0.95 * h), (0.14 * w, 0.56 * h), (0.14 * w, 0.06 * h)],
               fill=col1, width=max(2, int(w * 0.045)))
    elif kind == "plane":
        pts = [(0.5, 0.02), (0.58, 0.02), (0.61, 0.37), (0.99, 0.57), (0.99, 0.66), (0.61, 0.55), (0.58, 0.8),
               (0.73, 0.9), (0.73, 0.96), (0.5, 0.88), (0.27, 0.96), (0.27, 0.9), (0.42, 0.8), (0.39, 0.55),
               (0.01, 0.66), (0.01, 0.57), (0.39, 0.37), (0.42, 0.02)]
        d.polygon([(px(u), py(v)) for u, v in pts], fill=col1)
    elif kind == "anchor":
        lw = max(3, int(w * 0.085))
        cx = px(0.5)
        d.ellipse((cx - 0.13 * w, py(0.02), cx + 0.13 * w, py(0.02) + 0.26 * w), outline=col1, width=lw)
        d.line((cx, py(0.3), cx, py(0.95)), fill=col1, width=lw)
        d.line((px(0.24), py(0.44), px(0.76), py(0.44)), fill=col1, width=lw)
        d.arc((px(0.1), py(0.38), px(0.9), py(1.08)), 20, 160, fill=col1, width=lw)
    elif kind == "bridge":
        lw = max(3, int(w * 0.06))
        d.line((px(0.02), py(0.74), px(0.98), py(0.74)), fill=col1, width=lw)
        for tx in (0.3, 0.7):
            d.rectangle((px(tx) - lw // 2, py(0.14), px(tx) + lw // 2, py(0.95)), fill=col2)
        for a, b in ((0.02, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 0.98)):
            bx = (px(a) + px(b)) / 2
            bw_ = abs(px(b) - px(a))
            top = py(0.16) if (abs(a - 0.3) < 0.01 or abs(b - 0.7) < 0.01) else py(0.42)
            d.arc((bx - bw_ / 2, top, bx + bw_ / 2, py(0.74) + (py(0.74) - top)), 180, 360, fill=col1, width=max(2, lw - 2))
    elif kind == "falls":
        lw = max(3, int(w * 0.1))
        d.line((px(0.02), py(0.16), px(0.98), py(0.16)), fill=col2, width=lw)
        for k, xx in enumerate((0.22, 0.44, 0.66, 0.86)):
            x = px(xx)
            d.line((x, py(0.2), x, py(0.86 - 0.06 * (k % 2))), fill=col1 if k % 2 == 0 else col2, width=lw)
        d.arc((px(0.05), py(0.66), px(0.66), py(1.02)), 10, 170, fill=col1, width=lw)
        d.arc((px(0.34), py(0.66), px(0.95), py(1.02)), 10, 170, fill=col2, width=lw)
    elif kind == "skyline":
        blds = [(0.0, 0.34, 0.3), (0.07, 0.24, 0.52), (0.15, 0.3, 0.42), (0.23, 0.24, 0.62), (0.31, 0.28, 0.38),
                (0.39, 0.22, 0.7), (0.47, 0.28, 0.48), (0.55, 0.22, 0.58), (0.63, 0.26, 0.42), (0.71, 0.22, 0.66),
                (0.79, 0.28, 0.5), (0.87, 0.24, 0.4), (0.94, 0.26, 0.32)]
        for (bx, bw_, bh) in blds:
            d.rectangle((px(bx), py(0.92 - bh), px(bx + bw_), py(0.92)), fill=col1)
            # windows
            nx = max(1, int(bw_ * 18))
            ny = max(1, int(bh * 9))
            for i in range(nx):
                for j in range(ny):
                    if (i * 3 + j * 5) % 4 == 0:
                        wx = px(bx + bw_ * (0.2 + 0.6 * i / max(1, nx - 1))) if nx > 1 else px(bx + bw_ / 2)
                        wy = py(0.92 - bh + 0.05 + (bh - 0.08) * j / max(1, ny))
                        s_ = max(1, int(w * 0.012))
                        d.rectangle((wx, wy, wx + s_, wy + s_ * 1.3), fill=col2)
    elif kind == "tower":
        d.rectangle((px(0.3), py(0.4), px(0.7), py(0.95)), fill=col1)
        d.polygon([(px(0.2), py(0.42)), (px(0.5), py(0.16)), (px(0.8), py(0.42))], fill=col2)
        for bx in (0.26, 0.38, 0.5, 0.62, 0.7):
            d.rectangle((px(bx), py(0.32), px(bx + 0.06), py(0.42)), fill=col2)
        d.rounded_rectangle((px(0.42), py(0.68), px(0.58), py(0.96)), radius=int(w * 0.06), fill=col2)
        d.ellipse((px(0.42), py(0.48), px(0.58), py(0.48) + 0.16 * w), fill=col2)
        d.line((px(0.5), py(0.16), px(0.5), py(0.02)), fill=col2, width=max(2, int(w * 0.04)))
        d.polygon([(px(0.5), py(0.02)), (px(0.68), py(0.07)), (px(0.5), py(0.12))], fill=c1 and C.rgb(RED) + (255,))
    elif kind == "house":
        d.polygon([(px(0.04), py(0.5)), (px(0.5), py(0.06)), (px(0.96), py(0.5))], fill=col1)
        d.rectangle((px(0.16), py(0.48), px(0.84), py(0.94)), fill=col1)
        d.rectangle((px(0.41), py(0.64), px(0.59), py(0.94)), fill=col2)
        d.rectangle((px(0.66), py(0.56), px(0.76), py(0.68)), fill=col2)
    elif kind == "island":
        d.ellipse((px(0.08), py(0.5), px(0.66), py(1.1)), fill=col2)
        d.ellipse((px(0.58), py(0.08), px(0.9), py(0.4)), fill=col1)
        lw = max(2, int(w * 0.07))
        for k in range(2):
            _wave(d, px(0.0), py(0.72 + 0.14 * k), px(1.0), py(0.9 + 0.14 * k), col1, lw, freq=1.0, phase=k)
    elif kind == "arena":
        lw = max(3, int(w * 0.08))
        d.ellipse((px(0.04), py(0.36), px(0.96), py(0.92)), outline=col1, width=lw)
        d.ellipse((px(0.22), py(0.44), px(0.78), py(0.78)), outline=col2, width=max(2, lw - 2))
        for xx in (0.2, 0.34, 0.5, 0.66, 0.8):
            top = 0.56 if xx in (0.34, 0.5, 0.66) else 0.62
            d.line((px(xx), py(top), px(xx), py(0.86)), fill=col1, width=max(2, int(w * 0.045)))
        d.arc((px(0.12), py(0.26), px(0.88), py(0.72)), 190, 350, fill=col2, width=lw)
    elif kind == "flagcheck":
        cols, rows = 6, 5
        x_0, y_0 = px(0.06), py(0.16)
        cw, ch = 0.86 * w / cols, 0.66 * h / rows
        for i in range(cols):
            for j in range(rows):
                col = C.rgb(RED) + (255,) if (i + j) % 2 == 0 else (255, 255, 255, 255)
                d.rectangle((x_0 + i * cw, y_0 + j * ch, x_0 + (i + 1) * cw, y_0 + (j + 1) * ch), fill=col)
        d.rectangle((x_0, y_0, x_0 + cols * cw, y_0 + rows * ch), outline=col1, width=max(2, int(w * 0.04)))


# ------------------------------------------------------------------------------------------------
# district logo styles
def finish(canvas):
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def logo_caps_grad(name, font, cols, stroke_col, glyph=None, glyph_cols=("#F2B632", "#E1252B")):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    if glyph:
        draw_glyph(cv, glyph, (14, 16, 118, 112), *glyph_cols)
        add_text(cv, name, font, cols, (112, 8, 500, 120), stroke=3, stroke_fill=stroke_col, shadow=(2, 3, 0.45))
    else:
        add_text(cv, name, font, cols, (8, 8, 504, 120), stroke=3, stroke_fill=stroke_col, shadow=(2, 3, 0.45))
    return finish(cv)


def logo_caps_outline(name, font, fill, stroke_col, glyph=None, glyph_cols=(WHITE, None)):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    if glyph:
        draw_glyph(cv, glyph, (16, 18, 112, 110), *glyph_cols)
        add_text(cv, name, font, fill, (106, 10, 498, 118), stroke=5, stroke_fill=stroke_col, shadow=(2, 3, 0.4))
    else:
        add_text(cv, name, font, fill, (8, 10, 504, 118), stroke=5, stroke_fill=stroke_col, shadow=(2, 3, 0.4))
    return finish(cv)


def logo_skyline(name, font, bg_cols, win_col, text_fill=WHITE, stroke_col="#0E1B45"):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    draw_glyph(cv, "skyline", (6, 4, 506, 124), *bg_cols)
    add_text(cv, name, font, text_fill, (14, 12, 498, 116), stroke=4, stroke_fill=stroke_col, shadow=(2, 3, 0.4))
    return finish(cv)


def logo_script(name, font, cols, stroke_col=None, glyph=None, glyph_cols=(GOLD, WHITE)):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    if glyph:
        draw_glyph(cv, glyph, (18, 16, 110, 112), *glyph_cols)
        add_text(cv, name, font, cols, (100, 8, 502, 120), stroke=2 if stroke_col else 0, stroke_fill=stroke_col, shadow=(2, 3, 0.45))
    else:
        add_text(cv, name, font, cols, (10, 6, 502, 122), stroke=2 if stroke_col else 0, stroke_fill=stroke_col, shadow=(2, 3, 0.45))
    return finish(cv)


def logo_pill(name, font, bg, fg, glyph=None, glyph_cols=(WHITE, None), border=None):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    d.rounded_rectangle((10 * S, 14 * S, 502 * S, 114 * S), radius=50 * S, fill=C.rgb(bg) + (255,),
                        outline=(C.rgb(border) + (255,)) if border else None, width=(3 * S) if border else 0)
    if glyph:
        draw_glyph(cv, glyph, (28, 26, 104, 102), *glyph_cols)
        add_text(cv, name, font, fg, (104, 20, 488, 108), max_size=100)
    else:
        add_text(cv, name, font, fg, (26, 20, 486, 108), max_size=100)
    return finish(cv)


def logo_box(name, font, bg, fg, glyph=None, glyph_cols=(WHITE, None), lines=1, border=None):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    d.rounded_rectangle((26 * S, 10 * S, 486 * S, 118 * S), radius=18 * S, fill=C.rgb(bg) + (255,),
                        outline=(C.rgb(border) + (255,)) if border else None, width=(3 * S) if border else 0)
    if glyph:
        draw_glyph(cv, glyph, (38, 22, 104, 106), *glyph_cols)
        tx0 = 108
    else:
        tx0 = 40
    if lines == 2:
        parts = name.split("\n")
        if len(parts) == 1:
            parts = [name]
        n = len(parts)
        fsize = 100 if n == 1 else (58 if n == 2 else 42)
        for i, part in enumerate(parts):
            add_text(cv, part, font, fg, (tx0, 16 + i * (92 // n), 476, 16 + (i + 1) * (92 // n)), max_size=fsize)
    else:
        add_text(cv, name, font, fg, (tx0, 18, 476, 110), max_size=100)
    return finish(cv)


def logo_stack(name, font1, cols1, font2, cols2, accent, glyph=None, glyph_cols=(GOLD, None), line2=None):
    """Two-line stacked wordmark with accent bar."""
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    if line2 is None:
        parts = name.split("\n")
        line2 = parts[1] if len(parts) > 1 else None
    x0 = 14
    if glyph:
        draw_glyph(cv, glyph, (12, 18, 100, 110), *glyph_cols)
        x0 = 122
    if line2:
        add_text(cv, name.split("\n")[0], font1, cols1, (x0, 6, 504, 70), stroke=2, stroke_fill=accent, shadow=(1, 2, 0.4))
        d.rectangle((x0 + 8, 70 * S, 502 * S, 78 * S), fill=C.rgb(accent) + (255,))
        add_text(cv, line2, font2, cols2, (x0, 82, 504, 124), stroke=0, shadow=None)
    else:
        add_text(cv, name, font1, cols1, (x0, 6, 504, 122), stroke=2, stroke_fill=accent, shadow=(1, 2, 0.4))
    return finish(cv)


def logo_colorful(name, font, palette, stroke_col=DARK):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    # render each letter separately and distribute across width
    pad = 10
    layers = []
    for i, ch in enumerate(name):
        col = palette[i % len(palette)]
        lay = _text_layer(ch, font, 360, col, stroke=8, stroke_fill=stroke_col, pad=20)
        layers.append(lay)
    if not layers:
        return finish(cv)
    hh = max(l.height for l in layers)
    total_w = sum(l.width for l in layers)
    # target width up to 480 logical px
    scale = min((480 * S) / total_w, (108 * S) / hh)
    pos = (W * S - total_w * scale) / 2
    cy = (H * S) / 2
    for lay in layers:
        nw, nh = max(1, int(lay.width * scale)), max(1, int(lay.height * scale))
        r = lay.resize((nw, nh), Image.Resampling.LANCZOS)
        # crop horizontally to reduce transparent padding overlap
        cv.alpha_composite(r, (int(pos), int(cy - r.height / 2)))
        pos += nw * 0.86
    # recentre
    bb = cv.getbbox()
    if bb:
        dx = (cv.width - (bb[0] + bb[2])) // 2
        dy = (cv.height - (bb[1] + bb[3])) // 2
        out = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        out.alpha_composite(cv, (dx, dy))
        cv = out
    return finish(cv)


def logo_neon(name, font, neon, core, inner=None):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    size = _fit_size(name, font, 468 * S, 92 * S, stroke=0, lo=8, hi=300 * S // 1)
    glow = _text_layer(name, font, size, neon, stroke=0, pad=26)
    # blurred halo
    halo = glow.filter(ImageFilter.GaussianBlur(10))
    halo2 = glow.filter(ImageFilter.GaussianBlur(4))
    cx, cy = (W * S) // 2, (H * S) // 2
    for layer in (halo, halo2):
        cv.alpha_composite(layer, (cx - layer.width // 2, cy - layer.height // 2))
    if inner:
        # thick neon tube, then bright core
        tube = _text_layer(name, font, size, neon, stroke=6, stroke_fill=neon, pad=16)
        core_l = _text_layer(name, font, size, core, stroke=0, pad=16)
        for layer in (tube, core_l):
            cv.alpha_composite(layer, (cx - layer.width // 2, cy - layer.height // 2))
    else:
        core_l = _text_layer(name, font, size, core, stroke=4, stroke_fill=neon, pad=16)
        cv.alpha_composite(core_l, (cx - core_l.width // 2, cy - core_l.height // 2))
    return finish(cv)


def logo_serif(name, font, cols, stroke_col, glyph=None, glyph_cols=("#F2B632", "#12306E")):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    if glyph:
        draw_glyph(cv, glyph, (16, 14, 114, 114), *glyph_cols)
        add_text(cv, name, font, cols, (106, 12, 500, 118), stroke=2, stroke_fill=stroke_col, shadow=(1, 2, 0.5))
    else:
        add_text(cv, name, font, cols, (8, 10, 504, 120), stroke=2, stroke_fill=stroke_col, shadow=(1, 2, 0.5))
    return finish(cv)


def logo_outline(name, font, col, glyph=None, glyph_cols=(GOLD, None)):
    cv = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    x0 = 10
    if glyph:
        draw_glyph(cv, glyph, (18, 16, 110, 112), *glyph_cols)
        x0 = 104
    bw = (504 - x0) * S
    size = _fit_size(name, font, bw, 100 * S, stroke=4 * S, lo=8, hi=260 * S)
    f = C.font(font, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = tmp.textbbox((0, 0), name, font=f, stroke_width=4 * S)
    layer = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.text((20 - l, 20 - t), name, font=f, fill=(0, 0, 0, 0), stroke_width=4 * S, stroke_fill=C.rgb(col) + (255,))
    # hollow: redraw with transparent fill by using mask: draw stroke then erase interior
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).text((20 - l, 20 - t), name, font=f, fill=255)
    inner = Image.new("L", layer.size, 255)
    ImageDraw.Draw(inner).text((20 - l, 20 - t), name, font=f, fill=0)
    a = layer.getchannel("A")
    import PIL.ImageChops as IC
    layer.putalpha(IC.multiply(a, inner))
    cx, cy = (x0 * S + 504 * S) // 2, (H * S) // 2
    cv.alpha_composite(layer, (cx - layer.width // 2, cy - layer.height // 2))
    return finish(cv)


# ------------------------------------------------------------------------------------------------
# district specifications: (rfo_name, display, style, params, label)
def build_districts():
    spec = {}

    def add(name, label, fn):
        spec[name] = (label, fn)

    add("allapattah", "KMAN", lambda: logo_caps_grad("KMAN", F_IMPACT, ["#FFB347", "#E1252B"], "#2A0C06"))
    add("apalachicola", "ČAKOVEC", lambda: logo_serif("ČAKOVEC", F_GEORGIA, ["#FFD77A", "#E08A1E"], "#4A2400", glyph="tower", glyph_cols=("#E08A1E", "#FFD77A")))
    add("big_cypress", "LONJSKO POLJE", lambda: logo_stack("LONJSKO\nPOLJE", F_BOLD, ["#D6F5A8", "#5DBB46"], F_BOLD, GOLD, "#14532D", glyph="leaf", glyph_cols=("#7AC143", "#F2B632")))
    add("brickell", "TROGIR", lambda: logo_skyline("TROGIR", F_IMPACT, ("#2B3FBF", "#6F8BE8"), "#CFE0FF", text_fill=WHITE, stroke_col="#0A1440"))
    add("brickell_b", "GRAD", lambda: logo_caps_grad("GRAD", F_IMPACT, ["#C9D6FF", "#4C63D2"], "#0E1B52"))
    add("brickell_key", "SLATINE", lambda: logo_serif("SLATINE", F_GEORGIA, ["#8FF0EE", "#0FA3A8"], "#06343A", glyph="wave", glyph_cols=("#29B6D8", "#0F8B8D")))
    add("broward_county", "ZADARSKA\nŽUPANIJA", lambda: logo_box("ZADARSKA\nŽUPANIJA", F_BOLD, "#1E56C8", WHITE, glyph="checker", glyph_cols=("#12306E",), lines=2))
    add("clewiston", "ZAGREB", lambda: logo_box("ZAGREB", F_IMPACT, "#123C8C", WHITE, glyph="checker", glyph_cols=("#F2B632",), border="#F2B632"))
    add("coconut_grove", "ZENTA", lambda: logo_script("ZENTA", F_SCRIPT, ["#8FF0E2", "#0F8B8D"], "#05403F", glyph="palm", glyph_cols=("#2FBF9B", "#F2B632")))
    add("collier_county", "PRIMORSKO-GORANSKA\nŽUPANIJA", lambda: logo_box("PRIMORSKO-GORANSKA\nŽUPANIJA", F_BOLD, "#1F8A4C", WHITE, glyph="checker", glyph_cols=("#0B4A28",), lines=2))
    add("design_district", "GRIPE", lambda: logo_script("GRIPE", F_SCRIPT, ["#C9A6FF", "#7B3FE4"], "#2A0E5A"))
    add("doral", "BRDA", lambda: logo_serif("BRDA", F_GEORGIA, ["#9FD8FF", "#2E6FBF"], "#0B2A5C", glyph="sun", glyph_cols=("#F2B632", "#FFE08A")))
    add("edgewater", "BAČVICE", lambda: logo_caps_grad("BAČVICE", F_BOLD, ["#7FE0FF", "#1565C0"], "#0A2A5E", glyph="wave", glyph_cols=("#7FE0FF", "#29B6D8")))
    add("everglades", "SISAK", lambda: logo_serif("SISAK", F_GEORGIA, ["#C6F08A", "#2E9E4F"], "#0B3B1C", glyph="leaf", glyph_cols=("#7AC143", "#1F6B34")))
    add("everglades_city", "MAKARSKA", lambda: logo_outline("MAKARSKA", F_IMPACT, "#F2B632", glyph="mountain", glyph_cols=("#F2B632", "#FFE9B0")))
    add("fisher_island", "ŠIPAN", lambda: logo_serif("ŠIPAN", F_GEORGIA, ["#FFF0B8", "#D9A62E"], "#3A2A06", glyph="anchor", glyph_cols=("#E8C25A", "#D9A62E")))
    add("fort_lauderdale", "ZADAR", lambda: logo_skyline("ZADAR", F_BOLD, ("#0E4FA8", "#4FB8E8"), "#DFF3FF", text_fill=WHITE, stroke_col="#08224F"))
    add("hialeah", "PLOKITE", lambda: logo_box("PLOKITE", F_IMPACT, "#F5F0E1", "#1A3A8F", glyph="checker", glyph_cols=("#1A3A8F",), border="#F2B632"))
    add("hibiscus_island", "OTOK ZLARIN", lambda: logo_script("OTOK ZLARIN", F_SCRIPT, ["#FFB3D1", "#D62E6E"], "#5E0B2C", glyph="sun", glyph_cols=("#FF7EB3", "#FFE08A")))
    add("homestead", "KARLOVAC", lambda: logo_pill("KARLOVAC", F_IMPACT, "#0E7A3D", "#FFE066", glyph="star", glyph_cols=("#FFE066", "#F2B632")))
    add("indian_creek", "PALMIŽANA", lambda: logo_pill("PALMIŽANA", F_BOLD, "#0F6B4E", WHITE, glyph="palm", glyph_cols=("#8FE3B0", "#F2B632")))
    add("key_biscayne", "PELJEŠAC", lambda: logo_stack("PELJEŠAC", F_BOLD, ["#CFE6FF", "#3F86D6"], F_GEORGIA, "#F2D27A", "#0B2E66", glyph="bridge", glyph_cols=("#CFE6FF", "#3F86D6")))
    add("key_largo", "DUBROVNIK", lambda: logo_serif("DUBROVNIK", F_GEORGIA, ["#FFF0B8", "#E0A522"], "#3A2404", glyph="tower", glyph_cols=("#E8C25A", "#B5651D")))
    add("key_west", "KORČULA", lambda: logo_script("KORČULA", F_SCRIPT, ["#FF9BD2", "#8A4BE0"], "#2E0B52", glyph="sun", glyph_cols=("#FF7EB3", "#FFE08A")))
    add("liberty_city", "ŠINE", lambda: logo_caps_grad("ŠINE", F_IMPACT, ["#FFB199", "#D6202E"], "#42070A"))
    add("little_haiti", "SPINUT", lambda: logo_colorful("SPINUT", F_IMPACT, [RED, ORANGE, GOLD, GREEN, CYAN, PURPLE]))
    add("little_havana", "VAROŠ", lambda: logo_neon("VAROŠ", F_IMPACT, "#FF4FA3", "#EAF6FF", inner=True))
    add("marco_island", "OTOK CRES", lambda: logo_serif("OTOK CRES", F_GEORGIA, ["#9FF0EE", "#1B8FA8"], "#05303A", glyph="island", glyph_cols=("#F2B632", "#1F9FA8")))
    add("marion_county", "VARAŽDINSKA\nŽUPANIJA", lambda: logo_box("VARAŽDINSKA\nŽUPANIJA", F_BOLD, "#2F6F3E", WHITE, glyph="checker", glyph_cols=("#F2B632",), lines=2))
    add("medley", "OSIJEK", lambda: logo_pill("OSIJEK", F_IMPACT, "#E8751A", WHITE, glyph="tower", glyph_cols=("#FFE0B2", "#D9480F")))
    add("mia", "ZRAČNA LUKA\nSPLIT", lambda: logo_box("ZRAČNA LUKA\nSPLIT", F_BOLD, "#1B4FA8", WHITE, glyph="plane", glyph_cols=(WHITE,), lines=2))
    add("miami_dade_county", "SPLITSKO-DALMATINSKA\nŽUPANIJA", lambda: logo_box("SPLITSKO-DALMATINSKA\nŽUPANIJA", F_BOLD, "#2F4DB5", WHITE, glyph="checker", glyph_cols=(WHITE,), lines=2))
    add("mid_beach", "OKRUG", lambda: logo_script("OKRUG", F_SCRIPT, ["#FFC9A8", "#E2467A"], "#5E1027", glyph="sun", glyph_cols=("#FFB347", "#FFE08A")))
    add("monroe_county", "DUBROVAČKO-NERETVANSKA\nŽUPANIJA", lambda: logo_box("DUBROVAČKO-NERETVANSKA\nŽUPANIJA", F_BOLD, "#1F6FA8", WHITE, glyph="checker", glyph_cols=("#F2B632",), lines=2))
    add("naples", "PULA", lambda: logo_serif("PULA", F_GEORGIA, ["#FFF4D6", "#D4A94A"], "#3A2A08", glyph="arena", glyph_cols=("#F2C86A", "#C9962E")))
    add("naval_air_station_key_west", "ZRAČNA LUKA\nKORČULA", lambda: logo_box("ZRAČNA LUKA\nKORČULA", F_BOLD, "#1C3D6E", WHITE, glyph="plane", glyph_cols=("#F2B632",), lines=2))
    add("ocala", "VELIKA GORICA", lambda: logo_serif("VELIKA GORICA", F_GEORGIA, ["#D6F5A8", "#3E9E5B"], "#0B3B1C", glyph="sun", glyph_cols=("#F2B632", "#FFE08A")))
    add("ocala_national_forest", "PLITVIČKA\nJEZERA", lambda: logo_caps_grad("PLITVIČKA\nJEZERA", F_BOLD, ["#B8F5E0", "#1E9E7A"], "#053A2C", glyph="falls", glyph_cols=("#7FE0C3", "#1E8F6A")))
    add("overtown", "KOCUNAR", lambda: logo_neon("KOCUNAR", F_BRUSH, "#FFD23F", "#FFF7CC"))
    add("pahokee", "VARAŽDIN", lambda: logo_pill("VARAŽDIN", F_IMPACT, "#2456A8", WHITE, glyph="tower", glyph_cols=("#FFE08A", "#F2B632")))
    add("panama_city", "RIJEKA", lambda: logo_skyline("RIJEKA", F_IMPACT, ("#1E4FA8", "#38A8E0"), "#DFF3FF", text_fill=WHITE, stroke_col="#081E4F"))
    add("portmiami", "LUKA SPLIT", lambda: logo_box("LUKA SPLIT", F_IMPACT, "#1A66C8", WHITE, glyph="anchor", glyph_cols=(WHITE,)))
    add("silver_springs", "KRKA", lambda: logo_outline("KRKA", F_GEORGIA, "#2FB7A0", glyph="falls", glyph_cols=("#2FB7A0", "#7FE0C3")))
    add("south_beach", "ŽNJAN", lambda: logo_neon("ŽNJAN", F_IMPACT, "#FF5FA2", "#FFF0F6", inner=True))
    add("star_island", "OTOK BIŠEVO", lambda: logo_caps_grad("OTOK BIŠEVO", F_BOLD, ["#FFD27A", "#E2461F"], "#4A1005", glyph="star", glyph_cols=("#FFD23F", "#E2461F")))
    add("venetian_islands", "KORNATI", lambda: logo_serif("KORNATI", F_GEORGIA, ["#B8F0E6", "#2A8FA0"], "#06343C", glyph="island", glyph_cols=("#F2B632", "#2A8FA0")))
    add("virginia_key", "OTOK HVAR", lambda: logo_box("OTOK HVAR", F_BOLD, "#2E8B57", WHITE, glyph="sun", glyph_cols=("#FFE066", "#F2B632")))
    add("wynwood", "KOPILICA", lambda: logo_neon("KOPILICA", F_IMPACT, "#FF3FA4", "#FFF2FA"))
    return spec


def make_glow(im):
    white = Image.new("RGB", im.size, (255, 255, 255))
    rgb = Image.blend(im.convert("RGB"), white, 0.52)
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(4.2))
    a = a.point(lambda v: min(255, int(v * 1.18)))
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out


# ------------------------------------------------------------------------------------------------
# blips
def blip_firearms(size=128):
    D = size * 4
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, D - 3, D - 3), fill=C_("#F5F5F5"))
    d.ellipse((10, 10, D - 11, D - 11), fill=C_(RED))
    d.ellipse((26, 26, D - 27, D - 27), fill=C_("#121212"))
    C.put_text(im, "SPLIT", (D * 0.16, D * 0.2, D * 0.84, D * 0.44), F_DARK, fill=C_(WHITE), start=int(D * 0.3))
    C.put_text(im, "ORUŽARNA", (D * 0.12, D * 0.44, D * 0.88, D * 0.63), F_BOLD, fill=C_("#FFD23F"), start=int(D * 0.22))
    C.put_text(im, "ORUŽJE & MUNICIJA", (D * 0.14, D * 0.65, D * 0.86, D * 0.79), F_BOLD, fill=C_(WHITE), start=int(D * 0.13))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_police(size=128):
    D = size * 4
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold, navy, red = C_("#F2C14E"), C_("#14295E"), C_(RED)
    d.ellipse((0, 0, D - 1, D - 1), fill=gold)
    d.ellipse((int(D * 0.035), int(D * 0.035), D - int(D * 0.035), D - int(D * 0.035)), fill=navy)
    d.ellipse((int(D * 0.075), int(D * 0.075), D - int(D * 0.075), D - int(D * 0.075)), outline=gold, width=int(D * 0.012))
    d.ellipse((int(D * 0.15), int(D * 0.15), D - int(D * 0.15), D - int(D * 0.15)), fill=C_("#F7F4EC"))
    # laurel dots on navy ring
    for k in range(9):
        for side in (-1, 1):
            ang = math.radians(90 + side * (32 + k * 14))
            r = D * 0.415
            cx, cy = D / 2 + r * math.cos(ang), D / 2 + r * math.sin(ang)
            d.ellipse((cx - D * 0.012, cy - D * 0.012, cx + D * 0.012, cy + D * 0.012), fill=gold)
    fnt = C.font(F_BOLD, int(D * 0.075))
    C.arc_text(im, "POLICIJA", D / 2, D / 2, D * 0.36, fnt, fill=C_(WHITE), bottom=False)
    fnt2 = C.font(F_BOLD, int(D * 0.056))
    C.arc_text(im, "REPUBLIKA HRVATSKA", D / 2, D / 2, D * 0.37, fnt2, fill=gold, bottom=True)
    # centre: checker shield + SPLIT
    sx0, sy0, sx1, sy1 = int(D * 0.4), int(D * 0.2), int(D * 0.6), int(D * 0.47)
    d.polygon([(sx0, sy0), (sx1, sy0), (sx1, int(sy1 - D * 0.04)), (D // 2, sy1), (sx0, int(sy1 - D * 0.04))], fill=WHITE, outline=navy)
    cell = (sx1 - sx0) // 4
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                d.rectangle((sx0 + i * cell, sy0 + j * cell, sx0 + (i + 1) * cell, sy0 + (j + 1) * cell), fill=red)
    d.line([(sx0, sy0), (sx1, sy0), (sx1, int(sy1 - D * 0.04)), (D // 2, sy1), (sx0, int(sy1 - D * 0.04)), (sx0, sy0)], fill=navy, width=max(2, D // 64))
    C.put_text(im, "SPLIT", (D * 0.26, D * 0.52, D * 0.74, D * 0.7), F_DARK, fill=navy, start=int(D * 0.19))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_club(size=64, letter="B"):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, D - 4, D - 4), radius=int(D * 0.34), fill=C_("#0B1B2B"), outline=C_("#2BD9E8"), width=int(D * 0.09))
    d.rounded_rectangle((int(D * 0.1), int(D * 0.1), D - int(D * 0.1) - 1, D - int(D * 0.1) - 1), radius=int(D * 0.27), outline=C_("#0E5E78"), width=int(D * 0.02))
    C.put_text(im, letter, (D * 0.14, D * 0.08, D * 0.86, D * 0.92), F_IMPACT, fill=C_(WHITE), start=int(D * 0.8))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_riva(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 5, D - 5), fill=C_("#14101C"), outline=C_("#FF3FA4"), width=int(D * 0.09))
    d.rectangle((int(D * 0.3), int(D * 0.19), int(D * 0.7), int(D * 0.215)), fill=C_("#2BD9E8"))
    d.rectangle((int(D * 0.3), int(D * 0.785), int(D * 0.7), int(D * 0.81)), fill=C_("#FF3FA4"))
    C.put_text(im, "KLUB", (D * 0.28, D * 0.24, D * 0.72, D * 0.38), F_BOLD, fill=C_("#2BD9E8"), start=int(D * 0.14))
    C.put_text(im, "RIVA", (D * 0.14, D * 0.38, D * 0.86, D * 0.76), F_IMPACT, fill=C_(WHITE), start=int(D * 0.42))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_hajduk(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, D - 3, D - 3), fill=C_(WHITE), outline=C_("#F26B21"), width=int(D * 0.07))
    crest = C.trim(C.brand("odjeca_sport/hnk_hajduk.png"))
    r = C.contain(crest, int(D * 0.84), int(D * 0.84))
    im.alpha_composite(r, ((D - r.width) // 2, (D - r.height) // 2))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_kbc(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blue = C_("#1B5FD1")
    d.ellipse((2, 2, D - 3, D - 3), fill=blue)
    d.ellipse((int(D * 0.075), int(D * 0.075), D - int(D * 0.075), D - int(D * 0.075)), fill=C_(WHITE))
    cx, cy = D // 2, int(D * 0.42)
    a, b = int(D * 0.2), int(D * 0.075)
    red = C_(RED)
    d.rectangle((cx - a, cy - b, cx + a, cy + b), fill=red)
    d.rectangle((cx - b, cy - a, cx + b, cy + a), fill=red)
    C.put_text(im, "KBC", (D * 0.28, D * 0.68, D * 0.72, D * 0.86), F_DARK, fill=blue, start=int(D * 0.17))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_spaladium(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 5, D - 5), fill=C_("#151210"), outline=C_("#F26B21"), width=int(D * 0.09))
    d.arc((int(D * 0.14), int(D * 0.12), D - int(D * 0.14), D - int(D * 0.14)), 200, 340, fill=C_("#FFB347"), width=int(D * 0.05))
    C.put_text(im, "SPALADIUM", (D * 0.11, D * 0.33, D * 0.89, D * 0.56), F_DARK, fill=C_(WHITE), start=int(D * 0.14))
    C.put_text(im, "ARENA", (D * 0.28, D * 0.58, D * 0.72, D * 0.77), F_BOLD, fill=C_("#FFB347"), start=int(D * 0.2))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_airport(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, D - 3, D - 3), fill=C_(WHITE))
    d.ellipse((int(D * 0.065), int(D * 0.065), D - int(D * 0.065), D - int(D * 0.065)), fill=C_("#1565C0"))
    # plane polygon centered
    pts = [(0.5, 0.1), (0.57, 0.1), (0.6, 0.42), (0.9, 0.58), (0.9, 0.66), (0.6, 0.57), (0.57, 0.8),
           (0.7, 0.89), (0.7, 0.94), (0.5, 0.87), (0.3, 0.94), (0.3, 0.89), (0.43, 0.8), (0.4, 0.57),
           (0.1, 0.66), (0.1, 0.58), (0.4, 0.42), (0.43, 0.1)]
    d.polygon([(u * D, v * D) for u, v in pts], fill=C_(WHITE))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def blip_speedway(size=64):
    D = size * 6
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((3, 3, D - 4, D - 4), fill=C_("#111111"), outline=C_("#F5D21F"), width=int(D * 0.1))
    # checkered flag directly
    cols, rows = 6, 5
    x0, y0 = D * 0.17, D * 0.2
    cw, ch = D * 0.66 / cols, D * 0.56 / rows
    for i in range(cols):
        for j in range(rows):
            col = C_(RED) if (i + j) % 2 == 0 else C_(WHITE)
            d.rectangle((x0 + i * cw, y0 + j * ch, x0 + (i + 1) * cw, y0 + (j + 1) * ch), fill=col)
    d.rectangle((x0, y0, x0 + cols * cw, y0 + rows * ch), outline=C_(WHITE), width=max(2, D // 48))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def build_blips():
    return {
        "rsf_avatar_miami_firearms": ("Oružarna Split (avatar)", blip_firearms(128)),
        "rsf_avatar_naples_pd": ("Policija – splitska značka (avatar)", blip_police(128)),
        "rsf_blip_club_space": ("Klub Bačvice – blip", blip_club(64, "B")),
        "rsf_blip_club_space_cash": ("Klub Bačvice – blip (varijanta)", blip_club(64, "B")),
        "rsf_blip_e11even": ("Klub Riva – blip", blip_riva(64)),
        "rsf_blip_hardrock": ("Stadion Poljud (Hajduk) – blip", blip_hajduk(64)),
        "rsf_blip_jackson": ("KBC Split – blip", blip_kbc(64)),
        "rsf_blip_kaseya": ("Spaladium Arena – blip", blip_spaladium(64)),
        "rsf_blip_mia": ("Zračna luka Split – blip", blip_airport(64)),
        "rsf_blip_speedway": ("Automotodrom Grobnik – blip", blip_speedway(64)),
    }


def main():
    out_png = C.ROOT / "build" / "pngs_map_phone2" / "map"
    out_png.mkdir(parents=True, exist_ok=True)
    manifest = []
    blips = build_blips()
    for name, (label, im) in blips.items():
        p = out_png / f"hr_{name}.png"
        im.save(p)
        manifest.append({"src": f"real-south-florida/blips/{name}.dgtex", "png": str(p),
                         "out": f"hr_{name}.dgtex", "cat": "map", "label": label})
    spec = build_districts()
    for name, (label, fn) in spec.items():
        im = fn()
        assert im.size == (W, H), (name, im.size)
        p = out_png / f"hr_{name}.png"
        im.save(p)
        manifest.append({"src": f"real-south-florida/districts/{name}.dgtex", "png": str(p),
                         "out": f"hr_{name}.dgtex", "cat": "map", "label": label})
        glow = make_glow(im)
        pg = out_png / f"hr_{name}_glow.png"
        glow.save(pg)
        manifest.append({"src": f"real-south-florida/districts/{name}_glow.dgtex", "png": str(pg),
                         "out": f"hr_{name}_glow.dgtex", "cat": "map", "label": label + " (glow)"})
    (HERE / "manifest_map.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"generated {len(manifest)} map PNGs ({len(blips)} blips + {len(spec)*2} districts)")


if __name__ == "__main__":
    main()
