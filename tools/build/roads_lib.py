"""Drawing helpers for RCO Croatian road / highway / town sign textures."""
from __future__ import annotations

import io
import math
import pathlib
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
ASSETS = ROOT / "assets_raw"
PHOTOS = ASSETS / "photos"
FLAGS = ASSETS / "flags_symbols"
FONTS = pathlib.Path(r"C:\Windows\Fonts")

F = dict(
    arial_b="arialbd.ttf", arial="arial.ttf", arial_i="ariali.ttf", arial_bi="arialbi.ttf",
    arialn="ARIALN.TTF", arialn_b="ARIALNB.TTF", arialn_bi="ARIALNBI.TTF",
    georgia="georgia.ttf", georgia_b="georgiab.ttf", georgia_i="georgiai.ttf", georgia_bi="georgiaz.ttf",
    times="times.ttf", times_b="timesbd.ttf", times_bi="timesbi.ttf", times_i="timesi.ttf",
    book="BOOKOS.TTF", book_b="BOOKOSB.TTF", book_bi="BOOKOSBI.TTF", book_i="BOOKOSI.TTF",
    impact="impact.ttf", bahn="bahnschrift.ttf", calibri="calibri.ttf", calibri_b="calibrib.ttf",
    segoe="segoeui.ttf", segoe_b="segoeuib.ttf", segoe_sb="segoeuisl.ttf", segoe_i="segoeuii.ttf",
    script_b="segoescb.ttf", script="segoesc.ttf", print_b="segoeprb.ttf", print="segoepr.ttf",
    corbel_b="corbelb.ttf", candara_b="Candarab.ttf", trebuc_b="trebucbd.ttf", trebuc="trebuc.ttf",
    verdana_b="verdanab.ttf", century="CENTURY.TTF", cour_b="courbd.ttf", consola_b="consolab.ttf",
    dubai_b="DUBAI-BOLD.TTF", tahoma_b="tahomabd.ttf", gabriola="Gabriola.ttf", inkfree="Inkfree.ttf",
    sitka_b="SitkaVF.ttf",
)


def hexrgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=512)
def _font(fname: str, size: int, vary: str | None):
    path = FONTS / fname
    font = ImageFont.truetype(str(path), int(size))
    if vary:
        try:
            font.set_variation_by_name(vary)
        except Exception:
            pass
    return font


def get_font(name: str, size: int, vary: str | None = None):
    fname = F.get(name, name)
    return _font(fname, int(round(size)), vary)


def text_layer(text: str, font_name: str, size: int, fill=(255, 255, 255, 255), stroke_width: int = 0,
               stroke_fill=None, tracking: float = 0.0, vary: str | None = None, shear: float = 0.0,
               pad: int = 12) -> Image.Image:
    """Render one line of text into a tight RGBA image (antialiased, optional tracking/shear/stroke)."""
    stroke_width = int(round(stroke_width))
    size = int(round(size))
    font = get_font(font_name, size, vary)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    if tracking == 0.0:
        l, t, r, b = probe.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
        bw, bh = r - l, b - t
        W, H = int(math.ceil(bw)) + 2 * pad, int(math.ceil(bh)) + 2 * pad
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((pad - l, pad - t), text, font=font, fill=fill, stroke_width=stroke_width,
               stroke_fill=stroke_fill or fill)
    else:
        adv = [probe.textlength(ch, font=font) for ch in text]
        step = [a + tracking * size for a in adv]
        total = sum(step) - tracking * size
        asc, desc = font.getmetrics()
        W, H = int(math.ceil(total)) + 2 * pad + stroke_width * 2, asc + desc + 2 * pad + stroke_width * 2
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        x = pad + stroke_width
        for ch, s in zip(text, step):
            d.text((x, pad + stroke_width), ch, font=font, fill=fill, stroke_width=stroke_width,
                   stroke_fill=stroke_fill or fill)
            x += s
    if shear:
        w, h = img.size
        img = img.transform((w, h), Image.AFFINE, (1, shear, -shear * h / 2, 0, 1, 0), resample=Image.BICUBIC)
    # tight crop
    bbox = img.getchannel("A").getbbox()
    if bbox:
        img = img.crop(bbox)
    return img


