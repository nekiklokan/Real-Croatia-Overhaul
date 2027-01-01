#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for RFO real-apps / real-iphone (phone UI, apps, wallpapers)."""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
import common as C  # noqa: E402


# ---------------------------------------------------------------------------------------------
# custom icons
def hak_icon(size: int) -> Image.Image:
    S = 4
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=(0, 82, 164, 255))
    for y in range(D):
        t = y / D
        col = (int(8 + 6 * t), int(96 - 26 * t), int(180 - 44 * t), 255)
        d.line((0, y, D, y), fill=col)
    # clip gradient inside rounded square
    mask = Image.new("L", (D, D), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=255)
    # yellow stripe at bottom
    d.rectangle((0, int(D * 0.74), D, D), fill=(250, 204, 24, 255))
    # re-apply rounded mask
    im.putalpha(mask)
    C.put_text(im, "HAK", (D * 0.08, D * 0.10, D * 0.92, D * 0.66), C.F_IMPACT, fill=(255, 255, 255, 255),
               start=int(D * 0.6))
    if size >= 96:
        C.put_text(im, "HRVATSKI AUTOKLUB", (D * 0.06, D * 0.775, D * 0.94, D * 0.945), C.F_BOLD,
                   fill=(10, 40, 96, 255), start=int(D * 0.13))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def dhmz_icon(size: int) -> Image.Image:
    S = 4
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(D):
        t = y / D
        d.line((0, y, D, y), fill=(int(54 + 60 * t), int(132 + 60 * t), int(214 + 30 * t), 255))
    mask = Image.new("L", (D, D), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, D - 1, D - 1), radius=int(D * 0.22), fill=255)
    # sun
    sx, sy, sr = D * 0.66, D * 0.33, D * 0.15
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 214, 40, 255))
    # cloud
    cb = (246, 250, 255, 255)
    d.ellipse((D * 0.20, D * 0.38, D * 0.52, D * 0.70), fill=cb)
    d.ellipse((D * 0.36, D * 0.28, D * 0.72, D * 0.64), fill=cb)
    d.ellipse((D * 0.52, D * 0.40, D * 0.84, D * 0.72), fill=cb)
    d.rounded_rectangle((D * 0.20, D * 0.55, D * 0.84, D * 0.72), radius=int(D * 0.08), fill=cb)
    im.putalpha(mask)
    C.put_text(im, "DHMZ", (D * 0.10, D * 0.74, D * 0.90, D * 0.94), C.F_BOLD, fill=(255, 255, 255, 255),
               stroke_width=max(1, D // 90), stroke_fill=(20, 60, 120, 255), start=int(D * 0.24))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def euro_glyph(size: int, text: str = "€", color=(255, 255, 255, 255)) -> Image.Image:
    S = 4
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    C.put_text(im, text, (D * 0.08, D * 0.06, D * 0.92, D * 0.94), C.F_BOLD, fill=color, start=int(D * 0.95))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def euro_note(w: int, h: int) -> Image.Image:
    S = 3
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=int(H * 0.12), fill=(60, 150, 96, 255))
    d.rounded_rectangle((int(W * 0.05), int(H * 0.10), int(W * 0.95), int(H * 0.90)),
                        radius=int(H * 0.08), outline=(160, 220, 180, 255), width=2 * S)
    d.ellipse((int(W * 0.40), int(H * 0.18), int(W * 0.60), int(H * 0.82)), outline=(160, 220, 180, 255),
              width=2 * S)
    C.put_text(im, "€", (W * 0.42, H * 0.20, W * 0.58, H * 0.80), C.F_BOLD, fill=(235, 250, 240, 255),
               start=int(H * 0.7))
    C.put_text(im, "100", (W * 0.07, H * 0.30, W * 0.28, H * 0.70), C.F_BOLD, fill=(235, 250, 240, 255),
               start=int(H * 0.42))
    C.put_text(im, "EURO", (W * 0.72, H * 0.30, W * 0.93, H * 0.70), C.F_BOLD, fill=(235, 250, 240, 255),
               start=int(H * 0.36))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def hak_background(size: int = 1024) -> Image.Image:
    im = C.gradient(size, size, (6, 72, 154), (4, 44, 108)).convert("RGB")
    # faint checker pattern
    ch = C.checkerboard(size, size, size // 16, (20, 100, 190), (10, 80, 168)).convert("RGB")
    im = Image.blend(im, ch, 0.16)
    im = im.convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(size * 0.84), size, int(size * 0.90)), fill=(250, 204, 24, 255))
    C.put_text(im, "HAK", (size * 0.10, size * 0.14, size * 0.90, size * 0.52), C.F_IMPACT,
               fill=(255, 255, 255, 255), start=int(size * 0.6))
    C.put_text(im, "HRVATSKI AUTOKLUB", (size * 0.10, size * 0.56, size * 0.90, size * 0.72), C.F_BOLD,
               fill=(250, 204, 24, 255), start=int(size * 0.14))
    C.put_text(im, "POMOĆ NA CESTI · 01 / 1987", (size * 0.08, size * 0.93, size * 0.92, size * 0.985), C.F_BOLD,
               fill=(230, 238, 250, 255), start=int(size * 0.07))
    return im


