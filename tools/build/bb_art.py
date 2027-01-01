"""Artwork helpers + layout composers for RCO Croatian billboards."""
from __future__ import annotations

import io
import math
import pathlib
from functools import lru_cache

import sys
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
BRANDS = ROOT / "assets_raw" / "brands"
FLAGS = ROOT / "assets_raw" / "flags_symbols"
PHOTOS = ROOT / "assets_raw" / "photos"
if str(ROOT / "build") not in sys.path:
    sys.path.insert(0, str(ROOT / "build"))
import brand_fonts as bf  # noqa: E402

# default font aliases (brand_fonts).  Specs override these per advertiser.
F_BOLD = "barlow_eb"
F_BLACK = "barlow_c_blk"
F_REG = "barlow_sb"
F_ITAL = "barlow_c_bi"
F_SEGOE_BLK = "archivo_blk"
F_SEGOE_B = "barlow_b"
F_IMPACT = "anton"

_DUMMY = ImageDraw.Draw(Image.new("RGB", (8, 8)))


@lru_cache(maxsize=2048)
def _font(font, size):
    """Resolve either a brand_fonts alias or a filesystem path to a PIL font."""
    if font in bf._RAW:
        return bf.font(font, max(4, int(round(size))))
    return ImageFont.truetype(font, int(round(size)))


# ------------------------------------------------------------------ colours / backgrounds
def hx(h: str | None, default=None):
    if h is None:
        return default
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vgrad(w: int, h: int, top, bottom) -> Image.Image:
    top = np.array(top, np.float32)
    bottom = np.array(bottom, np.float32)
    ramp = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    col = (top[None, :] * (1 - ramp) + bottom[None, :] * ramp).astype(np.uint8)
    arr = np.repeat(col[:, None, :], w, axis=1)
    return Image.fromarray(arr, "RGB")


def auto_grad(w, h, bg, bg2=None, plain=False) -> Image.Image:
    if plain and bg2 is None:
        return Image.new("RGB", (w, h), bg)
    if bg2 is not None:
        return vgrad(w, h, bg, bg2)
    lum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    if bg == (255, 255, 255):
        return vgrad(w, h, (255, 255, 255), (233, 236, 240))
    if lum > 170:
        return vgrad(w, h, bg, tuple(int(v * 0.90) for v in bg))
    top = tuple(min(255, int(v * 1.18)) for v in bg)
    bot = tuple(int(v * 0.86) for v in bg)
    return vgrad(w, h, top, bot)


def make_bg(w, h, sp) -> Image.Image:
    bg = hx(sp["bg"])
    bg2 = hx(sp["bg2"]) if sp.get("bg2") else None
    return auto_grad(w, h, bg, bg2, plain=bool(sp.get("plain_bg")))


# ------------------------------------------------------------------ assets
def _trim_alpha(img: Image.Image) -> Image.Image:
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
    if bbox:
        img = img.crop(bbox)
    return img


def _clean_white_jpeg(img: Image.Image) -> Image.Image:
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
    arr = np.asarray(rgb)
    ys, xs = np.where((arr < 236).any(axis=2))
    box = (max(0, int(xs.min()) - 3), max(0, int(ys.min()) - 3), min(w, int(xs.max()) + 4), min(h, int(ys.max()) + 4))
    return rgb.crop(box).convert("RGBA")


def _asset_path(rel: str) -> pathlib.Path:
    if rel.startswith("flags/"):
        return FLAGS / rel[6:]
    return BRANDS / rel


@lru_cache(maxsize=None)
def load_logo(rel: str) -> Image.Image:
    p = _asset_path(rel)
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1800)
        img = Image.open(io.BytesIO(b)).convert("RGBA")
    elif p.suffix.lower() in (".jpg", ".jpeg"):
        img = _clean_white_jpeg(Image.open(p))
        return img
    else:
        img = Image.open(p)
        if img.mode not in ("RGBA", "LA"):
            img = img.convert("RGBA")
        else:
            img = img.convert("RGBA")
    return _trim_alpha(img)


@lru_cache(maxsize=None)
def mark_on_color(rel: str, mode: str = "light", color: str = "FFFFFF"):
    """Real logo turned into a single-colour mark (white lettering extracted from a coloured plate)."""
    from rco_tex import get_mark
    return get_mark(rel, mode, color)


