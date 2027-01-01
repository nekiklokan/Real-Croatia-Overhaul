#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for all 26 RFO 'real-miami/police' slots."""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
import common as C  # noqa: E402

MANIFEST = []
POLICE_BG = (18, 40, 92)
GOLD = (244, 202, 64)
NAVY = (16, 34, 78)


def _polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def _arc_band(d, cx, cy, r_out, r_in, a0, a1, fill, n=8):
    pts = [_polar(cx, cy, r_out, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts += [_polar(cx, cy, r_in, a1 + (a0 - a1) * i / n) for i in range(n + 1)]
    d.polygon(pts, fill=fill)


def round_seal(size: int, top: str, bottom: str, logo: Image.Image | None = None, *,
               bg=POLICE_BG, ring=GOLD, text_color=(255, 255, 255), inner_bg=None,
               checker: bool = True, logo_frac: float = 0.56, opaque_bg=None,
               top_size: float = 0.062, bottom_size: float = 0.058,
               outer_ring_w: float = 0.024, checker_w: float = 0.046) -> Image.Image:
    S = 2
    D = size * S
    im = Image.new("RGBA", (D, D), opaque_bg + (255,) if opaque_bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = D / 2
    R = D * 0.486
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=ring + (255,))
    rw = D * outer_ring_w
    R2 = R - rw
    d.ellipse((cx - R2, cy - R2, cx + R2, cy + R2), fill=bg + (255,))
    r_inner = R2 - rw * 0.8
    if checker:
        # layout: gold ring | text band (bg colour) | red-white checker ring | inner disc
        text_band_h = D * 0.082
        band_out = R2 - text_band_h
        band_in = band_out - D * checker_w
        n = 28
        for i in range(n):
            col = (226, 28, 40, 255) if i % 2 == 0 else (246, 246, 243, 255)
            _arc_band_fn(d, cx, cy, band_out, band_in, i * 360 / n, (i + 1) * 360 / n, col)
        r_inner = band_in - D * 0.012
        d.ellipse((cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner),
                  fill=(inner_bg or bg) + (255,), outline=ring + (255,), width=max(2, int(D * 0.008)))
        r_text = (R2 + band_out) / 2
        band_h = text_band_h
    else:
        r_inner = R2 - D * 0.105
        d.ellipse((cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner),
                  fill=(inner_bg or bg) + (255,), outline=ring + (255,), width=max(3, int(D * 0.012)))
        r_text = R2 - D * 0.052
        band_h = D * 0.104
    if logo is not None:
        lim = r_inner * 2 * logo_frac * 1.5
        C.paste(im, C.trim(logo), cx, cy, min(lim, r_inner * 1.8), min(lim, r_inner * 1.8))
    # texts
    for txt, bottom, fs_frac in ((top, False, top_size), (bottom, True, bottom_size)):
        if not txt:
            continue
        r_t = r_text
        fs = min(int(D * fs_frac), int(band_h * 0.82))
        # shrink to span <= 150 deg
        while fs > 8:
            f = C.font(C.F_BOLD, fs)
            w = sum(d.textlength(ch, font=f) for ch in txt)
            if w / r_t <= math.radians(148):
                break
            fs -= 2
        C.arc_text(im, txt, cx, cy, r_t, C.font(C.F_BOLD, fs), text_color + (255,), bottom=bottom)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def _arc_band_fn(d, cx, cy, r_out, r_in, a0, a1, fill, n=6):
    _arc_band(d, cx, cy, r_out, r_in, a0, a1, fill, n)


def star_patch(size: int, logo: Image.Image | None = None, *, points: int = 7,
               color=(240, 198, 70), dark=(70, 44, 8), bg=POLICE_BG) -> Image.Image:
    S = 2
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = D / 2
    R = D * 0.485
    r_in = R * 0.56

    def star_pts(scale):
        pts = []
        for i in range(points * 2):
            ang = -math.pi / 2 + i * math.pi / points
            rad = (R if i % 2 == 0 else r_in) * scale
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        return pts

    d.polygon(star_pts(1.0), fill=dark + (255,))
    d.polygon(star_pts(0.955), fill=color + (255,))
    d.polygon(star_pts(0.80), fill=(250, 214, 96, 255))
    # centre disc
    rc = D * 0.27
    d.ellipse((cx - rc, cy - rc, cx + rc, cy + rc), fill=dark + (255,))
    rc2 = D * 0.252
    d.ellipse((cx - rc2, cy - rc2, cx + rc2, cy + rc2), fill=bg + (255,),
              outline=color + (255,), width=max(2, int(D * 0.012)))
    if logo is not None:
        C.paste(im, C.trim(logo), cx, cy, rc2 * 1.75, rc2 * 1.75)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def shield_patch(size: int, top: str, bottom: str, emblem: Image.Image | None = None, *,
                 bg=(158, 26, 30), border=GOLD, text_color=(255, 255, 255)) -> Image.Image:
    S = 2
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def shield_pts(inset=0.0):
        l, r, t = 0.05 + inset, 0.95 - inset, 0.05 + inset
        b = 0.96 - inset
        pts = [(l + 0.10, t), (r - 0.10, t), (r, t + 0.08)]
        pts += [(r, t + (b - t) * 0.50)]
        for i in range(1, 9):
            u = i / 8
            y = t + (b - t) * (0.50 + 0.50 * u)
            half = (r - l) / 2 * math.cos(u * math.pi / 2) ** 0.75
            pts.append((0.5 + half, y))
        pts += [(0.5, b)]
        for i in range(8, 0, -1):
            u = i / 8
            y = t + (b - t) * (0.50 + 0.50 * u)
            half = (r - l) / 2 * math.cos(u * math.pi / 2) ** 0.75
            pts.append((0.5 - half, y))
        pts += [(l, t + (b - t) * 0.50), (l, t + 0.08)]
        return [(x * D, y * D) for x, y in pts]

    d.polygon(shield_pts(0.0), fill=border + (255,))
    d.polygon(shield_pts(0.035), fill=bg + (255,))
    d.line(shield_pts(0.065) + [shield_pts(0.065)[0]], fill=border + (255,), width=max(2, int(D * 0.008)))
    C.put_text(im, top, (D * 0.15, D * 0.085, D * 0.85, D * 0.225), C.F_BOLD, fill=text_color + (255,),
               start=int(D * 0.10))
    if emblem is not None:
        C.paste(im, C.trim(emblem), D * 0.5, D * 0.46, D * 0.42, D * 0.40)
    C.put_text(im, bottom, (D * 0.22, D * 0.765, D * 0.78, D * 0.905), C.F_BOLD, fill=text_color + (255,),
               start=int(D * 0.09))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def embroidered_patch(size: int) -> Image.Image:
    src = Image.open(C.PLATES / "policijska_oznaka_03.jpg").convert("RGBA")
    # circular patch in the photo: centre (646, 686), radius 600
    cx, cy, r = 646, 686, 602
    crop = src.crop((cx - r, cy - r, cx + r, cy + r)).resize((size * 2, size * 2), Image.Resampling.LANCZOS)
    m = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(m).ellipse((6, 6, size * 2 - 7, size * 2 - 7), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    crop.putalpha(m)
    return crop.resize((size, size), Image.Resampling.LANCZOS)


def fire_emblem_circle(size: int) -> Image.Image:
    src = Image.open(C.FLAGS / "vatrogasci_oznaka.jpg").convert("RGBA")
    # red shield in photo: crop centre emblem circle (arm with axes + grb)
    box = (300, 190, 1000, 890)
    crop = C.circle_crop(src.crop(box), size)
    return crop


def police_shield(size_w: int, size_h: int) -> Image.Image:
    canvas = Image.new("RGBA", (size_w, size_h), (0, 0, 0, 0))
    C.paste(canvas, C.trim(C.flag("policija_rh.png")), size_w / 2, size_h / 2, size_w, size_h)
    return canvas


# -----------------------------------------------------------------------------------------------
def gen_broward():
    return round_seal(1024, "POLICIJA", "REPUBLIKA HRVATSKA", C.flag("mup_rh.png"), bg=POLICE_BG,
                      ring=GOLD, text_color=(255, 255, 255), checker=True, inner_bg=(18, 40, 92))


def gen_clewiston():
    return round_seal(1024, "POLICIJA", "HRVATSKA", C.flag("policija_rh.png"), bg=NAVY,
                      ring=GOLD, text_color=GOLD, checker=False, inner_bg=(236, 238, 242))


def gen_fire_sheet(text_right=("HRVATSKA", "VATROGASNA ZAJEDNICA"), short="HVZ"):
    S = 1
    D = 1024
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    # flag of Croatia
    fl = C.cover(C.flag("zastava_hrvatske.png"), 150, 84)
    im.alpha_composite(fl, (432, 86))
    # fire emblem
    emb = fire_emblem_circle(128)
    im.alpha_composite(emb, (64, 96))
    gold = (240, 196, 56, 255)
    C.put_text(im, short, (16, 742, 250, 850), C.F_BOLD, fill=gold, start=110)
    C.put_text(im, "\n".join(text_right), (590, 660, 1004, 876), C.F_BOLD, fill=gold, start=86, spacing=8)
    return im


def gen_collier_fire():
    return gen_fire_sheet()


def gen_fire_sheet():
    return gen_fire_sheet_impl(("HRVATSKA", "VATROGASNA", "ZAJEDNICA"), "HVZ")


def gen_fire_sheet_impl(text_right, short):
    D = 1024
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    fl = C.cover(C.flag("zastava_hrvatske.png"), 150, 84)
    im.alpha_composite(fl, (432, 86))
    emb = fire_emblem_circle(128)
    im.alpha_composite(emb, (64, 96))
    gold = (240, 196, 56, 255)
    C.put_text(im, short, (16, 742, 250, 850), C.F_BOLD, fill=gold, start=110)
    C.put_text(im, "\n".join(text_right), (556, 640, 1012, 884), C.F_BOLD, fill=gold, start=110, spacing=10)
    return im


def gen_collier_fire_rescue_patch():
    return shield_patch(256, "VATROGASCI", "HRVATSKA", fire_emblem_circle(120), bg=(156, 26, 30),
                        border=GOLD, text_color=(255, 255, 255))


def gen_fdc():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    C.put_text(im, "ZATVOR", (50, 390, 974, 700), C.F_IMPACT, fill=(22, 25, 32, 255), start=420)
    C.put_text(im, "PRAVOSUDNA POLICIJA", (60, 720, 964, 800), C.F_BOLD, fill=(22, 25, 32, 255), start=70)
    return im


def gen_law_enforcement_seal():
    return police_shield(256, 256)


def gen_fort_lauderdale_uniform():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    p1 = round_seal(96, "POLICIJA", "", C.flag("mup_rh.png"), bg=POLICE_BG, ring=GOLD, checker=True)
    im.alpha_composite(p1, (928 - 48, 208 - 48))
    p2 = round_seal(96, "", "HRVATSKA", C.flag("grb_hrvatske.png"), bg=POLICE_BG, ring=GOLD,
                    text_color=GOLD, checker=False, inner_bg=(232, 236, 242))
    im.alpha_composite(p2, (960 - 48, 336 - 48))
    im.alpha_composite(police_shield(68, 98), (224 - 34, 368 - 49))
    C.put_text(im, "MUP RH", (4, 350, 110, 418), C.F_BOLD, fill=(26, 52, 110, 255), start=50)
    return im


def gen_key_largo_pd_patch():
    return police_shield(512, 512)


def gen_key_largo_police_mask():
    # vehicle livery mask (R channel only, BC7_UNORM): white text in R, black elsewhere
    im = Image.new("RGB", (512, 256), (0, 0, 0))
    mask = Image.new("L", (512, 256), 0)
    d = ImageDraw.Draw(mask)
    for text, box, start in (("MUP RH", (16, 10, 496, 124), 150), ("POLICIJA", (10, 128, 502, 248), 170)):
        f = C.fit_font(d, text, C.F_BOLD, box[2] - box[0], box[3] - box[1], start=start)
        l, t, r, b = d.textbbox((0, 0), text, font=f)
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), text, font=f, fill=255, anchor="mm")
    r_ch = mask
    im = Image.merge("RGB", (r_ch, Image.new("L", (512, 256), 0), Image.new("L", (512, 256), 0)))
    return im.convert("RGBA")


def gen_miami_beach_decal():
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    C.put_text(im, "HRVATSKA", (32, 32, 480, 120), C.F_BOLD, fill=(255, 255, 255, 255), start=110)
    C.put_text(im, "POLICIJA", (28, 118, 484, 232), C.F_BOLD, fill=(255, 255, 255, 255), start=150)
    sh = police_shield(200, 226)
    im.alpha_composite(sh, (256 - 100, 254))
    return im


def gen_miami_dade_patch():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    p = embroidered_patch(610)
    im.alpha_composite(p, (512 - 305, 512 - 305))
    return im


def gen_miami_dade_uniform():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    C.put_text(im, "MUP RH\nPOLICIJA", (32, 372, 610, 620), C.F_BOLD, fill=(112, 28, 40, 255), start=150, spacing=14)
    p = embroidered_patch(220)
    im.alpha_composite(p, (736 - 110, 272 - 110))
    im.alpha_composite(police_shield(150, 218), (784 - 75, 528 - 109))
    return im


def gen_bumper_sticker():
    S = 2
    W, H = 256, 128
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1 * S, 1 * S, (W - 1) * S - 1, (H - 1) * S - 1), radius=13 * S, fill=(14, 40, 92, 255),
                        outline=GOLD + (255,), width=4 * S)
    seal = round_seal(184, "MUP", "", C.flag("mup_rh.png"), bg=(14, 40, 92), ring=GOLD, checker=False,
                      inner_bg=(14, 40, 92), top_size=0.11)
    seal = seal.resize((78 * S, 78 * S), Image.Resampling.LANCZOS)
    im.alpha_composite(seal, (11 * S, 24 * S))
    C.put_text(im, "REPUBLIKA HRVATSKA", (94 * S, 20 * S, 246 * S, 46 * S), C.F_BOLD,
               fill=GOLD + (255,), start=26 * S)
    C.put_text(im, "POLICIJA", (94 * S, 52 * S, 246 * S, 104 * S), C.F_BOLD,
               fill=(255, 255, 255, 255), start=52 * S)
    return im.resize((W, H), Image.Resampling.LANCZOS)


