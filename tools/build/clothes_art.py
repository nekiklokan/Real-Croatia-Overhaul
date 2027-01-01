"""Croatian clothing art: themes, asset loading and drawing primitives for RCO clothes textures.

Everything here is pure Pillow/numpy composition. Canvas is always RGBA; opaque outputs are
converted to RGB before saving.
"""
from __future__ import annotations

import io
import math
import pathlib
import random
from functools import lru_cache

import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
ASSETS_RAW = ROOT / "assets_raw"
FONTS = pathlib.Path(r"C:\Windows\Fonts")
F_IMPACT = str(FONTS / "impact.ttf")
F_BLACK = str(FONTS / "ariblk.ttf")
F_BOLD = str(FONTS / "arialbd.ttf")
F_BOLD_I = str(FONTS / "arialbi.ttf")
F_SERIF_B = str(FONTS / "georgiab.ttf")
F_SERIF_I = str(FONTS / "georgiai.ttf")
F_SCRIPT = str(FONTS / "segoescb.ttf")
F_BOOK = str(FONTS / "BOOKOSB.TTF")

# ------------------------------------------------------------------ colours
RED = (227, 6, 19)
WHITE = (255, 255, 255)
NAVY = (11, 45, 113)
BLUE = (13, 71, 161)
GOLD = (250, 197, 28)
BLACK = (14, 14, 14)
GREY = (60, 64, 70)


def rgba(c, a: int = 255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def lum(c) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


# ------------------------------------------------------------------ assets
def _tight(im: Image.Image) -> Image.Image:
    a = im.getchannel("A")
    lo, hi = a.getextrema()
    if lo < 245:
        bb = a.point(lambda v: 255 if v > 10 else 0).getbbox()
        if bb:
            im = im.crop(bb)
        return im
    arr = np.asarray(im.convert("RGB"))
    mask = (arr < 236).any(axis=2)
    ys, xs = np.where(mask)
    if len(xs):
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        if (box[2] - box[0]) * (box[3] - box[1]) < 0.985 * im.width * im.height:
            im = im.crop(box)
    return im


@lru_cache(maxsize=None)
def asset(key: str) -> Image.Image:
    """flags:<file> | brands:<rel> | abs:<path>  -> tight-cropped RGBA image."""
    if key.startswith("flags:"):
        p = ASSETS_RAW / "flags_symbols" / key[6:]
    elif key.startswith("brands:"):
        p = ASSETS_RAW / "brands" / key[7:]
    elif key.startswith("abs:"):
        p = pathlib.Path(key[4:])
    else:
        raise KeyError(key)
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.suffix.lower() == ".svg":
        b = resvg_py.svg_to_bytes(svg_path=str(p), width=1600)
        im = Image.open(io.BytesIO(b)).convert("RGBA")
    else:
        im = Image.open(p).convert("RGBA")
    return _tight(im)


# ------------------------------------------------------------------ text helpers
def fit_text(canvas: Image.Image, text: str, box, font_path: str, fill, stroke_fill=None,
             stroke_frac: float = 0.0, tracking: float = 0.0, pad: float = 0.06, max_size: int | None = None):
    """Draw single-line text centred in box=(x0,y0,x1,y1), auto-fit with optional stroke/tracking."""
    x0, y0, x1, y1 = [float(v) for v in box]
    bw = (x1 - x0) * (1 - 2 * pad)
    bh = (y1 - y0) * (1 - 2 * pad)
    if bw < 4 or bh < 4 or not text:
        return None
    draw = ImageDraw.Draw(canvas)
    lo, hi = 5, int(min(bh * 1.9, (x1 - x0) * 2.0)) + 14
    if max_size:
        hi = min(hi, int(max_size))
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(font_path, mid)
        sw = int(round(mid * stroke_frac)) if stroke_frac else 0
        if tracking:
            widths = [draw.textlength(ch, font=f) for ch in text]
            tw = sum(widths) + tracking * mid * (len(text) - 1) + 2 * sw
            asc, desc = f.getmetrics()
            th = (asc + desc) * 0.92 + 2 * sw
        else:
            l, t, r, b = draw.textbbox((0, 0), text, font=f, stroke_width=sw)
            tw, th = r - l, b - t
        if tw <= bw and th <= bh:
            best = (mid, f, sw, tw, th)
            lo = mid + 1
        else:
            hi = mid - 1
    if best is None:
        return None
    size, f, sw, tw, th = best
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    if tracking:
        widths = [draw.textlength(ch, font=f) for ch in text]
        total = sum(widths) + tracking * size * (len(text) - 1)
        asc, desc = f.getmetrics()
        x = cx - total / 2
        y = cy - (asc + desc) * 0.46
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke_fill)
            x += w + tracking * size
    else:
        l, t, r, b = draw.textbbox((0, 0), text, font=f, stroke_width=sw)
        draw.text((cx - (r - l) / 2 - l, cy - (b - t) / 2 - t), text, font=f, fill=fill,
                  stroke_width=sw, stroke_fill=stroke_fill)
    return (size, tw, th)