def paste_logo(canvas: Image.Image, logo: Image.Image, box, pad=0.0, halign="center", valign="middle"):
    x0, y0, x1, y1 = box
    pw = (x1 - x0) * pad
    ph = (y1 - y0) * pad
    bx0, by0, bx1, by1 = x0 + pw, y0 + ph, x1 - pw, y1 - ph
    s = min((bx1 - bx0) / logo.width, (by1 - by0) / logo.height)
    nw = max(1, int(round(logo.width * s)))
    nh = max(1, int(round(logo.height * s)))
    im = logo.resize((nw, nh), Image.LANCZOS)
    if halign == "center":
        px = bx0 + ((bx1 - bx0) - nw) / 2
    elif halign == "left":
        px = bx0
    else:
        px = bx1 - nw
    if valign == "middle":
        py = by0 + ((by1 - by0) - nh) / 2
    elif valign == "top":
        py = by0
    else:
        py = by1 - nh
    px, py = int(round(px)), int(round(py))
    canvas.paste(im, (px, py), im)
    return (px, py, px + nw, py + nh)


# ------------------------------------------------------------------ text
def _line_w(l, r, ln, size, tracking, stroke=0):
    return (r - l) + (tracking * size * max(0, len(ln) - 1) if tracking else 0.0)


def fit_text(text: str, font_path: str, max_w: float, max_h: float, max_size=None, step=1.07, stroke=0, tracking=0.0):
    lines = text.split("\n")
    hi = int(max_size) if max_size else int(max_h * 1.6) + 12
    hi = max(6, min(hi, 2600))
    lo = 6
    best = None

    def measure(mid):
        f = _font(font_path, mid)
        spx = int(round(mid * step))
        bbs = []
        for ln in lines:
            l, t, r, b = _DUMMY.textbbox((0, 0), ln, font=f, stroke_width=stroke)
            bbs.append((l, t, r, b))
        vis_top = bbs[0][1]
        vis_bot = (len(lines) - 1) * spx + bbs[-1][3]
        vis_h = vis_bot - vis_top
        vis_w = max(_line_w(l, r, ln, mid, tracking) for ln, (l, t, r, b) in zip(lines, bbs))
        return mid, f, spx, bbs, vis_top, vis_bot, vis_h, vis_w

    while lo <= hi:
        mid = (lo + hi) // 2
        cand = measure(mid)
        if cand[7] <= max_w and cand[6] <= max_h:
            best = cand
            lo = mid + 1
        else:
            hi = mid - 1
    if best is None:
        best = measure(6)
    sz, f, spx, bbs, vis_top, vis_bot, vis_h, vis_w = best
    return dict(text=text, lines=lines, font=f, size=sz, spx=spx, bbs=bbs, vis_top=vis_top,
                vis_bot=vis_bot, vis_h=vis_h, vis_w=vis_w, tracking=tracking)