def gen_dept_seal():
    base = Image.new("RGBA", (1024, 1024), (22, 62, 140, 255))
    seal = round_seal(1024, "POLICIJA", "REPUBLIKA HRVATSKA", C.flag("mup_rh.png"), bg=(22, 62, 140),
                      ring=(255, 255, 255), text_color=(255, 255, 255), checker=False,
                      inner_bg=(22, 62, 140))
    base.alpha_composite(seal)
    return base


def _dash_arc(d, cx, cy, r, w, start, end, fill):
    d.arc((cx - r, cy - r, cx + r, cy + r), start=start, end=end, fill=fill, width=w)


def gen_mdt_screen():
    S = 1
    D = 1024
    im = Image.new("RGB", (D, D), (8, 12, 20))
    d = ImageDraw.Draw(im)
    # upper dashboard glow
    for y in range(0, 600):
        t = y / 600
        col = (int(8 + 10 * t), int(14 + 16 * t), int(26 + 26 * t))
        d.line((0, y, D, y), fill=col)
    # gauges
    for cx, label in ((215, "km/h"), (800, "o/min")):
        cy = 262
        r = 176
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(14, 18, 28), outline=(40, 52, 74), width=20)
        d.ellipse((cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26), fill=(6, 9, 16))
        _dash_arc(d, cx, cy, r - 44, 8, -220, 40, (60, 120, 210))
        _dash_arc(d, cx, cy, r - 44, 8, -220, -150, (210, 60, 60))
        for i in range(13):
            ang = math.radians(-215 + i * 255 / 12)
            x0, y0 = cx + (r - 70) * math.cos(ang), cy + (r - 70) * math.sin(ang)
            x1, y1 = cx + (r - 54) * math.cos(ang), cy + (r - 54) * math.sin(ang)
            d.line((x0, y0, x1, y1), fill=(190, 200, 220), width=5)
        ang = math.radians(-120)
        d.line((cx, cy, cx + (r - 78) * math.cos(ang), cy + (r - 78) * math.sin(ang)), fill=(240, 70, 60), width=7)
        d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(200, 210, 230))
        C.put_text(im, label, (cx - 70, cy + 84, cx + 70, cy + 120), C.F_BOLD, fill=(140, 160, 190), start=30)
    # centre info screen
    d.rounded_rectangle((392, 78, 630, 300), radius=16, fill=(10, 22, 44), outline=(40, 70, 120), width=4)
    C.put_text(im, "MUP RH", (400, 92, 622, 142), C.F_BOLD, fill=(240, 200, 70), start=46)
    C.put_text(im, "POLICIJA", (400, 148, 622, 188), C.F_BOLD, fill=(230, 236, 246), start=36)
    C.put_text(im, "HR-123-AB", (400, 200, 622, 244), C.F_BOLD, fill=(120, 190, 255), start=40)
    C.put_text(im, "08:26  ZAGREB", (400, 250, 622, 286), C.F_BOLD, fill=(150, 170, 200), start=26)
    # lower left MDT panel
    d.rectangle((0, 560, 470, D), fill=(16, 48, 116))
    for y in range(560, D):
        t = (y - 560) / (D - 560)
        d.line((0, y, 470, y), fill=(int(18 + 6 * (1 - t)), int(56 + 16 * (1 - t)), int(132 + 26 * (1 - t))))
    d.rectangle((0, 560, 470, 616), fill=(10, 66, 170))
    C.put_text(im, "MUP RH — POLICIJSKA EVIDENCIJA", (12, 564, 462, 612), C.F_BOLD, fill=(255, 255, 255), start=40)
    # emblem on panel
    emb = C.flag("policija_rh.png")
    eb = C.contain(C.trim(emb), 150, 150)
    im_rgba = im.convert("RGBA")
    im_rgba.alpha_composite(eb, (26, 648))
    im = im_rgba.convert("RGB")
    d = ImageDraw.Draw(im)
    C.put_text(im, "MUP RH", (186, 650, 460, 716), C.F_BOLD, fill=(255, 255, 255), start=64)
    C.put_text(im, "REPUBLIKA HRVATSKA", (186, 716, 460, 752), C.F_BOLD, fill=GOLD, start=30)
    C.put_text(im, "ZAGREB · PROMETNA POLICIJA", (186, 752, 460, 786), C.F_BOLD, fill=(170, 200, 240), start=26)
    # search field
    d.rounded_rectangle((18, 806, 452, 862), radius=8, fill=(8, 28, 74), outline=(90, 140, 210), width=3)
    C.put_text(im, "HR-123-AB", (30, 810, 250, 858), C.F_BOLD, fill=(230, 236, 246), start=42)
    C.put_text(im, "TRAŽI", (300, 810, 440, 858), C.F_BOLD, fill=(110, 190, 255), start=36)
    # info lines
    for i, (lab, val) in enumerate((("VOZILO", "ŠKODA OCTAVIA · ZG 123-AB"), ("STATUS", "U SLUŽBI"),
                                     ("LOKACIJA", "ZAGREB · ILICA 1"))):
        y = 874 + i * 28
        C.put_text(im, lab, (22, y, 110, y + 24), C.F_BOLD, fill=(130, 170, 220), start=20)
        C.put_text(im, val, (118, y, 460, y + 24), C.F_BOLD, fill=(235, 240, 248), start=20)
    # icon buttons
    for i in range(9):
        x = 18 + i * 50
        d.rounded_rectangle((x, 964, x + 42, 1006), radius=6, fill=(28, 76, 160), outline=(100, 150, 220), width=2)
        d.ellipse((x + 13, 975, x + 29, 991), outline=(220, 230, 245), width=3)
    # lower right console
    d.rectangle((470, 560, D, D), fill=(10, 14, 24))
    for i in range(5):
        y = 590 + i * 84
        d.rounded_rectangle((492, y, 1000, y + 62), radius=8, fill=(16, 24, 40), outline=(34, 50, 80), width=2)
        for j in range(12):
            x = 510 + j * 40
            d.rectangle((x, y + 16, x + 26, y + 46), fill=(24, 38, 66) if (i + j) % 3 else (30, 90, 180))
    d.line((470, 560, 470, D), fill=(60, 110, 200), width=4)
    return im


