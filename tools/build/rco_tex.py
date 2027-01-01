"""Logo loading + texture composition helpers for RCO brand textures."""
from __future__ import annotations

import io
import pathlib
from functools import lru_cache

import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import brand_fonts as bf

BRANDS = pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\brands")

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_ITALIC_BOLD = r"C:\Windows\Fonts\arialbi.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _scale(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def gradient_bg(size, bg: tuple[int, int, int], bg2: tuple[int, int, int] | None = None) -> Image.Image:
    """Subtle vertical gradient: lighter at top, slightly darker at bottom (or bg -> bg2)."""
    w, h = size
    if bg2 is not None:
        top, bottom = bg, bg2
    elif _lum(bg) > 170:
        top, bottom = _scale(bg, 1.0), _scale(bg, 0.90)
        # keep pure white top for white backgrounds
        if bg == (255, 255, 255):
            top, bottom = (255, 255, 255), (236, 236, 236)
    else:
        top, bottom = _scale(bg, 1.18), _scale(bg, 0.86)
    grad = Image.new("RGB", (1, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(3))
    return grad.resize((w, h), Image.BILINEAR)


def _trim_alpha(img: Image.Image) -> Image.Image:
    a = img.getchannel("A")
    lo, hi = a.getextrema()
    if lo > 250:  # fully opaque: maybe trim uniform white border
        rgb = img.convert("RGB")
        # use white-ish mask
        arr = np.asarray(rgb)
        mask = (arr < 238).any(axis=2)
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return img
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        if (box[2] - box[0]) * (box[3] - box[1]) < 0.995 * img.width * img.height:
            return img.crop(box)
        return img
    bbox = a.point(lambda v: 255 if v > 8 else 0).getbbox()
    if bbox:
        img = img.crop(bbox)
    return img


def _clean_white_jpeg(img: Image.Image) -> Image.Image:
    """Clean a JPEG logo that sits on a white background: flood-fill the outside white to pure
    white (removes JPEG noise/halo), crop tight to the mark and return an opaque RGB->RGBA image."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    work = rgb.copy()
    marker = (255, 0, 255)
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)):
        if work.getpixel(xy) != marker:
            ImageDraw.floodfill(work, xy, marker, thresh=52)
    wp, op = work.load(), rgb.load()
    for y in range(h):
        for x in range(w):
            if wp[x, y] == marker:
                op[x, y] = (255, 255, 255)
    # crop to the non-white content with a small margin
    arr = np.asarray(rgb)
    ys, xs = np.where((arr < 236).any(axis=2))
    box = (max(0, int(xs.min()) - 3), max(0, int(ys.min()) - 3), min(w, int(xs.max()) + 4), min(h, int(ys.max()) + 4))
    rgb = rgb.crop(box)
    return rgb.convert("RGBA")


@lru_cache(maxsize=None)
def _load_raw(rel: str) -> Image.Image:
    p = BRANDS / rel
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1600)
        return Image.open(io.BytesIO(b)).convert("RGBA")
    if p.name.lower() == "tifon.jpg":
        return _clean_white_jpeg(Image.open(p))
    return Image.open(p).convert("RGBA")


@lru_cache(maxsize=None)
def load_logo(rel: str) -> Image.Image:
    p = BRANDS / rel
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.name.lower() == "tifon.jpg":
        return _load_raw(rel)  # already tight-cropped
    return _trim_alpha(_load_raw(rel).copy())


def mark_alpha(img: Image.Image, mode: str = "alpha", lo: float | None = None, hi: float | None = None) -> Image.Image:
    """Return RGBA copy where alpha is derived from the image content.

    mode='alpha' : keep the image's own alpha channel (transparent logo assets)
    mode='light' : keep the LIGHT parts (white/yellow text on a coloured box) -> e.g. TISAK, PLODINE, KRAŠ
    mode='dark'  : keep the DARK parts (dark text on a white plate) -> e.g. prints on white
    mode='sat'   : keep saturated (coloured) parts, drop white/grey background
    """
    if mode == "alpha":
        return img
    arr = np.asarray(img.convert("RGBA")).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if mode == "light":
        lo = 135.0 if lo is None else lo
        hi = 225.0 if hi is None else hi
        w = np.clip((lum - lo) / (hi - lo), 0.0, 1.0)
    elif mode == "dark":
        lo = 70.0 if lo is None else lo
        hi = 205.0 if hi is None else hi
        w = np.clip((hi - lum) / (hi - lo), 0.0, 1.0)
    elif mode == "sat":
        mx = arr[..., :3].max(axis=2)
        mn = arr[..., :3].min(axis=2)
        sat = (mx - mn) / np.maximum(mx, 1.0)
        w = np.clip((sat - 0.12) / 0.25, 0.0, 1.0) * np.clip((mx - 40) / 60.0, 0.0, 1.0)
    else:
        raise ValueError(mode)
    out = arr.copy()
    out[..., 3] = np.clip(a * w, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


@lru_cache(maxsize=None)
def get_mark(rel: str, mode: str = "alpha", tint: str | None = None) -> Image.Image:
    """Logo loaded with an extracted mark alpha, trimmed, optionally tinted to one colour."""
    img = _load_raw(rel).copy()
    if mode != "alpha":
        img = mark_alpha(img, mode)
        bbox = img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bbox:
            img = img.crop(bbox)
        if tint:
            rgb = hex_rgb(tint)
            a = img.getchannel("A")
            out = Image.new("RGBA", img.size, rgb + (0,))
            out.putalpha(a)
            img = out
    elif tint:
        img = tint_alpha(_trim_alpha(img), hex_rgb(tint))
    else:
        img = _trim_alpha(img)
    return img


def tint_alpha(img: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    """Recolor a transparent-background logo to a solid color (keeps alpha, slightly boosted)."""
    a = img.getchannel("A").point(lambda v: min(255, int(v * 1.6)))
    out = Image.new("RGBA", img.size, color + (0,))
    out.putalpha(a)
    return out


def fit_size(lw, lh, aw, ah):
    s = min(aw / lw, ah / lh)
    return max(1, int(round(lw * s))), max(1, int(round(lh * s)))


def draw_text_fit(canvas: Image.Image, text: str, font_path: str, color, box, stroke_fill=None,
                  stroke_width=0, tracking=0):
    """Draw single-line text centered inside box=(x0,y0,x1,y1), auto-fitting."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    draw = ImageDraw.Draw(canvas)
    lo, hi = 8, int(bh * 2.2) + 10
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        font = ImageFont.truetype(font_path, mid)
        if tracking:
            widths = [draw.textlength(ch, font=font) for ch in text]
            tw = sum(widths) + tracking * mid * (len(text) - 1)
            th = mid * 1.05
        else:
            l, t, r, b = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
            tw, th = r - l, b - t
        if tw <= bw and th <= bh:
            best = (mid, font, tw, th)
            lo = mid + 1
        else:
            hi = mid - 1
    if best is None:
        best = (8, ImageFont.truetype(font_path, 8), 10, 10)
    size, font, tw, th = best
    if tracking:
        widths = [draw.textlength(ch, font=font) for ch in text]
        total = sum(widths) + tracking * size * (len(text) - 1)
        x = x0 + (bw - total) / 2
        asc, desc = font.getmetrics()
        y = y0 + (bh - (asc + desc)) / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=font, fill=color, stroke_width=stroke_width, stroke_fill=stroke_fill)
            x += w + tracking * size
        return (x0 + (bw - total) / 2, y, x0 + (bw + total) / 2, y + asc + desc)
    l, t, r, b = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    x = x0 + (bw - (r - l)) / 2 - l
    y = y0 + (bh - (b - t)) / 2 - t
    draw.text((x, y), text, font=font, fill=color, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return (x + l, y + t, x + r, y + b)


def draw_text_alias(canvas: Image.Image, text: str, alias: str, color, box, *, tracking=0.0, stroke_width=0,
                    stroke_fill=None, align="center", mode="line"):
    """Draw text with a brand_fonts alias, auto-fitting into box. mode='line' fits on one line,
    mode='block' shrinks until the longest word fits. Returns the drawn bbox."""
    x0, y0, x1, y1 = box
    bw, bh = max(1.0, x1 - x0), max(1.0, y1 - y0)
    draw = ImageDraw.Draw(canvas)
    col = hex_rgb(color) if isinstance(color, str) else color
    lines = text.split("\n")

    def layout(fs):
        f = bf.font(alias, fs)
        rows = []
        gap = fs * 0.16
        total_h = 0.0
        max_w = 0.0
        for ln in lines:
            l, t, r, b = draw.textbbox((0, 0), ln, font=f, stroke_width=stroke_width)
            tw = (r - l) + (tracking * fs * max(0, len(ln) - 1) if tracking else 0)
            th = b - t
            rows.append((ln, f, l, t, r, b, tw, th))
            max_w = max(max_w, tw)
            total_h += th
        total_h += gap * (len(lines) - 1)
        return rows, max_w, total_h, gap

    lo, hi = 6, int(max(bh * 2.4, bw * 0.6)) + 12
    best = 6
    while lo <= hi:
        mid = (lo + hi) // 2
        _, mw, th, _ = layout(mid)
        if mw <= bw and th <= bh:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    rows, mw, th, gap = layout(best)
    y = y0 + (bh - th) / 2.0
    sfill = hex_rgb(stroke_fill) if isinstance(stroke_fill, str) else stroke_fill
    lbox = [1e9, 1e9, -1e9, -1e9]
    for (ln, f, l, t, r, b, tw, rh) in rows:
        row_w = r - l if not tracking else tw
        if align == "center":
            start_x = x0 + (bw - row_w) / 2.0
        elif align == "left":
            start_x = x0
        else:
            start_x = x1 - row_w
        if tracking:
            cx = start_x
            for ch in ln:
                dch = draw.textbbox((0, 0), ch, font=f, stroke_width=stroke_width)
                draw.text((cx - dch[0], y - t), ch, font=f, fill=col, stroke_width=stroke_width, stroke_fill=sfill)
                cx += draw.textlength(ch, font=f) + tracking * f.size
        else:
            draw.text((start_x - l, y - t), ln, font=f, fill=col, stroke_width=stroke_width, stroke_fill=sfill)
        lbox[0] = min(lbox[0], start_x)
        lbox[1] = min(lbox[1], y)
        lbox[2] = max(lbox[2], start_x + row_w)
        lbox[3] = max(lbox[3], y + rh)
        y += rh + gap
    return tuple(lbox)


# ---------------------------------------------------------------- custom painters
def _paste_fit(canvas, img, box, halign="center", valign="middle"):
    x0, y0, x1, y1 = box
    nw, nh = fit_size(img.width, img.height, max(1.0, x1 - x0), max(1.0, y1 - y0))
    im = img.resize((nw, nh), Image.LANCZOS)
    px = int(round(x0 + ((x1 - x0) - nw) / 2)) if halign == "center" else int(round(x0 if halign == "left" else x1 - nw))
    py = int(round(y0 + ((y1 - y0) - nh) / 2)) if valign == "middle" else int(round(y0 if valign == "top" else y1 - nh))
    canvas.paste(im, (px, py), im)
    return (px, py, px + nw, py + nh)


def _paste_logo(canvas: Image.Image, logo: Image.Image, box, sharpen=False):
    """Fit logo into box=(x0,y0,x1,y1) and paste centered."""
    x0, y0, x1, y1 = [int(v) for v in box]
    nw, nh = fit_size(logo.width, logo.height, x1 - x0, y1 - y0)
    im = logo.resize((nw, nh), Image.LANCZOS)
    if sharpen:
        a = im.getchannel("A")
        im = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=max(1.2, nw / 500), percent=85, threshold=2)).convert("RGBA")
        im.putalpha(a)
    px = x0 + (x1 - x0 - nw) // 2
    py = y0 + (y1 - y0 - nh) // 2
    canvas.paste(im, (px, py), im)
    return (px, py, px + nw, py + nh)