def draw_fitted(canvas, ft, box, color, align="left", valign="middle", stroke=0, stroke_fill=None, return_box=False):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    vh = ft["vis_h"]
    if valign == "middle":
        base = y0 + (bh - vh) / 2 - ft["vis_top"]
    elif valign == "top":
        base = y0 - ft["vis_top"]
    else:
        base = y1 - ft["vis_bot"]
    d = ImageDraw.Draw(canvas)
    vis_l = vis_r = None
    tracking = ft.get("tracking", 0.0)
    for i, (ln, (l, t, r, b)) in enumerate(zip(ft["lines"], ft["bbs"])):
        w = _line_w(l, r, ln, ft["size"], tracking)
        if align == "left":
            x = x0 - l
        elif align == "center":
            x = x0 + (bw - w) / 2 - l
        else:
            x = x1 - w - l
        if tracking:
            cx = x + l
            for ch in ln:
                d.text((cx, base + i * ft["spx"]), ch, font=ft["font"], fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
                cx += d.textlength(ch, font=ft["font"]) + tracking * ft["size"]
        else:
            d.text((x, base + i * ft["spx"]), ln, font=ft["font"], fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
        vl, vr = x + l, x + l + w
        vis_l = vl if vis_l is None else min(vis_l, vl)
        vis_r = vr if vis_r is None else max(vis_r, vr)
    if return_box:
        return (vis_l, base + ft["vis_top"], vis_r, base + ft["vis_bot"])
    return None


def draw_text(canvas, text, box, font=F_BOLD, color=(0, 0, 0), align="left", valign="middle",
              max_size=None, step=1.07, stroke=0, stroke_fill=None, return_box=False, tracking=0.0):
    x0, y0, x1, y1 = box
    ft = fit_text(text, font, x1 - x0, y1 - y0, max_size=max_size, step=step, stroke=stroke, tracking=tracking)
    return draw_fitted(canvas, ft, box, color, align=align, valign=valign, stroke=stroke,
                       stroke_fill=stroke_fill, return_box=return_box)


def text_height(text, font, max_w, max_h, max_size=None, step=1.07, tracking=0.0):
    ft = fit_text(text, font, max_w, max_h, max_size=max_size, step=step, tracking=tracking)
    return ft["vis_h"], ft


def draw_stack(canvas, items, box, gap, align="left", valign="middle"):
    """items: list of dict(text, font, color, h (max height px), max_size, step, stroke, stroke_fill, gap_after)."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    fts = []
    for it in items:
        ft = fit_text(it["text"], it.get("font", F_BOLD), bw, it["h"], max_size=it.get("max_size"), step=it.get("step", 1.07),
                      stroke=it.get("stroke", 0), tracking=it.get("tracking", 0.0))
        fts.append((it, ft))
    total = sum(ft["vis_h"] for _, ft in fts) + gap * (len(fts) - 1)
    if valign == "middle":
        y = y0 + (bh - total) / 2
    elif valign == "top":
        y = y0
    else:
        y = y1 - total
    out = []
    for it, ft in fts:
        b = draw_fitted(canvas, ft, (x0, y, x1, y + ft["vis_h"]), it.get("color", (0, 0, 0)), align=align,
                        valign="top", stroke=it.get("stroke", 0), stroke_fill=it.get("stroke_fill"), return_box=True)
        out.append((it, b, ft))
        y += ft["vis_h"] + gap
    return out, total


# ------------------------------------------------------------------ drawing helpers
def rounded_card(canvas, box, fill=(255, 255, 255), radius=None, shadow=True, outline=None, shadow_alpha=105, shadow_off_frac=0.012):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    if radius is None:
        radius = int(min(w, h) * 0.09)
    radius = max(0, int(radius))
    if shadow:
        pad = int(radius * 1.3) + 24
        sh = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=shadow_alpha)
        sh = sh.filter(ImageFilter.GaussianBlur(radius=max(3, int(radius * 0.30))))
        off = int(max(3, h * shadow_off_frac))
        canvas.paste(Image.new("RGB", sh.size, (0, 0, 0)), (x0 - pad, y0 - pad + off), sh)
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline,
                                             width=0 if outline is None else max(2, int(radius * 0.07)))
    return (x0, y0, x1, y1)


def overlay(canvas: Image.Image, box, color, a0, a1, direction="left"):
    """Blend `color` over box with linear alpha: at the named edge alpha=a0, opposite edge alpha=a1 (0..255)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    region = np.asarray(canvas.crop((x0, y0, x1, y1))).astype(np.float32)
    if direction == "left":
        t = np.linspace(0, 1, w, dtype=np.float32)[None, :].repeat(h, 0)
    elif direction == "right":
        t = np.linspace(1, 0, w, dtype=np.float32)[None, :].repeat(h, 0)
    elif direction == "top":
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None].repeat(w, 1)
    else:  # bottom
        t = np.linspace(1, 0, h, dtype=np.float32)[:, None].repeat(w, 1)
    a = (a0 + (a1 - a0) * t)[..., None] / 255.0
    c = np.array(color, np.float32)[None, None, :]
    out = np.clip(region * (1 - a) + c * a, 0, 255).astype(np.uint8)
    canvas.paste(Image.fromarray(out, "RGB"), (x0, y0))


def draw_bar(canvas: Image.Image, bar_col, bar_text, bar_fg, bar_h, margin=0.045, font=F_BOLD, y_pad=0.13, align="center"):
    W, H = canvas.size
    bh = int(round(bar_h))
    if bh <= 0:
        return
    ImageDraw.Draw(canvas).rectangle([0, H - bh, W, H], fill=bar_col)
    if bar_text:
        draw_text(canvas, bar_text, (W * margin, H - bh + bh * y_pad, W * (1 - margin), H - bh * y_pad * 1.05),
                  font=font, color=bar_fg, align=align, valign="middle")


# ------------------------------------------------------------------ photos
@lru_cache(maxsize=None)
def load_photo(rel: str) -> Image.Image:
    return Image.open(PHOTOS / rel).convert("RGB")


def crop_cover(im: Image.Image, W: int, H: int, fx=0.5, fy=0.5, zoom=1.0) -> Image.Image:
    iw, ih = im.size
    s = max(W / iw, H / ih) * zoom
    rw, rh = max(W, int(math.ceil(iw * s))), max(H, int(math.ceil(ih * s)))
    r = im.resize((rw, rh), Image.LANCZOS)
    ox = int(round((rw - W) * fx))
    oy = int(round((rh - H) * fy))
    ox = max(0, min(rw - W, ox))
    oy = max(0, min(rh - H, oy))
    return r.crop((ox, oy, ox + W, oy + H))


# ------------------------------------------------------------------ HTZ brand mark
def draw_htz_mark(canvas, box, align="left", text_col=(255, 255, 255), sub_col=(255, 216, 77)):
    """Coat of arms + HRVATSKA + Croatia Full of Life inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    bh = y1 - y0
    grb = load_logo("flags/grb_hrvatske.png")
    gh = int(bh)
    gw = int(round(grb.width * gh / grb.height))
    g = grb.resize((gw, gh), Image.LANCZOS)
    gap = int(bh * 0.26)
    tw = (x1 - x0) - gw - gap
    if align == "left":
        gx = x0
    elif align == "center":
        gx = x0 + ((x1 - x0) - (gw + gap + tw)) / 2
    else:
        gx = x1 - (gw + gap + tw)
    canvas.paste(g, (int(gx), int(y0)), g)
    tx0 = gx + gw + gap
    # official wordmark pairing: bold humanist caps + handwritten "Full of Life" script
    draw_text(canvas, "HRVATSKA", (tx0, y0, tx0 + tw, y0 + bh * 0.58), font="mont_xb", color=text_col, align="left", valign="top", tracking=0.04)
    draw_text(canvas, "Croatia Full of Life", (tx0, y0 + bh * 0.60, tx0 + tw, y0 + bh), font="lobster", color=sub_col, align="left", valign="top")


def draw_logo_draw(canvas, kind, box, sp=None):
    """Brand marks that used to be text-drawn.  Real logo files are used where available."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    if kind == "tommy":
        # real Tommy wordmark (rounded geometric lowercase, from tommy.hr) tinted to card colour
        try:
            from rco_tex import get_mark
            logo = get_mark("trgovine/tommy.svg", "alpha", "E30613" if sp and sp.get("logo_on_light") else "FFFFFF")
            paste_logo(canvas, logo, (x0 + 0.04 * w, y0 + 0.20 * h, x1 - 0.04 * w, y1 - 0.20 * h), pad=0.0)
            return
        except Exception:
            pass
        col = (255, 255, 255)
        draw_text(canvas, "tommy", (x0 + 0.05 * w, y0 + 0.16 * h, x1 - 0.05 * w, y0 + 0.84 * h), font="poppins_xb",
                  color=col, align="center", valign="middle")
    elif kind == "hzjz":
        try:
            logo = load_logo("ostalo/hzjz_logo.png")
            padx, pady = w * 0.05, h * 0.06
            paste_logo(canvas, logo, (x0 + padx, y0 + pady, x1 - padx, y1 - pady), pad=0.0)
            return
        except Exception:
            pass
        green = hx("007A3D")
        padx, pady = w * 0.09, h * 0.09
        ix0, iy0, ix1, iy1 = x0 + padx, y0 + pady, x1 - padx, y1 - pady
        side = int(min(h * 0.38, w * 0.32))
        icon = (ix0, iy0 + (h * 0.04), ix0 + side, iy0 + (h * 0.04) + side)
        rounded_card(canvas, icon, fill=green, radius=int(side * 0.16), shadow=False)
        cw, ch = side * 0.54, side * 0.17
        cx, cy = (icon[0] + icon[2]) / 2, (icon[1] + icon[3]) / 2
        d.rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], fill=(255, 255, 255))
        d.rectangle([cx - ch / 2, cy - cw / 2, cx + ch / 2, cy + cw / 2], fill=(255, 255, 255))
        draw_text(canvas, "HZJZ", (icon[2] + w * 0.045, icon[1], ix1, icon[3]), font=F_BLACK, color=hx("006B3C"),
                  align="left", valign="middle")
        draw_text(canvas, "HRVATSKI ZAVOD ZA\nJAVNO ZDRAVSTVO", (ix0, icon[3] + h * 0.075, ix1, iy1), font=F_BOLD,
                  color=hx("006B3C"), align="center", valign="middle", step=1.14)