def gen_vest_print():
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    C.put_text(im, "MUP RH\nPOLICIJA", (40, 170, 984, 870), C.F_IMPACT, fill=(70, 214, 74, 255), start=330,
               spacing=26)
    return im


def gen_star(size, logo, points=7):
    return star_patch(size, logo, points=points)


def gen_seal_yellow():
    return round_seal(1024, "POLICIJA", "REPUBLIKA HRVATSKA", C.flag("mup_rh.png"), bg=(240, 200, 44),
                      ring=(20, 50, 120), text_color=(20, 50, 120), checker=False, inner_bg=(20, 50, 120))


def gen_seal_shield_opaque():
    base = Image.new("RGBA", (1024, 1024), (18, 62, 140, 255))
    d = ImageDraw.Draw(base)
    for y in range(1024):
        t = y / 1023
        d.line((0, y, 1024, y), fill=(int(22 + 10 * t), int(66 + 30 * t), int(146 + 40 * t), 255))
    C.put_text(base, "REPUBLIKA HRVATSKA", (60, 36, 964, 118), C.F_BOLD, fill=GOLD + (255,), start=90)
    sh = police_shield(560, 640)
    base.alpha_composite(sh, (512 - 280, 150))
    C.put_text(base, "MUP RH", (60, 840, 964, 970), C.F_IMPACT, fill=(255, 255, 255, 255), start=150)
    return base


