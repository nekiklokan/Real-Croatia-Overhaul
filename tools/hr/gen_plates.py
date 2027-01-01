#!/usr/bin/env python3
"""Generate Croatian replacement PNGs for every RFO license-plate slot (512x256)."""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image, ImageDraw  # noqa: E402
import common as C  # noqa: E402

W, H = 512, 256
S = 2  # supersampling


def _clip_layer(bg: Image.Image, radius: int = 21, inset: int = 10) -> Image.Image:
    """Put bg (512x256 RGBA) inside plate inner area, rounded, on transparent canvas."""
    bg = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    mask = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (inset * 2, inset * 2, (W - inset) * 2 - 1, (H - inset) * 2 - 1), radius=radius * 2, fill=255)
    mask = mask.resize((W, H), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(bg)
    out.putalpha(mask)
    return out


def _outline(canvas: Image.Image, color=(18, 18, 18), radius: int = 26, inset: int = 6, width: int = 5) -> None:
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(
        (inset * S, inset * S, (W - inset) * S - 1, (H - inset) * S - 1),
        radius=radius * S, outline=color, width=width * S)
    canvas.alpha_composite(lay)


def draw_eu_strip(im: Image.Image, x0: int = 10, x1: int = 64) -> None:
    """Draw blue EU band with 12 stars + HR on the supersampled canvas (S=2)."""
    d = ImageDraw.Draw(im)
    b, t = x0 * S, 10 * S
    r = x1 * S
    bot = (H - 10) * S
    d.rounded_rectangle((b, t, r, bot), radius=21 * S, fill=C.BLUE_EU)
    d.rectangle((r - 24 * S, t, r, bot), fill=C.BLUE_EU)  # square right edge
    cx = (b + r - 0) / 2 - 0  # visual centre of visible strip
    cx = (b + r) / 2 - 0
    cy = t + 54 * S
    rad = 19 * S
    for k in range(12):
        ang = -3.14159265 / 2 + k * 3.14159265 / 6
        C.draw_star(d, cx + rad * __import__("math").cos(ang), cy + rad * __import__("math").sin(ang),
                    4.6 * S, C.YELLOW_EU)
    f = C.font(C.F_NARROW, 36 * S)
    d.text((cx, t + 190 * S), "HR", font=f, fill=(255, 255, 255, 255), anchor="mm")


def standard_plate(city: str, number: str, bg=(243, 245, 241), dark=(18, 18, 18)) -> Image.Image:
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6 * S, 6 * S, (W - 6) * S - 1, (H - 6) * S - 1), radius=26 * S,
                        fill=bg + (255,), outline=dark, width=5 * S)
    draw_eu_strip(im)
    # city code
    C.put_text(im, city, (74 * S, 58 * S, 178 * S, 206 * S), C.F_NARROW, fill=dark, start=130 * S)
    # coat of arms
    grb = C.trim(C.flag("grb_hrvatske.png"))
    C.paste(im, grb, 214 * S, 128 * S, 76 * S, 100 * S)
    # number
    C.put_text(im, number, (252 * S, 54 * S, 500 * S, 206 * S), C.F_NARROW, fill=dark, start=130 * S)
    return im.resize((W, H), Image.Resampling.LANCZOS)


def sticker(im: Image.Image, text: str) -> None:
    """Small yellow registration sticker top-right (drawn at S scale)."""
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = (W - 100) * S, 13 * S, (W - 22) * S, 62 * S
    d.rounded_rectangle((x0, y0, x1, y1), radius=5 * S, fill=(250, 205, 25, 255),
                        outline=(18, 18, 18, 255), width=2 * S)
    C.put_text(im, "HR", (x0, y0 + 3 * S, x1, y0 + 24 * S), C.F_BOLD, fill=(15, 15, 15, 255), start=18 * S)
    C.put_text(im, text, (x0 + 2 * S, y0 + 25 * S, x1 - 2 * S, y1 - 3 * S), C.F_BOLD, fill=(15, 15, 15, 255), start=14 * S)