def draw_tommy(canvas: Image.Image, spec: dict):
    """Real Tommy wordmark (rounded geometric lowercase, tommy.hr) in white on brand red."""
    w, h = canvas.size
    fg = hex_rgb(spec.get("fg", "FFFFFF"))
    logo = get_mark("trgovine/tommy.svg", "alpha", spec.get("fg", "FFFFFF"))
    # keep the white bar as a subtle accent under some signs if requested
    _paste_fit(canvas, logo, (w * 0.07, h * 0.25, w * 0.93, h * 0.75))


def draw_ljekarna(canvas: Image.Image, spec: dict):
    """Croatian pharmacy sign: green rounded square with white cross + LJEKARNA wordmark."""
    w, h = canvas.size
    green = hex_rgb(spec.get("fg", "007A33"))
    d = ImageDraw.Draw(canvas)
    # measure wordmark first
    alias = "rubik_b"
    mx, my = 0.09, 0.20
    # try icon + text side by side, fall back to stacked when box is narrow
    if w / h >= 1.5:
        icon_h = h * 0.56
        icon_w = icon_h
        gap = w * 0.035
        tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        box = (w * 0.06 + icon_w + gap, h * 0.18, w * 0.97, h * 0.82)
        # estimate text width at full height
        fs = int((box[3] - box[1]) * 0.70)
        f = bf.font(alias, fs)
        tw = d.textlength("LJEKARNA", font=f) + 0.06 * fs * 8
        icon_w = min(icon_h, h * 0.56)
        total = icon_w + gap + tw
        if total > w * 0.86:
            scale = (w * 0.86) / total
            icon_h *= scale
            icon_w = icon_h
            tw *= scale
            gap *= scale
        x = (w - (icon_w + gap + tw)) / 2
        y = (h - icon_h) / 2
        d.rounded_rectangle([x, y, x + icon_w, y + icon_h], radius=icon_h * 0.20, fill=green)
        cw, ch = icon_w * 0.56, icon_h * 0.17
        cx, cy = x + icon_w / 2, y + icon_h / 2
        d.rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], fill=(255, 255, 255))
        d.rectangle([cx - ch / 2, cy - cw / 2, cx + ch / 2, cy + cw / 2], fill=(255, 255, 255))
        draw_text_alias(canvas, "LJEKARNA", alias, green, (x + icon_w + gap, h * 0.16, w * 0.975, h * 0.84), tracking=0.05, align="left")
    else:
        icon_h = h * 0.38
        x = (w - icon_h) / 2
        y = h * 0.12
        d.rounded_rectangle([x, y, x + icon_h, y + icon_h], radius=icon_h * 0.20, fill=green)
        cw, ch = icon_h * 0.56, icon_h * 0.17
        cx, cy = w / 2, y + icon_h / 2
        d.rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], fill=(255, 255, 255))
        d.rectangle([cx - ch / 2, cy - cw / 2, cx + ch / 2, cy + cw / 2], fill=(255, 255, 255))
        draw_text_alias(canvas, "LJEKARNA", alias, green, (w * 0.06, h * 0.54, w * 0.94, h * 0.86), tracking=0.05)