def gen_seal_blue_round():
    return round_seal(1024, "REPUBLIKA HRVATSKA", "MUP RH", C.flag("mup_rh.png"), bg=(14, 50, 118),
                      ring=(255, 255, 255), text_color=(255, 255, 255), checker=False, inner_bg=(14, 50, 118))


def gen_seal_grey_round():
    return round_seal(1024, "PROMETNA POLICIJA", "MUP RH", C.flag("mup_rh.png"), bg=(58, 62, 70),
                      ring=(208, 212, 220), text_color=(228, 230, 236), checker=False, inner_bg=(44, 48, 56))


def gen_seal_512_opaque():
    base = Image.new("RGBA", (512, 512), (18, 58, 130, 255))
    d = ImageDraw.Draw(base)
    for y in range(512):
        t = y / 511
        d.line((0, y, 512, y), fill=(int(20 + 8 * t), int(60 + 26 * t), int(136 + 34 * t), 255))
    C.put_text(base, "REPUBLIKA HRVATSKA", (20, 14, 492, 62), C.F_BOLD, fill=GOLD + (255,), start=46)
    sh = police_shield(250, 330)
    base.alpha_composite(sh, (256 - 125, 78))
    C.put_text(base, "POLICIJA", (20, 422, 492, 494), C.F_IMPACT, fill=(255, 255, 255, 255), start=90)
    return base