def theme_plate(spec: dict) -> Image.Image:
    bg = spec.get("bg", ("solid", (20, 40, 90)))
    kind = bg[0]
    if kind == "solid":
        base = Image.new("RGB", (W, H), C.rgb(bg[1]))
    elif kind == "grad":
        horiz = len(bg) > 4 and bg[4] == "h"
        c3 = bg[3] if len(bg) > 3 and isinstance(bg[3], (tuple, list, str)) else None
        base = C.gradient(W, H, bg[1], bg[2], horizontal=horiz, c3=c3).convert("RGB")
    elif kind == "checker":
        base = C.checkerboard(W, H, 32, (255, 255, 255), (222, 28, 40)).convert("RGB")
        # soft darkening toward edges not needed
    elif kind == "flag":
        base = C.cover(C.load("flags_symbols/zastava_hrvatske.png"), W, H).convert("RGB")
    elif kind == "photo":
        ph = C.cover(C.load(bg[1]), W, H).convert("RGB")
        f = bg[2] if len(bg) > 2 else 0.55
        base = Image.blend(ph, Image.new("RGB", (W, H), (10, 12, 20)), 1 - f)
    else:
        raise ValueError(kind)
    if spec.get("checker_overlay"):
        ch = C.checkerboard(W, H, 32, (255, 255, 255), (222, 28, 40))
        base = Image.blend(base, ch.convert("RGB"), spec["checker_overlay"])
    canvas = _clip_layer(base)

    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    im.alpha_composite(canvas.resize((W * S, H * S), Image.Resampling.LANCZOS))
    d = ImageDraw.Draw(im)

    if spec.get("corners"):
        l, r = spec["corners"]
        C.put_text(im, l, (22 * S, 20 * S, 90 * S, 70 * S), C.F_BOLD, fill=spec.get("corner_fill", (255, 255, 255, 255)), start=40 * S)
        C.put_text(im, r, ((W - 90) * S, 20 * S, (W - 22) * S, 70 * S), C.F_BOLD, fill=spec.get("corner_fill", (255, 255, 255, 255)), start=40 * S)

    text = spec.get("text", (255, 255, 255))
    stroke = spec.get("stroke", (0, 0, 0))
    sw = spec.get("sw", 2)
    has_sticker = bool(spec.get("sticker"))
    tb = spec.get("title_box", (24 * S, 10 * S, (W - (104 if has_sticker else 24)) * S, 74 * S))
    if spec.get("title"):
        C.put_text(im, spec["title"], tb, spec.get("title_font", C.F_IMPACT), fill=text + (255,),
                   stroke_width=sw * S, stroke_fill=stroke + (255,), start=int((tb[3] - tb[1]) * 1.5))
    logo = spec.get("logo")
    if logo:
        kind_l, rel = logo[0], logo[1]
        lg = C.trim(C.brand(rel) if kind_l == "brand" else C.flag(rel))
        y0 = 74 * S if spec.get("title") else 26 * S
        y1 = 198 * S if spec.get("sub") else (H - 20) * S
        C.paste(im, lg, 256 * S, (y0 + y1) / 2, spec.get("logo_w", 220) * S, (y1 - y0 - 6 * S))
    if spec.get("sub"):
        sb = spec.get("sub_box", (24 * S, 198 * S, 488 * S, 246 * S))
        C.put_text(im, spec["sub"], sb, spec.get("sub_font", C.F_BOLD), fill=text + (255,),
                   stroke_width=sw * S, stroke_fill=stroke + (255,), start=int((sb[3] - sb[1]) * 1.5))
    if has_sticker:
        sticker(im, spec["sticker"])
    _outline(im, spec.get("border", (18, 18, 18)) + (255,))
    return im.resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------------------------------