def fit_text(text: str, font_name: str, max_w: float, max_h: float, *, stroke_width: int = 0,
             tracking: float = 0.0, vary: str | None = None, shear: float = 0.0,
             lo: int = 8, hi: int | None = None, fill=(255, 255, 255, 255), stroke_fill=None) -> tuple[Image.Image, int]:
    """Binary-search the largest font size whose tight rendered line fits max_w x max_h."""
    if hi is None:
        hi = int(max(max_h * 2.2, 24)) + 8
    best = None
    best_size = lo
    while lo <= hi:
        mid = (lo + hi) // 2
        img = text_layer(text, font_name, mid, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill,
                         tracking=tracking, vary=vary, shear=shear, pad=4)
        if img.width <= max_w and img.height <= max_h:
            best = img
            best_size = mid
            lo = mid + 1
        else:
            hi = mid - 1
    if best is None:
        best = text_layer(text, font_name, max(6, best_size), fill=fill, stroke_width=stroke_width,
                          stroke_fill=stroke_fill, tracking=tracking, vary=vary, shear=shear, pad=4)
    return best, best_size


def paste_center(canvas: Image.Image, layer: Image.Image, cx: float, cy: float, anchor_y: float = 0.5):
    x = int(round(cx - layer.width / 2))
    y = int(round(cy - layer.height * anchor_y))
    canvas.alpha_composite(layer, (x, y)) if (x >= 0 and y >= 0 and x + layer.width <= canvas.width and y + layer.height <= canvas.height) else _safe_composite(canvas, layer, x, y)


def _safe_composite(canvas: Image.Image, layer: Image.Image, x: int, y: int):
    """alpha_composite that tolerates negative / out-of-bounds origins."""
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(layer.width - sx0, canvas.width - dx0)
    h = min(layer.height - sy0, canvas.height - dy0)
    if w <= 0 or h <= 0:
        return
    part = layer.crop((sx0, sy0, sx0 + w, sy0 + h))
    canvas.alpha_composite(part, (dx0, dy0))


def paste_at(canvas: Image.Image, layer: Image.Image, x: float, y: float):
    _safe_composite(canvas, layer, int(round(x)), int(round(y)))


def arc_text(canvas: Image.Image, text: str, font_name: str, size: int, cx: float, cy: float, radius: float,
             fill=(255, 255, 255, 255), *, top: bool = True, track_deg: float = 0.35, vary: str | None = None,
             stroke_width: int = 0, stroke_fill=None, inner: bool = False):
    """Draw text along a circle. top=True: text on upper arc reading clockwise; top=False: lower arc upright."""
    font = get_font(font_name, size, vary)
    probe = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    advs = [probe.textlength(ch, font=font) for ch in text]
    adv_deg = [math.degrees(a / radius) for a in advs]
    total = sum(adv_deg) + track_deg * (len(text) - 1)
    # angle convention: phi clockwise from 12 o'clock
    if top:
        phi = 0.0 if inner else 0.0
        start = -total / 2 if not inner else -total / 2
        seq = list(zip(text, adv_deg))
        cur = -total / 2 + (0.0)
    else:
        seq = list(reversed(list(zip(text[::-1], adv_deg[::-1]))))  # placeholder, replaced below
    if top:
        pos = []
        cur = -total / 2
        for ch, ad in zip(text, adv_deg):
            mid = cur + ad / 2
            pos.append((ch, mid))
            cur += ad + track_deg
        for ch, phi in pos:
            _place_arc_char(canvas, ch, font, cx, cy, radius, phi, fill, stroke_width, stroke_fill, top=True)
    else:
        # reading left -> right along bottom: first char at largest phi (left-bottom), decreasing phi
        pos = []
        cur = total / 2
        for ch, ad in zip(text, adv_deg):
            mid = cur - ad / 2
            pos.append((ch, mid))
            cur -= ad + track_deg
        for ch, dphi in pos:
            phi = 180.0 + dphi  # left-bottom is >180
            _place_arc_char(canvas, ch, font, cx, cy, radius, phi, fill, stroke_width, stroke_fill, top=False)


def _place_arc_char(canvas, ch, font, cx, cy, radius, phi, fill, stroke_width, stroke_fill, top=True):
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    l, t, r, b = probe.textbbox((0, 0), ch, font=font, stroke_width=stroke_width)
    pad = 8
    gw, gh = int(math.ceil(r - l)) + 2 * pad + 4, int(math.ceil(b - t)) + 2 * pad + 4
    tile = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    # anchor so glyph optical centre sits at tile centre
    d.text((pad - l, pad - t), ch, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill or fill)
    rad = math.radians(phi)
    if top:
        px = cx + radius * math.sin(rad)
        py = cy - radius * math.cos(rad)
        rot = -phi
    else:
        px = cx + radius * math.sin(rad)
        py = cy - radius * math.cos(rad)
        rot = -(phi)  # at phi=180 -> rotate(-180)? fixed below
        rot = 180.0 - phi
    tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_center(canvas, tile, px, py)