def draw_bolt(canvas, cx, cy, w, h, color):
    pts = [(-0.10, -0.48), (-0.42, 0.06), (-0.10, 0.06), (-0.24, 0.48), (0.42, -0.10), (0.06, -0.10), (0.22, -0.48)]
    poly = [(cx + px * w, cy + py * h) for px, py in pts]
    ImageDraw.Draw(canvas).polygon(poly, fill=color)


def draw_cross(canvas, cx, cy, size, color, weight=0.32):
    d = ImageDraw.Draw(canvas)
    a = size / 2
    b = size * weight / 2
    d.rectangle([cx - a, cy - b, cx + a, cy + b], fill=color)
    d.rectangle([cx - b, cy - a, cx + b, cy + a], fill=color)


# ------------------------------------------------------------------ composers for ad areas
def _paste_logo_el(canvas, sp, box, default_card=True, logo_pad=None):
    """Draw the advertiser logo inside box: rounded white card (default) or bare/tinted."""
    use_card = sp.get("card", default_card)
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if sp.get("logo_draw"):
        if use_card:
            rounded_card(canvas, box, fill=hx(sp.get("card_col", "FFFFFF")),
                         radius=sp.get("card_radius", int(min(bw, bh) * 0.075)),
                         outline=hx(sp.get("card_outline")), shadow_alpha=sp.get("shadow_alpha", 105))
        draw_logo_draw(canvas, sp["logo_draw"], box, sp)
        return
    if use_card:
        rounded_card(canvas, box, fill=hx(sp.get("card_col", "FFFFFF")),
                     radius=sp.get("card_radius", int(min(bw, bh) * 0.075)),
                     outline=hx(sp.get("card_outline")), shadow_alpha=sp.get("shadow_alpha", 105))
        pad = sp.get("logo_pad", 0.11) if logo_pad is None else logo_pad
    else:
        pad = sp.get("logo_pad", 0.03) if logo_pad is None else logo_pad
    inner = (x0 + bw * pad, y0 + bh * pad, x1 - bw * pad, y1 - bh * pad)
    logo = load_logo(sp["logo"])
    if sp.get("logo_tint"):
        a = logo.getchannel("A")
        t = Image.new("RGBA", logo.size, hx(sp["logo_tint"]) + (0,))
        t.putalpha(a)
        logo = t
    if sp.get("logo_scale"):
        f = sp["logo_scale"]
        mcx, mcy = (inner[0] + inner[2]) / 2, (inner[1] + inner[3]) / 2
        iw, ih = (inner[2] - inner[0]) * f, (inner[3] - inner[1]) * f
        inner = (mcx - iw / 2, mcy - ih / 2, mcx + iw / 2, mcy + ih / 2)
    paste_logo(canvas, logo, inner, pad=0)