def gen_seal_brown():
    return round_seal(1024, "POLICIJA", "REPUBLIKA HRVATSKA", C.flag("mup_rh.png"), bg=(88, 54, 18),
                      ring=(244, 202, 64), text_color=(252, 214, 96), checker=False,
                      inner_bg=(64, 38, 12), opaque_bg=(126, 84, 32))


def gen_seal_tan():
    return round_seal(1024, "MUP RH", "POLICIJA", C.flag("policija_rh.png"), bg=(224, 200, 160),
                      ring=(96, 58, 24), text_color=(96, 58, 24), checker=False,
                      inner_bg=(238, 222, 192), opaque_bg=(208, 180, 138))


def main():
    items = [
        ("broward_sheriff_community_shield", gen_broward, "POLICIJA patch (šahovnica)"),
        ("clewiston_hendry_police_patch", gen_clewiston, "POLICIJA patch (štit)"),
        ("collier_county_fire", gen_fire_sheet, "Vatrogasci (zastava+oznaka+HVZ)"),
        ("collier_fire_rescue_patch", gen_collier_fire_rescue_patch, "VATROGASCI štit patch"),
        ("fdc_corrections_decal", gen_fdc, "ZATVOR / Pravosudna policija"),
        ("florida_law_enforcement_seal", gen_law_enforcement_seal, "POLICIJA štit (mali)"),
        ("fort_lauderdale_police_uniform", gen_fort_lauderdale_uniform, "Uniforma: policijski našivi"),
        ("key_largo_pd_patch", gen_key_largo_pd_patch, "POLICIJA štit 512"),
        ("key_largo_police_ee6403", gen_key_largo_police_mask, "Mask: MUP RH / POLICIJA"),
        ("miami_beach_police_decal", gen_miami_beach_decal, "Dekal POLICIJA + štit"),
        ("miami_dade_police_patch", gen_miami_dade_patch, "Vezeni POLICIJA patch (foto)"),
        ("miami_dade_police_uniform", gen_miami_dade_uniform, "Uniforma: MUP RH POLICIJA + našivi"),
        ("miami_pd_bumper_sticker", gen_bumper_sticker, "Bumper sticker REPUBLIKA HRVATSKA / POLICIJA"),
        ("miami_police_dept_seal", gen_dept_seal, "Policijski pečat (plava podloga)"),
        ("miami_police_mdt_screen", gen_mdt_screen, "MDT ekran MUP RH"),
        ("miami_police_vest_print", gen_vest_print, "Prsni print MUP RH / POLICIJA (zelena)"),
        ("monroe_county_fire", gen_fire_sheet, "Vatrogasci (zastava+oznaka+HVZ)"),
        ("monroe_county_sheriff_door_star", lambda: gen_star(512, C.flag("mup_rh.png")), "Zvijezda MUP RH 512"),
        ("monroe_county_sheriff_star", lambda: gen_star(1024, C.flag("policija_rh.png")), "Zvijezda POLICIJA 1024"),
        ("police_seal_257b4eca", gen_seal_yellow, "Žuti okrugli pečat POLICIJA"),
        ("police_seal_2aa3a20e", gen_seal_shield_opaque, "Plavi štit REPUBLIKA HRVATSKA / MUP RH"),
        ("police_seal_4b205bc0", gen_seal_blue_round, "Plavi okrugli pečat MUP RH"),
        ("police_seal_4dffa926", gen_seal_grey_round, "Sivi okrugli pečat PROMETNA POLICIJA"),
        ("police_seal_6fa394ea", gen_seal_512_opaque, "Plavi štit POLICIJA 512"),
        ("police_seal_980cd88f", gen_seal_brown, "Smeđi okrugli pečat POLICIJA"),
        ("police_seal_dcad41e6", gen_seal_tan, "Bež okrugli pečat MUP RH"),
    ]
    manifest = []
    for name, fn, label in items:
        im = fn()
        p = C.save(im, "police", f"hr_{name}.png")
        manifest.append({"src": f"real-miami/police/{name}.dgtex", "png": str(p),
                         "out": f"hr_{name}.dgtex", "cat": "police", "label": label})
    (HERE / "manifest_police.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"generated {len(manifest)} police PNGs")


if __name__ == "__main__":
    main()