def hak_badge(size: int = 128) -> Image.Image:
    S = 2
    D = size * S
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, D - 1, D - 1), fill=(250, 204, 24, 255))
    d.ellipse((int(D * 0.06), int(D * 0.06), int(D * 0.94), int(D * 0.94)), fill=(0, 82, 164, 255))
    d.ellipse((int(D * 0.11), int(D * 0.11), int(D * 0.89), int(D * 0.89)), outline=(255, 255, 255, 255),
              width=int(D * 0.02))
    C.put_text(im, "HAK", (D * 0.18, D * 0.28, D * 0.82, D * 0.60), C.F_IMPACT, fill=(255, 255, 255, 255),
               start=int(D * 0.4))
    C.put_text(im, "HRVATSKA", (D * 0.18, D * 0.63, D * 0.82, D * 0.78), C.F_BOLD, fill=(250, 204, 24, 255),
               start=int(D * 0.12))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def hak_splash(w: int = 512, h: int = 256) -> Image.Image:
    S = 2
    W, H = w * S, h * S
    im = C.gradient(W, H, (6, 76, 160), (4, 44, 108), horizontal=True).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(H * 0.80), W, int(H * 0.87)), fill=(250, 204, 24, 255))
    C.put_text(im, "HAK", (W * 0.04, H * 0.08, W * 0.42, H * 0.74), C.F_IMPACT, fill=(255, 255, 255, 255),
               start=int(H * 0.9))
    C.put_text(im, "HRVATSKI AUTOKLUB", (W * 0.44, H * 0.20, W * 0.97, H * 0.46), C.F_BOLD,
               fill=(250, 204, 24, 255), start=int(H * 0.22))
    C.put_text(im, "POMOĆ NA CESTI", (W * 0.44, H * 0.48, W * 0.97, H * 0.74), C.F_BOLD,
               fill=(255, 255, 255, 255), start=int(H * 0.2))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def zaba_bg(size: int = 1024) -> Image.Image:
    im = C.gradient(size, size, (238, 245, 255), (206, 226, 250)).convert("RGB")
    ch = C.checkerboard(size, size, size // 12, (255, 255, 255), (222, 234, 250)).convert("RGB")
    im = Image.blend(im, ch, 0.35).convert("RGBA")
    # red accent band bottom
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(size * 0.93), size, size), fill=(222, 30, 40, 255))
    C.put_text(im, "ZABA", (size * 0.2, size * 0.04, size * 0.8, size * 0.13), C.F_BOLD,
               fill=(14, 60, 140, 255), start=int(size * 0.1))
    return im