def draw_arena(canvas: Image.Image, spec: dict):
    w, h = canvas.size
    fg = hex_rgb(spec.get("fg", "FFFFFF"))
    acc = hex_rgb(spec.get("accent", "F39200"))
    d = ImageDraw.Draw(canvas)
    draw_text_alias(canvas, "ARENA", "outfit_blk", fg, (w * 0.10, h * 0.10, w * 0.90, h * 0.60), tracking=0.02)
    by = h * 0.635
    d.rectangle([w * 0.34, by, w * 0.66, by + max(4, h * 0.028)], fill=acc)
    draw_text_alias(canvas, "CENTAR", "outfit_m", fg, (w * 0.16, h * 0.68, w * 0.84, h * 0.90), tracking=0.42)


def draw_aci(canvas: Image.Image, spec: dict):
    w, h = canvas.size
    blue = hex_rgb(spec.get("fg", "0055A5"))
    light = hex_rgb(spec.get("accent", "0093DD"))
    draw_text_alias(canvas, "ACI", "barlow_eb", blue, (w * 0.10, h * 0.10, w * 0.90, h * 0.56), tracking=0.04)
    draw_text_alias(canvas, "MARINA", "barlow_sb", light, (w * 0.10, h * 0.62, w * 0.90, h * 0.88), tracking=0.22)