def _stack_for(canvas, sp, tx0, ty0, tx1, ty1, align, head_font, sub_font, head_fg, sub_fg):
    items = []
    if sp.get("head") and isinstance(sp["head"], list):
        head_items = sp["head"]
    else:
        head_items = [dict(text=sp["headline"], font=head_font, color=head_fg, h_frac=sp.get("head_h", 0.56),
                           tracking=sp.get("head_tracking", 0.0))]
    for it in head_items:
        d = dict(it)
        d["h"] = (ty1 - ty0) * it.get("h_frac", 0.56 if len(head_items) == 1 else 0.40)
        d.setdefault("font", head_font)
        d.setdefault("color", head_fg)
        items.append(d)
    if sp.get("sub"):
        subs = sp["sub"] if isinstance(sp["sub"], list) else [sp["sub"]]
        for s_ in subs:
            items.append(dict(text=s_, font=sub_font, color=sub_fg, h=(ty1 - ty0) * sp.get("sub_h", 0.26), step=1.12,
                              tracking=sp.get("sub_tracking", 0.0)))
    gap = sp.get("gap", (ty1 - ty0) * 0.06)
    return draw_stack(canvas, items, (tx0, ty0, tx1, ty1), gap, align=align, valign=sp.get("valign", "middle"))


def comp_split(W: int, H: int, sp: dict) -> Image.Image:
    """Billboard ad composer with several brand-specific layouts:

    layout="split"   : logo card left, headline + sub right (classic)
    layout="split_r" : headline + sub left, logo card right (mirrored)
    layout="center"  : logo large and centred on top, headline + sub centred below
    layout="band"    : full-width brand band on top with the logo inside, headline + sub below
    H is the ad-area height (excludes any metal band).
    """
    canvas = make_bg(W, H, sp)
    bar_col = hx(sp.get("bar"))
    bar_fg = hx(sp.get("bar_fg"), (255, 255, 255))
    bar_h = int(round(H * sp.get("bar_h", 0.115))) if bar_col else 0
    aspect = W / H
    top_pad = H * sp.get("top_pad", 0.06)
    free_bot = H - bar_h
    layout = sp.get("layout", "split")
    head_fg = hx(sp.get("head_fg", "111111"))
    sub_fg = hx(sp.get("sub_fg", "333333"))
    head_font = sp.get("head_font", F_BOLD)
    sub_font = sp.get("sub_font", F_BOLD)
    bar_font = sp.get("bar_font", sub_font)

    if layout == "center":
        lw = W * sp.get("logo_w", 0.52)
        lh = (free_bot - top_pad) * sp.get("logo_h", 0.44)
        lx0 = (W - lw) / 2
        ly0 = top_pad + (free_bot - top_pad) * sp.get("logo_y", 0.02)
        _paste_logo_el(canvas, sp, (lx0, ly0, lx0 + lw, ly0 + lh))
        ty0 = ly0 + lh + H * 0.035
        ty1 = free_bot - H * 0.035
        out, total = _stack_for(canvas, sp, W * 0.06, ty0, W * 0.94, ty1, "center", head_font, sub_font, head_fg, sub_fg)
        if sp.get("accent_line") and out:
            b = out[0][1]
            y = b[1] - sp.get("gap", (ty1 - ty0) * 0.06) * 0.5
            lw2 = W * sp.get("accent_w", 0.09)
            lh2 = max(3, int(H * 0.012))
            ImageDraw.Draw(canvas).rectangle([W / 2 - lw2 / 2, y - lh2 / 2, W / 2 + lw2 / 2, y + lh2 / 2], fill=hx(sp["accent_line"]))
        if bar_col:
            draw_bar(canvas, bar_col, sp.get("bar_text"), bar_fg, bar_h, font=bar_font)
        return canvas

    if layout == "band":
        band_h = H * sp.get("band_h", 0.36)
        band_col = hx(sp.get("band"), sp.get("bg"))
        ImageDraw.Draw(canvas).rectangle([0, 0, W, band_h], fill=band_col)
        if sp.get("band_line"):
            lh_ = max(3, int(H * 0.014))
            ImageDraw.Draw(canvas).rectangle([0, band_h - lh_, W, band_h], fill=hx(sp["band_line"]))
        sp2 = dict(sp)
        sp2.setdefault("card", False)
        bw_ = W * sp.get("logo_w", 0.32)
        mh = band_h * sp.get("logo_h", 0.60)
        _paste_logo_el(canvas, sp2, ((W - bw_) / 2, (band_h - mh) / 2, (W + bw_) / 2, (band_h + mh) / 2), default_card=False)
        ty0 = band_h + H * 0.05
        ty1 = free_bot - H * 0.04
        out, total = _stack_for(canvas, sp, W * 0.06, ty0, W * 0.94, ty1, sp.get("align", "center"), head_font, sub_font,
                                head_fg, sub_fg)
        if sp.get("accent_line") and out:
            b = out[0][1]
            y = b[1] - sp.get("gap", (ty1 - ty0) * 0.06) * 0.5
            lw2 = W * sp.get("accent_w", 0.09)
            lh2 = max(3, int(H * 0.012))
            ImageDraw.Draw(canvas).rectangle([W / 2 - lw2 / 2, y - lh2 / 2, W / 2 + lw2 / 2, y + lh2 / 2], fill=hx(sp["accent_line"]))
        if bar_col:
            draw_bar(canvas, bar_col, sp.get("bar_text"), bar_fg, bar_h, font=bar_font)
        return canvas

    # split / split_r
    cw = sp.get("card_w", 0.295 if aspect < 2.9 else 0.265)
    ch = sp.get("card_h", 0.63 if aspect < 2.9 else 0.70)
    ymid = (top_pad + free_bot) / 2 - H * 0.02
    cy0, cy1 = ymid - H * ch / 2, ymid + H * ch / 2
    if layout == "split_r":
        cx1 = W * (1 - sp.get("card_x", 0.045))
        cx0 = cx1 - W * cw
        tx0 = W * sp.get("right", 0.045)
        tx1 = cx0 - W * sp.get("text_gap", 0.045)
        align = sp.get("align", "right")
    else:
        cx0 = W * sp.get("card_x", 0.045)
        cx1 = cx0 + W * cw
        tx0 = cx1 + W * sp.get("text_gap", 0.045)
        tx1 = W * (1 - sp.get("right", 0.045))
        align = sp.get("align", "left")
    _paste_logo_el(canvas, sp, (cx0, cy0, cx1, cy1))
    ty0 = top_pad
    ty1 = free_bot - H * 0.045
    out, total = _stack_for(canvas, sp, tx0, ty0, tx1, ty1, align, head_font, sub_font, head_fg, sub_fg)
    if sp.get("accent_line") and out:
        b = out[0][1]
        y = b[1] - sp.get("gap", (ty1 - ty0) * 0.06) * 0.55
        lw = W * sp.get("accent_w", 0.075)
        lh = max(3, int(H * 0.012))
        if align == "right":
            ImageDraw.Draw(canvas).rectangle([tx1 - lw, y - lh / 2, tx1, y + lh / 2], fill=hx(sp["accent_line"]))
        elif align == "center":
            ImageDraw.Draw(canvas).rectangle([(tx0 + tx1) / 2 - lw / 2, y - lh / 2, (tx0 + tx1) / 2 + lw / 2, y + lh / 2], fill=hx(sp["accent_line"]))
        else:
            ImageDraw.Draw(canvas).rectangle([tx0, y - lh / 2, tx0 + lw, y + lh / 2], fill=hx(sp["accent_line"]))
    if bar_col:
        draw_bar(canvas, bar_col, sp.get("bar_text"), bar_fg, bar_h, font=bar_font)
    return canvas