def load_photo(rel: str, size: tuple[int, int], focus=(0.5, 0.5), zoom: float = 1.0) -> Image.Image:
    p = PHOTOS / rel
    im = Image.open(p).convert("RGB")
    tw, th = size
    scale = max(tw / im.width, th / im.height) * zoom
    nw, nh = max(tw, int(math.ceil(im.width * scale))), max(th, int(math.ceil(im.height * scale)))
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - tw) * focus[0])
    y = int((nh - th) * focus[1])
    return im.crop((x, y, x + tw, y + th))


def load_symbol(name: str, size: tuple[int, int]) -> Image.Image:
    im = Image.open(FLAGS / name).convert("RGBA")
    return im.resize(size, Image.LANCZOS)


def gradient_h(w: int, h: int, top, bottom) -> Image.Image:
    """Vertical gradient RGB image."""
    g = Image.new("RGB", (1, h))
    px = g.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(3))
    return g.resize((w, h), Image.BILINEAR)


def gradient_horizontal(w: int, h: int, left, right) -> Image.Image:
    g = Image.new("RGB", (w, 1))
    px = g.load()
    for x in range(w):
        t = x / max(1, w - 1)
        px[x, 0] = tuple(int(round(left[i] + (right[i] - left[i]) * t)) for i in range(3))
    return g.resize((w, h), Image.BILINEAR)


def fill_gradient_text(layer: Image.Image, top, bottom) -> Image.Image:
    """Recolour an RGBA text layer with a vertical gradient, keeping alpha."""
    w, h = layer.size
    grad = gradient_h(w, h, top, bottom).convert("RGBA")
    grad.putalpha(layer.getchannel("A"))
    return grad


