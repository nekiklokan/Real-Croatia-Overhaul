#!/usr/bin/env python3
"""Shared helpers for Real Croatia Overhaul texture generators (plates, police, phone)."""
from __future__ import annotations

import math
import pathlib
import sys
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "assets_raw"
BRANDS = RAW / "brands"
FLAGS = RAW / "flags_symbols"
PLATES = RAW / "plates_police"
PHOTOS = RAW / "photos"
PNG_ROOT = ROOT / "build" / "pngs_plates_police_phone"
MOD_ROOT = ROOT / "mod" / "mods" / "textures" / "real-croatia"

FONT_DIR = pathlib.Path("C:/Windows/Fonts")
F_BOLD = str(FONT_DIR / "arialbd.ttf")
F_REG = str(FONT_DIR / "arial.ttf")
F_NARROW = str(FONT_DIR / "ARIALNB.TTF")
F_IMPACT = str(FONT_DIR / "impact.ttf")
F_SEGOE = str(FONT_DIR / "segoeuib.ttf")
F_BAHN = str(FONT_DIR / "bahnschrift.ttf")

BLUE_EU = (0, 51, 153)
YELLOW_EU = (255, 204, 0)


@lru_cache(maxsize=512)
def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def load(path) -> Image.Image:
    p = pathlib.Path(path)
    if not p.is_absolute():
        p = RAW / p
    return Image.open(p).convert("RGBA")


def trim(im: Image.Image, thresh: int = 8) -> Image.Image:
    a = im.split()[3].point(lambda v: 255 if v > thresh else 0)
    bb = a.getbbox()
    return im.crop(bb) if bb else im