def comp_photo(W: int, H: int, sp: dict) -> Image.Image:
    """Photo background with gradient overlays, text, optional logo card, HTZ mark and bar."""
    ph = load_photo(sp["photo"])
    canvas = crop_cover(ph, W, H, fx=sp.get("fx", 0.5), fy=sp.get("fy", 0.5), zoom=sp.get("zoom", 1.0))
    # slight saturation/contrast lift
    if sp.get("brighten", 0.0):
        overlay(canvas, (0, 0, W, H), (255, 255, 255), sp["brighten"], sp["brighten"], "left")
    bar_col = hx(sp.get("bar"))
    bar_h = int(round(H * sp.get("bar_h", 0.115))) if bar_col else 0
    for ov in sp.get("overlays", []):
        x0, y0, x1, y1 = ov["box"]
        col = hx(ov.get("color", "000000"))
        overlay(canvas, (W * x0, H * y0, W * x1, H * y1), col, ov["a0"], ov.get("a1", 0), ov.get("dir", "left"))
    if sp.get("logo_card"):
        lc = sp["logo_card"]
        bx = (W * lc["box"][0], H * lc["box"][1], W * lc["box"][2], H * lc["box"][3])
        rounded_card(canvas, bx, fill=hx(lc.get("fill", "FFFFFF")), radius=lc.get("radius", int(min(bx[2] - bx[0], bx[3] - bx[1]) * 0.14)),
                     shadow=True, shadow_alpha=110)
        paste_logo(canvas, load_logo(lc["logo"]), bx, pad=lc.get("pad", 0.14))
    if sp.get("headline"):
        hb = sp["head_box"]
        draw_text(canvas, sp["headline"], (W * hb[0], H * hb[1], W * hb[2], H * hb[3]), font=sp.get("head_font", F_BLACK),
                  color=hx(sp.get("head_fg", "FFFFFF")), align=sp.get("head_align", "left"), valign=sp.get("head_valign", "top"),
                  step=sp.get("head_step", 1.03), max_size=sp.get("head_max_size"), tracking=sp.get("head_tracking", 0.0))
    if sp.get("sub"):
        sb = sp["sub_box"]
        draw_text(canvas, sp["sub"], (W * sb[0], H * sb[1], W * sb[2], H * sb[3]), font=sp.get("sub_font", F_BOLD),
                  color=hx(sp.get("sub_fg", "FFFFFF")), align=sp.get("head_align", "left"), valign=sp.get("sub_valign", "top"),
                  tracking=sp.get("sub_tracking", 0.0))
    if sp.get("htz_mark"):
        mb = sp["htz_mark"]
        draw_htz_mark(canvas, (W * mb[0], H * mb[1], W * mb[2], H * mb[3]), align=sp.get("head_align", "left"),
                      text_col=hx(sp.get("htz_fg", "FFFFFF")), sub_col=hx(sp.get("htz_sub", "FFD84D")))
    if bar_col:
        draw_bar(canvas, bar_col, sp.get("bar_text"), hx(sp.get("bar_fg", "FFFFFF")), bar_h, font=sp.get("bar_font", sp.get("sub_font", F_BOLD)))
    return canvas