CUSTOM = {
    "tommy": draw_tommy,
    "ljekarna": draw_ljekarna,
    "arena": draw_arena,
    "aci": draw_aci,
}


def compose(spec: dict, size: tuple[int, int]) -> Image.Image:
    W, H = size
    bg = hex_rgb(spec.get("bg", "FFFFFF"))
    bg2 = hex_rgb(spec["bg2"]) if spec.get("bg2") else None
    if spec.get("plain_bg"):
        canvas = Image.new("RGB", (W, H), bg)
    else:
        canvas = gradient_bg((W, H), bg, bg2)
    d = ImageDraw.Draw(canvas)

    # optional frame (real fascia signs often have a thin bezel / border)
    if spec.get("frame"):
        fw = max(2, int(round(min(W, H) * spec.get("frame_w", 0.03))))
        d.rectangle([0, 0, W - 1, H - 1], outline=hex_rgb(spec["frame"]), width=fw)

    if "custom" in spec:
        CUSTOM[spec["custom"]](canvas, spec)
        return canvas

    bar_col = spec.get("bar")
    bar_h = int(round(H * spec.get("bar_h", 0.055))) if bar_col else 0
    subtitle = spec.get("subtitle")
    sub_h = int(round(H * spec.get("sub_h", 0.115))) if subtitle else 0

    # stripe (thin brand band at top or bottom, NOT a full colour bar with url)
    stripe = spec.get("stripe")
    stripe_h = 0
    if stripe:
        stripe_h = int(round(H * stripe.get("h", 0.045)))
        y0 = 0 if stripe.get("pos", "bottom") == "top" else H - stripe_h
        d.rectangle([0, y0, W, y0 + stripe_h], fill=hex_rgb(stripe["color"]))

    y_top = stripe_h if (stripe and stripe.get("pos", "bottom") == "top") else 0
    logo_box_h = H - bar_h - sub_h - stripe_h

    # optional plate: rounded card behind the logo (like a real fascia panel or a price board)
    plate = spec.get("plate")
    if plate:
        px0 = W * plate.get("mx", 0.06)
        py0 = y_top + logo_box_h * plate.get("my", 0.08)
        px1 = W * (1 - plate.get("mx", 0.06))
        py1 = y_top + logo_box_h * (1 - plate.get("my", 0.08))
        rad = int(min(px1 - px0, py1 - py0) * plate.get("radius", 0.12))
        pc = hex_rgb(plate["color"])
        d.rounded_rectangle([px0, py0, px1, py1], radius=rad, fill=pc,
                            outline=hex_rgb(plate["outline"]) if plate.get("outline") else None,
                            width=max(2, int(min(px1 - px0, py1 - py0) * plate.get("outline_w", 0.035))) if plate.get("outline") else 0)
        mx, my = plate.get("logo_mx", 0.10), plate.get("logo_my", 0.14)
        box = (px0 + (px1 - px0) * mx, py0 + (py1 - py0) * my, px1 - (px1 - px0) * mx, py1 - (py1 - py0) * my)
    else:
        aspect = W / H
        if aspect > 3.2:
            mx, my = 0.07, 0.14
        elif aspect > 1.6:
            mx, my = 0.09, 0.11
        elif aspect < 0.75:
            mx, my = 0.09, 0.10
        else:
            mx, my = 0.11, 0.11
        mx = spec.get("mx", mx)
        my = spec.get("my", my)
        box = (W * mx, y_top + logo_box_h * my, W * (1 - mx), y_top + logo_box_h * (1 - my))

    logo_mode = spec.get("logo_mode", "alpha")
    if spec.get("logo"):
        if logo_mode == "alpha":
            logo = load_logo(spec["logo"])
            if spec.get("tint"):
                logo = tint_alpha(logo, hex_rgb(spec["tint"]))
        else:
            logo = get_mark(spec["logo"], logo_mode, spec.get("tint"))
        _paste_logo(canvas, logo, box, sharpen=bool(spec.get("sharpen")))

    if bar_h:
        d.rectangle([0, H - bar_h, W, H], fill=hex_rgb(bar_col))
    if subtitle:
        sub_col = hex_rgb(spec.get("sub_fg", "333333"))
        top = H - bar_h - sub_h
        alias = spec.get("sub_font", "mont_b")
        draw_text_alias(canvas, subtitle, alias, sub_col,
                        (W * 0.06, top + sub_h * 0.08, W * 0.94, H - bar_h - sub_h * 0.10),
                        tracking=spec.get("sub_tracking", 0.04))
    return canvas