def contain(im: Image.Image, w: int, h: int) -> Image.Image:
    w, h = max(1, int(w)), max(1, int(h))
    s = min(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    return im.resize((nw, nh), Image.Resampling.LANCZOS)


def cover(im: Image.Image, w: int, h: int) -> Image.Image:
    w, h = max(1, int(w)), max(1, int(h))
    s = max(w / im.width, h / im.height)
    nw, nh = max(w, round(im.width * s)), max(h, round(im.height * s))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return im2.crop((x, y, x + w, y + h))


def cover_focus(im: Image.Image, w: int, h: int, fx: float = 0.5, fy: float = 0.5) -> Image.Image:
    w, h = max(1, int(w)), max(1, int(h))
    s = max(w / im.width, h / im.height)
    nw, nh = max(w, round(im.width * s)), max(h, round(im.height * s))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x, y = int((nw - w) * fx), int((nh - h) * fy)
    return im2.crop((x, y, x + w, y + h))


def fit_font(draw: ImageDraw.ImageDraw, text: str, font_path: str, max_w: float, max_h: float,
             start: int = 240, min_size: int = 6) -> ImageFont.FreeTypeFont:
    size = int(start)
    while size > min_size:
        f = font(font_path, size)
        l, t, r, b = draw.textbbox((0, 0), text, font=f)
        if (r - l) <= max_w and (b - t) <= max_h:
            return f
        size -= 1
    return font(font_path, min_size)


def put_text(im: Image.Image, text: str, box, font_path: str = F_BOLD, fill=(255, 255, 255, 255),
             stroke_width: int = 0, stroke_fill=None, start: int | None = None,
             min_size: int = 8, anchor: str = "mm", spacing: int = 4) -> None:
    """Fit `text` inside box=(x0,y0,x1,y1) and draw centered (multi-line with \\n allowed)."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    lines = text.split("\n")
    bw, bh = x1 - x0, y1 - y0
    if start is None:
        start = int(bh * 1.6)
    # binary-ish search via fit_font on the widest line and total height
    size = int(start)
    while size > min_size:
        f = font(font_path, size)
        widest = 0
        total_h = 0
        for ln in lines:
            l, t, r, b = d.textbbox((0, 0), ln, font=f)
            widest = max(widest, r - l)
            total_h += (b - t) + spacing
        total_h -= spacing
        if widest <= bw and total_h <= bh:
            break
        size -= 1
    f = font(font_path, size)
    total_h = 0
    heights = []
    for ln in lines:
        l, t, r, b = d.textbbox((0, 0), ln, font=f)
        heights.append(b - t)
        total_h += (b - t) + spacing
    total_h -= spacing
    y = (y0 + y1) / 2 - total_h / 2
    for ln, hh in zip(lines, heights):
        cy = y + hh / 2
        d.text(((x0 + x1) / 2, cy), ln, font=f, fill=fill, anchor="mm",
               stroke_width=stroke_width, stroke_fill=stroke_fill)
        y += hh + spacing


def rounded_mask(size, radius: int) -> Image.Image:
    w, h = size
    m = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=radius * 4, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def rounded_rect_layer(size, radius: int, fill, outline=None, width: int = 0, inset: int = 0) -> Image.Image:
    """Antialiased rounded rectangle as RGBA layer of `size`."""
    w, h = size
    S = 2
    layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((inset * S, inset * S, (w - inset) * S - 1, (h - inset) * S - 1),
                        radius=radius * S, fill=fill, outline=outline, width=width * S)
    return layer.resize((w, h), Image.Resampling.LANCZOS)


def gradient(w: int, h: int, c1, c2, horizontal: bool = False, c3=None) -> Image.Image:
    c1, c2 = rgb(c1), rgb(c2)
    im = Image.new("RGB", (w, 1) if horizontal else (1, h))
    px = im.load()
    n = (h if not horizontal else w)
    for i in range(n):
        t = i / max(1, n - 1)
        if c3 is not None:
            c3 = rgb(c3)
            if t < 0.5:
                u = t * 2
                col = tuple(round(c1[k] + (c2[k] - c1[k]) * u) for k in range(3))
            else:
                u = (t - 0.5) * 2
                col = tuple(round(c2[k] + (c3[k] - c2[k]) * u) for k in range(3))
        else:
            col = tuple(round(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
        if horizontal:
            px[i, 0] = col
        else:
            px[0, i] = col
    return im.resize((w, h)).convert("RGBA")


def paste(base: Image.Image, im: Image.Image, cx: float, cy: float, max_w: float, max_h: float) -> Image.Image:
    """Contain-paste im centered at (cx, cy) inside max_w x max_h; returns pasted image."""
    r = contain(im, int(max_w), int(max_h))
    base.alpha_composite(r, (round(cx - r.width / 2), round(cy - r.height / 2)))
    return r


def paste_top(base: Image.Image, im: Image.Image, cx: float, top: float, max_w: float, max_h: float) -> Image.Image:
    r = contain(im, int(max_w), int(max_h))
    base.alpha_composite(r, (round(cx - r.width / 2), round(top)))
    return r


def star_points(cx: float, cy: float, r: float, inner: float = 0.382):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


def draw_star(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill):
    d.polygon(star_points(cx, cy, r), fill=fill)


def checkerboard(w: int, h: int, sq: int, c1=(255, 255, 255), c2=(226, 28, 42), x0: int = 0, y0: int = 0) -> Image.Image:
    im = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(im)
    for yy in range(y0, h, sq):
        for xx in range(x0, w, sq):
            i = (xx - x0) // sq
            j = (yy - y0) // sq
            if (i + j) % 2 == 0:
                d.rectangle((xx, yy, xx + sq - 1, yy + sq - 1), fill=c2)
    return im.convert("RGBA")


def paste_logo(base: Image.Image, logo: Image.Image, cx: float, cy: float, max_w: float, max_h: float) -> None:
    paste(base, trim(logo), cx, cy, max_w, max_h)


def brand(rel: str) -> Image.Image:
    return load(BRANDS / rel)


def flag(rel: str) -> Image.Image:
    return load(FLAGS / rel)


def photo(rel: str) -> Image.Image:
    return load(PHOTOS / rel)


def save(im: Image.Image, category: str, name: str) -> pathlib.Path:
    out = PNG_ROOT / category / name
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def logo_card(logo: Image.Image, size: int, bg=(255, 255, 255, 255), radius_frac: float = 0.22,
              margin_frac: float = 0.14, circle: bool = False, grow: float = 1.0) -> Image.Image:
    """Rounded-square (or circle) app icon with logo centered."""
    S = 4
    big = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    if circle:
        d.ellipse((0, 0, size * S - 1, size * S - 1), fill=bg)
    else:
        d.rounded_rectangle((0, 0, size * S - 1, size * S - 1), radius=int(size * S * radius_frac), fill=bg)
    lg = trim(logo)
    # scale a bit larger for small logos
    inner = max(1, round(size * S * (1 - 2 * margin_frac) * grow))
    r = contain(lg, inner, inner)
    if r.width < inner * 0.9 and r.height < inner * 0.9:
        # try filling the box more (wide logos use width, square logos use height already)
        pass
    big.alpha_composite(r, ((size * S - r.width) // 2, (size * S - r.height) // 2))
    return big.resize((size, size), Image.Resampling.LANCZOS)


def darken(im: Image.Image, factor: float = 0.55) -> Image.Image:
    rgb_im = ImageEnhance.Brightness(im.convert("RGB")).enhance(factor)
    out = rgb_im.convert("RGBA")
    out.putalpha(im.getchannel("A") if im.mode == "RGBA" else 255)
    return out


def arc_text(im: Image.Image, text: str, cx: float, cy: float, radius: float, fnt: ImageFont.FreeTypeFont,
             fill, bottom: bool = False, stroke_width: int = 0, stroke_fill=None) -> float:
    """Draw text along a circle. Returns angular span in radians."""
    tmp_draw = ImageDraw.Draw(im)
    widths = []
    for ch in text:
        l, t, r, b = tmp_draw.textbbox((0, 0), ch, font=fnt)
        widths.append(max(1.0, (r - l) * 1.04))
    total = sum(widths)
    span = total / radius
    if bottom:
        theta = math.pi / 2 + span / 2
    else:
        theta = -math.pi / 2 - span / 2
    for ch, w in zip(text, widths):
        dtheta = w / radius
        if bottom:
            mid = theta - dtheta / 2
        else:
            mid = theta + dtheta / 2
        rot = (mid - math.pi / 2) if bottom else (mid + math.pi / 2)
        x = cx + radius * math.cos(mid)
        y = cy + radius * math.sin(mid)
        pad = 8
        l, t, r, b = tmp_draw.textbbox((0, 0), ch, font=fnt, stroke_width=stroke_width)
        cw, chh = r - l + pad * 2, b - t + pad * 2
        tile = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((pad - l, pad - t), ch, font=fnt, fill=fill,
                                  stroke_width=stroke_width, stroke_fill=stroke_fill)
        tile = tile.rotate(-math.degrees(rot), resample=Image.Resampling.BICUBIC, expand=True)
        im.alpha_composite(tile, (round(x - tile.width / 2), round(y - tile.height / 2)))
        theta = (theta - dtheta) if bottom else (theta + dtheta)
    return span


def circle_crop(im: Image.Image, size: int) -> Image.Image:
    im = cover(im.convert("RGBA"), size, size)
    m = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 2 - 1, size * 2 - 1), fill=255)
    m = m.resize((size, size), Image.Resampling.LANCZOS)
    im.putalpha(m)
    return im