def add_noise_layer(img: Image.Image, seed: int, amp: float = 0.04, blur: float = 0.0) -> Image.Image:
    """Multiplicative low-frequency mottling (RGB only)."""
    rng = np.random.default_rng(seed)
    w, h = img.size
    small = rng.normal(0.0, 1.0, (max(2, h // 24), max(2, w // 24))).astype(np.float32)
    noise = Image.fromarray(((small - small.min()) / (small.max() - small.min() + 1e-6) * 255).astype(np.uint8))
    noise = noise.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(max(1.0, blur)))
    n = np.asarray(noise).astype(np.float32) / 255.0 - 0.5
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    arr = np.clip(arr * (1.0 + n[..., None] * 2.0 * amp * 2.0), 0, 255).astype(np.uint8)
    out = Image.fromarray(arr, "RGB")
    if img.mode == "RGBA":
        out.putalpha(img.getchannel("A"))
    return out


def add_scratches(img: Image.Image, seed: int, n: int = 40, length=(20, 160), alpha=(25, 90),
                  angle=None, color=(255, 255, 255), width=(1, 2), area=None) -> Image.Image:
    """Scratch overlay (returns RGBA if img RGB)."""
    rng = random.Random(seed)
    w, h = img.size
    base = img.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ax0, ay0, ax1, ay1 = area if area else (0, 0, w, h)
    for _ in range(n):
        x = rng.uniform(ax0, ax1)
        y = rng.uniform(ay0, ay1)
        ang = rng.uniform(0, 2 * math.pi) if angle is None else math.radians(rng.uniform(*angle))
        L = rng.uniform(*length)
        x2, y2 = x + L * math.cos(ang), y + L * math.sin(ang)
        a = rng.randint(*alpha)
        c = color + (a,)
        d.line([(x, y), (x2, y2)], fill=c, width=rng.randint(*width))
    ov = ov.filter(ImageFilter.GaussianBlur(0.6))
    base.alpha_composite(ov)
    return base


def add_specks(img: Image.Image, seed: int, n: int = 300, color=(0, 0, 0), alpha=(20, 80), r=(0.5, 2.5),
               area=None) -> Image.Image:
    rng = random.Random(seed + 7)
    w, h = img.size
    base = img.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ax0, ay0, ax1, ay1 = area if area else (0, 0, w, h)
    for _ in range(n):
        x, y = rng.uniform(ax0, ax1), rng.uniform(ay0, ay1)
        rr = rng.uniform(*r)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color + (rng.randint(*alpha),))
    base.alpha_composite(ov)
    return base


def concrete(size: tuple[int, int], seed: int = 1) -> Image.Image:
    """Light grey concrete wall (like RFO clewiston backdrop)."""
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[...] = (159, 152, 142)
    rng = np.random.default_rng(seed)
    low = rng.normal(0, 1, (max(2, h // 60), max(2, w // 60))).astype(np.float32)
    low = np.asarray(Image.fromarray(((low - low.min()) / (low.max() - low.min() + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 - 0.5
    arr += low[..., None] * 18.0
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    arr += fine[..., None] * 4.0
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB").convert("RGBA")
    im = add_specks(im, seed + 1, n=max(60, w * h // 12000), color=(70, 66, 60), alpha=(10, 40), r=(0.6, 2.2))
    im = add_specks(im, seed + 2, n=max(40, w * h // 18000), color=(230, 226, 218), alpha=(10, 35), r=(0.6, 2.0))
    return im


def downsample(img: Image.Image, size: tuple[int, int], opaque: bool = False) -> Image.Image:
    """High-quality downsample that respects alpha (premultiplied)."""
    if img.size != size:
        if img.mode == "RGBA":
            img = img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
        else:
            img = img.resize(size, Image.LANCZOS)
    if opaque:
        if img.mode == "RGBA":
            bg = Image.new("RGBA", img.size, (128, 128, 128, 255))
            bg.alpha_composite(img)
            img = bg.convert("RGB")
        else:
            img = img.convert("RGB")
    elif img.mode != "RGBA":
        img = img.convert("RGBA")
    return img


def crop_circle(img: Image.Image, r: int | None = None, feather: float = 0.0) -> Image.Image:
    """Apply circular alpha mask to a square RGBA image."""
    w, h = img.size
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, w * 2 - 1, h * 2 - 1], fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    out = img.convert("RGBA")
    out.putalpha(ImageChops.multiply(out.getchannel("A"), mask))
    return out


def rounded_mask(w: int, h: int, radius: int, ss: int = 3) -> Image.Image:
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=radius * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def with_rounded_alpha(img: Image.Image, radius: int) -> Image.Image:
    out = img.convert("RGBA")
    out.putalpha(rounded_mask(img.width, img.height, radius))
    return out


def checker_shield(size: tuple[int, int]) -> Image.Image:
    return load_symbol("sahovnica.png", size)


CRO_RED = (200, 16, 46)
CRO_BLUE = (23, 51, 145)
CRO_GOLD = (232, 192, 100)


def make_palm(height: int, seed: int = 3) -> Image.Image:
    """Hand-drawn palm tree (RGBA), trunk bottom-centre."""
    S = 2
    H = height * S
    W = int(H * 0.9)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # trunk: curved, from bottom centre to crown near (W*0.45, H*0.42)
    base_x, base_y = W * 0.52, H * 0.99
    top_x, top_y = W * 0.42, H * 0.40
    n = 26
    trunk_cols = [(107, 74, 42), (128, 92, 54), (92, 62, 36)]
    for i in range(n):
        t = i / (n - 1)
        x = base_x + (top_x - base_x) * (t ** 1.6)
        y = base_y + (top_y - base_y) * t
        half = (0.050 - 0.020 * t) * H
        c = trunk_cols[i % 2]
        d.ellipse([x - half, y - H * 0.03, x + half, y + H * 0.03], fill=c + (255,))
    # rings
    for i in range(4, n, 3):
        t = i / (n - 1)
        x = base_x + (top_x - base_x) * (t ** 1.6)
        y = base_y + (top_y - base_y) * t
        half = (0.048 - 0.018 * t) * H
        d.arc([x - half, y - H * 0.025, x + half, y + H * 0.025], 200, 340, fill=(70, 46, 26, 220), width=max(2, H // 160))
    # crown fronds
    rng = random.Random(seed)
    cx, cy = top_x, top_y
    greens = [(74, 142, 44), (92, 164, 52), (58, 122, 38), (110, 176, 60)]
    angles = [-170, -150, -128, -104, -78, -52, -28, -6, 18, 44, 160, 196]
    for k, ang in enumerate(angles):
        rad = math.radians(ang + rng.uniform(-4, 4))
        L = H * rng.uniform(0.34, 0.46)
        # spine curve as quadratic bezier: start at crown, control up, end drooping
        dx, dy = math.cos(rad), math.sin(rad)
        droop = H * rng.uniform(0.10, 0.20)
        x0, y0 = cx, cy
        x1, y1 = cx + dx * L * 0.55, cy + dy * L * 0.55 - H * 0.05
        x2, y2 = cx + dx * L, cy + dy * L * 0.55 + droop
        gcol = greens[k % len(greens)]
        # leaflets along curve
        steps = 16
        pts = []
        for i in range(steps + 1):
            t = i / steps
            px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2
            py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2
            pts.append((px, py))
        d.line(pts, fill=(54, 104, 36, 255), width=max(3, int(H * 0.012)))
        for i in range(2, steps + 1):
            t = i / steps
            px, py = pts[i]
            tx, ty = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            tl = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / tl, tx / tl
            leaflen = H * 0.125 * math.sin(math.pi * (0.15 + 0.85 * t)) + H * 0.02
            lean = H * 0.05 * t
            for sgn in (-1, 1):
                ex = px + sgn * nx * leaflen + tx / tl * lean
                ey = py + sgn * ny * leaflen + H * 0.045 * t + ty / tl * lean
                d.line([(px, py), (ex, ey)], fill=gcol + (255,), width=max(3, int(H * 0.016)))
                # small leaflets
                mx, my = (px + ex) / 2, (py + ey) / 2
                d.line([(mx, my), (mx + sgn * nx * leaflen * 0.35 + tx / tl * leaflen * 0.25, my + sgn * ny * leaflen * 0.35 + H * 0.03 + ty / tl * leaflen * 0.25)], fill=gcol + (255,), width=max(2, int(H * 0.010)))
    # crown bulb
    d.ellipse([cx - H * 0.035, cy - H * 0.03, cx + H * 0.035, cy + H * 0.035], fill=(64, 112, 40, 255))
    return img.resize((W // S, H // S), Image.LANCZOS)


def fit_text_h(text: str, font_name: str, max_h: float, max_w: float | None = None, *, squeeze: bool = False, **kw):
    """Fit text by height; optionally squeeze horizontally to max_w (condensed display lettering)."""
    img, size = fit_text(text, font_name, 1e9 if squeeze else (max_w or 1e9), max_h, **kw)
    if squeeze and max_w and img.width > max_w:
        img = img.resize((max(1, int(round(max_w))), img.height), Image.LANCZOS)
    return img, size


def wear_text(layer: Image.Image, seed: int, cracks: int = 8, mottle: float = 0.06, crack_alpha=(60, 150),
              crack_color=(60, 60, 60), light=(255, 255, 255)) -> Image.Image:
    """Distress an RGBA text layer: mottled fill + thin crack lines that also nick the alpha."""
    out = layer.copy()
    rgb = Image.new("RGB", out.size, light)
    base = Image.merge("RGBA", (*rgb.split(), out.getchannel("A")))
    alpha0 = out.getchannel("A")
    base = add_noise_layer(base, seed, amp=mottle)
    base = add_specks(base, seed + 3, n=max(8, out.width * out.height // 2500), color=crack_color, alpha=(20, 70), r=(0.5, 1.6))
    rng = random.Random(seed + 11)
    ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(cracks):
        x, y = rng.uniform(0, out.width), rng.uniform(0, out.height)
        ang = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(0.08, 0.45) * max(out.size)
        pts = [(x, y)]
        for _k in range(rng.randint(1, 3)):
            ang += rng.uniform(-0.7, 0.7)
            x, y = x + L / 3 * math.cos(ang), y + L / 3 * math.sin(ang)
            pts.append((x, y))
        d.line(pts, fill=crack_color + (rng.randint(*crack_alpha),), width=rng.randint(1, 2))
    crack_mask = Image.new("L", out.size, 0)
    cd = ImageDraw.Draw(crack_mask)
    for _ in range(cracks):
        x, y = rng.uniform(0, out.width), rng.uniform(0, out.height)
        ang = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(0.08, 0.4) * max(out.size)
        pts = [(x, y)]
        for _k in range(rng.randint(1, 2)):
            ang += rng.uniform(-0.7, 0.7)
            x, y = x + L / 2 * math.cos(ang), y + L / 2 * math.sin(ang)
            pts.append((x, y))
        cd.line(pts, fill=255, width=rng.randint(1, 2))
    # RGB: keep base colours but darken along cracks; alpha: nick along cracks
    base.alpha_composite(ov)
    a = base.getchannel("A")
    a = ImageChops.subtract(a, crack_mask.point(lambda v: int(v * 0.55)))
    base.putalpha(a)
    return base


def soft_glow_layer(src_rgba: Image.Image, blur: float = 2.0, boost: float = 1.0) -> Image.Image:
    """Blur alpha/RGB a little to emulate the soft printed-glow look of the RFO toll signs."""
    r, g, b, a = src_rgba.split()
    a2 = a.filter(ImageFilter.GaussianBlur(blur))
    rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.GaussianBlur(blur * 0.7))
    rgb = rgb.point(lambda v: min(255, int(v * boost)))
    out = rgb.convert("RGBA")
    out.putalpha(a2.point(lambda v: min(255, int(v * 1.25))))
    return out