def comp_collection(W: int, H: int, sp: dict) -> Image.Image:
    """Dark premium layout: title + subtitle + row of logo cards + bottom bar."""
    canvas = make_bg(W, H, sp)
    bar_col = hx(sp.get("bar"))
    bar_fg = hx(sp.get("bar_fg"), (255, 255, 255))
    bar_h = int(round(H * sp.get("bar_h", 0.115))) if bar_col else 0
    free_bot = H - bar_h
    # title block
    ty0 = H * 0.055
    ty1 = free_bot - H * 0.025
    title_h = (ty1 - ty0) * 0.27
    sub_h = (ty1 - ty0) * 0.14
    tb = draw_text(canvas, sp["headline"], (W * 0.05, ty0, W * 0.95, ty0 + title_h), font=sp.get("head_font", F_BLACK),
                   color=hx(sp.get("head_fg", "FFFFFF")), align="center", valign="middle")
    draw_text(canvas, sp["sub"], (W * 0.08, ty0 + title_h + H * 0.012, W * 0.92, ty0 + title_h + H * 0.012 + sub_h),
              font=sp.get("sub_font", F_BOLD), color=hx(sp.get("sub_fg", "C8A24A")), align="center", valign="middle", tracking=sp.get("sub_tracking", 0.0))
    # logo cards row
    logos = sp["logos"]
    n = len(logos)
    gap_frac = 0.024
    x_start = W * 0.05
    total_w = W * 0.90
    cw = (total_w - gap_frac * W * (n - 1)) / n
    cy0 = ty0 + title_h + H * 0.012 + sub_h + H * 0.045
    cy1 = free_bot - H * 0.055
    for i, rel in enumerate(logos):
        x0 = x_start + i * (cw + gap_frac * W)
        rounded_card(canvas, (x0, cy0, x0 + cw, cy1), fill=(255, 255, 255), radius=int(min(cw, cy1 - cy0) * 0.08),
                     shadow_alpha=120)
        paste_logo(canvas, load_logo(rel), (x0, cy0, x0 + cw, cy1), pad=sp.get("logo_pad", 0.13))
    if bar_col:
        draw_bar(canvas, bar_col, sp.get("bar_text"), bar_fg, bar_h, font=sp.get("bar_font", sp.get("sub_font", F_BOLD)))
    return canvas