def build_specs():
    specs = {}

    def std(name, city, num):
        specs[name] = {"kind": "std", "city": city, "number": num}

    def th(name, title, sub, bg, logo=None, text=(255, 255, 255), sticker="ZG 123-AB",
           stroke=(0, 0, 0), sw=2, **extra):
        s = {"kind": "theme", "title": title, "sub": sub, "bg": bg, "logo": logo, "text": text,
             "sticker": sticker, "stroke": stroke, "sw": sw}
        s.update(extra)
        specs[name] = s

    # ---- standard slots -----------------------------------------------------------------
    std("fl_standard_sunshine_state", "ZG", "123-AB")

    # ---- Croatian cities for the 17 generic plate_* slots + 2 Georgia slots --------------------
    city_slots = [
        ("plate_2ab0b2fc", "ST", "456-CD", "SPLIT"),
        ("plate_3453e3bf", "RI", "789-EF", "RIJEKA"),
        ("plate_36ff6e5d", "OS", "123-GH", "OSIJEK"),
        ("plate_7a0ff9ee", "ZD", "456-IJ", "ZADAR"),
        ("plate_82d95346", "PU", "789-KL", "PULA"),
        ("plate_85fbeceb", "DU", "123-MN", "DUBROVNIK"),
        ("plate_867128f1", "ČK", "456-OP", "ČAKOVEC"),
        ("plate_8cf9c6f7", "VŽ", "789-RS", "VARAŽDIN"),
        ("plate_923b0db5", "KC", "123-TV", "KOPRIVNICA"),
        ("plate_a0dbbcd3", "SB", "456-UV", "SLAVONSKI BROD"),
        ("plate_a7738e94", "VT", "789-ZA", "VIROVITICA"),
        ("plate_cfdf6d47", "PŽ", "123-BC", "POŽEGA"),
        ("plate_d3fd5c96", "GS", "456-DE", "GOSPIĆ"),
        ("plate_d6c031f7", "MA", "789-FG", "MAKARSKA"),
        ("plate_daeb4f1a", "KA", "123-HI", "KARLOVAC"),
        ("plate_e624961c", "KR", "456-JK", "KRAPINA"),
        ("plate_e82a8638", "SK", "789-LM", "SISAK"),
    ]
    for slot, city, num, _ in city_slots:
        std(slot, city, num)
    specs["georgia_classic_plate"] = {"kind": "std", "city": "VK", "number": "123-NO"}
    specs["georgia_peach_plate"] = {"kind": "std", "city": "VU", "number": "456-PR"}

    # ---- themed / sports / organisations ------------------------------------------------------
    th("fl_agriculture", "SLAVONIJA", "ZLATNA DOLINA", ("grad", (238, 196, 56), (150, 104, 24)),
       text=(255, 255, 255), stroke=(70, 40, 0), sticker="OS 123-GH", logo=None)
    th("fl_air_force", "HRZ i PZO", "HRVATSKO RATNO ZRAKOPLOVSTVO", ("grad", (36, 96, 176), (120, 176, 232)),
       text=(255, 255, 255), stroke=(10, 34, 80), sticker="ZG 220-FA", logo=None)
    th("fl_army", "HRVATSKA VOJSKA", "OSRH", ("grad", (86, 98, 56), (46, 54, 32)),
       text=(240, 230, 190), stroke=(20, 24, 12), sticker="ZG 101-VJ", logo=("flag", "grb_hrvatske.png"))
    th("fl_blue_angels", "KRILA OLUJE", "HRVATSKA", ("grad", (12, 60, 150), (70, 150, 220)),
       text=(255, 255, 255), stroke=(8, 24, 70), sticker="ZG 330-KO", logo=None)
    th("fl_challenger_columbia", "RIMAC", "NEVERA", ("solid", (232, 234, 238)),
       text=(20, 22, 28), stroke=(232, 234, 238), sw=0, sticker="ZG 500-RM", logo=("brand", "auto/rimac_automobili.png"),
       title_font=C.F_BOLD)
    th("fl_city_gov", "GRAD ZAGREB", "GRADSKI URED", ("solid", (242, 202, 42)),
       text=(16, 42, 110), stroke=(242, 202, 42), sw=0, sticker="ZG 100-GZ", logo=("flag", "grb_hrvatske.png"),
       logo_w=170, logo_h=118)
    th("fl_classic_green", "HRVATSKA", "JADRANSKA", ("solid", (10, 104, 72)),
       text=(255, 255, 255), stroke=(4, 50, 34), sticker="ZG 123-AB", corners=("19", "62"),
       corner_fill=(255, 255, 255))
    th("fl_coast_guard", "OBALNA STRAŽA", "REPUBLIKA HRVATSKA", ("grad", (14, 58, 122), (40, 110, 180)),
       text=(255, 255, 255), stroke=(8, 26, 60), sticker="RI 200-OS", logo=None)
    th("fl_conserve_wildlife", "ZAŠTITA PRIRODE", "HRVATSKA", ("grad", (40, 120, 64), (16, 70, 40)),
       text=(255, 255, 255), stroke=(8, 40, 20), sticker="GS 300-ZP", logo=None)
    th("fl_county_gov", "ŽUPANIJA", "REPUBLIKA HRVATSKA", ("grad", (28, 72, 140), (16, 42, 92)),
       text=(250, 210, 70), stroke=(8, 20, 50), sticker="ZG 200-ŽU", logo=("flag", "grb_hrvatske.png"))
    th("fl_delta_sigma_theta", "STUDENTI", "UNIZG", ("grad", (78, 30, 110), (40, 14, 64)),
       text=(255, 255, 255), stroke=(20, 6, 34), sticker="ZG 400-ST", logo=None)
    th("fl_design_district_luxury", "LUKSUZ HRVATSKA", "DIZAJN DISTRIKT", ("grad", (24, 22, 20), (64, 54, 34)),
       text=(240, 200, 100), stroke=(0, 0, 0), sticker="ZG 888-LX", logo=None)
    th("fl_discover_oceans", "OTKRIJ JADRAN", "HRVATSKO MORE", ("grad", (8, 96, 168), (4, 40, 100), (8, 96, 168)),
       text=(255, 255, 255), stroke=(4, 24, 60), sticker="ZD 250-JA", logo=None)
    th("fl_dont_tread_on_me", "NE GAZI ME", "SLOBODA", ("solid", (242, 204, 32)),
       text=(20, 20, 20), stroke=(242, 204, 32), sw=0, sticker="ZG 177-SL", logo=("flag", "sahovnica.png"))
    th("fl_embry_riddle", "FER", "ZAGREB", ("grad", (18, 42, 92), (36, 78, 150)),
       text=(255, 255, 255), stroke=(8, 18, 44), sticker="ZG 610-FE", logo=None)
    th("fl_endless_summer", "BESKRAJNO LJETO", "JADRAN", ("grad", (250, 170, 70), (150, 70, 140), (40, 40, 110)),
       text=(255, 255, 255), stroke=(60, 20, 60), sticker="ST 321-LJ", logo=None)
    th("fl_end_breast_cancer", "ZA ŽIVOT", "HRVATSKA", ("grad", (236, 90, 150), (170, 40, 100)),
       text=(255, 255, 255), stroke=(90, 10, 50), sticker="ZG 350-RU", logo=None)
    th("fl_everglades", "KOPAČKI RIT", "MOČVARA", ("grad", (50, 104, 58), (20, 58, 36)),
       text=(255, 255, 255), stroke=(10, 30, 16), sticker="OS 410-KR", logo=None)
    th("fl_explore_off_road", "OFF ROAD", "HRVATSKA", ("grad", (126, 82, 36), (60, 38, 18)),
       text=(255, 255, 255), stroke=(30, 16, 6), sticker="ZG 404-OR", logo=None)
    th("fl_family_values", "OBITELJ", "HRVATSKA", ("grad", (186, 54, 54), (110, 26, 32)),
       text=(255, 255, 255), stroke=(50, 8, 10), sticker="ZG 700-OB", logo=("flag", "grb_hrvatske.png"))
    th("fl_florida_bay_forever", "JADRAN", "ZAUVIJEK", ("grad", (0, 96, 158), (0, 44, 92)),
       text=(255, 255, 255), stroke=(0, 20, 50), sticker="RI 123-JA", logo=None)
    th("fl_florida_gators", "HRVATSKA", "HNS", ("checker",),
       text=(255, 255, 255), stroke=(190, 20, 30), sticker="ZG 1990-HN", logo=("brand", "odjeca_sport/hns_3.png"),
       logo_w=230, title_box=(26 * S, 8 * S, (W - 108) * S, 66 * S))
    th("fl_florida_gulf_coast_university", "UNIRI", "SVEUČILIŠTE U RIJECI", ("grad", (20, 74, 148), (12, 44, 96)),
       text=(255, 255, 255), stroke=(6, 20, 50), sticker="RI 456-UN", logo=None)
    th("fl_florida_state_university", "UNIZG", "SVEUČILIŠTE U ZAGREBU", ("grad", (150, 32, 44), (90, 16, 26)),
       text=(250, 214, 90), stroke=(40, 8, 12), sticker="ZG 1669-UN", logo=None)
    th("fl_florida_whales", "KITOVI", "JADRANA", ("grad", (24, 70, 140), (8, 36, 84)),
       text=(255, 255, 255), stroke=(6, 18, 44), sticker="ZD 600-KT", logo=None)
    th("fl_golf_capital", "GOLF", "ISTRA", ("grad", (44, 132, 70), (18, 76, 44)),
       text=(255, 255, 255), stroke=(8, 40, 20), sticker="PU 500-GF", logo=None)
    th("fl_gopher_tortoise", "KORNATI", "NACIONALNI PARK", ("grad", (40, 108, 150), (14, 60, 96)),
       text=(255, 255, 255), stroke=(6, 28, 50), sticker="ZD 700-KO", logo=None)
    th("fl_highway_patrol_fhp", "PROMETNA POLICIJA", "MUP RH", ("grad", (24, 32, 48), (10, 14, 24)),
       text=(250, 206, 70), stroke=(0, 0, 0), sticker="ZG 1950-PP", logo=("flag", "mup_rh.png"),
       logo_w=190, logo_h=112)
    th("fl_inter_miami_cf", "INTER", "ZAPREŠIĆ", ("grad", (24, 58, 132), (12, 30, 76)),
       text=(255, 255, 255), stroke=(6, 16, 44), sticker="ZG 700-IN", logo=("flag", "sahovnica.png"),
       logo_w=120)
    th("fl_jacksonville_jaguars", "ISTRA", "PULA", ("grad", (242, 202, 24), (206, 156, 8)),
       text=(24, 70, 40), stroke=(242, 202, 24), sw=0, sticker="PU 1961-I", logo=None)
    th("fl_margaritaville", "KORČULA", "JADRANSKI OTOK", ("grad", (0, 148, 176), (0, 84, 120)),
       text=(255, 255, 255), stroke=(0, 34, 50), sticker="DU 600-KO", logo=None)
    th("fl_marine_corps", "HRVATSKA VOJSKA", "TEMELJNA BOJNA", ("grad", (74, 84, 52), (38, 44, 26)),
       text=(240, 230, 190), stroke=(16, 20, 10), sticker="ZG 800-TB", logo=("flag", "grb_hrvatske.png"))
    th("fl_marine_wildlife", "JADRANSKA FAUNA", "ZAŠTITA PRIRODE", ("grad", (0, 118, 158), (0, 62, 98)),
       text=(255, 255, 255), stroke=(0, 26, 46), sticker="ZD 500-JF", logo=None)
    th("fl_masonic", "SLOBODNI ZIDARI", "HRVATSKA", ("grad", (24, 36, 76), (10, 16, 38)),
       text=(240, 206, 110), stroke=(0, 0, 0), sticker="ZG 1781-SZ", logo=None)
    th("fl_miami_dolphins", "DINAMO", "ZAGREB", ("grad", (22, 64, 156), (10, 36, 96)),
       text=(255, 255, 255), stroke=(4, 18, 60), sticker="ZG 1945-DN", logo=("brand", "odjeca_sport/gnk_dinamo_2.png"),
       logo_w=190, logo_h=118)
    th("fl_miami_heat", "ZADAR", "KOŠARKA", ("grad", (24, 24, 28), (54, 26, 14)),
       text=(255, 255, 255), stroke=(0, 0, 0), sticker="ZD 2004-KK", logo=None)
    th("fl_miami_marlins", "OSIJEK", "NK OSIJEK", ("grad", (22, 62, 144), (10, 32, 84)),
       text=(255, 255, 255), stroke=(4, 16, 50), sticker="OS 1947-NK", logo=("brand", "odjeca_sport/nk_osijek.png"),
       logo_w=150, logo_h=118)
    th("fl_miami_police_heroes", "POLICIJA", "HRABRIMA", ("grad", (26, 36, 54), (10, 14, 24)),
       text=(250, 206, 70), stroke=(0, 0, 0), sticker="ZG 1991-PH", logo=("flag", "mup_rh.png"),
       logo_w=190, logo_h=112)
    th("fl_nascar", "RALLY CROATIA", "WRC", ("grad", (206, 34, 40), (120, 14, 20)),
       text=(255, 255, 255), stroke=(40, 4, 8), sticker="ZG 2021-RC", logo=None)
    th("fl_navy", "HRVATSKA MORNARICA", "HRM", ("grad", (22, 56, 122), (8, 24, 64)),
       text=(255, 255, 255), stroke=(4, 12, 34), sticker="ST 1991-HM", logo=("flag", "grb_hrvatske.png"))
    th("fl_navy_submariner", "HRM", "PODMORNICA", ("grad", (16, 38, 84), (6, 14, 36)),
       text=(255, 255, 255), stroke=(0, 6, 20), sticker="ST 900-PD", logo=None)
    th("fl_orlando_magic", "RIJEKA", "HNK RIJEKA", ("solid", (242, 244, 248)),
       text=(22, 74, 150), stroke=(242, 244, 248), sw=0, sticker="RI 1946-HR",
       logo=("brand", "odjeca_sport/hnk_rijeka.png"), logo_w=170, logo_h=118)
    th("fl_paratrooper", "PADOBRANCI", "HRVATSKA VOJSKA", ("grad", (58, 92, 58), (26, 46, 30)),
       text=(240, 230, 190), stroke=(10, 20, 10), sticker="ZG 1991-PD", logo=None)
    th("fl_protect_our_reefs", "ČUVAJMO JADRAN", "GREBENI", ("grad", (0, 136, 166), (0, 72, 108)),
       text=(255, 255, 255), stroke=(0, 30, 50), sticker="ST 500-GR", logo=None)
    th("fl_railroad_safety", "HŽ", "HRVATSKE ŽELJEZNICE", ("solid", (242, 244, 248)),
       text=(16, 60, 130), stroke=(242, 244, 248), sw=0, sticker="ZG 1991-HŽ", logo=None)
    th("fl_salutes_firefighters", "VATROGASCI", "HRVATSKA", ("grad", (196, 32, 32), (110, 14, 18)),
       text=(255, 255, 255), stroke=(50, 4, 6), sticker="ZG 1864-VG", logo=None)
    th("fl_save_the_bees", "SPASIMO PČELE", "HRVATSKA", ("solid", (244, 194, 22)),
       text=(20, 20, 20), stroke=(244, 194, 22), sw=0, sticker="ZG 500-PČ", logo=None)
    th("fl_share_the_road", "PODIJELI CESTU", "HRVATSKA", ("grad", (34, 100, 64), (14, 56, 36)),
       text=(255, 255, 255), stroke=(6, 30, 16), sticker="ZG 300-PC", logo=None)
    th("fl_sheriffs_association", "MUP RH", "HRVATSKA POLICIJA", ("grad", (232, 236, 242), (196, 204, 216)),
       text=(18, 44, 96), stroke=(232, 236, 242), sw=0, sticker="ZG 1991-MP", logo=("flag", "mup_rh.png"),
       logo_w=190, logo_h=110)
    th("fl_st_thomas_university", "UNIDU", "SVEUČILIŠTE U DUBROVNIKU", ("grad", (22, 62, 126), (10, 34, 78)),
       text=(255, 255, 255), stroke=(4, 16, 44), sticker="DU 2003-UN", logo=None)
    th("fl_state_gov", "REPUBLIKA HRVATSKA", "VLADA RH", ("grad", (244, 206, 44), (214, 166, 16)),
       text=(18, 34, 84), stroke=(244, 206, 44), sw=0, sticker="ZG 1990-RH", logo=("flag", "grb_hrvatske.png"),
       logo_w=170, logo_h=116)
    th("fl_state_old", "HRVATSKA", "ZAGREB", ("solid", (234, 198, 22)),
       text=(22, 22, 22), stroke=(234, 198, 22), sw=0, sticker="ZG 543-AA", logo=None)
    th("fl_state_parks", "NACIONALNI PARKOVI", "PLITVICE", ("grad", (26, 108, 74), (10, 58, 40)),
       text=(255, 255, 255), stroke=(6, 30, 18), sticker="GS 1949-NP", logo=None)
    th("fl_state_wildflower", "CVIJET HRVATSKE", "PERUNIKA", ("grad", (104, 58, 146), (54, 26, 86)),
       text=(255, 255, 255), stroke=(24, 10, 40), sticker="ZD 300-CV", logo=None)
    th("fl_stetson_university", "UNIPU", "SVEUČILIŠTE U PULI", ("grad", (20, 72, 132), (10, 40, 80)),
       text=(255, 255, 255), stroke=(4, 18, 44), sticker="PU 2006-UN", logo=None)
    th("fl_stop_heart_disease", "ZDRAVO SRCE", "HRVATSKA", ("grad", (202, 34, 52), (116, 14, 28)),
       text=(255, 255, 255), stroke=(50, 6, 10), sticker="ZG 600-SR", logo=None)
    th("fl_support_education", "OBRAZOVANJE", "HRVATSKA", ("grad", (30, 104, 84), (12, 58, 46)),
       text=(255, 255, 255), stroke=(6, 28, 22), sticker="ZG 700-OB", logo=None)
    th("fl_support_our_troops", "PODRŠKA", "HRVATSKIM BRANITELJIMA", ("grad", (156, 32, 42), (88, 14, 22)),
       text=(255, 255, 255), stroke=(40, 4, 8), sticker="ZG 1991-PB", logo=("flag", "sahovnica.png"),
       logo_w=120, checker_overlay=0.0)
    th("fl_swim_for_life", "PLIVAJ ZA ŽIVOT", "JADRAN", ("grad", (0, 132, 196), (0, 70, 130)),
       text=(255, 255, 255), stroke=(0, 24, 50), sticker="ST 400-PZ", logo=None)
    th("fl_tampa_bay_buccaneers", "HAJDUK", "SPLIT", ("solid", (242, 244, 248)),
       text=(22, 56, 130), stroke=(242, 244, 248), sw=0, sticker="ST 1911-HJ",
       logo=("brand", "odjeca_sport/hnk_hajduk.png"), logo_w=180, logo_h=118)
    th("fl_tampa_bay_lightning", "VUKOVAR", "HRVATSKA", ("grad", (32, 74, 148), (14, 38, 88)),
       text=(255, 255, 255), stroke=(4, 14, 40), sticker="VU 1991-VK", logo=("flag", "grb_hrvatske.png"))
    th("fl_tampa_bay_rays", "ŠIBENIK", "HRVATSKA", ("grad", (242, 146, 24), (190, 90, 8)),
       text=(255, 255, 255), stroke=(70, 30, 0), sticker="ŠI 600-ŠB", logo=None)
    th("fl_team_usa", "HRVATSKA", "REPREZENTACIJA", ("flag",),
       text=(255, 255, 255), stroke=(10, 30, 90), sticker="ZG 1990-RH",
       logo=("brand", "odjeca_sport/hrvatska_reprezentacija.png"), logo_w=190, logo_h=118)
    th("fl_ucf", "UNIOS", "SVEUČILIŠTE U OSIJEKU", ("grad", (22, 54, 118), (10, 30, 70)),
       text=(255, 255, 255), stroke=(4, 14, 40), sticker="OS 1975-UN", logo=None)
    th("fl_university_of_miami", "UNIST", "SVEUČILIŠTE U SPLITU", ("grad", (22, 66, 136), (10, 36, 82)),
       text=(255, 255, 255), stroke=(4, 16, 44), sticker="ST 1974-UN", logo=None)
    th("fl_usf", "UNIZD", "SVEUČILIŠTE U ZADRU", ("grad", (22, 74, 126), (10, 42, 78)),
       text=(255, 255, 255), stroke=(4, 18, 44), sticker="ZD 2002-UN", logo=None)
    th("fl_veteran", "BRANITELJ", "HRVATSKA", ("grad", (34, 56, 118), (14, 26, 64)),
       text=(255, 255, 255), stroke=(4, 10, 30), sticker="ZG 1991-BR", logo=("flag", "sahovnica.png"),
       logo_w=110, checker_overlay=0.0)
    th("fl_vintage_1969", "HRVATSKA", "JADRANSKA", ("solid", (196, 34, 42)),
       text=(255, 255, 255), stroke=(90, 10, 16), sticker="ZG 1969-VN", corners=("19", "69"),
       corner_fill=(255, 255, 255))
    th("fl_vintage_1975", "HRVATSKA", "ZAGREB", ("solid", (242, 242, 238)),
       text=(24, 60, 140), stroke=(242, 242, 238), sw=0, sticker="ZG 1975-VN", corners=("19", "75"),
       corner_fill=(24, 60, 140))
    th("fl_walt_disney_world", "DALMATIA PARK", "HRVATSKA", ("grad", (22, 94, 176), (86, 168, 226)),
       text=(255, 255, 255), stroke=(8, 30, 80), sticker="ZG 2000-DP", logo=None)
    th("fl_wildlife_foundation", "HRVATSKE ŠUME", "ZAŠTITA DIVLJINE", ("grad", (36, 116, 64), (14, 64, 38)),
       text=(255, 255, 255), stroke=(6, 32, 18), sticker="ZG 800-HŠ", logo=None)
    th("fl_wild_dolphins", "DUPINI", "JADRANA", ("grad", (0, 108, 168), (0, 52, 100)),
       text=(255, 255, 255), stroke=(0, 22, 48), sticker="ZD 400-DU", logo=None)
    th("fl_woman_veteran", "BRANITELJICA", "HRVATSKA", ("grad", (126, 34, 62), (66, 14, 34)),
       text=(255, 255, 255), stroke=(30, 4, 14), sticker="ZG 1991-BŽ", logo=("flag", "grb_hrvatske.png"))
    return specs


def main():
    specs = build_specs()
    manifest = []
    for name, spec in specs.items():
        if spec["kind"] == "std":
            im = standard_plate(spec["city"], spec["number"])
        else:
            im = theme_plate(spec)
        p = C.save(im, "plates", f"hr_{name}.png")
        label = (f"HR tablica {spec['city']} {spec['number']}" if spec["kind"] == "std"
                 else f"{spec.get('title')} / {spec.get('sub')}")
        manifest.append({"src": f"real-miami/plates/{name}.dgtex", "png": str(p),
                         "out": f"hr_{name}.dgtex", "cat": "plates", "label": label})
    (HERE / "manifest_plates.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"generated {len(manifest)} plate PNGs")


if __name__ == "__main__":
    main()