def zaba_dark(size: int = 1024) -> Image.Image:
    im = C.gradient(size, size, (14, 50, 112), (6, 20, 48)).convert("RGB")
    ch = C.checkerboard(size, size, size // 12, (22, 66, 140), (14, 48, 106)).convert("RGB")
    im = Image.blend(im, ch, 0.4).convert("RGBA")
    return im


def zaba_card(w: int = 1024, h: int = 512) -> Image.Image:
    S = 1
    W, H = w * S, h * S
    body = C.gradient(W, H, (10, 52, 130), (34, 112, 206), horizontal=True).convert("RGB")
    # diagonal highlight
    d0 = ImageDraw.Draw(body)
    d0.polygon([(W * 0.55, 0), (W * 0.78, 0), (W * 0.50, H), (W * 0.27, H)], fill=(70, 140, 224))
    body = body.convert("RGBA")
    mask = Image.new("L", (W * 4, H * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * 4 - 1, H * 4 - 1), radius=int(H * 0.11 * 4), fill=255)
    body.putalpha(mask.resize((W, H), Image.Resampling.LANCZOS))
    d = ImageDraw.Draw(body)
    # checkered stripe (Croatian touch)
    sq = H // 14
    for i, x in enumerate(range(0, int(W * 0.34), sq)):
        d.rectangle((x, 0, x + sq, sq), fill=(222, 30, 40, 255) if i % 2 == 0 else (255, 255, 255, 255))
    # chip
    d.rounded_rectangle((int(W * 0.07), int(H * 0.36), int(W * 0.15), int(H * 0.56)), radius=10,
                        fill=(238, 204, 110, 255), outline=(160, 128, 50, 255), width=3)
    for k in range(3):
        y = int(H * (0.40 + k * 0.055))
        d.line((int(W * 0.07), y, int(W * 0.15), y), fill=(160, 128, 50, 255), width=3)
    # contactless waves
    for k in range(3):
        r = int(H * (0.07 + k * 0.04))
        d.arc((int(W * 0.19) - r, int(H * 0.46) - r, int(W * 0.19) + r, int(H * 0.46) + r), -55, 55,
              fill=(235, 242, 255, 255), width=6)
    C.put_text(body, "ZABA", (W * 0.62, H * 0.09, W * 0.94, H * 0.26), C.F_IMPACT, fill=(255, 255, 255, 255),
               start=int(H * 0.2))
    C.put_text(body, "Zagrebačka banka", (W * 0.55, H * 0.27, W * 0.95, H * 0.36), C.F_BOLD,
               fill=(220, 232, 250, 255), start=int(H * 0.08))
    C.put_text(body, "••••  ••••  ••••  2024", (W * 0.07, H * 0.60, W * 0.93, H * 0.74), C.F_BOLD,
               fill=(255, 255, 255, 255), start=int(H * 0.14))
    C.put_text(body, "IVAN HORVAT", (W * 0.07, H * 0.76, W * 0.60, H * 0.90), C.F_BOLD,
               fill=(255, 255, 255, 255), start=int(H * 0.11))
    C.put_text(body, "HRVATSKA", (W * 0.68, H * 0.78, W * 0.93, H * 0.90), C.F_BOLD,
               fill=(250, 204, 24, 255), start=int(H * 0.10))
    return body


def zaba_splash(size: int = 512) -> Image.Image:
    S = 2
    D = size * S
    im = C.gradient(D, D, (12, 58, 140), (6, 30, 78)).convert("RGBA")
    C.put_text(im, "ZABA", (D * 0.12, D * 0.12, D * 0.88, D * 0.34), C.F_IMPACT, fill=(255, 255, 255, 255),
               start=int(D * 0.3))
    card = C.logo_card(C.brand("banke/zaba.png"), int(D * 0.62), bg=(255, 255, 255, 255), margin_frac=0.06)
    im.alpha_composite(card, (int(D * 0.19), int(D * 0.40)))
    C.put_text(im, "Zagrebačka banka", (D * 0.1, D * 0.76, D * 0.9, D * 0.90), C.F_BOLD,
               fill=(250, 204, 24, 255), start=int(D * 0.09))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def pbz_splash(size: int = 512) -> Image.Image:
    S = 2
    D = size * S
    im = Image.new("RGBA", (D, D), (252, 252, 252, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, D, int(D * 0.07)), fill=(243, 110, 30, 255))
    d.rectangle((0, int(D * 0.93), D, D), fill=(235, 25, 35, 255))
    card = C.logo_card(C.brand("banke/pbz.png"), int(D * 0.62), bg=(255, 255, 255, 255), margin_frac=0.04)
    im.alpha_composite(card, (int(D * 0.19), int(D * 0.19)))
    C.put_text(im, "PRIVREDNA BANKA ZAGREB", (D * 0.06, D * 0.76, D * 0.94, D * 0.88), C.F_BOLD,
               fill=(30, 40, 60, 255), start=int(D * 0.075))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def pleter_bg(size: int = 1024) -> Image.Image:
    base = Image.new("RGBA", (size, size), (236, 231, 219, 255))
    pleter = C.trim(C.flag("hrvatski_pleter_19.png"))
    tile_w = size // 4
    tile_h = round(tile_w * pleter.height / pleter.width)
    tile = pleter.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
    r, g, b, a = tile.split()
    a = a.point(lambda v: int(v * 0.16))
    tile = Image.merge("RGBA", (r, g, b, a))
    for y in range(-tile_h, size + tile_h, tile_h):
        for x in range(-tile_w, size + tile_w, tile_w):
            base.alpha_composite(tile, (x, y))
    return base


def text_word(w: int, h: int, main: str, sub: str | None = None) -> Image.Image:
    S = 4
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sub:
        C.put_text(im, main, (W * 0.04, H * 0.06, W * 0.96, H * 0.62), C.F_IMPACT, fill=(255, 255, 255, 255),
                   start=int(H * 0.6))
        C.put_text(im, sub, (W * 0.04, H * 0.62, W * 0.96, H * 0.94), C.F_BOLD, fill=(255, 255, 255, 255),
                   start=int(H * 0.3))
    else:
        C.put_text(im, main, (W * 0.03, H * 0.08, W * 0.97, H * 0.92), C.F_IMPACT, fill=(255, 255, 255, 255),
                   start=int(H * 0.95))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def wallpaper(rel: str, w: int = 512, h: int = 1024, fx: float = 0.5, fy: float = 0.5, dark: float | None = None):
    im = C.photo(rel).convert("RGB")
    out = C.cover_focus(im, w, h, fx=fx, fy=fy).convert("RGBA")
    if dark:
        out = C.darken(out, dark)
    return out


def icon_card(rel: str, size: int, bg=(255, 255, 255, 255), margin: float = 0.14, grow: float = 1.0):
    return C.logo_card(C.brand(rel), size, bg=bg, margin_frac=margin, grow=grow)


def main():
    items = []  # (src, png_rel_name, img, label)

    def add(src, name, im, label):
        items.append((src, name, im, label))

    # ---------------- wallpapers (apps) ----------------
    wp_apps = [
        ("real_apps_vi_wp_neon_1", "more_otoci/jadransko_more_1.jpg", "Jadransko more", 0.5, 0.5),
        ("real_apps_vi_wp_neon_2", "more_otoci/brac_zlatni_rat_1.jpg", "Zlatni rat (Brač)", 0.5, 0.5),
        ("real_apps_vi_wp_neon_3", "more_otoci/hvar_grad_1.jpg", "Hvar", 0.5, 0.5),
        ("real_apps_vi_wp_neon_4", "more_otoci/krk_otok_1.jpg", "Krk", 0.5, 0.5),
        ("real_apps_vi_wp_sunset_1", "gradovi/zadar_pozdrav_suncu_1.jpg", "Zadar – Pozdrav Suncu", 0.45, 0.5),
        ("real_apps_vi_wp_sunset_2", "gradovi/split_riva_1.jpg", "Split – Riva", 0.5, 0.55),
        ("real_apps_vi_wp_sunset_3", "gradovi/dubrovnik_panorama_1.jpg", "Dubrovnik", 0.5, 0.5),
        ("real_apps_vi_wp_sunset_4", "gradovi/rijeka_korzo_1.jpg", "Rijeka – Korzo", 0.5, 0.5),
    ]
    for name, photo, label, fx, fy in wp_apps:
        add(f"real-apps/wallpapers/{name}.dgtex", f"hr_{name}.png", wallpaper(photo, fx=fx, fy=fy),
            f"Pozadina: {label}")

    # ---------------- wallpapers (iphone 18) ----------------
    wp_ip = [
        ("iphone18_black", "more_otoci/korcula_stari_grad_1.jpg", "Korčula", 0.5, 0.5, None),
        ("iphone18_burgundy", "more_otoci/hvar_grad_2.jpg", "Hvar", 0.5, 0.5, None),
        ("iphone18_burgundy_dim", "more_otoci/hvar_grad_2.jpg", "Hvar (tamna)", 0.5, 0.5, 0.72),
        ("iphone18_glacier", "more_otoci/vis_otok_1.jpg", "Vis", 0.5, 0.5, None),
        ("iphone18_glacier_dim", "more_otoci/vis_otok_1.jpg", "Vis (tamna)", 0.5, 0.5, 0.72),
        ("iphone18_silver", "more_otoci/mljet_1.jpg", "Mljet", 0.5, 0.5, None),
    ]
    for name, photo, label, fx, fy, dk in wp_ip:
        add(f"real-iphone/wallpapers/{name}.dgtex", f"hr_{name}.png", wallpaper(photo, fx=fx, fy=fy, dark=dk),
            f"iPhone pozadina: {label}")

    # ---------------- app icons ----------------
    icons = [
        ("real_apps_vi_aaa", 128, lambda s: hak_icon(s), "HAK ikona"),
        ("real_apps_vi_aaa_small", 64, lambda s: hak_icon(s), "HAK ikona (mala)"),
        ("real_apps_vi_cashapp", 128, lambda s: icon_card("banke/zaba.png", s, margin=0.07, grow=1.2), "ZABA ikona"),
        ("real_apps_vi_cashapp_small", 64, lambda s: icon_card("banke/zaba.png", s, margin=0.07, grow=1.2), "ZABA ikona (mala)"),
        ("real_apps_vi_cashapp_premium", 128, lambda s: icon_card("banke/pbz.png", s, margin=0.10), "PBZ ikona"),
        ("real_apps_vi_cashapp_premium_small", 64, lambda s: icon_card("banke/pbz.png", s, margin=0.10), "PBZ ikona (mala)"),
        ("real_apps_vi_chase_contact", 128, lambda s: icon_card("banke/otp_banka.png", s, margin=0.12), "OTP banka kontakt"),
        ("real_apps_vi_coinbase", 128, lambda s: icon_card("banke/hnb.png", s, margin=0.10), "HNB ikona"),
        ("real_apps_vi_coinbase_small", 64, lambda s: icon_card("banke/hnb.png", s, margin=0.10), "HNB ikona (mala)"),
        ("real_apps_vi_news", 128, lambda s: icon_card("ostalo/hrt_2.png", s, bg=(0, 66, 152, 255), margin=0.13, grow=1.1), "HRT ikona"),
        ("real_apps_vi_news_small", 64, lambda s: icon_card("ostalo/hrt_2.png", s, bg=(0, 66, 152, 255), margin=0.13, grow=1.1), "HRT ikona (mala)"),
        ("real_apps_vi_weather", 128, lambda s: dhmz_icon(s), "DHMZ vremenska ikona"),
        ("real_apps_vi_weather_small", 64, lambda s: dhmz_icon(s), "DHMZ vremenska ikona (mala)"),
    ]
    for name, size, fn, label in icons:
        add(f"real-apps/icons/{name}.dgtex", f"hr_{name}.png", fn(size), label)

    # ---------------- in-app graphics ----------------
    add("real-apps/inapp/real_apps_vi_aaa_background.dgtex", "hr_real_apps_vi_aaa_background.png",
        hak_background(1024), "HAK pozadina aplikacije")
    add("real-apps/inapp/real_apps_vi_aaa_badge.dgtex", "hr_real_apps_vi_aaa_badge.png",
        hak_badge(128), "HAK značka")
    add("real-apps/inapp/real_apps_vi_aaa_splash.dgtex", "hr_real_apps_vi_aaa_splash.png",
        hak_splash(512, 256), "HAK splash")
    add("real-apps/inapp/real_apps_vi_cashapp_bg.dgtex", "hr_real_apps_vi_cashapp_bg.png",
        zaba_bg(1024), "ZABA pozadina aplikacije")
    add("real-apps/inapp/real_apps_vi_cashapp_dark.dgtex", "hr_real_apps_vi_cashapp_dark.png",
        zaba_dark(1024), "ZABA tamna pozadina")
    add("real-apps/inapp/real_apps_vi_cashapp_light.dgtex", "hr_real_apps_vi_cashapp_light.png",
        Image.new("RGBA", (512, 512), (232, 241, 253, 255)), "ZABA svijetla ploha")
    add("real-apps/inapp/real_apps_vi_cashapp_card.dgtex", "hr_real_apps_vi_cashapp_card.png",
        zaba_card(1024, 512), "ZABA bankovna kartica")
    add("real-apps/inapp/real_apps_vi_cashapp_splash.dgtex", "hr_real_apps_vi_cashapp_splash.png",
        zaba_splash(512), "ZABA splash")
    add("real-apps/inapp/real_apps_vi_cashapp_splash_premium.dgtex", "hr_real_apps_vi_cashapp_splash_premium.png",
        pbz_splash(512), "PBZ splash")
    add("real-apps/inapp/real_apps_vi_cashapp_word.dgtex", "hr_real_apps_vi_cashapp_word.png",
        text_word(128, 32, "ZABA"), "ZABA logotip (tekst)")
    add("real-apps/inapp/real_apps_vi_cashapp_word_premium.dgtex", "hr_real_apps_vi_cashapp_word_premium.png",
        text_word(128, 64, "PBZ", "PREMIUM"), "PBZ PREMIUM logotip (tekst)")
    for name in ("real_apps_vi_cashapp_mark_32", "real_apps_vi_cashapp_mark_64"):
        size = int(name.rsplit("_", 1)[1])
        add(f"real-apps/inapp/{name}.dgtex", f"hr_{name}.png", text_word(size, size, "Z"), "ZABA znak (Z)")
    for name in ("real_apps_vi_cashapp_mark_bell", "real_apps_vi_cashapp_mark_pay", "real_apps_vi_cashapp_mini"):
        add(f"real-apps/inapp/{name}.dgtex", f"hr_{name}.png", euro_glyph(64, "€"), "Euro znak (€)")
    add("real-apps/inapp/real_apps_vi_cashapp_investing.dgtex", "hr_real_apps_vi_cashapp_investing.png",
        euro_note(128, 64), "Novčanica 100 € ikona")
    add("real-apps/inapp/real_apps_vi_whatsapp_chat_background.dgtex",
        "hr_real_apps_vi_whatsapp_chat_background.png", pleter_bg(1024), "Pozadina chata: hrvatski pleter")
    add("real-apps/inapp/real_apps_vi_tinder_background.dgtex", "hr_real_apps_vi_tinder_background.png",
        wallpaper("more_otoci/hvar_grad_3.jpg", 512, 1024), "Pozadina: Hvar")

    # ---------------- profiles ----------------
    profiles = [
        ("arbys", "trgovine/konzum.png", (255, 255, 255, 255), 0.12, 1.0, "Konzum"),
        ("becks", "hrana_pice/karlovacko.png", (255, 255, 255, 255), 0.14, 1.0, "Karlovačko"),
        ("budweiser", "hrana_pice/jamnica.png", (255, 255, 255, 255), 0.12, 1.0, "Jamnica"),
        ("checkers", "trgovine/plodine.png", (255, 255, 255, 255), 0.10, 1.0, "Plodine"),
        ("cheetos", "hrana_pice/zvijezda.png", (255, 255, 255, 255), 0.12, 1.0, "Zvijezda"),
        ("corona", "hrana_pice/cedevita.png", (255, 255, 255, 255), 0.12, 1.0, "Cedevita"),
        ("florida_highway_patrol", "telekom_energija_posta/hrvatske_ceste.png", (255, 255, 255, 255), 0.10, 1.0, "Hrvatske ceste"),
        ("mia", "odjeca_sport/hrvatska_reprezentacija.png", (255, 255, 255, 255), 0.16, 1.0, "Hrvatska reprezentacija"),
        ("miami_beach_police", "flags_symbols/policija_rh.png", (255, 255, 255, 255), 0.14, 1.0, "POLICIJA"),
        ("miami_police", "flags_symbols/mup_rh.png", (18, 40, 92, 255), 0.14, 1.0, "MUP RH"),
        ("nike", "gorivo/ina.png", (255, 255, 255, 255), 0.12, 1.0, "INA"),
        ("popeyes", "hrana_pice/vegeta.png", (255, 255, 255, 255), 0.14, 1.0, "Vegeta"),
        ("seven_eleven", "trgovine/tisak.png", (255, 255, 255, 255), 0.14, 1.0, "Tisak"),
        ("seven_eleven_b", "trgovine/dm.png", (255, 255, 255, 255), 0.16, 1.0, "dm"),
        ("sprite", "hrana_pice/ledo.png", (255, 255, 255, 255), 0.12, 1.0, "Ledo"),
        ("tmz", "ostalo/nova_tv.png", (255, 255, 255, 255), 0.16, 1.0, "Nova TV"),
        ("tmz_small", "ostalo/nova_tv.png", (255, 255, 255, 255), 0.16, 1.0, "Nova TV (mala)"),
        ("topgolf", "telekom_energija_posta/hep.jpg", (255, 255, 255, 255), 0.05, 1.0, "HEP"),
    ]
    for name, logo, bg, margin, grow, label in profiles:
        size = 64 if name.endswith("_small") else 128
        if logo.startswith("flags_symbols/"):
            lg = C.flag(logo.split("/", 1)[1])
        else:
            lg = C.brand(logo)
        im = C.logo_card(lg, size, bg=bg, margin_frac=margin, grow=grow)
        add(f"real-apps/profiles/real_apps_vi_profile_{name}.dgtex",
            f"hr_real_apps_vi_profile_{name}.png", im, f"Profil: {label}")

    manifest = []
    for src, fname, im, label in items:
        cat = "phone"
        p = C.save(im, cat, fname)
        src_stem = pathlib.Path(src).stem
        manifest.append({"src": src, "png": str(p), "out": f"hr_{src_stem}.dgtex", "cat": "phone",
                         "label": label})
    (HERE / "manifest_phone.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"generated {len(manifest)} phone PNGs")


if __name__ == "__main__":
    main()
