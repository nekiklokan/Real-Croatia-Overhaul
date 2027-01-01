#!/usr/bin/env python3
"""Build Croatian brand .dgtex replacements for RFO slots.

Stage 1: compose PNGs into build/brand_pngs/<out>.png (exact RFO dims)
Stage 2: call VISE stream_texture.cmd_replace to encode .dgtex into mod/mods/textures/real-croatia/brands/
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys
import time
import traceback

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
TOOLS = ROOT / "tools" / "vise_stream"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "build"))

import dgtex  # noqa: E402
import ttpf  # noqa: E402
import stream_texture  # noqa: E402
from PIL import Image  # noqa: E402
import rco_tex  # noqa: E402
import brand_layout  # noqa: E402

GAME = pathlib.Path(r"C:\GTAVI_DUMP")
RFO = pathlib.Path(r"E:\suspect\native\mods\textures")
PNG_DIR = ROOT / "build" / "brand_pngs"
OUT_DIR = ROOT / "mod" / "mods" / "textures" / "real-croatia" / "brands"
INV = ROOT / "build" / "rfo_inventory.csv"

INA = dict(logo="gorivo/ina.png", bg="FFFFFF", bar="005EB8", bar_h=0.06)
PETROL = dict(logo="gorivo/petrol_hrvatska.png", bg="FFFFFF", bar="E30613", bar_h=0.055)
LUKOIL = dict(logo="gorivo/lukoil_hrvatska.png", bg="FFFFFF", bar="C8102E", bar_h=0.055)
# Crodux is gone from Croatia (rebranded to TIFON); tifon_logo.png is the current TIFON
# mark from tifon.hr (transparent, 268x65) - sharper than the old 286x150 facebook JPEG.
TIFON = dict(logo="gorivo/tifon_logo.png", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.16)
TISAK = dict(logo="trgovine/tisak.png", bg="FFFFFF", plain_bg=True, mx=0.12, my=0.14)

ZABA = dict(logo="banke/zaba.png", bg="FFFFFF")
PBZ = dict(logo="banke/pbz.png", bg="FFFFFF")
ERSTE = dict(logo="banke/erstebank.svg", bg="FFFFFF")
OTP = dict(logo="banke/otp_banka_2.png", bg="FFFFFF")
RAIFF = dict(logo="banke/raiffeisen.png", bg="FFE500")
HPB = dict(logo="banke/hpb.png", bg="FFFFFF")
ADDIKO = dict(logo="banke/addiko_bank_2.png", bg="FFFFFF")
IMEX = dict(logo="banke/imex_banka.png", bg="FFFFFF", mx=0.16, my=0.14)
AGRAM = dict(logo="banke/agram_banka_2.png", bg="1F2D5A")

POZIV = None  # placeholder


def s(out, rfo, brand, **kw):
    d = dict(out=out, rfo=rfo, brand=brand)
    d.update(kw)
    return d


def specs() -> list[dict]:
    L: list[dict] = []
    # ---------------------------------------------------------------- gas stations
    # Every fuel-station texture below is built ON TOP of the RFO source image: the pump
    # machinery, canopy ribs, walls, price panels and UI frames stay; only the source
    # brand's colours are recoloured and its logo/text boxes are repainted with our brand
    # inside the very same rectangles (so the UV mapping fits and nothing is clipped).
    INA_BLUE, PETROL_RED, LUKOIL_RED, TIFON_Y = "#005EB8", "#E30613", "#E30613", "#FFD400"
    INA_LOGO, PETROL_LOGO, LUKOIL_LOGO, LUKOIL_MARK, TIFON_LOGO = (
        "gorivo/ina.png", "gorivo/petrol_hrvatska.png", "gorivo/lukoil_hrvatska.png",
        "gorivo/lukoil_hrvatska_2.png", "gorivo/tifon_logo.png")
    LUKOIL_RECOLOR = [("#FFCF08", "#F4F4F4", 50), ("#FFD308", "#F4F4F4", 50), ("#FCCD08", "#F4F4F4", 50),
                      ("#E71C21", LUKOIL_RED, 50), ("#D81C21", LUKOIL_RED, 50), ("#DE1C21", LUKOIL_RED, 50),
                      ("#EFC708", "#E6E6E6", 45), ("#FFD710", "#F4F4F4", 50), ("#DE2818", LUKOIL_RED, 45)]
    L += [
        # ---- Exxon -> INA
        s("ina_canopy", "exxon_canopy", "INA",
          recolor=[("#E71C31", INA_BLUE, 55), ("#EF1C2E", INA_BLUE, 55), ("#DE1C31", INA_BLUE, 50), ("#EF2031", INA_BLUE, 50)],
          ops=[("logo_box", dict(rect=(538, 182, 902, 342), bg=INA_BLUE, logo=INA_LOGO, tint="#FFFFFF", margin=0.08))]),
        s("ina_canopy_far_1", "exxon_canopy_far_1", "INA",
          recolor=[("#E71C31", INA_BLUE, 55), ("#EF1C2E", INA_BLUE, 55), ("#DE1C31", INA_BLUE, 50), ("#EF2031", INA_BLUE, 50)],
          ops=[("logo_box", dict(rect=(268, 90, 452, 172), bg=INA_BLUE, logo=INA_LOGO, tint="#FFFFFF", margin=0.07))]),
        s("ina_tall_sign", "exxon_tall_sign", "INA",
          recolor=[("#A54542", INA_BLUE, 45), ("#9C4142", INA_BLUE, 40), ("#9A4139", INA_BLUE, 40),
                   ("#EF1C29", INA_BLUE, 55), ("#EF1C31", INA_BLUE, 55)],
          ops=[("logo_box", dict(rect=(8, 58, 305, 212), bg="#FFFFFF", logo=INA_LOGO, margin=0.06)),
               ("text", dict(rect=(20, 316, 294, 358), bg=INA_BLUE, text="INA FRESH CORNER", color="#FFFFFF")),
               ("text", dict(rect=(40, 776, 280, 848), bg="#0055A8", text="AUTO PRAONICA", color="#FFFFFF")),
               ("rect", dict(rect=(8, 874, 305, 1008), bg="#FFFFFF")),
               ("logo_box", dict(rect=(10, 876, 303, 968), bg="#FFFFFF", logo=INA_LOGO, margin=0.06)),
               ("text", dict(rect=(10, 966, 303, 1006), bg="#FFFFFF", text="AUTO PRAONICA", color=INA_BLUE))]),
        s("ina_wall_sign", "exxon_wall_sign", "INA",
          recolor=[("#EF1C29", INA_BLUE, 55), ("#EF1C31", INA_BLUE, 55), ("#D62421", INA_BLUE, 50)],
          ops=[("logo_box", dict(rect=(250, 30, 890, 300), bg="#FFFFFF", logo=INA_LOGO, margin=0.06))]),
        s("ina_pump", "exxon_pump", "INA",
          recolor=[("#D62029", INA_BLUE, 55), ("#DE3039", INA_BLUE, 45), ("#DE3842", INA_BLUE, 45), ("#D62A31", INA_BLUE, 45),
                   ("#F7A6AD", "#9CC3E8", 35), ("#0053A5", INA_BLUE, 40)],
          ops=[("logo_box", dict(rect=(82, 8, 412, 134), bg="#FFFFFF", logo=INA_LOGO, margin=0.06)),
               ("logo_box", dict(rect=(72, 848, 328, 988), bg=INA_BLUE, logo=INA_LOGO, tint="#FFFFFF", margin=0.10))]),
        s("ina_price_panel", "exxon_price_panel", "INA", **INA),
        s("ina_hanging_1", "exxon_hanging_1", "INA",
          recolor=[("#E71C31", INA_BLUE, 55), ("#EF1C29", INA_BLUE, 55), ("#DE1C21", INA_BLUE, 50), ("#DEA0A5", "#B7D4F0", 30)],
          ops=[("logo_box", dict(rect=(2, 146, 234, 224), bg="#FFFFFF", logo=INA_LOGO, margin=0.05))]),
        s("ina_hanging_2", "exxon_hanging_2", "INA",
          recolor=[("#E71C31", INA_BLUE, 55), ("#EF1C29", INA_BLUE, 55), ("#DE1C21", INA_BLUE, 50), ("#DEA0A5", "#B7D4F0", 30)],
          ops=[("logo_box", dict(rect=(2, 146, 234, 224), bg="#FFFFFF", logo=INA_LOGO, margin=0.05))]),
        s("ina_hanging_3", "exxon_hanging_3", "INA",
          recolor=[("#E71C31", INA_BLUE, 55), ("#EF1C29", INA_BLUE, 55), ("#DE1C21", INA_BLUE, 50), ("#DEA0A5", "#B7D4F0", 30)],
          ops=[("logo_box", dict(rect=(2, 144, 240, 226), bg="#FFFFFF", logo=INA_LOGO, margin=0.05))]),
        # ---- Mobil -> PETROL
        s("petrol_pump", "mobil_pump", "PETROL",
          recolor=[("#0069B5", PETROL_RED, 55), ("#0871BD", PETROL_RED, 45), ("#006DB7", PETROL_RED, 45),
                   ("#0065AD", PETROL_RED, 40), ("#004994", PETROL_RED, 40)],
          ops=[("logo_box", dict(rect=(100, 6, 530, 154), bg="#FFFFFF", logo=PETROL_LOGO, margin=0.08)),
               ("logo_box", dict(rect=(36, 856, 390, 988), bg="#FFFFFF", logo=PETROL_LOGO, margin=0.08))]),
        s("petrol_gas_mart", "mobil_gas_mart", "PETROL",
          ops=[("text", dict(rect=(6, 8, 666, 100), bg="#FFFFFF", text="PETROL MART", color=PETROL_RED)),
               ("circle_logo", dict(center=(845, 186, 164), bg="#FFFFFF", ring=PETROL_RED, ring_w=14,
                                    logo=PETROL_LOGO, margin=0.16, sub="KAVA · SENDVIČI", sub_color="#004B93")),
               ("oval_logo", dict(rect=(22, 384, 1004, 1016), bg="#FFFFFF", ring=PETROL_RED, ring_w=16,
                                  logo=PETROL_LOGO, logo_w_frac=0.60, logo_h_frac=0.24))]),
        s("petrol_canopy_strip", "mobil_canopy_strip", "PETROL",
          recolor=[("#003D5E", PETROL_RED, 45), ("#003C60", PETROL_RED, 45), ("#0C425C", PETROL_RED, 45), ("#004061", PETROL_RED, 45)],
          ops=[("logo_box", dict(rect=(588, 384, 912, 484), bg="#FFFFFF", logo=PETROL_LOGO, margin=0.05))]),
        s("petrol_oval", "mobil_oval", "PETROL", **PETROL),
        # ---- Shell -> LUKOIL HRVATSKA
        s("lukoil_canopy", "shell_ron_canopy", "LUKOIL HRVATSKA", recolor=LUKOIL_RECOLOR,
          ops=[("logo_box", dict(rect=(150, 318, 490, 508), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.06))]),
        s("lukoil_pump", "shell_ron_pump", "LUKOIL HRVATSKA", recolor=LUKOIL_RECOLOR,
          ops=[("logo_box", dict(rect=(104, 6, 548, 148), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.05)),
               ("logo_box", dict(rect=(88, 820, 286, 1004), bg="#F4F4F4", logo=LUKOIL_MARK, margin=0.10))]),
        s("lukoil_pylon", "shell_ron_pylon", "LUKOIL HRVATSKA", recolor=LUKOIL_RECOLOR,
          ops=[("logo_box", dict(rect=(22, 22, 528, 498), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.06)),
               ("text", dict(rect=(8, 522, 544, 700), bg=LUKOIL_RED,
                             lines=[("LUKOIL MART", "#FFFFFF", 1.0), ("AUTO PRAONICA", "#FFFFFF", 0.82)], line_gap=1.10)),
               ("text", dict(rect=(18, 808, 536, 912), bg="#F4F4F4", text="LUKOIL SELECT", color=LUKOIL_RED, margin=0.10)),
               ("logo_box", dict(rect=(562, 12, 876, 148), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.06)),
               ("vtext", dict(rect=(882, 12, 1008, 280), bg="#F4F4F4", text="SELECT", color=LUKOIL_RED, rotation=270))]),
        s("lukoil_pylon_far_1", "shell_ron_pylon_far_1", "LUKOIL HRVATSKA", recolor=LUKOIL_RECOLOR,
          ops=[("logo_box", dict(rect=(11, 11, 264, 249), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.06)),
               ("text", dict(rect=(4, 261, 272, 350), bg=LUKOIL_RED,
                             lines=[("LUKOIL MART", "#FFFFFF", 1.0), ("AUTO PRAONICA", "#FFFFFF", 0.80)], line_gap=1.10)),
               ("text", dict(rect=(9, 404, 268, 456), bg="#F4F4F4", text="LUKOIL SELECT", color=LUKOIL_RED, margin=0.08)),
               ("logo_box", dict(rect=(281, 6, 438, 74), bg="#F4F4F4", logo=LUKOIL_LOGO, margin=0.06)),
               ("vtext", dict(rect=(442, 6, 504, 140), bg="#F4F4F4", text="SELECT", color=LUKOIL_RED, rotation=270))]),
        # ---- Gulf -> TIFON
        s("tifon_pump", "gulf_pump", "TIFON",
          recolor=[("#FF6518", TIFON_Y, 55), ("#FF7531", TIFON_Y, 45), ("#FF6B21", TIFON_Y, 45), ("#FF722B", TIFON_Y, 45),
                   ("#00287B", "#1A1A1A", 45)],
          ops=[("logo_box", dict(rect=(48, 10, 494, 152), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.05)),
               ("logo_box", dict(rect=(86, 824, 290, 1008), bg=TIFON_Y, logo=TIFON_LOGO, margin=0.06))]),
        s("tifon_round", "gulf_round", "TIFON",
          ops=[("circle_logo", dict(center=(562, 427, 392), bg="#F7F7F7", ring=TIFON_Y, ring_w=18, logo=TIFON_LOGO, margin=0.24))]),
        s("tifon_price_sign_far", "gulf_price_sign_far_1", "TIFON",
          recolor=[("#FF6518", TIFON_Y, 55), ("#FF7531", TIFON_Y, 45), ("#00287B", "#1A1A1A", 45)],
          ops=[("circle_logo", dict(center=(405, 391, 111), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.16))]),
        s("tifon_price_sign_far_2", "gulf_price_sign_far_2", "TIFON",
          recolor=[("#FF6518", TIFON_Y, 55), ("#FF7531", TIFON_Y, 45), ("#00287B", "#1A1A1A", 45)],
          ops=[("circle_logo", dict(center=(202, 196, 56), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.16))]),
        # ---- 7-Eleven station -> INA (whole station: canopy, wall logo, pump, mat, price signs, posters, window)
        s("ina_7e_canopy", "seven_eleven_canopy", "INA",
          recolor=[("#008263", "#0066B3", 55), ("#318A52", "#3F8FD0", 45), ("#29824A", "#3F8FD0", 45), ("#15A242", "#3F8FD0", 45),
                   ("#A54142", "#4F9BD9", 45), ("#AD7142", "#4F9BD9", 40), ("#943C39", "#4F9BD9", 45),
                   ("#F78221", "#4F9BD9", 55), ("#EF1C29", "#2F7EC4", 55)],
          ops=[("logo_box", dict(rect=(666, 306, 842, 476), bg=INA_BLUE, logo=INA_LOGO, tint="#FFFFFF", margin=0.14, radius=22))]),
        s("ina_7e_wall_logo", "seven_eleven_wall_logo", "INA",
          ops=[("logo_box", dict(rect=(334, 10, 840, 502), bg=INA_BLUE, logo=INA_LOGO, tint="#FFFFFF", margin=0.16, radius=20))]),
        s("ina_7e_pump", "seven_eleven_pump", "INA",
          recolor=[("#08624C", INA_BLUE, 45), ("#186952", "#1A6FC0", 35), ("#086152", INA_BLUE, 35), ("#008263", INA_BLUE, 50),
                   ("#15A242", "#3F8FD0", 50), ("#216952", "#1A6FC0", 35)],
          ops=[("logo_box", dict(rect=(352, 18, 654, 148), bg="#FFFFFF", logo=INA_LOGO, margin=0.07, radius=10)),
               ("logo_box", dict(rect=(96, 840, 336, 988), bg="#FFFFFF", logo=INA_LOGO, margin=0.07, radius=10))]),
        s("ina_7e_mat", "seven_eleven_mat", "INA",
          recolor=[("#1B6954", "#0B5CA8", 45), ("#105D4A", "#0B5CA8", 40), ("#15624F", "#0B5CA8", 40),
                   ("#217563", "#1E74C2", 40), ("#206D5A", "#1E74C2", 40), ("#21715A", "#1E74C2", 40)],
          ops=[("logo_box", dict(rect=(350, 62, 674, 366), bg="#FFFFFF", logo=INA_LOGO, margin=0.14, radius=28))]),
        s("ina_7e_price_sign", "seven_eleven_price_sign", "INA",
          recolor=[("#008060", INA_BLUE, 55), ("#017F61", INA_BLUE, 55), ("#007C5A", INA_BLUE, 55)],
          ops=[("logo_box", dict(rect=(138, 26, 374, 270), bg="#FFFFFF", logo=INA_LOGO, margin=0.12, radius=18)),
               ("text", dict(rect=(14, 298, 498, 392), bg=INA_BLUE, text="INA BENZINSKA POSTAJA", color="#FFFFFF")),
               ("text", dict(rect=(0, 402, 512, 512), bg="#E3E7E4", text="INA FRESH CORNER", color=INA_BLUE))]),
        s("ina_7e_price_sign_far_1", "seven_eleven_price_sign_far_1", "INA",
          recolor=[("#008060", INA_BLUE, 55), ("#017F61", INA_BLUE, 55), ("#007C5A", INA_BLUE, 55), ("#008263", INA_BLUE, 55)],
          ops=[("logo_box", dict(rect=(144, 10, 212, 86), bg="#FFFFFF", logo=INA_LOGO, margin=0.09, radius=4)),
               ("vtext", dict(rect=(206, 6, 236, 112), bg=INA_BLUE, text="INA", color="#FFFFFF", rotation=270, margin=0.08))]),
        s("ina_7e_price_sign_far_2", "seven_eleven_price_sign_far_2", "INA",
          recolor=[("#008060", INA_BLUE, 55), ("#017F61", INA_BLUE, 55), ("#007C5A", INA_BLUE, 55), ("#008263", INA_BLUE, 55)],
          ops=[("logo_box", dict(rect=(144, 10, 212, 86), bg="#FFFFFF", logo=INA_LOGO, margin=0.09, radius=4)),
               ("vtext", dict(rect=(206, 6, 236, 112), bg=INA_BLUE, text="INA", color="#FFFFFF", rotation=270, margin=0.08))]),
        s("ina_7e_window", "seven_eleven_window", "INA", poster=[
            dict(rect=(0, 0, 504, 504), bg="#005EB8", accent="#FFD400", fg="#FFFFFF",
                 title=["INA FRESH", "CORNER"], sub="KAVA · SENDVIČI · OSVJEŽENJE", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(520, 0, 1024, 504), bg="#F2F4F7", accent="#005EB8", fg="#005EB8", sub_fg="#1F3A5F",
                 title=["PUNIMO ENERGIJU", "NA SVAKOM PUTU"], sub="INA CLASS PLUS · PREMIUM · DIESEL", logo=INA_LOGO),
            dict(rect=(0, 520, 504, 1024), bg="#004B93", accent="#FFD400", fg="#FFFFFF",
                 title=["INA CARD"], sub="POVOLJNIJE GORIVO SVAKI DAN", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(520, 520, 1024, 1024), bg="#FFFFFF", accent="#005EB8", fg="#005EB8", sub_fg="#1F3A5F",
                 title=["0–24 UZ INA"], sub="TOPLI SENDVIČI, KAVA I NAPICI", logo=INA_LOGO),
        ]),
        s("ina_7e_posters", "seven_eleven_posters", "INA", poster=[
            dict(rect=(0, 0, 504, 504), bg="#005EB8", accent="#FFD400", fg="#FFFFFF",
                 title=["INA PREMIUM", "GORIVA"], sub="CLASS PLUS · PREMIUM · DIESEL", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(520, 0, 1024, 504), bg="#0B2B5E", accent="#FFD400", fg="#FFFFFF",
                 title=["INA CARD"], sub="POVOLJNIJE NA SVAKOJ CRPICI", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(0, 520, 504, 1024), bg="#F2F4F7", accent="#005EB8", fg="#005EB8", sub_fg="#1F3A5F",
                 title=["INA FRESH", "CORNER"], sub="KAVA · SENDVIČI · OSVJEŽENJE", logo=INA_LOGO),
            dict(rect=(520, 520, 1024, 1024), bg="#005EB8", accent="#FFD400", fg="#FFFFFF",
                 title=["PUNIMO", "ENERGIJU"], sub="ZA SVAKI KILOMETAR", logo=INA_LOGO, logo_tint="#FFFFFF"),
        ]),
        s("ina_7e_posters_2", "seven_eleven_posters_2", "INA", poster=[
            dict(rect=(0, 0, 504, 504), bg="#FFFFFF", accent="#005EB8", fg="#005EB8", sub_fg="#1F3A5F",
                 title=["INA FRESH", "CORNER"], sub="DORUČAK ZA PUT", logo=INA_LOGO),
            dict(rect=(520, 0, 1024, 504), bg="#005EB8", accent="#FFD400", fg="#FFFFFF",
                 title=["INA CARD"], sub="BRŽE · JEDNOSTAVNIJE · POVOLJNIJE", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(0, 520, 504, 1024), bg="#004B93", accent="#FFD400", fg="#FFFFFF",
                 title=["INA PREMIUM"], sub="ZA MIRNIJU I TIŠU VOŽNJU", logo=INA_LOGO, logo_tint="#FFFFFF"),
            dict(rect=(520, 520, 1024, 1024), bg="#005EB8", accent="#FFD400", fg="#FFFFFF",
                 title=["PRONAĐITE NAS"], sub="INA.HR", logo=INA_LOGO, logo_tint="#FFFFFF"),
        ]),
        # ---- Wawa station -> TIFON (whole station: pump, round signs, letters, price board, far signs)
        s("tifon_wawa_pump", "wawa_pump", "TIFON",
          recolor=[("#AD1C29", TIFON_Y, 45), ("#C61029", TIFON_Y, 45), ("#CE1031", TIFON_Y, 45), ("#AD1C31", TIFON_Y, 45),
                   ("#AD2031", TIFON_Y, 45), ("#39416B", "#242628", 45)],
          ops=[("logo_box", dict(rect=(110, 18, 530, 162), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04)),
               ("logo_box", dict(rect=(28, 858, 392, 1012), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04))]),
        s("tifon_wawa_round", "wawa_round", "TIFON",
          recolor=[("#AD1C29", "#1A1A1A", 50), ("#C61031", "#1A1A1A", 45), ("#AD1C31", "#1A1A1A", 45), ("#AD2031", "#1A1A1A", 45)],
          ops=[("logo_box", dict(rect=(104, 298, 906, 694), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04))]),
        s("tifon_wawa_round_far_1", "wawa_round_far_1", "TIFON",
          recolor=[("#AD1C29", "#1A1A1A", 50), ("#C61031", "#1A1A1A", 45)],
          ops=[("circle_logo", dict(center=(128, 128, 108), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.16))]),
        s("tifon_wawa_round_far_2", "wawa_round_far_2", "TIFON",
          recolor=[("#AD1C29", "#1A1A1A", 50), ("#C61031", "#1A1A1A", 45)],
          ops=[("circle_logo", dict(center=(64, 64, 55), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.14))]),
        s("tifon_wawa_round_sign_far_1", "wawa_round_sign_far_1", "TIFON",
          recolor=[("#AD1C29", "#1A1A1A", 50), ("#C61029", "#1A1A1A", 45)],
          ops=[("circle_logo", dict(center=(176, 56, 48), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.14)),
               ("circle_logo", dict(center=(185, 131, 27), bg="#F7F7F7", logo=TIFON_LOGO, margin=0.12))]),
        s("tifon_wawa_letters", "wawa_letters", "TIFON",
          ops=[("rect", dict(rect=(0, 0, 512, 256), bg=TIFON_Y)),
               ("logo_box", dict(rect=(52, 18, 460, 238), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04, radius=24))]),
        s("tifon_wawa_price_board", "wawa_price_board", "TIFON",
          recolor=[("#363852", "#23262B", 45), ("#2C4A8C", "#23262B", 50), ("#3A3F6E", "#23262B", 45), ("#39416B", "#23262B", 45)],
          ops=[("logo_box", dict(rect=(10, 24, 610, 222), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04)),
               ("logo_box", dict(rect=(10, 950, 610, 1008), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.05))]),
        s("tifon_wawa_price_sign_logo", "wawa_price_sign_logo", "TIFON",
          ops=[("rect", dict(rect=(0, 0, 512, 256), bg="#F2F2F2")),
               ("logo_box", dict(rect=(36, 30, 476, 226), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04))]),
        s("tifon_wawa_board_far_1", "wawa_board_far_1", "TIFON",
          recolor=[("#C8102E", TIFON_Y, 55), ("#AD1C29", TIFON_Y, 45), ("#B51518", TIFON_Y, 45), ("#C61430", TIFON_Y, 45), ("#AD1818", TIFON_Y, 45)],
          ops=[("logo_box", dict(rect=(32, 48, 262, 172), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04)),
               ("logo_box", dict(rect=(48, 304, 252, 428), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.04)),
               ("logo_box", dict(rect=(318, 20, 456, 106), bg="#FFFFFF", logo=TIFON_LOGO, margin=0.03))]),
    ]
    # ---------------------------------------------------------------- banks / ATMs
    L += [
        s("zaba_atm_header", "bofa_atm_header_2", "ZABA", **ZABA),
        # ATM menu/screen: keep the RFO ATM UI (Welcome to / card logos / Cash-Card-Receipt
        # buttons), only the bank logo zone is repainted with our bank's lockup.
        s("zaba_atm_menu", "bofa_atm_menu_2", "ZABA",
          ops=[("grad_logo", dict(rect=(36, 112, 476, 198), logo="banke/zaba.png", margin=0.05))]),
        s("zaba_atm_screen", "bofa_atm_screen", "ZABA",
          ops=[("grad_logo", dict(rect=(22, 156, 490, 260), logo="banke/zaba.png", margin=0.04))]),
        s("zaba_billboard", "bofa_miami_bb1", "ZABA", subtitle="Više od banke.", sub_fg="333333", sub_font="mont_m", sub_tracking=0.02, sub_h=0.13, **ZABA),
        s("pbz_atm_header", "chase_atm_header", "PBZ", **PBZ),
        s("pbz_atm_menu", "chase_atm_menu", "PBZ",
          ops=[("grad_logo", dict(rect=(40, 98, 472, 198), logo="banke/pbz.png", margin=0.05))]),
        s("pbz_atm_screen", "chase_atm_screen", "PBZ",
          ops=[("grad_logo", dict(rect=(44, 162, 466, 266), logo="banke/pbz.png", margin=0.05))]),
        s("erste_atm_header", "citibank_atm_header", "ERSTE", **ERSTE),
        s("erste_atm_menu", "citibank_atm_menu_2", "ERSTE",
          ops=[("grad_logo", dict(rect=(74, 94, 438, 208), logo="banke/erstebank.svg", margin=0.05))]),
        s("erste_atm_screen", "citibank_atm_screen", "ERSTE",
          ops=[("grad_logo", dict(rect=(74, 146, 438, 274), logo="banke/erstebank.svg", margin=0.05))]),
        s("otp_atm_header", "tdbank_atm_header_1", "OTP", **OTP),
        s("otp_atm_menu", "tdbank_atm_menu", "OTP",
          ops=[("grad_logo", dict(rect=(48, 68, 464, 220), logo="banke/otp_banka_2.png", margin=0.05))]),
        s("otp_round_sign", "tdbank_round_sign", "OTP", **OTP),
        s("raiffeisen_atm_header", "truist_atm_header", "RAIFFEISEN", **RAIFF),
        s("raiffeisen_atm_menu", "truist_atm_menu", "RAIFFEISEN",
          ops=[("grad_logo", dict(rect=(54, 86, 458, 208), logo="banke/raiffeisen.png", margin=0.05))]),
        s("raiffeisen_square_sign", "truist_square_sign", "RAIFFEISEN", **RAIFF),
        s("hpb_atm_header", "santander_atm_header", "HPB", **HPB),
        s("hpb_atm_menu", "santander_atm_menu", "HPB",
          ops=[("grad_logo", dict(rect=(54, 92, 458, 198), logo="banke/hpb.png", margin=0.05))]),
        s("hpb_lobby_wall", "santander_lobby_wall", "HPB", **HPB),
        s("addiko_atm_header", "pnc_atm_header", "ADDIKO", **ADDIKO),
        s("addiko_atm_menu", "pnc_atm_menu", "ADDIKO",
          ops=[("grad_logo", dict(rect=(58, 80, 454, 212), logo="banke/addiko_bank_2.png", margin=0.05))]),
        s("imex_atm_header", "capitalone_atm_header", "IMEX", **IMEX),
        s("agram_atm_header", "hsbc_atm_header", "AGRAM", **AGRAM),
    ]
    # ------------------------------------------------------------ retail store signs
    # Real fascia look per brand instead of one shared "white gradient + coloured bar" template:
    # white plain plates for Konzum/Kaufland/SPAR/dm/Nama/Emmezeta/Plodine, blue fascia with the
    # Lidl circle, red fascia with the real Tommy wordmark (tommy.hr), yellow Lesnina plate.
    L += [
        s("konzum_sign_1", "store_sign_1a8d6c95", "KONZUM", logo="trgovine/konzum_2.png", bg="FFFFFF", plain_bg=True, mx=0.08, my=0.22),
        s("konzum_sign_2", "store_sign_2ceab36a", "KONZUM", logo="trgovine/konzum_2.png", bg="FFFFFF", plain_bg=True, mx=0.06, my=0.24),
        s("lidl_sign_1", "store_sign_38c74ead", "LIDL", logo="trgovine/lidl_hrvatska_t.png", bg="0050AA", plain_bg=True, mx=0.24, my=0.10),
        s("lidl_sign_2", "store_sign_3cfc0e3a", "LIDL", logo="trgovine/lidl_hrvatska_t.png", bg="0050AA", plain_bg=True, mx=0.14, my=0.10),
        s("plodine_sign", "store_sign_4a309136", "PLODINE", logo="trgovine/plodine.png", bg="FFFFFF", plain_bg=True, mx=0.06, my=0.26),
        s("kaufland_sign", "store_sign_54224478", "KAUFLAND", logo="trgovine/kaufland_hrvatska.svg", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.24),
        s("spar_sign", "store_sign_0e05ae92", "SPAR", logo="trgovine/spar_hrvatska.png", bg="FFFFFF", plain_bg=True, mx=0.08, my=0.24),
        s("tommy_sign", "store_sign_6c085404", "TOMMY", custom="tommy", bg="E30613", bg2="C9040F", fg="FFFFFF"),
        s("dm_sign", "store_sign_42d225cd", "DM", logo="trgovine/dm.png", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.12),
        s("nama_sign", "store_sign_7501ca9a", "NAMA", logo="trgovine/nama.png", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.20),
        s("emmezeta_sign", "store_sign_841883fb", "EMMEZETA", logo="trgovine/emmezeta.svg", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.24),
        s("lesnina_sign", "store_sign_8e59a0c0", "LESNINA", logo="trgovine/lesnina.png", bg="FFFFFF", plain_bg=True, mx=0.05, my=0.20),
    ]
    # ------------------------------------------------------------- food and drinks
    COCKTA = dict(logo="hrana_pice/cockta.svg", bg="1E4FA0", bg2="17418A", mx=0.10, my=0.16)
    OZU = dict(logo="hrana_pice/ozujsko.svg", bg="FFF8E6", plain_bg=True, mx=0.08, my=0.12)
    KARLO = dict(logo="hrana_pice/karlovacko.png", bg="FFF8E6", plain_bg=True, mx=0.08, my=0.12)
    L += [
        s("cockta_can", "coke_can", "COCKTA", **COCKTA),
        s("cockta_bottle", "coke_bottle", "COCKTA", **COCKTA),
        s("jamnica_sprite_can", "sprite_can", "JAMNICA", logo="hrana_pice/jamnica.png", bg="FFFFFF", plain_bg=True, mx=0.09, my=0.12),
        s("cedevita_fanta_can", "fanta_can", "CEDEVITA", logo="hrana_pice/cedevita.png", bg="FFF6EC", plain_bg=True, mx=0.08, my=0.14),
        s("ozujsko_budweiser_can", "budweiser_can", "OŽUJSKO", **OZU),
        s("ozujsko_budweiser_bottle", "budweiser_bottle", "OŽUJSKO", **OZU),
        s("karlovacko_coors_can", "coors_light_can", "KARLOVAČKO", **KARLO),
        s("vindija_tropicana_carton", "tropicana_carton", "VINDIJA", logo="hrana_pice/vindija.png", bg="FFFFFF", plain_bg=True, mx=0.09, my=0.12),
        s("badel_jack_daniels", "jack_daniels", "BADEL 1862", logo="hrana_pice/badel_1862.svg", bg="1C1C1C", plain_bg=True, mx=0.10, my=0.18),
        s("podravka_campbells_soup", "campbells_soup_tomato", "PODRAVKA", logo="hrana_pice/podravka.svg", bg="FFFFFF", plain_bg=True, mx=0.09, my=0.12),
        s("vegeta_campbells_pack", "campbells_pack", "VEGETA", logo="hrana_pice/vegeta_2.png", bg="FFFFFF", plain_bg=True, mx=0.07, my=0.10),
        s("zvijezda_goya_olive_oil", "goya_olive_oil", "ZVIJEZDA", logo="hrana_pice/zvijezda.png", bg="FFFFFF", plain_bg=True, mx=0.09, my=0.12),
        s("kras_lays_bag", "lays_bag", "KRAŠ", logo="hrana_pice/kras_2.png", bg="FFFFFF", plain_bg=True, mx=0.03, my=0.08),
        s("kras_hersheys_bar", "hersheys_bar", "KRAŠ", logo="hrana_pice/kras_2.png", bg="FFFFFF", plain_bg=True, mx=0.03, my=0.08),
    ]
    # -------------------------------------------------- post / energy / telecom
    POSTA = dict(logo="telekom_energija_posta/hrvatska_posta.svg", bg="FFE000", plain_bg=True, mx=0.10, my=0.16)
    HEP = dict(logo="telekom_energija_posta/hep.svg", bg="FFFFFF", plain_bg=True, mx=0.09, my=0.18)
    L += [
        s("hrvatska_posta_round_sign", "usps_round_sign", "HRVATSKA POŠTA", **POSTA),
        s("hrvatska_posta_road_sign", "usps_road_sign", "HRVATSKA POŠTA", **POSTA),
        s("hep_beach_sign", "fpl_beach_sign", "HEP", **HEP),
        s("hep_power_plant_signs", "fpl_power_plant_signs", "HEP", **HEP),
        s("hep_substation_sign", "fpl_substation_sign", "HEP", **HEP),
        s("ht_billboard", "tmobile_5g_bb1", "HT", logo="telekom_energija_posta/hrvatski_telekom.png", bg="E20074", bg2="C4005F",
          tint="FFFFFF", subtitle="Najbrža 5G mreža u Hrvatskoj", sub_fg="FFFFFF", sub_font="mont_sb", sub_tracking=0.02, sub_h=0.13),
        s("a1_billboard", "tmobile_5g_bb2", "A1", logo="telekom_energija_posta/a1_hrvatska.png", bg="E30613", bg2="C00510",
          tint="FFFFFF", subtitle="5G mreža – sve u jednom", sub_fg="FFFFFF", sub_font="rubik_m", sub_tracking=0.02, sub_h=0.13),
    ]
    # ------------------------------------------------- transit / airport / landmarks
    L += [
        s("croatia_airlines_board", "mia_airlines_board_2", "CROATIA AIRLINES", logo="telekom_energija_posta/croatia_airlines.png", bg="FFFFFF", plain_bg=True, stripe=dict(color="0B2D71", h=0.05), mx=0.10, my=0.12),
        s("croatia_airlines_board_far", "mia_airlines_board_2_far_2", "CROATIA AIRLINES", logo="telekom_energija_posta/croatia_airlines.png", bg="FFFFFF", plain_bg=True, stripe=dict(color="0B2D71", h=0.05), mx=0.10, my=0.12),
        s("hz_train_logo", "brightline_train_logo_1", "HŽ PUTNIČKI PRIJEVOZ", logo="telekom_energija_posta/hz_putnicki_prijevoz.svg", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.14),
        s("hz_train_word", "brightline_train_word", "HŽ PUTNIČKI PRIJEVOZ", logo="telekom_energija_posta/hz_putnicki_prijevoz.svg", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.14),
        s("zet_transit_office", "miami_dade_transit_office", "ZET", logo="telekom_energija_posta/zet_zagreb.png", bg="FFFFFF", plain_bg=True, mx=0.10, my=0.16),
        s("luka_rijeka_port_sign", "portmiami_main_sign", "LUKA RIJEKA", logo="telekom_energija_posta/lucka_uprava_rijeka_2.png", bg="FFFFFF", plain_bg=True, mx=0.08, my=0.14),
    ]
    return L


def load_inventory():
    rows = list(csv.DictReader(open(INV, encoding="utf-8")))
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    return by


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="only these out names")
    ap.add_argument("--png-only", action="store_true")
    ap.add_argument("--dgtex-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    L = specs()
    outs = [x["out"] for x in L]
    assert len(outs) == len(set(outs)), "duplicate out names"
    by = load_inventory()
    if args.only:
        L = [x for x in L if x["out"] in args.only]
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    result_path = ROOT / "build" / "brands_result.json"
    results = json.loads(result_path.read_text(encoding="utf-8")) if result_path.is_file() else {}

    print(f"{len(L)} spec(s)")
    for i, sp in enumerate(L, 1):
        name = sp["out"]
        rfo = by.get(sp["rfo"])
        if not rfo:
            print(f"[{i}] {name}: RFO slot {sp['rfo']} NOT FOUND in inventory")
            continue
        r = rfo[0]
        w, h = int(r["width"]), int(r["height"])
        key = r["key"]
        pool_rel = r["pool_rel"]
        png = PNG_DIR / f"{name}.png"
        out = OUT_DIR / f"{name}.dgtex"
        rec = dict(out=name, rfo=r["file"], rfo_name=sp["rfo"], brand=sp["brand"], key=key, pool_rel=pool_rel,
                   width=w, height=h, format=r["format"])
        if not args.dgtex_only:
            try:
                if sp.get("ops") is not None or sp.get("poster") is not None or sp.get("recolor") is not None:
                    # Layout-aware: RFO source image + recolour + box patches (see brand_layout.py)
                    img = brand_layout.compose_patched(sp, r)
                else:
                    img = rco_tex.compose(sp, (w, h))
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
            continue
        except Exception as e:
            print(f"[{i}] {name}: REPLACE EXC {e}")
            traceback.print_exc()
            rec["dgtex_error"] = str(e)
            results[name] = rec
            continue
        dt = time.time() - t0
        try:
            rd = dgtex.read_dgtex(out)
            ok = (f"0x{rd['key']:016X}" == key and rd["pool_rel"] == pool_rel and rd["action"] == dgtex.REPLACE
                  and out.stat().st_size > 1024)
            rec.update(dgtex=str(out), dgtex_bytes=out.stat().st_size, key_out=f"0x{rd['key']:016X}",
                       pool_rel_out=rd["pool_rel"], verified=bool(ok), seconds=round(dt, 2))
            print(f"[{i}/{len(L)}] {name}: dgtex {out.stat().st_size//1024}KB in {dt:.1f}s verified={ok}")
            if not ok:
                rec["dgtex_error"] = "verification mismatch"
        except Exception as e:
            print(f"[{i}] {name}: VERIFY ERROR {e}")
            rec["dgtex_error"] = f"verify: {e}"
        results[name] = rec
        result_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    result_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    done = [k for k, v in results.items() if v.get("verified")]
    print(f"TOTAL verified: {len(done)}")


if __name__ == "__main__":
    main()
