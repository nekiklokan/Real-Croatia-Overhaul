#!/usr/bin/env python3
"""Build Croatian billboard .dgtex replacements for RFO (real-miami/billboards).

Stage 1: compose PNGs into build/pngs_billboards/<out>.png (exact RFO dims; banded billboards keep
         the RFO metal top band pixel-for-pixel and paint the ad area below it; far LODs are 1/8
         downscales of the matching main billboard, exactly like RFO did).
Stage 2: call VISE stream_texture.cmd_replace to encode .dgtex into
         mod/mods/textures/real-croatia/billboards/ (action Replace, same key/pool/dims/format).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import traceback

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
TOOLS = ROOT / "tools" / "vise_stream"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "tools"))

import dgtex  # noqa: E402
import ttpf  # noqa: E402
import stream_texture  # noqa: E402
import dgtex_preview  # noqa: E402
import bb_art as bb  # noqa: E402
from bb_art import (F_BLACK, F_BOLD, F_ITAL, F_REG, F_SEGOE_BLK, hx, vgrad, rounded_card, paste_logo,  # noqa: E402
                    draw_text, draw_stack, draw_fitted, fit_text, draw_bar, load_logo, overlay, make_bg)
from PIL import Image, ImageDraw  # noqa: E402

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
# RFO source textures: normally installed under suspect\native, but when the RFO mod is disabled
# (moved to suspect_disabled_rfo) the originals live there instead.
RFO = next((p for p in (
    pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards"),
    pathlib.Path(r"E:\suspect_disabled_rfo\mods\textures\real-miami\billboards"),
) if p.is_dir()), pathlib.Path(r"E:\suspect\native\mods\textures\real-miami\billboards"))
PNG_DIR = ROOT / "build" / "pngs_billboards"
BRAND_PNG = ROOT / "build" / "brand_pngs"
OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "billboards"
RESULT = ROOT / "build" / "billboards_result.json"


# =====================================================================================
#  Custom layouts (squares, posters, signs, banners)
# =====================================================================================
def _band(canvas, W, H, y0f, y1f, col, text=None, fg=(255, 255, 255), font=F_BOLD, margin=0.055, align="center", step=1.08, tracking=0.0):
    y0, y1 = int(round(y0f * H)), int(round(y1f * H))
    ImageDraw.Draw(canvas).rectangle([0, y0, W, y1], fill=col)
    if text:
        draw_text(canvas, text, (W * margin, y0 + (y1 - y0) * 0.09, W * (1 - margin), y1 - (y1 - y0) * 0.09),
                  font=font, color=fg, align=align, valign="middle", step=step, tracking=tracking)


def _draw_tisak_logo(canvas, box, red=None, fg=(255, 255, 255)):
    """Real TISAK wordmark (italic bold lettering extracted from tisak.png) in a red box."""
    red = red or hx("E30613")
    x0, y0, x1, y1 = box
    rounded_card(canvas, box, fill=red, radius=int((y1 - y0) * 0.16), shadow=False)
    try:
        wm = bb.mark_on_color("trgovine/tisak.png", "light", "FFFFFF")
        paste_logo(canvas, wm, box, pad=0.12)
    except Exception:
        draw_text(canvas, "TISAK", (x0 + (x1 - x0) * 0.06, y0 + (y1 - y0) * 0.14, x1 - (x1 - x0) * 0.06, y1 - (y1 - y0) * 0.14),
                  font="poppins_xbi", color=fg, align="center", valign="middle")


def c_ljekarna(W, H, sp):
    canvas = vgrad(W, H, (255, 255, 255), (233, 245, 238))
    green = hx("007A33")
    _band(canvas, W, H, 0, 0.15, green, "OTVORENO SVAKI DAN", (255, 255, 255), "rubik_b", tracking=0.05)
    s = int(W * 0.25)
    ix, iy = int(W * 0.075), int(H * 0.235)
    rounded_card(canvas, (ix, iy, ix + s, iy + s), fill=green, radius=int(s * 0.2), shadow=False)
    bb.draw_cross(canvas, ix + s / 2, iy + s / 2, s * 0.68, (255, 255, 255), weight=0.30)
    draw_text(canvas, "LJEKARNA", (ix + s + W * 0.035, iy, W * 0.955, iy + s * 0.62), font="rubik_b", color=green, align="left", valign="middle", tracking=0.04)
    draw_text(canvas, "Vaša ljekarna\nu susjedstvu", (ix + s + W * 0.035, iy + s * 0.68, W * 0.955, iy + s), font="rubik_m",
              color=hx("333333"), align="left", valign="top", step=1.10)
    draw_text(canvas, "ZDRAVLJE NA PRVOM MJESTU.", (W * 0.06, H * 0.545, W * 0.94, H * 0.665), font="rubik_b",
              color=hx("00542A"), align="center", valign="middle", tracking=0.03)
    draw_text(canvas, "Stručni savjeti • Recepti • Prevencija", (W * 0.06, H * 0.685, W * 0.94, H * 0.775), font="rubik_m",
              color=hx("333333"), align="center", valign="middle")
    _band(canvas, W, H, 0.83, 1.0, green, "LJEKARNA\nUVIJEK U BLIZINI", (255, 255, 255), "rubik_sb", step=1.10, tracking=0.05)
    return canvas


def c_kras(W, H, sp):
    canvas = vgrad(W, H, (255, 255, 255), (245, 240, 238))
    red, dark = hx("C8102E"), hx("7A0B14")
    _band(canvas, W, H, 0, 0.14, red, "OKUS TRADICIJE OD 1911.", (255, 255, 255), "robotoslab_b", tracking=0.04)
    paste_logo(canvas, load_logo("hrana_pice/kras_2.png"), (W * 0.07, H * 0.185, W * 0.93, H * 0.56), pad=0.0)
    draw_text(canvas, "NAJSLADI OKUS\nDJETINJSTVA.", (W * 0.07, H * 0.585, W * 0.93, H * 0.805), font="abril", color=dark,
              align="center", valign="middle", step=1.06)
    _band(canvas, W, H, 0.83, 1.0, red, "KRAŠ • KRAS.HR", (255, 255, 255), "breeserif", tracking=0.04)
    return canvas


def c_hns(W, H, sp):
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    navy, red = hx("0A1E46"), hx("D71920")
    d = ImageDraw.Draw(canvas)
    cols = 16
    cell = W / cols
    for r in range(2):
        for c in range(cols):
            col = red if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([c * cell, r * cell, (c + 1) * cell, (r + 1) * cell], fill=col)
    top_h = 2 * cell
    d.rectangle([0, top_h, W, top_h + max(4, int(H * 0.014))], fill=navy)
    top_h2 = top_h + max(4, int(H * 0.014))
    paste_logo(canvas, load_logo("odjeca_sport/hrvatska_reprezentacija.png"), (W * 0.055, top_h2 + H * 0.045, W * 0.41, H * 0.805), pad=0.0)
    col_top, col_bot = top_h2 + H * 0.07, H * 0.80
    draw_stack(canvas, [
        dict(text="PONOS\nNA DRESU.", font="russo", color=navy, h=(col_bot - col_top) * 0.62, step=1.04),
        dict(text="Navijajmo zajedno!", font="barlow_b", color=red, h=(col_bot - col_top) * 0.17),
    ], (W * 0.44, col_top, W * 0.955, col_bot), gap=H * 0.045, align="left", valign="middle")
    _band(canvas, W, H, 0.83, 1.0, red, "HNS • HRVATSKA NOGOMETNA\nREPREZENTACIJA", (255, 255, 255), "barlow_b", step=1.10, tracking=0.05)
    return canvas


def c_ledo(W, H, sp):
    canvas = vgrad(W, H, (255, 255, 255), (240, 244, 252))
    red, blue = hx("E01020"), hx("203090")
    _band(canvas, W, H, 0, 0.15, red, "OSVJEŽITE SE!", (255, 255, 255), "baloo2_xb", tracking=0.04)
    paste_logo(canvas, load_logo("hrana_pice/ledo_2.png"), (W * 0.07, H * 0.20, W * 0.93, H * 0.615), pad=0.0)
    draw_text(canvas, "Sladoled i smrznuta hrana\nza svaki dan.", (W * 0.07, H * 0.635, W * 0.93, H * 0.78), font="nunito_xb",
              color=blue, align="center", valign="middle", step=1.10)
    _band(canvas, W, H, 0.82, 1.0, blue, "LEDO • LEDO.HR", (255, 255, 255), "nunito_b", tracking=0.05)
    return canvas


def c_co_busstop(W, H, sp):
    canvas = vgrad(W, H, hx("0A4FA3"), hx("052C63"))
    draw_text(canvas, "CROATIA OSIGURANJE", (W * 0.06, H * 0.055, W * 0.94, H * 0.125), font="inter_b", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.08)
    draw_text(canvas, "VAŠA SIGURNOST\nJE NAŠA BRIGA.", (W * 0.06, H * 0.155, W * 0.94, H * 0.39), font="inter_blk",
              color=(255, 255, 255), align="center", valign="middle", step=1.05)
    rounded_card(canvas, (W * 0.20, H * 0.42, W * 0.80, H * 0.70), fill=(255, 255, 255), radius=int(H * 0.05))
    paste_logo(canvas, load_logo("osiguranje/croatia_osiguranje.jpg"), (W * 0.20, H * 0.42, W * 0.80, H * 0.70), pad=0.13)
    draw_text(canvas, "Vi ste nam najvažniji.", (W * 0.06, H * 0.72, W * 0.94, H * 0.795), font="inter_sb", color=hx("CFE6FF"),
              align="center", valign="middle")
    _band(canvas, W, H, 0.84, 1.0, hx("E30613"), "CROATIA OSIGURANJE • CROATIA.HR", (255, 255, 255), "inter_sb", margin=0.045, tracking=0.04)
    return canvas


def c_hzpp(W, H, sp):
    canvas = vgrad(W, H, hx("0A58AE"), hx("063B77"))
    draw_text(canvas, "VOZITE SE VLAKOM", (W * 0.06, H * 0.055, W * 0.94, H * 0.115), font="barlow_eb", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.10)
    rounded_card(canvas, (W * 0.06, H * 0.145, W * 0.94, H * 0.425), fill=(255, 255, 255), radius=int(H * 0.045))
    paste_logo(canvas, load_logo("telekom_energija_posta/hz_putnicki_prijevoz.svg"), (W * 0.06, H * 0.145, W * 0.94, H * 0.425), pad=0.15)
    draw_text(canvas, "VAŠA KARTA\nZA SVAKI PUT.", (W * 0.06, H * 0.46, W * 0.94, H * 0.705), font="barlow_eb",
              color=(255, 255, 255), align="center", valign="middle", step=1.05)
    draw_text(canvas, "Brzo, sigurno i povoljno.", (W * 0.06, H * 0.72, W * 0.94, H * 0.79), font="barlow_sb", color=hx("CFE6FF"),
              align="center", valign="middle")
    _band(canvas, W, H, 0.84, 1.0, hx("FFD100"), "HŽPP • HZPP.HR", hx("0A2A5C"), "barlow_c_eb", tracking=0.06)
    return canvas


def c_gavrilovic(W, H, sp):
    canvas = vgrad(W, H, hx("FBF7F0"), hx("EDE4D4"))
    red = hx("C8102E")
    _band(canvas, W, H, 0, 0.15, red, "OKUS PRAVE TRADICIJE", (255, 255, 255), "librebask_b", tracking=0.06)
    rounded_card(canvas, (W * 0.09, H * 0.185, W * 0.91, H * 0.655), fill=(255, 255, 255), radius=int(H * 0.045))
    paste_logo(canvas, load_logo("hrana_pice/gavrilovic_boja_2.png"), (W * 0.09, H * 0.185, W * 0.91, H * 0.655), pad=0.07)
    draw_text(canvas, "Mesne prerađevine od 1690.", (W * 0.06, H * 0.665, W * 0.94, H * 0.76), font="librebask_i", color=hx("5A1A1A"),
              align="center", valign="middle")
    _band(canvas, W, H, 0.82, 1.0, red, "GAVRILOVIĆ • GAVRILOVIC.HR", (255, 255, 255), "librebask_b", margin=0.05, tracking=0.05)
    return canvas


def c_cedevita(W, H, sp):
    canvas = vgrad(W, H, hx("F77B1E"), hx("DA4A00"))
    draw_text(canvas, "VITAMINSKI NAPITAK", (W * 0.08, H * 0.072, W * 0.92, H * 0.135), font="baloo2_b", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.14)
    rounded_card(canvas, (W * 0.20, H * 0.17, W * 0.80, H * 0.435), fill=(255, 255, 255), radius=int(H * 0.035))
    paste_logo(canvas, load_logo("hrana_pice/cedevita.png"), (W * 0.20, H * 0.17, W * 0.80, H * 0.435), pad=0.15)
    draw_text(canvas, "SNAGA ZA SVAKI DAN.", (W * 0.05, H * 0.475, W * 0.95, H * 0.605), font="baloo2_xb", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.02)
    draw_text(canvas, "Cedevita • Vitaminski napitak punog okusa", (W * 0.06, H * 0.625, W * 0.94, H * 0.71), font="nunito_b",
              color=hx("FFE6D0"), align="center", valign="middle")
    _band(canvas, W, H, 0.855, 1.0, (255, 255, 255), "CEDEVITA • CEDEVITA.HR", hx("E85500"), "baloo2_xb", tracking=0.04)
    return canvas


def c_grobnik(W, H, sp):
    canvas = Image.new("RGB", (W, H), (250, 250, 248))
    navy, red = hx("0B1F45"), hx("D71920")
    d = ImageDraw.Draw(canvas)
    inset = int(W * 0.022)
    d.rounded_rectangle([inset, inset, W - inset, H - inset], radius=int(W * 0.03), outline=navy, width=int(W * 0.016))
    inset2 = int(W * 0.045)
    d.rounded_rectangle([inset2, inset2, W - inset2, H - inset2], radius=int(W * 0.02), outline=red, width=max(3, int(W * 0.004)))
    d.rectangle([W * 0.075, H * 0.065, W * 0.925, H * 0.165], fill=red)
    draw_text(canvas, "DOBRODOŠLI NA", (W * 0.09, H * 0.075, W * 0.91, H * 0.155), font="oswald_b", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.12)
    x0, x1 = W * 0.075, W * 0.925
    ncol = 24
    cw = (x1 - x0) / ncol
    y0 = H * 0.19
    ch = cw
    for r in range(2):
        for c in range(ncol):
            col = red if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([x0 + c * cw, y0 + r * ch, x0 + (c + 1) * cw, y0 + (r + 1) * ch], fill=col)
    d.rectangle([x0, y0, x1, y0 + 2 * ch], outline=navy, width=max(3, int(W * 0.004)))
    draw_text(canvas, "AUTODROM\nGROBNIK", (W * 0.07, H * 0.305, W * 0.93, H * 0.665), font="oswald_b", color=navy,
              align="center", valign="middle", step=1.0, tracking=0.02)
    draw_text(canvas, "RIJEKA • HRVATSKA", (W * 0.10, H * 0.685, W * 0.90, H * 0.74), font="barlow_b", color=hx("333333"),
              align="center", valign="middle", tracking=0.12)
    draw_text(canvas, "BRZA STAZA • SIGURNA VOŽNJA", (W * 0.10, H * 0.752, W * 0.90, H * 0.795), font="barlow_b", color=red,
              align="center", valign="middle", tracking=0.08)
    d.rectangle([W * 0.075, H * 0.835, W * 0.925, H * 0.928], fill=navy)
    draw_text(canvas, "GROBNIK.HR • AUTOMOTODROM GROBNIK", (W * 0.09, H * 0.845, W * 0.91, H * 0.918), font="barlow_sb",
              color=(255, 255, 255), align="center", valign="middle", tracking=0.06)
    return canvas


def c_co_poster(W, H, sp):
    canvas = vgrad(W, H, hx("0A4FA3"), hx("052C63"))
    rounded_card(canvas, (W * 0.21, H * 0.075, W * 0.79, H * 0.265), fill=(255, 255, 255), radius=int(W * 0.022))
    paste_logo(canvas, load_logo("osiguranje/croatia_osiguranje.jpg"), (W * 0.21, H * 0.075, W * 0.79, H * 0.265), pad=0.15)
    draw_text(canvas, "VAŠA SIGURNOST\nJE NAŠA BRIGA.", (W * 0.06, H * 0.315, W * 0.94, H * 0.60), font="inter_blk",
              color=(255, 255, 255), align="center", valign="middle", step=1.04)
    draw_text(canvas, "CROATIA OSIGURANJE • VI STE NAM NAJVAŽNIJI", (W * 0.08, H * 0.63, W * 0.92, H * 0.70), font="inter_sb",
              color=hx("FFD84D"), align="center", valign="middle", tracking=0.04)
    draw_text(canvas, "OSIGURANJE IMOVINE • ŽIVOTNO OSIGURANJE • AUTO OSIGURANJE", (W * 0.06, H * 0.745, W * 0.94, H * 0.805),
              font="inter_sb", color=hx("CFE6FF"), align="center", valign="middle", tracking=0.02)
    _band(canvas, W, H, 0.90, 1.0, hx("D71920"), "CROATIA OSIGURANJE • CROATIA.HR", (255, 255, 255), "inter_b", margin=0.05, tracking=0.05)
    return canvas


def c_hac_poster(W, H, sp):
    canvas = vgrad(W, H, hx("0B4E91"), hx("062750"))
    rounded_card(canvas, (W * 0.17, H * 0.08, W * 0.83, H * 0.28), fill=(255, 255, 255), radius=int(W * 0.022))
    paste_logo(canvas, load_logo("telekom_energija_posta/hac.png"), (W * 0.17, H * 0.08, W * 0.83, H * 0.28), pad=0.12)
    draw_text(canvas, "POVEZUJEMO\nHRVATSKU.", (W * 0.06, H * 0.33, W * 0.94, H * 0.615), font="barlow_eb",
              color=(255, 255, 255), align="center", valign="middle", step=1.04)
    draw_text(canvas, "Hrvatske autoceste • Sigurna i brza vožnja", (W * 0.08, H * 0.645, W * 0.92, H * 0.715), font="barlow_sb",
              color=hx("FFD84D"), align="center", valign="middle")
    draw_text(canvas, "E-VINJETA • ODMORIŠTA • SIGURNOST U PROMETU", (W * 0.06, H * 0.755, W * 0.94, H * 0.815),
              font="barlow_b", color=hx("CFE6FF"), align="center", valign="middle", tracking=0.05)
    _band(canvas, W, H, 0.90, 1.0, hx("FFD100"), "HRVATSKE AUTOCESTE • HAC.HR", hx("0A2A5C"), "barlow_c_eb", margin=0.05, tracking=0.06)
    return canvas


def c_sponsors_poster(W, H, sp):
    canvas = vgrad(W, H, (250, 250, 251), (232, 235, 240))
    _band(canvas, W, H, 0, 0.115, hx("D71920"), "SLUŽBENI PARTNERI", (255, 255, 255), "barlow_eb", tracking=0.10)
    for i, rel in enumerate(sp["logos"]):
        y0 = H * (0.15 if i == 0 else 0.50)
        y1 = H * (0.465 if i == 0 else 0.825)
        rounded_card(canvas, (W * 0.07, y0, W * 0.93, y1), fill=(255, 255, 255), radius=int(W * 0.03), outline=hx("D3D8E0"))
        paste_logo(canvas, load_logo(rel), (W * 0.07, y0, W * 0.93, y1), pad=sp.get("logo_pad", 0.17))
    _band(canvas, W, H, 0.885, 1.0, hx("101A33"), sp["footer"], (255, 255, 255), "barlow_sb", margin=0.05, tracking=0.06)
    return canvas


def c_tisak_sign(W, H, sp):
    canvas = vgrad(W, H, hx("3A5C4A"), hx("223A2E"))
    m, gap = 0.035, 0.022
    size = (1 - 2 * m - gap) / 2
    for r in range(2):
        for c in range(2):
            tx0 = W * (m + c * (size + gap))
            ty0 = H * (m + r * (size + gap))
            tx1, ty1 = tx0 + W * size, ty0 + H * size
            rounded_card(canvas, (tx0, ty0, tx1, ty1), fill=hx("F6F4EE"), radius=int(W * 0.022), outline=hx("C6BFB0"),
                         shadow=True, shadow_alpha=140)
            s = tx1 - tx0
            _draw_tisak_logo(canvas, (tx0 + s * 0.15, ty0 + s * 0.185, tx1 - s * 0.15, ty0 + s * 0.535))
            draw_text(canvas, "TRAFIKA • OTVORENO SVAKI DAN", (tx0 + s * 0.07, ty0 + s * 0.62, tx1 - s * 0.07, ty0 + s * 0.78),
                      font="poppins_xbi", color=hx("C8102E"), align="center", valign="middle", tracking=0.02)
    return canvas


def c_viro_sign(W, H, sp):
    canvas = vgrad(W, H, hx("F3EBD9"), hx("E8DCC4"))
    green, dgreen = hx("1E6B3A"), hx("154D2A")
    _band(canvas, W, H, 0, 0.075, green, "ČISTI HRVATSKI ŠEĆER", (255, 255, 255), "lato_b", tracking=0.14)
    d = ImageDraw.Draw(canvas)
    cx, cy, R = W * 0.5, H * 0.285, W * 0.118
    # real VIRO logo (viro.hr) inside a white badge with a green ring
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 255, 255))
    d.ellipse([cx - R * 0.93, cy - R * 0.93, cx + R * 0.93, cy + R * 0.93], outline=green, width=int(W * 0.008))
    try:
        paste_logo(canvas, load_logo("hrana_pice/viro.png"), (cx - R * 0.62, cy - R * 0.62, cx + R * 0.62, cy + R * 0.62), pad=0.0)
    except Exception:
        draw_text(canvas, "VIRO", (cx - R * 0.8, cy - R * 0.52, cx + R * 0.8, cy + R * 0.10), font="breeserif", color=hx("0072BC"),
                  align="center", valign="middle")
    draw_text(canvas, "Šećer iz Slavonije", (W * 0.12, H * 0.43, W * 0.88, H * 0.60), font="breeserif", color=dgreen,
              align="center", valign="middle")
    draw_text(canvas, "OD POLJA DO VAŠEG STOLA", (W * 0.15, H * 0.64, W * 0.85, H * 0.71), font="lato_b", color=hx("6B5A3A"),
              align="center", valign="middle", tracking=0.18)
    # three small brand facts in brand typography
    facts = [("OD 1902.", "tradicija"), ("100% PRIRODNO", "bez dodataka"), ("VIROVITICA", "Slavonija")]
    fw = W * 0.25
    for i, (a, b_) in enumerate(facts):
        fx = W * 0.125 + i * W * 0.26
        rounded_card(canvas, (fx, H * 0.745, fx + fw, H * 0.875), fill=(255, 255, 255), radius=int(W * 0.02), outline=hx("D8CDB4"))
        draw_text(canvas, a, (fx + fw * 0.06, H * 0.752, fx + fw * 0.94, H * 0.822), font="robotoslab_blk", color=dgreen, align="center", valign="middle")
        draw_text(canvas, b_, (fx + fw * 0.06, H * 0.822, fx + fw * 0.94, H * 0.868), font="lato_b", color=hx("6B5A3A"), align="center", valign="middle", tracking=0.06)
    _band(canvas, W, H, 0.915, 1.0, green, "VIRO • VIROVITICA • HRVATSKA", hx("F3EBD9"), "lato_b", margin=0.05, tracking=0.10)
    return canvas


def c_hep_sign(W, H, sp):
    canvas = vgrad(W, H, hx("0F62B8"), hx("073E7E"))
    d = ImageDraw.Draw(canvas)
    inset = int(W * 0.026)
    d.rounded_rectangle([inset, inset, W - inset, H - inset], radius=int(W * 0.045), outline=(255, 255, 255), width=max(4, int(W * 0.010)))
    rounded_card(canvas, (W * 0.11, H * 0.062, W * 0.89, H * 0.26), fill=(255, 255, 255), radius=int(W * 0.04))
    paste_logo(canvas, load_logo("telekom_energija_posta/hep.svg"), (W * 0.11, H * 0.062, W * 0.89, H * 0.26), pad=0.15)
    draw_text(canvas, "HRVATSKA\nELEKTROPRIVREDA", (W * 0.06, H * 0.295, W * 0.94, H * 0.475), font="barlow_eb", color=(255, 255, 255),
              align="center", valign="middle", step=1.08, tracking=0.02)
    draw_text(canvas, "OPSKRBA ELEKTRIČNOM ENERGIJOM", (W * 0.08, H * 0.49, W * 0.92, H * 0.535), font="barlow_sb", color=hx("CFE6FF"),
              align="center", valign="middle", tracking=0.10)
    bw, bh, by = W * 0.185, H * 0.20, H * 0.585
    for cx in (W * 0.29, W * 0.50, W * 0.71):
        rounded_card(canvas, (cx - bw / 2, by, cx + bw / 2, by + bh), fill=(255, 255, 255), radius=int(W * 0.03), shadow_alpha=120)
        bb.draw_bolt(canvas, cx, by + bh * 0.50, bw * 0.62, bh * 0.62, hx("0A4C99"))
    draw_text(canvas, "SIGURNA OPSKRBA • BRIGA O KUPCMIMA", (W * 0.07, H * 0.805, W * 0.93, H * 0.855), font="barlow_b", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.08)
    draw_text(canvas, "HEP • HEP.HR", (W * 0.10, H * 0.905, W * 0.90, H * 0.955), font="barlow_eb", color=(255, 255, 255),
              align="center", valign="middle", tracking=0.10)
    return canvas


def c_alma_frame(W, H, sp):
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([10, 10, W - 10, H - 10], radius=14, outline=hx("161616"), width=11)
    ft = fit_text("ALMA QUATTRO", "poppins_sb", W * 0.80, H * 0.34, tracking=0.03)
    f = ft["font"]
    total = sum(d.textlength(ch, font=f) for ch in "ALMA QUATTRO") + 0.03 * f.size * 11
    y0, y1 = H * 0.16, H * 0.60
    base = y0 + ((y1 - y0) - ft["vis_h"]) / 2 - ft["vis_top"]
    x = W * 0.5 - total / 2
    for part, col in (("ALMA ", hx("161616")), ("QUATTRO", hx("7B2D8E"))):
        for ch in part:
            d.text((x, base), ch, font=f, fill=col)
            x += d.textlength(ch, font=f) + 0.03 * f.size
    draw_text(canvas, "VANJSKO OGLAŠAVANJE", (W * 0.10, H * 0.64, W * 0.90, H * 0.80), font="poppins_m", color=hx("555555"),
              align="center", valign="middle", tracking=0.22)
    return canvas


CUSTOM = {
    "sq_ljekarna": c_ljekarna,
    "sq_kras": c_kras,
    "sq_hns": c_hns,
    "sq_ledo": c_ledo,
    "sq_co": c_co_busstop,
    "sq_hzpp": c_hzpp,
    "sq_gavrilovic": c_gavrilovic,
    "sq_cedevita": c_cedevita,
    "sq_grobnik": c_grobnik,
    "poster_co": c_co_poster,
    "poster_hac": c_hac_poster,
    "poster_sponsors": c_sponsors_poster,
    "poster_tisak": c_tisak_sign,
    "poster_viro": c_viro_sign,
    "hep_sign": c_hep_sign,
    "frame_alma": c_alma_frame,
}


# =====================================================================================
#  Specs
# =====================================================================================
def S(rfo, out, adv, kind="split", **kw):
    d = dict(rfo=rfo, out=out, advertiser=adv, kind=kind)
    d.update(kw)
    return d


def FAR(rfo, main_out, out, adv=None):
    return dict(rfo=rfo, out=out, advertiser=adv, kind="far", far_from=main_out)


def FARB(rfo, brand_png, out, adv):
    return dict(rfo=rfo, out=out, advertiser=adv, kind="far", far_brand=brand_png)


def specs() -> list[dict]:
    L: list[dict] = []
    # ---------------------------------------------------------------- 2048x1024 main billboards
    L += [
        S("adidas_miami_bb", "hns_reprezentacija_bb1", "HNS – Hrvatska nogometna reprezentacija",
          bg="0A1E46", bg2="061331", logo="odjeca_sport/hrvatska_reprezentacija.png",
          headline="IGRAMO ZA\nHRVATSKU.", head_fg="FFFFFF",
          sub="Hrvatska nogometna reprezentacija\n• Vatreni", sub_fg="FFD84D",
          bar="D71920", bar_text="HNS • HRVATSKA NOGOMETNA REPREZENTACIJA • HNS-CFF.HR"),
        S("american_airlines_bb1", "croatia_airlines_bb1", "Croatia Airlines",
          bg="F2F6FB", bg2="E1EBF6", logo="telekom_energija_posta/croatia_airlines.png", logo_pad=0.07,
          headline="VAŠA VEZA\nS HRVATSKOM.", head_fg="0B2D71",
          sub="Izravni letovi\nprema cijeloj Europi", sub_fg="C8102E",
          bar="0B2D71", bar_h=0.105, bar_text="CROATIA AIRLINES • VAŠA VEZA S HRVATSKOM"),
        S("american_airlines_bb2", "croatia_airlines_bb2", "Croatia Airlines (foto: Dubrovnik)", kind="photo",
          photo="gradovi/dubrovnik_panorama_1.jpg", fx=0.5, fy=0.5,
          overlays=[dict(box=(0, 0, 0.66, 1), color="000000", a0=242, a1=70, dir="left"),
                    dict(box=(0.66, 0, 1, 1), color="000000", a0=70, a1=0, dir="left"),
                    dict(box=(0, 0.68, 1, 1), color="000000", a0=150, a1=0, dir="bottom")],
          headline="LETITE U\nHRVATSKU.", head_box=(0.05, 0.075, 0.61, 0.53),
          sub="Izravni letovi iz Zagreba,\nSplita i Dubrovnika", sub_box=(0.05, 0.555, 0.60, 0.70), sub_fg="FFFFFF",
          logo_card=dict(logo="telekom_energija_posta/croatia_airlines.png", box=(0.05, 0.73, 0.33, 0.865), pad=0.14),
          bar="C8102E", bar_text="CROATIA AIRLINES • CROATIAAIRLINES.COM"),
        S("bofa_miami_bb2", "pbz_bb1", "PBZ – Privredna banka Zagreb",
          bg="F4F6FA", bg2="E3E9F2", logo="banke/pbz.png",
          headline="ZA SVE VAŠE\nPLANOVE.", head_fg="C8102E",
          sub="Privredna banka Zagreb\n• Članica Intesa Sanpaolo grupe", sub_fg="333333",
          bar="C8102E", bar_text="PBZ • PRIVREDNA BANKA ZAGREB • PBZ.HR"),
        S("cadillac_escalade_bb", "volkswagen_bb1", "Volkswagen",
          bg="001E50", bg2="00112E", logo="auto/volkswagen.svg",
          headline="NOVI VOLKSWAGEN\nTOUAREG.", head_fg="FFFFFF",
          sub="Vrhunski SUV za svaki put.", sub_fg="9CD3F5",
          bar="00B0F0", bar_fg="001E50", bar_text="VOLKSWAGEN • VOLKSWAGEN.HR"),
        S("cashapp_miami_bb1", "otp_banka_bb1", "OTP banka",
          bg="00604A", bg2="003D2E", logo="banke/otp_banka_2.png",
          headline="VAŠ NOVAC.\nVAŠA PRAVILA.", head_fg="FFFFFF",
          sub="Otvorite račun online\nu nekoliko minuta.", sub_fg="D7F0E6",
          bar="60B030", bar_fg="06281C", bar_text="OTP BANKA • OTPBANKA.HR"),
        S("cashapp_miami_bb2", "addiko_bank_bb1", "Addiko Bank",
          bg="1B1C3A", bg2="101126", logo="banke/addiko_bank_2.png",
          headline="BANKA BEZ\nKOMPLIKACIJA.", head_fg="FFFFFF",
          sub="Addiko Bank\n• Jednostavno i brzo.", sub_fg="F5A3B0",
          bar="E04050", bar_text="ADDIKO BANK • ADDIKO.HR"),
        S("citibank_miami_bb", "raiffeisen_bb1", "Raiffeisen banka",
          bg="FFE500", bg2="F2D400", logo="banke/raiffeisen.png",
          headline="VIŠE ZA VAS.", head_fg="111111",
          sub="Raiffeisen banka\n• Raiffeisen grupa", sub_fg="111111",
          bar="111111", bar_fg="FFE500", bar_text="RAIFFEISEN BANKA • RAIFFEISEN.HR"),
        S("delta_miami_bb", "jadrolinija_bb1", "Jadrolinija",
          bg="00539F", bg2="00356B", logo="telekom_energija_posta/jadrolinija.svg",
          headline="S VAMA NA\nSVAKI OTOK.", head_fg="FFFFFF",
          sub="Redovite linije prema svim\njadranskim otocima.", sub_fg="CFE6FA",
          bar="C8102E", bar_text="JADROLINIJA • JADROLINIJA.HR"),
        S("e11even_miami_bb", "cockta_bb1", "Cockta",
          bg="143E9C", bg2="0A2258", card=False, logo="hrana_pice/cockta.svg", logo_pad=0.03,
          headline="OSVJEŽENJE\nKOJE TRAJE.", head_fg="FFFFFF",
          sub="Cockta • Originalno piće\nod 1953.", sub_fg="FFD400",
          bar="FFD400", bar_fg="0A2258", bar_h=0.105, bar_text="COCKTA • COCKTA.HR"),
        S("e11even_residences_bb", "karlovacko_bb1", "Karlovačko",
          bg="7A1220", bg2="3B0810", logo="hrana_pice/karlovacko.png",
          headline="PIVO S\nTRADICIJOM.", head_fg="FFFFFF",
          sub="Karlovačko\n• Od 1856. u Karlovcu", sub_fg="E8B54A",
          bar="E8B54A", bar_fg="3B0A10", bar_text="KARLOVAČKO • KARLOVACKO.HR"),
        S("e11even_ultraclub_bb", "badel_1862_bb1", "Badel 1862",
          bg="3A0A16", bg2="1C050B", card=False, logo="hrana_pice/badel_1862.svg", logo_pad=0.06,
          headline="TRADICIJA\nOKUSA OD 1862.", head_fg="F3E3C3",
          sub="Badel 1862 • Vrhunska vina\ni jaka pića", sub_fg="C8A24A",
          bar="C8A24A", bar_fg="2A0810", bar_text="BADEL 1862 • BADEL1862.HR"),
        S("el_zol_1067_bb", "nova_tv_bb1", "Nova TV",
          bg="F4F6FA", bg2="E3E8F1", logo="ostalo/nova_tv.png",
          headline="UVIJEK\nNOVO.", head_fg="E30613",
          sub="Nova TV • Serije, filmovi\ni vijesti svaki dan", sub_fg="222222",
          bar="E30613", bar_text="NOVA TV • NOVATV.HR"),
        S("enterprise_mia_bb1", "konzum_bb1", "Konzum",
          bg="F4F6FA", bg2="E3E9F2", logo="trgovine/konzum_2.png",
          headline="SVE ZA\nVAŠ DOM.", head_fg="D71920",
          sub="Konzum • Trgovine\ndiljem Hrvatske", sub_fg="222222",
          bar="D71920", bar_text="KONZUM • KONZUM.HR"),
        S("enterprise_mia_bb2", "petrol_bb1", "Petrol",
          bg="F4F6FA", bg2="E3E9F2", logo="gorivo/petrol_hrvatska.png",
          headline="UVIJEK NA\nPRAVOM MJESTU.", head_fg="E30613",
          sub="Petrol • Benzinske postaje\ni trgovine", sub_fg="222222",
          bar="E30613", bar_text="PETROL • PETROL.HR"),
        S("ferrari_miami_bb", "rimac_nevera_bb1", "Rimac Automobili",
          bg="121418", bg2="050608", card=False, logo="auto/rimac_automobili.png", logo_tint="FFFFFF", logo_pad=0.04,
          headline="NEVERA.", head_font=F_BLACK, head_fg="FFFFFF",
          sub="1.914 KS • 0–100 KM/H U 1,85 S • 412 KM/H", sub_fg="C8A24A",
          bar="C8A24A", bar_fg="111111", bar_text="RIMAC AUTOMOBILI • ZAGREB • RIMAC-AUTOMOBILI.COM"),
        S("ford_bronco_bb", "toyota_bb1", "Toyota",
          bg="F4F6FA", bg2="E3E9F2", logo="auto/toyota.svg",
          headline="TOYOTA\nRAV4.", head_fg="EB0A1E",
          sub="Hibridni SUV spreman\nza svaku avanturu.", sub_fg="222222",
          bar="EB0A1E", bar_text="TOYOTA • TOYOTA.HR"),
        S("ford_bronco_bb_far_2", "skoda_bb1", "Škoda Auto",
          bg="F4F6FA", bg2="E3E9F2", logo="auto/skoda.svg",
          headline="JEDNOSTAVNO\nGENIJALNO.", head_fg="107C3E",
          sub="Škoda Auto\n• Nova Octavia i Superb", sub_fg="222222",
          bar="3B9A2C", bar_text="ŠKODA • SKODA.HR"),
        S("goodyear_bb", "ina_bb1", "INA",
          bg="005EB8", bg2="003C7D", logo="gorivo/ina.png",
          headline="ENERGIJA ZA\nSVAKI DAN.", head_fg="FFFFFF",
          sub="INA • Goriva, plin\ni električna energija", sub_fg="CFE6FF",
          bar="00A3E0", bar_text="INA • INA.HR"),
        S("gucci_bb", "htz_plitvice_bb1", "HTZ – Hrvatska turistička zajednica (foto: Plitvička jezera)", kind="photo",
          photo="priroda/plitvicka_jezera_1.jpg", fx=0.5, fy=0.55,
          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=85, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=85, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=150, a1=0, dir="bottom")],
          headline="HRVATSKA.\nPUNIJA ŽIVOTA.", head_box=(0.05, 0.115, 0.68, 0.635), head_step=1.02,
          sub="Croatia Full of Life\nwww.croatia.hr", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),
        S("hard_rock_guitar_bb", "hpb_bb1", "HPB – Hrvatska poštanska banka",
          bg="24262C", bg2="101114", logo="banke/hpb.png",
          headline="SIGURNA LUKA\nZA VAŠ NOVAC.", head_fg="FFFFFF",
          sub="Hrvatska poštanska banka\n• hpb.hr", sub_fg="F5A3A3",
          bar="C8102E", bar_text="HPB • HRVATSKA POŠTANSKA BANKA • HPB.HR"),
        S("honda_anime_bb", "hyundai_bb1", "Hyundai",
          bg="002C5F", bg2="001B3D", logo="auto/hyundai.svg",
          headline="VOZITE\nNAPRIJED.", head_fg="FFFFFF",
          sub="Hyundai • Nova generacija modela", sub_fg="9FD9F0",
          bar="00AAD2", bar_fg="00203F", bar_h=0.125, bar_text="HYUNDAI • HYUNDAI.HR"),
        S("jackson_health_bb1", "hzjz_bb1", "HZJZ – Hrvatski zavod za javno zdravstvo",
          bg="EAF6EF", bg2="D8EEE2", logo_draw="hzjz",
          headline="ČUVAJTE SVOJE\nZDRAVLJE.", head_fg="006B3C",
          sub="Redoviti pregledi i cijepljenje\n• Prevencija je najbolji lijek", sub_fg="222222",
          bar="007A3D", bar_text="HZJZ • HRVATSKI ZAVOD ZA JAVNO ZDRAVSTVO • HZJZ.HR"),
        S("jackson_health_bb2", "dm_bb1", "dm drogerie markt",
          bg="F4F8FD", bg2="E2EDF9", logo="trgovine/dm.png",
          headline="SVE ZA LJEPOTU\nI ZDRAVLJE.", head_fg="005CA9",
          sub="dm • Drogerije\ns najboljim savjetima", sub_fg="222222",
          bar="005CA9", bar_h=0.125, bar_text="DM • DM.HR"),
        S("jackson_health_bb3", "mup_sigurnost_bb1", "MUP RH – sigurnost u prometu",
          bg="003C8F", bg2="00265E", logo="flags/mup_rh.png",
          headline="ALKOHOL I VOLAN\nNE IDU ZAJEDNO.", head_fg="FFFFFF",
          sub="MUP RH • Poštujte prometne propise.\nSačuvajte živote.", sub_fg="FFD100",
          bar="FFD100", bar_fg="00265E", bar_h=0.125, bar_text="MUP RH • SIGURNOST U PROMETU • MUP.HR"),
        S("lime_miami_bb", "spar_bb1", "SPAR Hrvatska",
          bg="007A3D", bg2="004D26", logo="trgovine/spar_hrvatska.png",
          headline="SVAKI DAN\nSVJEŽE.", head_fg="FFFFFF",
          sub="SPAR • Supermarketi i Interspar", sub_fg="D9F2E0",
          bar="FFFFFF", bar_fg="006B35", bar_text="SPAR • SPAR.HR"),
        S("liv_miami_bb", "telemach_bb1", "Telemach Hrvatska",
          bg="101B4C", bg2="070D26", logo="telekom_energija_posta/telemach_hrvatska.svg",
          headline="INTERNET\nKOJI LETI.", head_fg="FFD100",
          sub="Telemach • Internet, televizija\ni mobilna telefonija", sub_fg="E6ECFF",
          bar="FFD100", bar_fg="101B4C", bar_text="TELEMACH • TELEMACH.HR"),
        S("miami_dolphins_bb", "hajduk_bb1", "HNK Hajduk Split",
          bg="F4F6FA", bg2="E3E9F2", logo="odjeca_sport/hnk_hajduk.png",
          headline="PONOS\nDALMACIJE.", head_fg="1E4E9C",
          sub="HNK Hajduk Split • Od 1911.", sub_fg="222222",
          bar="1E4E9C", bar_text="HNK HAJDUK SPLIT • HAJDUK.HR"),
        S("miami_fm_bb", "rtl_bb1", "RTL Hrvatska",
          bg="141C2E", bg2="0A0F1C", logo="ostalo/rtl_hrvatska.svg",
          headline="UVIJEK UŽIVO.", head_fg="FFFFFF",
          sub="RTL Hrvatska • Vijesti, serije i zabava", sub_fg="C9D4EA",
          bar="E30613", bar_h=0.125, bar_text="RTL • RTL.HR"),
        S("miami_heat_bb1", "cedevita_bb1", "Cedevita",
          bg="F0600C", bg2="C84300", logo="hrana_pice/cedevita.png",
          headline="SNAGA ZA\nSVAKI DAN.", head_fg="FFFFFF",
          sub="Cedevita • Vitaminski napitak\npunog okusa", sub_fg="FFEBDA",
          bar="FFFFFF", bar_fg="E85500", bar_text="CEDEVITA • CEDEVITA.HR"),
        S("miami_police_recruit_bb", "mup_policija_bb1", "MUP RH – Policija",
          bg="0B3C8C", bg2="061F4E", logo="flags/policija_rh.png",
          headline="POSTANITE\nPOLICAJAC.", head_fg="FFFFFF",
          sub="Policijska akademija\n• Prijave su otvorene", sub_fg="FFD100",
          bar="FFD100", bar_fg="061F4E", bar_text="MUP RH • POLICIJA.HR"),
        S("morgan_and_morgan_bb1", "hrvatska_posta_bb1", "Hrvatska pošta",
          bg="FFE100", bg2="F5CF00", logo="telekom_energija_posta/hrvatska_posta.svg",
          headline="VAŠA POŠTA.\nVAŠA ADRESA.", head_fg="111111",
          sub="Hrvatska pošta • Pisma, paketi\ni financijske usluge", sub_fg="222222",
          bar="111111", bar_fg="FFE100", bar_text="HRVATSKA POŠTA • POSTA.HR"),
        S("morgan_and_morgan_bb3", "htz_zlatni_rat_bb1", "HTZ – Hrvatska turistička zajednica (foto: Zlatni rat)", kind="photo",
          photo="more_otoci/brac_zlatni_rat_2.jpg", fx=0.5, fy=0.5,
          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=95, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=95, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=140, a1=0, dir="bottom")],
          headline="ZLATNI RAT.\nODMOR IZ SNOVA.", head_box=(0.05, 0.115, 0.66, 0.635), head_step=1.02,
          sub="Brač • Hrvatska\nCroatia Full of Life", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),
        S("morgan_and_morgan_es", "htz_dubrovnik_bb1", "HTZ – Hrvatska turistička zajednica (foto: Dubrovnik)", kind="photo",
          photo="gradovi/dubrovnik_zidine_1.jpg", fx=0.5, fy=0.55,
          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=95, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=95, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=140, a1=0, dir="bottom")],
          headline="DUBROVNIK.\nGRAD KOJI OČARAVA.", head_box=(0.05, 0.115, 0.67, 0.635), head_step=1.02,
          sub="Dubrovačke zidine\nCroatia Full of Life", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),
        S("nike_just_do_it_bb", "dinamo_bb1", "GNK Dinamo",
          bg="0B2D71", bg2="061A47", logo="odjeca_sport/gnk_dinamo_2.png",
          headline="VIŠE OD KLUBA.", head_fg="FFFFFF",
          sub="GNK Dinamo Zagreb • Od 1945.", sub_fg="FFD100",
          bar="FFD100", bar_fg="0B2D71", bar_h=0.125, bar_text="GNK DINAMO • GNK-DINAMO.HR"),
        S("nike_miami_billboard", "hoo_bb1", "HOO – Hrvatski olimpijski odbor",
          bg="0E1B33", bg2="060C1A", logo="odjeca_sport/hoo.png",
          headline="ZA\nHRVATSKU.", head_fg="FFFFFF",
          sub="Hrvatski olimpijski odbor\n• Hrvatska olimpijska ekipa", sub_fg="FFD100",
          bar="E30613", bar_text="HOO • HOO.HR"),
        S("pollo_tropical_bb1", "podravka_bb1", "Podravka",
          bg="D71920", bg2="9E0E18", logo="hrana_pice/podravka.svg",
          headline="OKUS\nDOMA.", head_fg="FFFFFF",
          sub="Podravka • Više od 80 godina\ntradicije", sub_fg="FFE0B0",
          bar="7A0B14", bar_h=0.105, bar_text="PODRAVKA • PODRAVKA.HR"),
        S("pollo_tropical_bb2", "zvijezda_bb1", "Zvijezda",
          bg="0E6B3A", bg2="074222", logo="hrana_pice/zvijezda.png",
          headline="ZVIJEZDA NA\nVAŠEM STOLU.", head_fg="FFFFFF",
          sub="Zvijezda • Ulja, namazi\ni začini", sub_fg="D9F2E0",
          bar="FFFFFF", bar_fg="0E6B3A", bar_text="ZVIJEZDA • ZVIJEZDA.HR"),
        S("pollo_tropical_bb3", "vindija_bb1", "Vindija",
          bg="D00000", bg2="8E0000", logo="hrana_pice/vindija.png",
          headline="VRLO DOBRO!", head_font=F_BLACK, head_fg="FFFFFF",
          sub="Vindija • Mesne prerađevine\ni mliječni proizvodi", sub_fg="FFE0E0",
          bar="FFFFFF", bar_fg="D00000", bar_text="VINDIJA • VINDIJA.HR"),
        S("popeyes_bb", "dukat_bb1", "Dukat",
          bg="0050A8", bg2="00306E", logo="hrana_pice/dukat.png",
          headline="SVJEŽE\nSVAKI DAN.", head_fg="FFFFFF",
          sub="Dukat • Mlijeko, jogurti i sirevi", sub_fg="CFE6FF",
          bar="FFFFFF", bar_fg="0050A8", bar_text="DUKAT • DUKAT.HR"),
        S("porsche_911_bb", "porsche_bb1", "Porsche",
          bg="111317", bg2="07080A", logo="auto/porsche.png",
          headline="PORSCHE 911.", head_fg="FFFFFF",
          sub="Sportski automobil iz snova.\nPorsche centar Zagreb.", sub_fg="D0D4DC",
          bar="B12B28", bar_text="PORSCHE • PORSCHE.HR"),
        S("publix_miami_bb", "studenac_bb1", "Studenac Market",
          bg="F5F8F2", bg2="E6EFE0", logo="trgovine/studenac.svg",
          headline="UVIJEK U\nSUSJEDSTVU.", head_fg="007A3D",
          sub="Studenac Market\n• Trgovine diljem Hrvatske", sub_fg="222222",
          bar="FF6D00", bar_text="STUDENAC • STUDENAC.HR"),
        S("spirit_fll_bb", "lidl_bb1", "Lidl Hrvatska",
          bg="0050AA", bg2="002E6B", logo="trgovine/lidl_hrvatska.png",
          headline="PAMETNA KUPNJA\nSVAKI DAN.", head_fg="FFFFFF",
          sub="Lidl • Svježe namirnice\npo najboljim cijenama", sub_fg="FFF27A",
          bar="FFF000", bar_fg="00449A", bar_text="LIDL • LIDL.HR"),
        S("sprite_miami_bb", "jamnica_bb1", "Jamnica",
          bg="0068B4", bg2="003E78", logo="hrana_pice/jamnica.png",
          headline="OKUS PRAVE\nPRIRODE.", head_fg="FFFFFF",
          sub="Jamnica • Prirodna mineralna\nvoda od 1828.", sub_fg="CFE9FF",
          bar="FFD100", bar_fg="00305E", bar_h=0.105, bar_text="JAMNICA • JAMNICA.HR"),
        S("starbucks_miami_bb", "franck_bb1", "Franck",
          bg="8C1D2F", bg2="5A1020", logo="hrana_pice/franck.png", card_w=0.27, card_h=0.46, logo_scale=0.72,
          headline="UŽIVAJTE\nU OKUSU.", head_fg="FFFFFF",
          sub="Franck • Kave, čajevi\ni grickalice od 1892.", sub_fg="FFD9A0",
          bar="003C71", bar_text="FRANCK • FRANCK.HR"),
        S("supreme_miami_bb", "crveni_kriz_bb1", "Hrvatski Crveni križ",
          bg="1E1E1E", bg2="0C0C0C", logo="ostalo/hrvatski_crveni_kriz.svg", logo_pad=0.06,
          headline="DARUJTE KRV.", head_font=F_BLACK, head_fg="FFFFFF",
          sub="Svaka kap spašava život.\nHrvatski Crveni križ", sub_fg="FF9E9E",
          bar="C8102E", bar_text="HRVATSKI CRVENI KRIŽ • HCK.HR"),
        S("td_bank_ai_bb", "erste_bb1", "Erste banka",
          bg="0069B4", bg2="004080", logo="banke/erstebank.svg",
          headline="BANKARSTVO\nBUDUĆNOSTI.", head_fg="FFFFFF",
          sub="George • Erste banka\n• Bankarstvo kakvo želite", sub_fg="D6EBFF",
          bar="FFFFFF", bar_fg="00539F", bar_h=0.125, bar_text="ERSTE BANKA • ERSTEBANK.HR"),
        S("telemundo_51_bb", "hrt_bb1", "HRT – Hrvatska radiotelevizija",
          bg="004A99", bg2="002B63", logo="ostalo/hrt_2.png",
          headline="UVIJEK\nUZ VAS.", head_fg="FFFFFF",
          sub="HRT • Hrvatska radiotelevizija\n• Vijesti, sport i zabava", sub_fg="CFE6FF",
          bar="E30613", bar_text="HRT • HRT.HR"),
        S("the_collection_bb1", "premium_auto_bb1", "Premium auto izlog (Audi, Porsche, Volvo, Volkswagen)", kind="collection",
          bg="0F1320", bg2="070A12", headline="VRHUNSKI AUTOMOBILI.", head_fg="FFFFFF",
          sub="Odabrani modeli vodećih svjetskih marki", sub_fg="C8A24A",
          logos=["auto/audi.svg", "auto/porsche.png", "auto/volvo.svg", "auto/volkswagen.svg"],
          bar="C8A24A", bar_fg="0F1320", bar_text="AUDI • PORSCHE • VOLVO • VOLKSWAGEN • OVLAŠTENI PRODAVAČI"),
        S("the_collection_bb2", "auto_izlog_bb2", "Auto izlog (Kia, Ford, Peugeot, Opel)", kind="collection",
          bg="F4F6FA", bg2="E2E8F1", headline="NOVI AUTOMOBILI PO VAŠOJ MJERI.", head_fg="14213D",
          sub="Kia • Ford • Peugeot • Opel — ovlašteni prodavači i servisi", sub_fg="C8102E",
          logos=["auto/kia_logo.svg", "auto/ford.svg", "auto/peugeot.svg", "auto/opel.svg"],
          bar="14213D", bar_fg="FFFFFF", bar_text="KIA • FORD • PEUGEOT • OPEL • OVLAŠTENI PRODAVAČI"),
        S("ubereats_miami_bb", "tommy_bb1", "Tommy",
          bg="E30613", bg2="9E0209", logo_draw="tommy", card=False, logo_pad=0.06,
          headline="TOMMY.\nVAŠ SUSJED.", head_fg="FFFFFF",
          sub="Tommy • Svježe namirnice\ni najbolje cijene", sub_fg="FFE0E0",
          bar="FFFFFF", bar_fg="E30613", bar_text="TOMMY • TOMMY.HR"),
        S("university_of_miami_bb", "koncar_bb1", "Končar",
          bg="005EB8", bg2="003A78", logo="ostalo/koncar.svg",
          headline="GRADIMO\nBUDUĆNOST.", head_fg="FFFFFF",
          sub="Končar • Industrijska rješenja\ni inovacije od 1921.", sub_fg="CFE6FF",
          bar="FFD100", bar_fg="00306B", bar_text="KONČAR • KONCAR.HR"),
    ]

    # ---------------------------------------------------------------- far LODs (1/8 downscales)
    L += [
        FAR("adidas_miami_bb_far_1", "hns_reprezentacija_bb1", "hns_reprezentacija_bb1_far_1"),
        FAR("american_airlines_bb1_far_1", "croatia_airlines_bb1", "croatia_airlines_bb1_far_1"),
        FAR("american_airlines_bb2_far_1", "croatia_airlines_bb2", "croatia_airlines_bb2_far_1"),
        FARB("bofa_miami_bb1_far_1", "zaba_billboard.png", "zaba_bb1_far_1", "ZABA – Zagrebačka banka (glavni billboard u brands/zaba_billboard)"),
        FAR("bofa_miami_bb2_far_1", "pbz_bb1", "pbz_bb1_far_1"),
        FAR("cadillac_escalade_bb_far_1", "volkswagen_bb1", "volkswagen_bb1_far_1"),
        FAR("cashapp_miami_bb1_far_1", "otp_banka_bb1", "otp_banka_bb1_far_1"),
        FAR("cashapp_miami_bb2_far_1", "addiko_bank_bb1", "addiko_bank_bb1_far_1"),
        FAR("citibank_miami_bb_far_1", "raiffeisen_bb1", "raiffeisen_bb1_far_1"),
        FAR("delta_miami_bb_far_1", "jadrolinija_bb1", "jadrolinija_bb1_far_1"),
        FAR("e11even_miami_bb_far_1", "cockta_bb1", "cockta_bb1_far_1"),
        FAR("el_zol_1067_bb_far_1", "nova_tv_bb1", "nova_tv_bb1_far_1"),
        FAR("enterprise_mia_bb1_far_1", "konzum_bb1", "konzum_bb1_far_1"),
        FAR("enterprise_mia_bb2_far_1", "petrol_bb1", "petrol_bb1_far_1"),
        FAR("ferrari_miami_bb_far_1", "rimac_nevera_bb1", "rimac_nevera_bb1_far_1"),
        FAR("ford_bronco_bb_far_1", "toyota_bb1", "toyota_bb1_far_1"),
        FAR("hard_rock_guitar_bb_far_1", "hpb_bb1", "hpb_bb1_far_1"),
        FAR("miami_dolphins_bb_far_1", "hajduk_bb1", "hajduk_bb1_far_1"),
        FAR("miami_heat_bb1_far_1", "cedevita_bb1", "cedevita_bb1_far_1"),
        FAR("morgan_and_morgan_bb1_far_1", "hrvatska_posta_bb1", "hrvatska_posta_bb1_far_1"),
        FAR("morgan_and_morgan_bb3_far_1", "htz_zlatni_rat_bb1", "htz_zlatni_rat_bb1_far_1"),
        FAR("morgan_and_morgan_es_far_1", "htz_dubrovnik_bb1", "htz_dubrovnik_bb1_far_1"),
        FAR("nike_miami_billboard_far_1", "hoo_bb1", "hoo_bb1_far_1"),
        FAR("pollo_tropical_bb1_far_1", "podravka_bb1", "podravka_bb1_far_1"),
        FAR("pollo_tropical_bb2_far_1", "zvijezda_bb1", "zvijezda_bb1_far_1"),
        FAR("pollo_tropical_bb3_far_1", "vindija_bb1", "vindija_bb1_far_1"),
        FAR("porsche_911_bb_far_1", "porsche_bb1", "porsche_bb1_far_1"),
        FAR("publix_miami_bb_far_1", "studenac_bb1", "studenac_bb1_far_1"),
        FAR("spirit_fll_bb_far_1", "lidl_bb1", "lidl_bb1_far_1"),
        FAR("sprite_miami_bb_far_1", "jamnica_bb1", "jamnica_bb1_far_1"),
        FAR("sprite_miami_bb_far_2", "jamnica_bb1", "jamnica_bb1_far_2"),
        FAR("starbucks_miami_bb_far_1", "franck_bb1", "franck_bb1_far_1"),
        FAR("supreme_miami_bb_far_1", "crveni_kriz_bb1", "crveni_kriz_bb1_far_1"),
        FAR("telemundo_51_bb_far_1", "hrt_bb1", "hrt_bb1_far_1"),
        FAR("the_collection_bb1_far_1", "premium_auto_bb1", "premium_auto_bb1_far_1"),
        FAR("the_collection_bb2_far_1", "auto_izlog_bb2", "auto_izlog_bb2_far_1"),
        FARB("tmobile_5g_bb1_far_1", "ht_billboard.png", "ht_bb1_far_1", "HT – Hrvatski Telekom (glavni billboard u brands/ht_billboard)"),
        FARB("tmobile_5g_bb2_far_1", "a1_billboard.png", "a1_bb1_far_1", "A1 Hrvatska (glavni billboard u brands/a1_billboard)"),
        FAR("ubereats_miami_bb_far_1", "tommy_bb1", "tommy_bb1_far_1"),
        FAR("university_of_miami_bb_far_1", "koncar_bb1", "koncar_bb1_far_1"),
    ]

    # ---------------------------------------------------------------- 512x512 busstop ads
    L += [
        S("cvs_pharmacy_busstop_ad", "ljekarna_busstop", "Ljekarna", kind="sq_ljekarna"),
        S("dunkin_iced_coffee_busstop_ad", "kras_busstop", "Kraš", kind="sq_kras"),
        S("inter_miami_busstop_ad", "hns_busstop", "HNS – Hrvatska nogometna reprezentacija", kind="sq_hns"),
        S("miami_dolphins_busstop_ad", "ledo_busstop", "Ledo", kind="sq_ledo"),
        S("rolex_ad_1", "croatia_osiguranje_busstop", "Croatia osiguranje", kind="sq_co"),
        S("rolex_ad_2", "hzpp_busstop", "HŽ Putnički prijevoz", kind="sq_hzpp"),
        S("wawa_hoagies_busstop_ad", "gavrilovic_busstop", "Gavrilović", kind="sq_gavrilovic"),
    ]
    # ---------------------------------------------------------------- 1024x1024
    L += [
        S("miami_heat_busstop_ad", "cedevita_busstop", "Cedevita", kind="sq_cedevita"),
        S("hms_dragway_entrance_sign", "autodrom_grobnik_sign", "Automotodrom Grobnik", kind="sq_grobnik"),
    ]
    # ---------------------------------------------------------------- 1024x512 road billboards + track banner
    L += [
        S("e11even_road_bb", "ozujsko_road_bb", "Ožujsko",
          bg="7A0C14", bg2="3B0509", logo="hrana_pice/ozujsko.svg", card_w=0.27, card_h=0.58,
          headline="SLAVI SE\nS OŽUJSKIM.", head_fg="FFFFFF",
          sub="Hrvatsko pivo od 1892.", sub_fg="E8B54A",
          bar="E8B54A", bar_fg="2A060A", bar_h=0.12, sub_h=0.20, bar_text="OŽUJSKO • OZUJSKO.HR"),
        S("hms_rolex_track_banner", "ina_track_banner", "INA",
          bg="005EB8", bg2="003C7D", logo="gorivo/ina.png", card_w=0.27, card_h=0.52,
          headline="POKREĆE\nHRVATSKU.", head_fg="FFFFFF",
          sub="Energija za svaki dan.", sub_fg="CFE6FF",
          bar="00A3E0", bar_fg="FFFFFF", bar_h=0.12, sub_h=0.20, bar_text="INA • INA.HR"),
        S("liv_miami_road_bb", "htz_hvar_road_bb", "HTZ – Hrvatska turistička zajednica (foto: Hvar)", kind="photo",
          photo="more_otoci/hvar_grad_1.jpg", fx=0.5, fy=0.55,
          overlays=[dict(box=(0, 0, 0.66, 1), color="000000", a0=240, a1=80, dir="left"),
                    dict(box=(0.66, 0, 1, 1), color="000000", a0=80, a1=0, dir="left")],
          headline="ODMOR POČINJE\nOVDJE.", head_box=(0.05, 0.085, 0.64, 0.555), head_step=1.03,
          sub="Hrvatska\nCroatia Full of Life", sub_box=(0.05, 0.575, 0.47, 0.745), sub_fg="FFD84D",
          htz_mark=(0.05, 0.775, 0.44, 0.925)),
    ]
    # ---------------------------------------------------------------- 2048x2048 posters & signs
    L += [
        S("hms_geico_billboard_left", "croatia_osiguranje_poster", "Croatia osiguranje", kind="poster_co"),
        S("hms_geico_billboard_right", "hrvatske_autoceste_poster", "Hrvatske autoceste (HAC)", kind="poster_hac"),
        S("hms_sponsor_billboard_left", "sponsor_jamnica_cockta", "Jamnica + Cockta (službeni partneri)", kind="poster_sponsors",
          logos=["hrana_pice/jamnica.png", "hrana_pice/cockta.svg"], footer="JAMNICA • COCKTA • HRVATSKI OKUSI"),
        S("hms_sponsor_billboard_right", "sponsor_ozujsko_ina", "Ožujsko + INA (službeni partneri)", kind="poster_sponsors",
          logos=["hrana_pice/ozujsko.svg", "gorivo/ina.png"], footer="OŽUJSKO • INA • HRVATSKI PARTNERI"),
        S("seven_eleven_road_sign", "tisak_road_sign", "Tisak", kind="poster_tisak"),
        S("us_sugar_road_sign", "viro_road_sign", "Viro (šećer)", kind="poster_viro"),
    ]
    # ---------------------------------------------------------------- 1024x2048 vertical road sign
    L += [
        S("fpl_road_sign", "hep_road_sign", "HEP – Hrvatska elektroprivreda", kind="hep_sign"),
    ]
    # ---------------------------------------------------------------- 512x256 frame
    L += [
        S("outfront_media_frame", "alma_quattro_frame", "Alma Quattro (vanjsko oglašavanje)", kind="frame_alma"),
    ]
    # =====================================================================================
    #  Brand-matched typography + varied ad layouts
    #  (breaks the old "Arial Bold + white logo card left + text right + colour bar" template)
    # =====================================================================================
    import brand_fonts as _bf
    # layout / colour overrides keyed by output name
    PLAN = {
        # --- sport / telecom / retail / banks
        "hns_reprezentacija_bb1": dict(layout="band", band="0A1E46", band_line="D71920", bg="F4F6FA", bg2="E3E9F2",
                                        head_fg="0A1E46", sub_fg="D71920", card=False, logo_w=0.26, logo_h=0.74, head_tracking=0.0),
        "croatia_airlines_bb1": dict(layout="split_r"),
        "pbz_bb1": dict(layout="center", card=False, logo_w=0.46, logo_h=0.32, bg="F7F5F2", bg2="EDE7E0"),
        "volkswagen_bb1": dict(layout="center", card=False, logo_tint="FFFFFF", logo_w=0.24, logo_h=0.40, logo_y=0.04),
        "otp_banka_bb1": dict(layout="split_r", card=False, logo_tint="FFFFFF"),
        "addiko_bank_bb1": dict(layout="center", card=False, logo_w=0.50, logo_h=0.26, logo_y=0.06),
        "raiffeisen_bb1": dict(layout="band", band="FFE500", band_line="111111", bg="161616", bg2="0B0B0B",
                               head_fg="FFFFFF", sub_fg="FFE500", card=False, logo_w=0.34, logo_h=0.70),
        "cockta_bb1": dict(layout="center", card=False, logo_w=0.50, logo_h=0.42, logo_y=0.02),
        "karlovacko_bb1": dict(layout="split_r", head_tracking=0.0),
        "badel_1862_bb1": dict(layout="center", card=False, logo_w=0.50, logo_h=0.30, logo_y=0.04, head_tracking=0.04),
        "nova_tv_bb1": dict(layout="band", band="E30613", band_line="FFD100", bg="F4F6FA", bg2="E3E8F1",
                            logo_tint="FFFFFF", card=False, logo_w=0.16, logo_h=0.74, head_fg="E30613", sub_fg="222222"),
        "konzum_bb1": dict(layout="center", card=False, logo_w=0.50, logo_h=0.34, logo_y=0.03),
        "petrol_bb1": dict(layout="split_r", logo_w=0.30),
        "rimac_nevera_bb1": dict(layout="center", card=False, logo_tint="FFFFFF", logo_w=0.46, logo_h=0.30, logo_y=0.04, head_tracking=0.06),
        "toyota_bb1": dict(layout="split", card=False, logo_pad=0.06),
        "skoda_bb1": dict(layout="split_r", card=False, logo_pad=0.07),
        "ina_bb1": dict(layout="center", card=True, logo_w=0.42, logo_h=0.36, logo_y=0.02, logo_pad=0.10),
        "hpb_bb1": dict(layout="split_r"),
        "hyundai_bb1": dict(layout="band", band="FFFFFF", band_line="00AAD2", bg="002C5F", bg2="001B3D",
                            head_fg="FFFFFF", sub_fg="9FD9F0", card=False, logo_w=0.30, logo_h=0.56),
        "dm_bb1": dict(layout="band", band="FFFFFF", band_line="FFD700", bg="005CA9", bg2="004887",
                       head_fg="FFFFFF", sub_fg="FFF27A", card=False, logo_w=0.26, logo_h=0.80),
        "spar_bb1": dict(layout="center", card=True, logo_w=0.42, logo_h=0.36, logo_pad=0.12),
        "telemach_bb1": dict(layout="split_r", card=False, logo_tint="FFFFFF", logo_pad=0.06),
        "hajduk_bb1": dict(layout="split", card=True),
        "cedevita_bb1": dict(layout="center", card=True, logo_w=0.40, logo_h=0.34, logo_pad=0.14),
        "hrvatska_posta_bb1": dict(layout="center", card=False, logo_w=0.46, logo_h=0.34, logo_y=0.03),
        "dinamo_bb1": dict(layout="band", band="0B2D71", band_line="FFD100", bg="F4F6FA", bg2="E3E9F2",
                           head_fg="0B2D71", sub_fg="222222", card=False, logo_w=0.18, logo_h=0.80),
        "hoo_bb1": dict(layout="center", card=False, logo_w=0.34, logo_h=0.38, logo_y=0.02),
        "podravka_bb1": dict(layout="split", card=True),
        "zvijezda_bb1": dict(layout="split_r", card=True),
        "vindija_bb1": dict(layout="center", card=True, logo_w=0.44, logo_h=0.34, logo_pad=0.12),
        "dukat_bb1": dict(layout="split", card=True),
        "porsche_bb1": dict(layout="split", card=False, logo_pad=0.05),
        "studenac_bb1": dict(layout="split", card=True),
        "lidl_bb1": dict(layout="band", band="0050AA", band_line="E60A14", bg="F4F6FA", bg2="E3E9F2",
                         head_fg="0050AA", sub_fg="222222", card=False, logo_w=0.22, logo_h=0.86),
        "jamnica_bb1": dict(layout="split_r", card=True),
        "franck_bb1": dict(layout="split", card=True),
        "crveni_kriz_bb1": dict(layout="center", card=True, logo_w=0.42, logo_h=0.34, logo_pad=0.10),
        "erste_bb1": dict(layout="band", band="FFFFFF", band_line="FFFFFF", bg="0069B4", bg2="004A8A",
                          head_fg="FFFFFF", sub_fg="D6EBFF", card=False, logo_w=0.34, logo_h=0.54, band_h=0.38),
        "hrt_bb1": dict(layout="split", card=True),
        "tommy_bb1": dict(layout="center", card=False, logo_draw="tommy", logo_w=0.48, logo_h=0.34, logo_y=0.03),
        "koncar_bb1": dict(layout="split_r", card=True),
        "ozujsko_road_bb": dict(layout="split", card=True),
        "ina_track_banner": dict(layout="split", card=True),
        # photo billboards: elegant tourism typography
        "croatia_airlines_bb2": dict(head_font="lato_b", sub_font="lato_r"),
        "htz_plitvice_bb1": dict(head_font="playfair_xb", sub_font="mont_sb", head_tracking=0.0),
        "htz_zlatni_rat_bb1": dict(head_font="playfair_xb", sub_font="mont_sb"),
        "htz_dubrovnik_bb1": dict(head_font="playfair_xb", sub_font="mont_sb"),
        "htz_hvar_road_bb": dict(head_font="playfair_xb", sub_font="mont_sb"),
        # collections
        "premium_auto_bb1": dict(head_font="inter_b", sub_font="inter_sb", sub_tracking=0.03),
        "auto_izlog_bb2": dict(head_font="inter_b", sub_font="inter_sb", sub_tracking=0.02),
    }
    # font overrides where the brand's real advertising face differs from the default pick
    FONT_OVR = {
        "hns_reprezentacija_bb1": dict(head_font="russo", sub_font="barlow_b", bar_font="barlow_b"),
        "croatia_airlines_bb1": dict(head_font="lato_b", sub_font="lato_r"),
        "pbz_bb1": dict(head_font="mont_b", sub_font="mont_m"),
        "volkswagen_bb1": dict(head_font="outfit_b", sub_font="outfit_m"),
        "otp_banka_bb1": dict(head_font="rubik_b", sub_font="rubik_m"),
        "addiko_bank_bb1": dict(head_font="poppins_b", sub_font="poppins_m"),
        "raiffeisen_bb1": dict(head_font="mont_xb", sub_font="mont_sb"),
        "jadrolinija_bb1": dict(head_font="outfit_b", sub_font="outfit_m"),
        "cockta_bb1": dict(head_font="pacifico", sub_font="poppins_sb"),
        "karlovacko_bb1": dict(head_font="librebask_b", sub_font="librebask_i"),
        "badel_1862_bb1": dict(head_font="cinzel_b", sub_font="librebask_i"),
        "nova_tv_bb1": dict(head_font="mont_xb", sub_font="mont_m"),
        "konzum_bb1": dict(head_font="poppins_xb", sub_font="poppins_sb"),
        "petrol_bb1": dict(head_font="kanit_eb", sub_font="kanit_sb"),
        "rimac_nevera_bb1": dict(head_font="spacegrotesk_b", sub_font="spacegrotesk_m"),
        "toyota_bb1": dict(head_font="inter_b", sub_font="inter_r"),
        "skoda_bb1": dict(head_font="barlow_b", sub_font="barlow_sb"),
        "ina_bb1": dict(head_font="barlow_blk", sub_font="barlow_sb"),
        "hpb_bb1": dict(head_font="playfair_b", sub_font="lato_b"),
        "hyundai_bb1": dict(head_font="spacegrotesk_b", sub_font="spacegrotesk_m"),
        "dm_bb1": dict(head_font="nunito_xb", sub_font="nunito_b"),
        "spar_bb1": dict(head_font="barlow_eb", sub_font="barlow_sb"),
        "telemach_bb1": dict(head_font="archivo_blk", sub_font="inter_b"),
        "hajduk_bb1": dict(head_font="saira_c_blk", sub_font="barlow_b"),
        "cedevita_bb1": dict(head_font="baloo2_xb", sub_font="nunito_b"),
        "hrvatska_posta_bb1": dict(head_font="mont_b", sub_font="mont_m"),
        "dinamo_bb1": dict(head_font="archivo_blk", sub_font="inter_sb"),
        "hoo_bb1": dict(head_font="righteous", sub_font="barlow_b"),
        "podravka_bb1": dict(head_font="breeserif", sub_font="breeserif"),
        "zvijezda_bb1": dict(head_font="robotoslab_blk", sub_font="lato_b"),
        "vindija_bb1": dict(head_font="russo", sub_font="barlow_b"),
        "dukat_bb1": dict(head_font="poppins_xb", sub_font="poppins_sb"),
        "porsche_bb1": dict(head_font="oswald_b", sub_font="barlow_sb"),
        "studenac_bb1": dict(head_font="rubik_b", sub_font="rubik_m"),
        "lidl_bb1": dict(head_font="barlow_c_eb", sub_font="barlow_sb"),
        "jamnica_bb1": dict(head_font="yeseva", sub_font="poppins_sb"),
        "franck_bb1": dict(head_font="dmserif", sub_font="playfair_r"),
        "crveni_kriz_bb1": dict(head_font="mont_xb", sub_font="mont_m"),
        "erste_bb1": dict(head_font="outfit_b", sub_font="outfit_m"),
        "hrt_bb1": dict(head_font="lato_b", sub_font="lato_r"),
        "tommy_bb1": dict(head_font="poppins_xb", sub_font="poppins_sb"),
        "koncar_bb1": dict(head_font="outfit_b", sub_font="outfit_m"),
        "ozujsko_road_bb": dict(head_font="alfaslab", sub_font="breeserif"),
        "ina_track_banner": dict(head_font="barlow_blk", sub_font="barlow_sb"),
        # custom kinds: font keys are read inside c_* only for defaults; no override needed
    }
    for sp in L:
        if sp.get("kind") not in ("split", "photo", "collection"):
            continue
        key = _bf.guess_brand_key(sp.get("advertiser"), sp.get("brand"))
        style = _bf.brand_style(key)
        sp.setdefault("head_font", style["head"])
        sp.setdefault("sub_font", style["sub"])
        sp.setdefault("bar_font", style["sub"])
        if sp["out"] in FONT_OVR:
            sp.update(FONT_OVR[sp["out"]])
        if sp["out"] in PLAN:
            sp.update(PLAN[sp["out"]])
    return L


# =====================================================================================
#  Pipeline
# =====================================================================================
def load_meta():
    rows = json.loads((ROOT / "build" / "billboards_rfo.json").read_text(encoding="utf-8"))
    bands = json.loads((ROOT / "build" / "billboard_bands.json").read_text(encoding="utf-8"))
    by = {r["name"]: r for r in rows}
    return by, bands


def compose_one(sp: dict, info: dict, top: int) -> Image.Image:
    W, H = int(info["w"]), int(info["h"])
    if sp.get("far_from"):
        src = PNG_DIR / (sp["far_from"] + ".png")
        return Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    if sp.get("far_brand"):
        src = BRAND_PNG / sp["far_brand"]
        return Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    kind = sp["kind"]
    if kind in ("split", "photo", "collection"):
        ad_h = H - top
        fn = {"split": bb.comp_split, "photo": bb.comp_photo, "collection": bb.comp_collection}[kind]
        ad = fn(W, ad_h, sp)
        if top > 0:
            band = dgtex_preview.decode_dgtex(RFO / (sp["rfo"] + ".dgtex")).convert("RGB").crop((0, 0, W, top))
            # rows from floor(top/4)*4 on belong to the BC1 boundary block and carry colour bleed
            # from RFO's ad below the band; overwrite them with a clean band row.
            cut = (top // 4) * 4
            if cut < top and cut >= 4:
                clean_row = band.crop((0, cut - 1, W, cut))
                for y in range(cut, top):
                    band.paste(clean_row, (0, y))
            full = Image.new("RGB", (W, H))
            full.paste(band, (0, 0))
            full.paste(ad, (0, top))
            return full
        return ad
    return CUSTOM[kind](W, H, sp)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="only these out names")
    ap.add_argument("--png-only", action="store_true")
    ap.add_argument("--dgtex-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    L = specs()
    outs = [x["out"] for x in L]
    assert len(outs) == len(set(outs)), "duplicate out names"
    by, bands = load_meta()
    missing = [x["rfo"] for x in L if x["rfo"] not in by]
    assert not missing, f"specs refer to unknown RFO slots: {missing}"
    uncovered = [n for n in by if n not in {x["rfo"] for x in L}]
    assert not uncovered, f"RFO slots without spec: {uncovered}"
    # far LODs must come after their main
    order = {sp["out"]: i for i, sp in enumerate(L)}
    for sp in L:
        if sp.get("far_from"):
            assert sp["far_from"] in order, f"{sp['out']}: far_from {sp['far_from']} unknown"
            assert not sp["far_from"].startswith(tuple(x["out"] for x in L if x["kind"] == "far")), "far from far"

    if args.only:
        L = [x for x in L if x["out"] in args.only]
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.is_file() else {}

    print(f"{len(L)} spec(s), {len(specs())} total")
    for i, sp in enumerate(L, 1):
        name = sp["out"]
        info = by[sp["rfo"]]
        w, h = int(info["w"]), int(info["h"])
        key, pool_rel = info["key"], info["pool_rel"]
        png = PNG_DIR / f"{name}.png"
        out = OUT_DIR / f"{name}.dgtex"
        rec = dict(out=name, rfo=sp["rfo"], advertiser=sp["advertiser"], key=key, pool_rel=pool_rel,
                   width=w, height=h, format=info["fmt"], kind=sp["kind"])
        if not args.dgtex_only:
            try:
                top = bands.get(sp["rfo"], (0, 0))[0]
                img = compose_one(sp, info, top)
                assert img.size == (w, h), f"size {img.size} != {(w, h)}"
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.save(png, "PNG", optimize=True)
                rec["png"] = str(png)
                rec["png_bytes"] = png.stat().st_size
            except Exception as e:
                print(f"[{i}] {name}: PNG ERROR {e}")
                traceback.print_exc()
                rec["png_error"] = str(e)
                results[name] = rec
                RESULT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
                continue
        if args.png_only:
            results[name] = rec
            print(f"[{i}/{len(L)}] {name}: PNG {w}x{h} ({sp['advertiser']}) ok")
            continue
        if not png.is_file():
            print(f"[{i}] {name}: PNG missing")
            continue
        if out.is_file() and not args.force and results.get(name, {}).get("verified"):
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
            ri = ttpf.descriptor_fields(rd["record"])
            ok = (f"0x{rd['key']:016X}" == key and rd["pool_rel"] == pool_rel and rd["action"] == dgtex.REPLACE
                  and ri["width"] == w and ri["height"] == h and ttpf.format_name(ri["format"]) == info["fmt"]
                  and out.stat().st_size > 1024)
            rec.update(dgtex=str(out), dgtex_bytes=out.stat().st_size, key_out=f"0x{rd['key']:016X}",
                       pool_rel_out=rd["pool_rel"], verified=bool(ok), seconds=round(dt, 2))
            print(f"[{i}/{len(L)}] {name}: dgtex {out.stat().st_size // 1024}KB in {dt:.1f}s verified={ok}")
            if not ok:
                rec["dgtex_error"] = "verification mismatch"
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