def fit_text_vertical(canvas: Image.Image, text: str, box, font_path: str, fill, stroke_fill=None,
                      stroke_frac: float = 0.0, tracking: float = 0.0, pad: float = 0.04, down: bool = False):
    """Vertical text inside box. down=False reads bottom-to-top, down=True top-to-bottom."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    bw, bh = x1 - x0, y1 - y0
    if bw < 6 or bh < 6 or not text:
        return None
    tmp = Image.new("RGBA", (bh, bw), (0, 0, 0, 0))
    r = fit_text(tmp, text, (0, 0, bh, bw), font_path, fill, stroke_fill, stroke_frac, tracking, pad=pad)
    if r is None:
        return None
    rot = tmp.rotate(-90 if down else 90, expand=True)
    px = x0 + (bw - rot.width) // 2
    py = y0 + (bh - rot.height) // 2
    comp(canvas, rot, px, py)
    return r


def comp(canvas: Image.Image, im: Image.Image, px: int, py: int):
    """Safe alpha composite (crops if partially outside)."""
    W, H = canvas.size
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(W, px + im.width), min(H, py + im.height)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (px, py, px + im.width, py + im.height):
        im = im.crop((x0 - px, y0 - py, x1 - px, y1 - py))
    canvas.alpha_composite(im, (x0, y0))


def paste_fit(canvas: Image.Image, logo: Image.Image, box, pad: float = 0.06, quiet: bool = False):
    x0, y0, x1, y1 = [float(v) for v in box]
    bw = (x1 - x0) * (1 - 2 * pad)
    bh = (y1 - y0) * (1 - 2 * pad)
    if bw < 4 or bh < 4:
        return None
    s = min(bw / logo.width, bh / logo.height)
    nw = max(1, int(round(logo.width * s)))
    nh = max(1, int(round(logo.height * s)))
    im = logo.resize((nw, nh), Image.LANCZOS)
    px = int(round(x0 + (x1 - x0 - nw) / 2))
    py = int(round(y0 + (y1 - y0 - nh) / 2))
    comp(canvas, im, px, py)
    return (px, py, px + nw, py + nh)


# ------------------------------------------------------------------ shapes
def draw_checkers(canvas: Image.Image, box, cols: int, rows: int, c1, c2):
    d = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = [float(v) for v in box]
    W, H = x1 - x0, y1 - y0
    f1, f2 = rgba(c1), rgba(c2)
    for r in range(rows):
        for c in range(cols):
            col = f1 if (r + c) % 2 == 0 else f2
            xa = int(round(x0 + W * c / cols))
            xb = int(round(x0 + W * (c + 1) / cols))
            ya = int(round(y0 + H * r / rows))
            yb = int(round(y0 + H * (r + 1) / rows))
            d.rectangle([xa, ya, xb - 1, yb - 1], fill=col)


def clamp_box(box, W, H, inset=0):
    x0, y0, x1, y1 = box
    x0 = max(inset, min(W - inset - 2, int(round(x0))))
    y0 = max(inset, min(H - inset - 2, int(round(y0))))
    x1 = max(x0 + 2, min(W - inset, int(round(x1))))
    y1 = max(y0 + 2, min(H - inset, int(round(y1))))
    return (x0, y0, x1, y1)


def tile_logo(canvas: Image.Image, logo: Image.Image, box, tint=None, scale: float = 1.0, gap: float = 0.0):
    """Tile logo horizontally inside box (scaled to box height*scale), alpha composited."""
    x0, y0, x1, y1 = clamp_box(box, *canvas.size)
    bw, bh = x1 - x0, y1 - y0
    lg = logo
    if tint is not None:
        a = logo.getchannel("A")
        lg = Image.new("RGBA", logo.size, rgba(tint, 0))
        lg.putalpha(a)
    th = max(4, int(bh * scale))
    tw = max(1, int(lg.width * th / lg.height))
    if tw > bw * 2:  # single giant glyph, scale to width instead
        tw = max(1, int(bw * scale))
        th = max(1, int(lg.height * tw / lg.width))
    unit = lg.resize((tw, th), Image.LANCZOS)
    layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    x = 0
    while x < bw:
        comp(layer, unit, x, (bh - th) // 2)
        x += tw + int(gap * tw)
    canvas.alpha_composite(layer, (x0, y0))


# ------------------------------------------------------------------ roundel badge
@lru_cache(maxsize=None)
def roundel(top: str, bottom: str, c1, c2, c3, checkers: bool = True, size: int = 512) -> Image.Image:
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=rgba(c1))
    m = S * 0.045
    d.ellipse([m, m, S - 1 - m, S - 1 - m], fill=rgba(c2))
    m2 = S * 0.085
    d.ellipse([m2, m2, S - 1 - m2, S - 1 - m2], fill=rgba(WHITE))
    fit_text(im, top, (S * 0.14, S * 0.105, S * 0.86, S * 0.31), F_IMPACT, rgba(c2), tracking=0.06, pad=0.0)
    cx0, cy0, cx1, cy1 = S * 0.31, S * 0.33, S * 0.69, S * 0.68
    if checkers:
        draw_checkers(im, (cx0, cy0, cx1, cy1), 3, 3, c1, WHITE)
        d.rectangle([cx0, cy0, cx1, cy1], outline=rgba(c2), width=max(2, S // 110))
    fit_text(im, bottom, (S * 0.10, S * 0.70, S * 0.90, S * 0.885), F_BLACK, rgba(c3), tracking=0.05, pad=0.0)
    return im


# ------------------------------------------------------------------ sponsors
SPONSORS_LIGHT = [
    "brands:osiguranje/croatia_osiguranje.jpg", "brands:hrana_pice/jamnica.png", "brands:gorivo/ina.png",
    "brands:hrana_pice/ozujsko.svg", "brands:trgovine/konzum_2.png", "brands:hrana_pice/cedevita.png",
    "brands:hrana_pice/karlovacko.png", "brands:hrana_pice/podravka.svg", "brands:hrana_pice/vegeta_2.png",
    "brands:hrana_pice/vindija.png", "brands:hrana_pice/franck.png", "brands:hrana_pice/dukat.png",
    "brands:hrana_pice/kras_2.png", "brands:trgovine/studenac.svg", "brands:trgovine/tisak.png",
    "brands:telekom_energija_posta/croatia_airlines.png", "brands:telekom_energija_posta/hrvatski_telekom.png",
    "brands:telekom_energija_posta/jadrolinija.svg", "brands:telekom_energija_posta/hz_putnicki_prijevoz.svg",
    "brands:telekom_energija_posta/zet_zagreb.png", "brands:trgovine/plodine.png", "brands:hrana_pice/ledo.png",
    "brands:gorivo/petrol_hrvatska.svg", "brands:hrana_pice/cockta.svg", "brands:telekom_energija_posta/hrvatska_posta.svg",
    "brands:hrana_pice/zvijezda.png", "brands:trgovine/dm.png", "brands:telekom_energija_posta/a1_hrvatska.png",
    "brands:ostalo/htz.png", "brands:ostalo/hrt.png",
]
SPONSORS_DARK = [
    "brands:hrana_pice/ozujsko.svg", "brands:gorivo/ina.svg", "brands:gorivo/petrol_hrvatska.svg",
    "brands:hrana_pice/cockta.svg", "brands:trgovine/studenac.svg", "brands:hrana_pice/cedevita.png",
    "brands:hrana_pice/karlovacko.png", "brands:hrana_pice/jamnica.png", "brands:telekom_energija_posta/zet_zagreb.png",
    "brands:hrana_pice/badel_1862.svg", "brands:auto/rimac_automobili.svg", "brands:ostalo/infobip.svg",
    "brands:telekom_energija_posta/jadrolinija.svg", "brands:trgovine/tisak.png", "brands:hrana_pice/kras_2.png",
    "brands:telekom_energija_posta/hz_putnicki_prijevoz.svg", "brands:telekom_energija_posta/hrvatska_posta.svg",
    "brands:trgovine/plodine.png", "brands:hrana_pice/zvijezda.png", "brands:gorivo/petrol_hrvatska_2.svg",
]
# sponsors that are fully opaque white-background JPEGs: only usable on white/light canvases
WHITE_BG_ONLY = {"brands:osiguranje/croatia_osiguranje.jpg"}

# ------------------------------------------------------------------ themes
def _theme(name: str) -> dict:
    if name == "CROATIA":
        return dict(
            key="CROATIA", label="Hrvatska reprezentacija (HNS)", patch="checkers", p1=RED, p2=WHITE,
            num_fill=NAVY, num_stroke=WHITE, ink_light=NAVY, ink_dark=WHITE, acc_light=RED, acc_dark=GOLD,
            crests=["flags:hns_grb.png", "brands:odjeca_sport/hns_3.png", "flags:grb_hrvatske.svg", "flags:sahovnica.png"],
            emblem="flags:hns_grb.png",
            wordmarks=["CROATIA", "HRVATSKA", "HNS", "CROATIA"],
            names=["MODRIĆ", "PERIŠIĆ", "KOVAČIĆ", "GVARDIOL", "LIVAKOVIĆ", "KRAMARIĆ", "BROZOVIĆ", "PAŠALIĆ",
                   "MAJER", "SUČIĆ", "VUŠKOVIĆ", "BUDIMIR", "VIDA", "LOVREN", "BARIŠIĆ", "ĆALETA-CAR"],
            numbers=["10", "7", "8", "9", "11", "4", "20", "14", "6", "17", "19", "13", "2", "3", "5", "22"],
            fill="checkers",
        )
    if name == "CROATA":
        return dict(
            key="CROATA", label="Croata / hrvatski brand print", patch="checkers", p1=(200, 16, 46), p2=WHITE,
            num_fill=(200, 16, 46), num_stroke=WHITE, ink_light=NAVY, ink_dark=WHITE,
            acc_light=(200, 16, 46), acc_dark=GOLD,
            crests=["flags:hns_grb.png", "flags:grb_hrvatske.svg"], emblem="flags:grb_hrvatske.svg",
            wordmarks=["CROATA", "ZAGREB", "ARENA", "HRVATSKA"],
            names=["MODRIĆ", "KOVAČIĆ", "PERIŠIĆ", "LUKA", "IVAN", "MARKO"],
            numbers=["10", "7", "9", "11", "4", "8"],
            fill="solid",
        )
    if name == "JADRO":
        return dict(
            key="JADRO", label="Jadrolinija / ACI marina", patch="solid", p1=(0, 85, 165), p2=WHITE,
            num_fill=WHITE, num_stroke=(0, 85, 165), ink_light=(0, 85, 165), ink_dark=WHITE,
            acc_light=(0, 159, 227), acc_dark=GOLD,
            crests=[roundel("ACI", "MARINA", (0, 85, 165), (0, 85, 165), (0, 85, 165), True)],
            emblem=roundel("ACI", "MARINA", (0, 85, 165), (0, 85, 165), (0, 85, 165), True),
            wordmarks=["JADROLINJA", "ACI MARINA", "ACI", "RIJEKA"],
            names=["KAPETAN", "MORNAR", "KRMA", "PRAAMAC", "JEDRO", "VESLO"],
            numbers=["1", "2", "3", "4", "5", "6"],
            fill="solid",
        )
    if name == "VATRENI":
        t = _theme("CROATIA")
        t.update(key="VATRENI", label="Navijačka majica VATRENI", ink_light=RED,
                 wordmarks=["VATRENI", "HRVATSKA", "VATRENI", "CROATIA"], acc_light=NAVY)
        return t
    if name == "DINAMO":
        return dict(
            key="DINAMO", label="GNK Dinamo Zagreb", patch="solid", p1=(11, 60, 140), p2=WHITE,
            num_fill=WHITE, num_stroke=(11, 60, 140), ink_light=(11, 60, 140), ink_dark=WHITE,
            acc_light=(215, 25, 32), acc_dark=GOLD,
            crests=["brands:odjeca_sport/gnk_dinamo_2.svg", "brands:odjeca_sport/gnk_dinamo_3.png"],
            emblem="brands:odjeca_sport/gnk_dinamo_2.svg",
            wordmarks=["DINAMO", "ZAGREB", "GNK DINAMO", "DINAMO ZAGREB"],
            names=["PETKOVIĆ", "IVANUŠEC", "MIŠIĆ", "ŠPIKIĆ", "BATURINA", "NEVISTIĆ", "BOČKAJ", "PERIĆ",
                   "ŽIVKOVIĆ", "RISTOVSKI", "PAVKOVIĆ", "SUČIĆ"],
            numbers=["9", "10", "7", "99", "11", "5", "21", "20", "17", "6", "30", "4"],
            fill="solid",
        )
    if name == "HAJDUK":
        return dict(
            key="HAJDUK", label="HNK Hajduk Split", patch="solid", p1=(29, 79, 161), p2=WHITE,
            num_fill=WHITE, num_stroke=(29, 79, 161), ink_light=(29, 79, 161), ink_dark=WHITE,
            acc_light=(215, 25, 32), acc_dark=(255, 211, 77),
            crests=["brands:odjeca_sport/hnk_hajduk.svg"],
            emblem="brands:odjeca_sport/hnk_hajduk.svg",
            wordmarks=["HAJDUK", "SPLIT", "HNK HAJDUK", "HAJDUK SPLIT"],
            names=["LIVAJA", "KROVINOVIĆ", "UREMOVIĆ", "MELNJAK", "BENRAHOU", "SAHITI", "PRPIĆ", "ŠIMIĆ",
                   "ČUBELIĆ", "BIUK", "SKOKO", "DIAWARA"],
            numbers=["1", "9", "10", "11", "77", "23", "24", "8", "7", "17", "4", "5"],
            fill="solid",
        )
    if name == "RIJEKA":
        return dict(
            key="RIJEKA", label="HNK Rijeka", patch="solid", p1=(15, 91, 166), p2=WHITE,
            num_fill=WHITE, num_stroke=(15, 91, 166), ink_light=(15, 91, 166), ink_dark=WHITE,
            acc_light=(0, 159, 227), acc_dark=GOLD,
            crests=["brands:odjeca_sport/hnk_rijeka.svg", "brands:odjeca_sport/hnk_rijeka_2.svg"],
            emblem="brands:odjeca_sport/hnk_rijeka.svg",
            wordmarks=["RIJEKA", "HNK RIJEKA", "RIJEKA"],
            names=["KOVAČIĆ", "JURIĆ", "TOMIĆ", "MATIĆ", "NOVAK", "HORVAT", "BABIĆ", "MARIĆ", "KNEŽEVIĆ",
                   "GRGIĆ", "PAVIĆ", "BOŠNJAK"],
            numbers=["8", "10", "9", "11", "7", "4", "31", "5", "6", "17", "21", "27"],
            fill="solid",
        )
    if name == "OSIJEK":
        return dict(
            key="OSIJEK", label="NK Osijek", patch="solid", p1=(15, 76, 156), p2=WHITE,
            num_fill=WHITE, num_stroke=(15, 76, 156), ink_light=(15, 76, 156), ink_dark=WHITE,
            acc_light=(0, 159, 227), acc_dark=GOLD,
            crests=["brands:odjeca_sport/nk_osijek_2.svg", "brands:odjeca_sport/nk_osijek_2.png"],
            emblem="brands:odjeca_sport/nk_osijek_2.svg",
            wordmarks=["OSIJEK", "NK OSIJEK", "OSIJEK"],
            names=["MIEREZ", "RAMÍREZ", "BARIŠIĆ", "GRGIĆ", "TOMIĆ", "MATIĆ", "JUKIĆ", "ŠIMIĆ", "LUKIĆ",
                   "KOVAČ", "NOVAK", "MARIĆ"],
            numbers=["9", "10", "11", "5", "6", "7", "8", "20", "21", "22", "17", "4"],
            fill="solid",
        )
    if name == "CIBONA":
        return dict(
            key="CIBONA", label="KK Cibona Zagreb", patch="solid", p1=(29, 47, 122), p2=WHITE,
            num_fill=WHITE, num_stroke=(29, 47, 122), ink_light=(29, 47, 122), ink_dark=WHITE,
            acc_light=RED, acc_dark=GOLD,
            crests=[roundel("CIBONA", "ZAGREB", (29, 47, 122), (29, 47, 122), (29, 47, 122), True)],
            emblem=roundel("CIBONA", "ZAGREB", (29, 47, 122), (29, 47, 122), (29, 47, 122), True),
            wordmarks=["CIBONA", "ZAGREB", "CIBONA ZAGREB", "KOŠARKA"],
            names=["PETROVIĆ", "KUKOČ", "MULAOMEROVIĆ", "PLANINIĆ", "ŠARIĆ", "TOMIĆ", "MARIĆ", "NOVAK"],
            numbers=["4", "5", "7", "9", "10", "11", "14", "23", "30", "44", "20", "8"],
            fill="solid",
        )
    if name == "KK_SPLIT":
        return dict(
            key="KK_SPLIT", label="KK Split (žuti)", patch="solid", p1=(242, 194, 0), p2=(15, 45, 107),
            num_fill=(15, 45, 107), num_stroke=(242, 194, 0), ink_light=(15, 45, 107), ink_dark=(255, 212, 0),
            acc_light=(242, 194, 0), acc_dark=WHITE,
            crests=[roundel("SPLIT", "KOŠARKA", (242, 194, 0), (15, 45, 107), (15, 45, 107), True)],
            emblem=roundel("SPLIT", "KOŠARKA", (242, 194, 0), (15, 45, 107), (15, 45, 107), True),
            wordmarks=["SPLIT", "KK SPLIT", "SPLIT"],
            names=["PETROVIĆ", "KUKOČ", "SKANSI", "TOMIĆ", "MARIĆ", "NOVAK", "JURIĆ", "PERIĆ"],
            numbers=["4", "5", "7", "9", "10", "11", "14", "15", "8", "6", "12", "23"],
            fill="solid",
        )
    raise KeyError(name)


@lru_cache(maxsize=None)
def theme(name: str) -> dict:
    return _theme(name)


ALL_THEMES = ["CROATIA", "VATRENI", "DINAMO", "HAJDUK", "RIJEKA", "OSIJEK", "CIBONA", "KK_SPLIT"]


# ------------------------------------------------------------------ element painters
def _inks(t: dict, dark: bool):
    if dark:
        return dict(ink=t["ink_dark"], acc=t["acc_dark"], stroke=shade(t["ink_dark"], 0.0))
    return dict(ink=t["ink_light"], acc=t["acc_light"], stroke=None)


def paint_number(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, text: str | None = None):
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 8 or bh < 8:
        return
    num = text or rng.choice(t["numbers"])
    d = ImageDraw.Draw(canvas)
    if t["patch"] == "checkers":
        cols = 3 if bw / bh < 0.85 else 4
        rows = max(2, int(round(cols * bh / bw)))
        draw_checkers(canvas, (x0, y0, x1, y1), cols, rows, t["p1"], t["p2"])
        d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=rgba(t["num_fill"]), width=max(2, int(min(bw, bh) * 0.022)))
        fit_text(canvas, num, (x0, y0, x1, y1), F_IMPACT, rgba(t["num_fill"]), stroke_fill=rgba(t["num_stroke"]),
                 stroke_frac=0.055, pad=0.10)
    else:
        rad = max(3, int(min(bw, bh) * 0.09))
        d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=rad, fill=rgba(t["p1"]))
        if lum(t["p2"]) > 150:
            ins = max(2, int(min(bw, bh) * 0.035))
            d.rounded_rectangle([x0 + ins, y0 + ins, x1 - 1 - ins, y1 - 1 - ins], radius=max(2, rad - ins),
                                outline=rgba(t["p2"], 170), width=max(2, int(min(bw, bh) * 0.018)))
        fit_text(canvas, num, (x0, y0, x1, y1), F_IMPACT, rgba(t["num_fill"]), stroke_fill=rgba(t["num_stroke"]),
                 stroke_frac=0.03, pad=0.10)


def paint_crest(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, which: int | None = None, pad: float = 0.04):
    crests = t["crests"]
    logo = crests[which % len(crests)] if which is not None else rng.choice(crests)
    if isinstance(logo, str):
        logo = asset(logo)
    paste_fit(canvas, logo, box, pad=pad)


def paint_wordmark(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, text: str | None = None,
                   font: str | None = None, tracking: float | None = None, accent_bar: bool = False):
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 8 or bh < 8:
        return
    ik = _inks(t, dark)
    word = text or rng.choice(t["wordmarks"])
    font = font or F_IMPACT
    aspect = bw / bh
    if aspect < 0.62 and text is None:
        stroke_fill = rgba(shade(t["p1"], 0.55)) if dark and t["patch"] == "checkers" else (rgba(ik["ink"]) if not dark else rgba(BLACK))
        fit_text_vertical(canvas, word, (x0, y0, x1, y1), F_IMPACT, rgba(ik["ink"]),
                          stroke_fill=stroke_fill if (dark or t["patch"] == "solid") else None,
                          stroke_frac=0.035, tracking=0.05)
        return
    tr = tracking if tracking is not None else (0.06 if len(word) <= 9 else 0.03)
    if dark:
        sw_fill = rgba(BLACK) if t["patch"] == "checkers" and font == F_IMPACT else None
        res = fit_text(canvas, word, (x0, y0, x1, y1), font, rgba(ik["ink"]), stroke_fill=sw_fill,
                       stroke_frac=0.03 if sw_fill else 0.0, tracking=tr, pad=0.05)
    else:
        res = fit_text(canvas, word, (x0, y0, x1, y1), font, rgba(ik["ink"]), tracking=tr, pad=0.05)
    if res and accent_bar:
        size, tw, th = res
        cx = (x0 + x1) / 2
        by = (y0 + y1) / 2 + th / 2 + size * 0.10
        bar_h = max(2, int(size * 0.10))
        half = min(tw * 0.42, bw * 0.45)
        ImageDraw.Draw(canvas).rectangle([cx - half, by, cx + half, by + bar_h], fill=rgba(ik["acc"]))


def paint_sponsor(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, key: str | None = None, pad: float = 0.07):
    if key is None:
        lst = SPONSORS_DARK if dark else SPONSORS_LIGHT
        key = rng.choice(lst)
    logo = asset(key)
    if dark:
        # opaque white-background logos would show as white boxes on dark cloth: skip them
        if key in WHITE_BG_ONLY:
            return
    paste_fit(canvas, logo, box, pad=pad)


def paint_band(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, style: str | None = None):
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 8 or bh < 6:
        return
    aspect = bw / bh
    style = style or rng.choice(["checkers", "checkers", "pleter", "sponsor"])
    if style == "checkers":
        rows = 2 if bh >= 10 else 1
        cols = max(2, min(24, int(round(aspect * rows))))
        c1, c2 = (t["p1"], t["p2"])
        draw_checkers(canvas, (x0, y0, x1, y1), cols, rows, c1, c2)
    elif style == "pleter":
        ik = _inks(t, dark)
        pleter = asset("flags:hrvatski_pleter_11.png")
        tile_logo(canvas, pleter, (x0, y0, x1, y1), tint=ik["ink"] if not dark else WHITE, scale=0.86, gap=0.25)
    else:
        paint_sponsor(canvas, (x0, y0, x1, y1), t, rng, dark)


def paint_stripe(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool):
    x0, y0, x1, y1 = clamp_box(box, *canvas.size, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 4 or bh < 8:
        return
    aspect = bw / bh
    cols = 2 if bw >= 8 else 1
    if cols == 1:
        draw_checkers(canvas, (x0, y0, x1, y1), 1, max(2, min(40, int(round(bh / max(1, bw))))), t["p1"], t["p2"])
    else:
        draw_checkers(canvas, (x0, y0, x1, y1), cols, max(3, min(40, int(round(bh / (bw / 2))))), t["p1"], t["p2"])


def paint_badge(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool):
    r = rng.random()
    if r < 0.38:
        paint_sponsor(canvas, box, t, rng, dark, pad=0.05)
    elif r < 0.66:
        paint_crest(canvas, box, t, rng, dark, pad=0.05)
    elif r < 0.85:
        # small checkered shield / pleter mark
        x0, y0, x1, y1 = clamp_box(box, *canvas.size, inset=1)
        bw, bh = x1 - x0, y1 - y0
        cols = max(2, int(round(math.sqrt(max(1.0, bw / bh) * 2.2))))
        rows = max(2, int(round(cols * bh / max(1, bw))))
        draw_checkers(canvas, (x0, y0, x1, y1), cols, rows, t["p1"], t["p2"])
        ImageDraw.Draw(canvas).rectangle([x0, y0, x1 - 1, y1 - 1], outline=rgba(WHITE if dark else t["ink_light"]),
                                         width=max(1, min(bw, bh) // 30))
    else:
        paint_wordmark(canvas, box, t, rng, dark, text=rng.choice(t["wordmarks"]), tracking=0.10)


def paint_emblem(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, word: str | None = None,
                 which: int | None = None):
    """Composite: wordmark + big crest for single-logo decals."""
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    aspect = bw / bh
    word = word or rng.choice(t["wordmarks"])
    if aspect > 1.55:
        # crest on the left, stacked wordmark on the right
        paint_crest(canvas, (x0, y0, x0 + bw * 0.42, y1), t, rng, dark, which=which, pad=0.02)
        paint_wordmark(canvas, (x0 + bw * 0.44, y0, x1, y1), t, rng, dark, text=word, accent_bar=True)
        return
    paint_wordmark(canvas, (x0 + bw * 0.04, y0, x1 - bw * 0.04, y0 + bh * 0.22), t, rng, dark, text=word)
    paint_crest(canvas, (x0 + bw * 0.06, y0 + bh * 0.23, x1 - bw * 0.06, y1), t, rng, dark, which=which, pad=0.0)


def paint_generic(canvas: Image.Image, boxes: list, t: dict, rng: random.Random, dark: bool,
                  transparent: bool = False, prefer_numbers: int = 0):
    """Fill a print sheet: one Croatian element per ink region of the RFO original."""
    W, H = canvas.size
    if not boxes:
        # blank / very faint original: one centred composition
        paint_emblem(canvas, (W * 0.16, H * 0.14, W * 0.84, H * 0.86), t, rng, dark)
        return
    boxes = sorted(boxes, key=lambda b: -(b[2] - b[0]) * (b[3] - b[1]))
    num_left = prefer_numbers
    for i, (nx0, ny0, nx1, ny1) in enumerate(boxes):
        box = (nx0 * W, ny0 * H, nx1 * W, ny1 * H)
        bw, bh = box[2] - box[0], box[3] - box[1]
        if bw < 6 or bh < 6:
            continue
        aspect = bw / bh
        frac = (bw * bh) / (W * H)
        if aspect < 0.22:
            paint_stripe(canvas, box, t, rng, dark)
        elif aspect > 2.6 and bh < 0.34 * H:
            paint_band(canvas, box, t, rng, dark)
        elif aspect > 1.75:
            r = rng.random()
            if r < 0.52:
                paint_wordmark(canvas, box, t, rng, dark)
            elif r < 0.72:
                paint_sponsor(canvas, box, t, rng, dark)
            elif r < 0.86:
                paint_wordmark(canvas, box, t, rng, dark, text=rng.choice(t["names"]), tracking=0.08)
            else:
                paint_band(canvas, box, t, rng, dark, style="pleter")
        elif aspect < 0.60:
            r = rng.random()
            if r < 0.42:
                paint_wordmark(canvas, box, t, rng, dark)
            elif r < 0.72:
                paint_crest(canvas, box, t, rng, dark)
            elif r < 0.86:
                paint_band(canvas, box, t, rng, dark, style="checkers" if aspect < 0.22 else rng.choice(["checkers", "pleter"]))
            else:
                paint_sponsor(canvas, box, t, rng, dark)
        else:
            if frac >= 0.30:
                if dark and not transparent and i == 0:
                    paint_emblem(canvas, box, t, rng, dark)
                elif num_left > 0 or (rng.random() < 0.42 and not transparent):
                    paint_number(canvas, box, t, rng, dark)
                    num_left -= 1
                else:
                    paint_crest(canvas, box, t, rng, dark, pad=0.06)
            elif frac >= 0.09:
                r = rng.random()
                if r < 0.45 and not transparent:
                    paint_number(canvas, box, t, rng, dark)
                elif r < 0.72:
                    paint_crest(canvas, box, t, rng, dark, pad=0.06)
                elif r < 0.86:
                    paint_wordmark(canvas, box, t, rng, dark)
                else:
                    paint_band(canvas, box, t, rng, dark, style="checkers")
            else:
                paint_badge(canvas, box, t, rng, dark)


F_BOOK_BI = str(FONTS / "BOOKOSBI.TTF")

# Croatian clothing / lifestyle brands drawn as wordmarks (no official logo file available)
BRAND_DEFS = {
    "CROATA": dict(word="CROATA", sub="ZAGREB", font=F_BOOK, style="bar", tracking=0.16),
    "CROATA_BOX": dict(word="CROATA", sub=None, font=F_BOOK_BI, style="box", tracking=0.04),
    "CROATA_SCRIPT": dict(word="Croata", sub=None, font=F_SCRIPT, style="bar", tracking=0.0),
    "ARENA": dict(word="ARENA", sub="CENTAR", font=F_BLACK, style="bar", tracking=0.12),
    "STARTAS": dict(word="STARTAS", sub="VINKOVCI", font=F_IMPACT, style="checkers", tracking=0.06),
    "BOROVO": dict(word="BOROVO", sub="VUKOVAR 1931", font=F_BLACK, style="bar", tracking=0.06),
    "RIMAC": dict(word="RIMAC", sub="AUTOMOBILI", font=F_BLACK, style="bar", tracking=0.12),
    "RIMAC_NEVERA": dict(word="NEVERA", sub="RIMAC AUTOMOBILI", font=F_BLACK, style="bar", tracking=0.14),
    "VATRA": dict(word="VATRA", sub="ZAGREB", font=F_BLACK, style="bar", tracking=0.12),
    "KONZUM": dict(word="KONZUM", sub=None, font=F_BLACK, style="box", tracking=0.06),
}
CITY_NAMES = ["ZAGREB", "SPLIT", "RIJEKA", "OSIJEK", "DUBROVNIK", "VUKOVAR", "ZADAR", "PULA", "ŠIBENIK", "VARAŽDIN",
              "KARLOVAC", "SLAVONSKI BROD", "HVAR", "ROVINJ", "SAMOBOR", "SENJ"]


def paint_brand(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, brand: str):
    """Wordmark-style Croatian brand print inside box (fitted as one block: word + sub/bar/checkers)."""
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 10 or bh < 10:
        return
    b = BRAND_DEFS[brand]
    word, sub, font, style, tr = b["word"], b["sub"], b["font"], b["style"], b["tracking"]
    ik = _inks(t, dark)
    fill = rgba(ik["ink"])
    if style == "box":
        box_col = rgba(RED) if brand != "KONZUM" else rgba(RED)
        rad = max(2, int(min(bw, bh) * 0.06))
        ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=rad, fill=box_col)
        fit_text(canvas, word, (x0, y0, x1, y1), font, rgba(WHITE), tracking=tr, pad=0.10)
        return
    sub_h = 0.24 if sub or style in ("bar", "checkers") else 0.0
    if sub or style in ("bar", "checkers"):
        res = fit_text(canvas, word, (x0, y0, x1, y0 + bh * (1 - sub_h)), font, fill, tracking=tr, pad=0.03)
        wy1 = y0 + bh * (1 - sub_h)
        if style == "checkers":
            rows = 2 if bh * sub_h >= 10 else 1
            cols = max(2, min(24, int(round(bw / (bh * sub_h / rows)))))
            draw_checkers(canvas, (x0 + bw * 0.06, wy1 + bh * 0.03, x1 - bw * 0.06, y1 - bh * 0.02), cols, rows, t["p1"], t["p2"])
        elif style == "bar":
            if sub:
                fit_text(canvas, sub, (x0 + bw * 0.08, wy1 + bh * 0.03, x1 - bw * 0.08, y1 - bh * 0.02), F_BOLD,
                         rgba(ik["acc"] if dark else t["acc_light"]), tracking=0.30, pad=0.0)
            else:
                cx = (x0 + x1) / 2
                by = wy1 + bh * 0.08
                ImageDraw.Draw(canvas).rectangle([cx - bw * 0.26, by, cx + bw * 0.26, by + max(2, bh * 0.045)], fill=rgba(RED))
    else:
        fit_text(canvas, word, (x0, y0, x1, y1), font, fill, tracking=tr, pad=0.03)


def paint_city(canvas: Image.Image, box, t: dict, rng: random.Random, dark: bool, city: str | None = None,
               font: str | None = None):
    """City wordmark tee: big city name + checkered band beneath."""
    W, H = canvas.size
    x0, y0, x1, y1 = clamp_box(box, W, H, inset=1)
    bw, bh = x1 - x0, y1 - y0
    if bw < 20 or bh < 20:
        return
    city = city or rng.choice(CITY_NAMES)
    ik = _inks(t, dark)
    fit_text(canvas, city, (x0, y0, x1, y0 + bh * 0.72), font or F_IMPACT, rgba(ik["ink"]), tracking=0.05, pad=0.03)
    band_y0 = y0 + bh * 0.78
    rows = 2 if bh * 0.22 >= 10 else 1
    cols = max(3, min(28, int(round(bw / max(4.0, bh * 0.20 / rows)))))
    draw_checkers(canvas, (x0 + bw * 0.03, band_y0, x1 - bw * 0.03, y1), cols, rows, t["p1"], t["p2"])


def fill_fullbleed(canvas: Image.Image, t: dict, style: str | None = None):
    """Fill the whole canvas with the team's base design. Returns True if background is dark."""
    W, H = canvas.size
    style = style or t["fill"]
    if style == "checkers":
        cols = 8 if W >= H else max(4, round(8 * W / H))
        rows = 8 if H >= W else max(4, round(8 * H / W))
        draw_checkers(canvas, (0, 0, W, H), cols, rows, t["p1"], t["p2"])
        return False
    if style == "dark":
        ImageDraw.Draw(canvas).rectangle([0, 0, W, H], fill=rgba(BLACK))
        return True
    # solid team colour with a subtle vertical gradient
    base = t["p1"] if t["patch"] == "solid" else t["ink_dark"]
    if style == "solid_dark":
        base = shade(base, 0.75)
    top, bot = shade(base, 1.08), shade(base, 0.86)
    grad = Image.new("RGBA", (1, H))
    px = grad.load()
    for y in range(H):
        f = y / max(1, H - 1)
        px[0, y] = tuple(int(round(top[k] + (bot[k] - top[k]) * f)) for k in range(3)) + (255,)
    canvas.paste(grad.resize((W, H), Image.BILINEAR), (0, 0))
    return lum(base) < 110


def seed_for(name: str) -> int:
    return sum((i + 1) * ord(ch) for i, ch in enumerate(name)) * 7919 % 1_000_003
