"""Brand typography registry for Real Croatia Overhaul textures.

Fonts live in assets_src/fonts (Google Fonts, SIL OFL / Apache 2.0) plus a few
Windows system fonts.  Aliases are semantic (family_weight_style) so builders can
ask for e.g. "poppins_xb", "barlow_c_bi", "playfair_b" without caring about files.

Variable fonts are instanced on the fly (PIL + FreeType): the axis list is read
with fontTools so the order is always right.
"""
from __future__ import annotations

import io
import math
import pathlib
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
FONT_DIR = ROOT / "assets_src" / "fonts"
WIN = pathlib.Path(r"C:\Windows\Fonts")

# alias -> (file, axes or None, base_dir "g" google / "w" windows)
_RAW = {
    # ---------------- Poppins (static, geometric rounded) ----------------
    "poppins_r": ("Poppins-Regular.ttf", None, "g"),
    "poppins_m": ("Poppins-Medium.ttf", None, "g"),
    "poppins_sb": ("Poppins-SemiBold.ttf", None, "g"),
    "poppins_b": ("Poppins-Bold.ttf", None, "g"),
    "poppins_xb": ("Poppins-ExtraBold.ttf", None, "g"),
    "poppins_blk": ("Poppins-Black.ttf", None, "g"),
    "poppins_i": ("Poppins-Italic.ttf", None, "g"),
    "poppins_bi": ("Poppins-BoldItalic.ttf", None, "g"),
    "poppins_xbi": ("Poppins-ExtraBoldItalic.ttf", None, "g"),
    "poppins_blki": ("Poppins-BlackItalic.ttf", None, "g"),
    # ---------------- Montserrat (variable) ----------------
    "mont_r": ("Montserrat[wght].ttf", {"wght": 400}, "g"),
    "mont_m": ("Montserrat[wght].ttf", {"wght": 500}, "g"),
    "mont_sb": ("Montserrat[wght].ttf", {"wght": 600}, "g"),
    "mont_b": ("Montserrat[wght].ttf", {"wght": 700}, "g"),
    "mont_xb": ("Montserrat[wght].ttf", {"wght": 800}, "g"),
    "mont_blk": ("Montserrat[wght].ttf", {"wght": 900}, "g"),
    "mont_i": ("Montserrat-Italic[wght].ttf", {"wght": 500}, "g"),
    "mont_bi": ("Montserrat-Italic[wght].ttf", {"wght": 700}, "g"),
    "mont_xbi": ("Montserrat-Italic[wght].ttf", {"wght": 800}, "g"),
    "mont_blki": ("Montserrat-Italic[wght].ttf", {"wght": 900}, "g"),
    # ---------------- Barlow / Barlow Condensed (static) ----------------
    "barlow_sb": ("Barlow-SemiBold.ttf", None, "g"),
    "barlow_b": ("Barlow-Bold.ttf", None, "g"),
    "barlow_eb": ("Barlow-ExtraBold.ttf", None, "g"),
    "barlow_blk": ("Barlow-Black.ttf", None, "g"),
    "barlow_c_m": ("BarlowCondensed-Medium.ttf", None, "g"),
    "barlow_c_sb": ("BarlowCondensed-SemiBold.ttf", None, "g"),
    "barlow_c_b": ("BarlowCondensed-Bold.ttf", None, "g"),
    "barlow_c_eb": ("BarlowCondensed-ExtraBold.ttf", None, "g"),
    "barlow_c_blk": ("BarlowCondensed-Black.ttf", None, "g"),
    "barlow_c_bi": ("BarlowCondensed-BoldItalic.ttf", None, "g"),
    # ---------------- Saira Condensed / Kanit (static) ----------------
    "saira_c_b": ("SairaCondensed-Bold.ttf", None, "g"),
    "saira_c_eb": ("SairaCondensed-ExtraBold.ttf", None, "g"),
    "saira_c_blk": ("SairaCondensed-Black.ttf", None, "g"),
    "kanit_sb": ("Kanit-SemiBold.ttf", None, "g"),
    "kanit_b": ("Kanit-Bold.ttf", None, "g"),
    "kanit_eb": ("Kanit-ExtraBold.ttf", None, "g"),
    "kanit_blk": ("Kanit-Black.ttf", None, "g"),
    # ---------------- Anton / Bebas Neue / Russo One / Lilita / Archivo Black / Righteous / Fjalla ----------------
    "anton": ("Anton-Regular.ttf", None, "g"),
    "bebas": ("BebasNeue-Regular.ttf", None, "g"),
    "russo": ("RussoOne-Regular.ttf", None, "g"),
    "lilita": ("LilitaOne-Regular.ttf", None, "g"),
    "archivo_blk": ("ArchivoBlack-Regular.ttf", None, "g"),
    "righteous": ("Righteous-Regular.ttf", None, "g"),
    "fjalla": ("FjallaOne-Regular.ttf", None, "g"),
    "bangers": ("Bangers-Regular.ttf", None, "g"),
    # ---------------- Oswald / Teko (variable) ----------------
    "oswald_m": ("Oswald[wght].ttf", {"wght": 500}, "g"),
    "oswald_sb": ("Oswald[wght].ttf", {"wght": 600}, "g"),
    "oswald_b": ("Oswald[wght].ttf", {"wght": 700}, "g"),
    "teko_sb": ("Teko[wght].ttf", {"wght": 600}, "g"),
    "teko_b": ("Teko[wght].ttf", {"wght": 700}, "g"),
    # ---------------- Rubik (variable) ----------------
    "rubik_r": ("Rubik[wght].ttf", {"wght": 400}, "g"),
    "rubik_m": ("Rubik[wght].ttf", {"wght": 500}, "g"),
    "rubik_sb": ("Rubik[wght].ttf", {"wght": 600}, "g"),
    "rubik_b": ("Rubik[wght].ttf", {"wght": 700}, "g"),
    "rubik_xb": ("Rubik[wght].ttf", {"wght": 800}, "g"),
    "rubik_blk": ("Rubik[wght].ttf", {"wght": 900}, "g"),
    "rubik_i": ("Rubik-Italic[wght].ttf", {"wght": 500}, "g"),
    "rubik_bi": ("Rubik-Italic[wght].ttf", {"wght": 700}, "g"),
    # ---------------- Inter (variable) ----------------
    "inter_r": ("Inter[opsz,wght].ttf", {"wght": 400, "opsz": 28}, "g"),
    "inter_sb": ("Inter[opsz,wght].ttf", {"wght": 600, "opsz": 28}, "g"),
    "inter_b": ("Inter[opsz,wght].ttf", {"wght": 700, "opsz": 28}, "g"),
    "inter_xb": ("Inter[opsz,wght].ttf", {"wght": 800, "opsz": 28}, "g"),
    "inter_blk": ("Inter[opsz,wght].ttf", {"wght": 900, "opsz": 28}, "g"),
    # ---------------- Outfit / Space Grotesk / League Spartan (variable) ----------------
    "outfit_b": ("Outfit[wght].ttf", {"wght": 700}, "g"),
    "outfit_xb": ("Outfit[wght].ttf", {"wght": 800}, "g"),
    "outfit_blk": ("Outfit[wght].ttf", {"wght": 900}, "g"),
    "outfit_m": ("Outfit[wght].ttf", {"wght": 500}, "g"),
    "spacegrotesk_b": ("SpaceGrotesk[wght].ttf", {"wght": 700}, "g"),
    "spacegrotesk_m": ("SpaceGrotesk[wght].ttf", {"wght": 500}, "g"),
    "leaguespartan_b": ("LeagueSpartan[wght].ttf", {"wght": 700}, "g"),
    "leaguespartan_xb": ("LeagueSpartan[wght].ttf", {"wght": 800}, "g"),
    # ---------------- Rounded: Fredoka, Baloo 2, Nunito, Quicksand (variable) ----------------
    "fredoka_m": ("Fredoka[wdth,wght].ttf", {"wght": 500, "wdth": 100}, "g"),
    "fredoka_sb": ("Fredoka[wdth,wght].ttf", {"wght": 600, "wdth": 100}, "g"),
    "fredoka_b": ("Fredoka[wdth,wght].ttf", {"wght": 700, "wdth": 100}, "g"),
    "baloo2_b": ("Baloo2[wght].ttf", {"wght": 700}, "g"),
    "baloo2_xb": ("Baloo2[wght].ttf", {"wght": 800}, "g"),
    "nunito_b": ("Nunito[wght].ttf", {"wght": 700}, "g"),
    "nunito_xb": ("Nunito[wght].ttf", {"wght": 800}, "g"),
    "nunito_blk": ("Nunito[wght].ttf", {"wght": 900}, "g"),
    "quicksand_b": ("Quicksand[wght].ttf", {"wght": 700}, "g"),
    "quicksand_sb": ("Quicksand[wght].ttf", {"wght": 600}, "g"),
    # ---------------- Lato / Ubuntu (static) ----------------
    "lato_r": ("Lato-Regular.ttf", None, "g"),
    "lato_b": ("Lato-Bold.ttf", None, "g"),
    "lato_blk": ("Lato-Black.ttf", None, "g"),
    "lato_i": ("Lato-Italic.ttf", None, "g"),
    "lato_bi": ("Lato-BoldItalic.ttf", None, "g"),
    "ubuntu_b": ("Ubuntu-Bold.ttf", None, "g"),
    # ---------------- Raleway / Josefin Sans (variable) ----------------
    "raleway_b": ("Raleway[wght].ttf", {"wght": 700}, "g"),
    "raleway_xb": ("Raleway[wght].ttf", {"wght": 800}, "g"),
    "raleway_blk": ("Raleway[wght].ttf", {"wght": 900}, "g"),
    "raleway_i": ("Raleway-Italic[wght].ttf", {"wght": 500}, "g"),
    "josefin_sb": ("JosefinSans[wght].ttf", {"wght": 600}, "g"),
    "josefin_b": ("JosefinSans[wght].ttf", {"wght": 700}, "g"),
    # ---------------- Serifs ----------------
    "playfair_r": ("PlayfairDisplay[wght].ttf", {"wght": 400}, "g"),
    "playfair_b": ("PlayfairDisplay[wght].ttf", {"wght": 700}, "g"),
    "playfair_xb": ("PlayfairDisplay[wght].ttf", {"wght": 800}, "g"),
    "playfair_blk": ("PlayfairDisplay[wght].ttf", {"wght": 900}, "g"),
    "playfair_i": ("PlayfairDisplay-Italic[wght].ttf", {"wght": 500}, "g"),
    "playfair_bi": ("PlayfairDisplay-Italic[wght].ttf", {"wght": 700}, "g"),
    "playfair_blki": ("PlayfairDisplay-Italic[wght].ttf", {"wght": 900}, "g"),
    "dmserif": ("DMSerifDisplay-Regular.ttf", None, "g"),
    "dmserif_i": ("DMSerifDisplay-Italic.ttf", None, "g"),
    "abril": ("AbrilFatface-Regular.ttf", None, "g"),
    "alfaslab": ("AlfaSlabOne-Regular.ttf", None, "g"),
    "breeserif": ("BreeSerif-Regular.ttf", None, "g"),
    "yeseva": ("YesevaOne-Regular.ttf", None, "g"),
    "bodonimoda_b": ("BodoniModa[opsz,wght].ttf", {"wght": 700, "opsz": 28}, "g"),
    "bodonimoda_blk": ("BodoniModa[opsz,wght].ttf", {"wght": 900, "opsz": 48}, "g"),
    "librebask_r": ("LibreBaskerville[wght].ttf", {"wght": 400}, "g"),
    "librebask_b": ("LibreBaskerville[wght].ttf", {"wght": 700}, "g"),
    "librebask_i": ("LibreBaskerville-Italic[wght].ttf", {"wght": 400}, "g"),
    "librebask_bi": ("LibreBaskerville-Italic[wght].ttf", {"wght": 700}, "g"),
    "cinzel_b": ("Cinzel[wght].ttf", {"wght": 700}, "g"),
    "cinzel_blk": ("Cinzel[wght].ttf", {"wght": 900}, "g"),
    "merriweather_b": ("Merriweather[opsz,wdth,wght].ttf", {"wght": 700, "opsz": 30, "wdth": 100}, "g"),
    "merriweather_blk": ("Merriweather[opsz,wdth,wght].ttf", {"wght": 900, "opsz": 30, "wdth": 100}, "g"),
    "robotoslab_b": ("RobotoSlab[wght].ttf", {"wght": 700}, "g"),
    "robotoslab_blk": ("RobotoSlab[wght].ttf", {"wght": 900}, "g"),
    # ---------------- Scripts ----------------
    "lobster": ("Lobster-Regular.ttf", None, "g"),
    "pacifico": ("Pacifico-Regular.ttf", None, "g"),
    "kaushan": ("KaushanScript-Regular.ttf", None, "g"),
    "caveat_b": ("Caveat[wght].ttf", {"wght": 700}, "g"),
    "dancing_b": ("DancingScript[wght].ttf", {"wght": 700}, "g"),
    "satisfy": ("Satisfy-Regular.ttf", None, "g"),
    "yellowtail": ("Yellowtail-Regular.ttf", None, "g"),
    "greatvibes": ("GreatVibes-Regular.ttf", None, "g"),
    "comforter": ("ComforterBrush-Regular.ttf", None, "g"),
    # ---------------- Windows system fonts ----------------
    "arial": ("arial.ttf", None, "w"),
    "arial_b": ("arialbd.ttf", None, "w"),
    "arial_i": ("ariali.ttf", None, "w"),
    "arial_bi": ("arialbi.ttf", None, "w"),
    "arial_blk": ("ariblk.ttf", None, "w"),
    "arial_n": ("ARIALN.TTF", None, "w"),
    "arial_nb": ("ARIALNB.TTF", None, "w"),
    "arial_nbi": ("ARIALNBI.TTF", None, "w"),
    "impact": ("impact.ttf", None, "w"),
    "bahn": ("bahnschrift.ttf", None, "w"),
    "segoe_b": ("segoeuib.ttf", None, "w"),
    "segoe_blk": ("seguibl.ttf", None, "w"),
    "segoe_sb": ("seguisb.ttf", None, "w"),
    "segoe_r": ("segoeui.ttf", None, "w"),
    "segoe_i": ("segoeuii.ttf", None, "w"),
    "segoe_script_b": ("segoescb.ttf", None, "w"),
    "segoe_brush_b": ("segoeprb.ttf", None, "w"),
    "segoe_print_b": ("segoeprb.ttf", None, "w"),
    "inkfree": ("Inkfree.ttf", None, "w"),
    "georgia": ("georgia.ttf", None, "w"),
    "georgia_b": ("georgiab.ttf", None, "w"),
    "georgia_i": ("georgiai.ttf", None, "w"),
    "georgia_bi": ("georgiaz.ttf", None, "w"),
    "times_b": ("timesbd.ttf", None, "w"),
    "times_bi": ("timesbi.ttf", None, "w"),
    "times_i": ("timesi.ttf", None, "w"),
    "trebuc_b": ("trebucbd.ttf", None, "w"),
    "trebuc_bi": ("trebucbi.ttf", None, "w"),
    "verdana_b": ("verdanab.ttf", None, "w"),
    "verdana_bi": ("verdanaz.ttf", None, "w"),
    "franklin": ("framd.ttf", None, "w"),
    "century_b": ("GOTHICB.TTF", None, "w"),
    "century_bi": ("GOTHICBI.TTF", None, "w"),
    "calibri_b": ("calibrib.ttf", None, "w"),
    "calibri_bi": ("calibriz.ttf", None, "w"),
    "candara_b": ("Candarab.ttf", None, "w"),
    "constan_b": ("constanb.ttf", None, "w"),
    "corbel_b": ("corbelb.ttf", None, "w"),
    "pala_b": ("palab.ttf", None, "w"),
    "pala_bi": ("palabi.ttf", None, "w"),
    "tahoma_b": ("tahomabd.ttf", None, "w"),
    "cambria_b": ("cambriab.ttf", None, "w"),
    "gabriola": ("Gabriola.ttf", None, "w"),
    "bookman_b": ("BOOKOSB.TTF", None, "w"),
    "dubai_b": ("DUBAI-BOLD.TTF", None, "w"),
    "dubai_m": ("DUBAI-MEDIUM.TTF", None, "w"),
    "comic_b": ("comicbd.ttf", None, "w"),
}


def _resolve(alias: str):
    if alias not in _RAW:
        raise KeyError(f"unknown font alias {alias!r}")
    fn, axes, base = _RAW[alias]
    d = FONT_DIR if base == "g" else WIN
    return d / fn, axes or {}


@lru_cache(maxsize=None)
def _axis_order(path_str: str):
    tt = TTFont(path_str, lazy=True)
    try:
        if "fvar" not in tt:
            return ()
        return tuple((a.axisTag, a.defaultValue) for a in tt["fvar"].axes)
    finally:
        tt.close()


@lru_cache(maxsize=None)
def _has_font(alias: str) -> bool:
    try:
        p, _ = _resolve(alias)
        return p.is_file()
    except Exception:
        return False


@lru_cache(maxsize=2048)
def font(alias: str, size: int):
    """Return a PIL FreeTypeFont for the alias at pixel size (cached)."""
    p, axes = _resolve(alias)
    if not p.is_file():
        # graceful fallback
        p = WIN / "arialbd.ttf"
        axes = {}
    size = max(4, int(round(size)))
    f = ImageFont.truetype(str(p), size)
    if axes:
        order = _axis_order(str(p))
        vals = []
        for tag, default in order:
            vals.append(float(axes.get(tag, default)))
        try:
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    return f


def has_font(alias: str) -> bool:
    return _has_font(alias)


# --------------------------------------------------------------------------- text helpers
def _apply_tracking(draw, text, fnt, tracking):
    if not tracking:
        return None
    return [draw.textlength(ch, font=fnt) for ch in text]


def measure(draw, text, fnt, tracking=0.0, stroke=0):
    """(width, height, bbox) of single-line text with optional em tracking."""
    if tracking:
        ws = [draw.textlength(ch, font=fnt) for ch in text]
        tw = sum(ws) + tracking * fnt.size * max(0, len(text) - 1)
        l, t, r, b = draw.textbbox((0, 0), "Hg" + text + "j", font=fnt, stroke_width=stroke)
        return tw, fnt.size * 1.05, (0, t, tw, b)
    l, t, r, b = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    return r - l, b - t, (l, t, r, b)


def render_text(text, alias, size, color, tracking=0.0, stroke=0, stroke_fill=None, small_caps=False):
    """Render single-line text into a tightly-cropped RGBA image (keeps colour).
    color / stroke_fill: (r,g,b) or '#RRGGBB' or (r,g,b,a)."""
    def _c(c):
        if isinstance(c, str):
            c = c.lstrip("#")
            return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
        if len(c) == 3:
            return tuple(c) + (255,)
        return tuple(c)

    col = _c(color)
    sfill = _c(stroke_fill) if stroke_fill is not None else None
    if small_caps:
        text = text.upper()
    fnt = font(alias, size)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    pad = max(6, int(size * 0.55)) + stroke + 2
    if tracking:
        ws = [probe.textlength(ch, font=fnt) for ch in text]
        asc, desc = fnt.getmetrics()
        w = int(math.ceil(sum(ws) + tracking * fnt.size * max(0, len(text) - 1))) + 2 * pad
        h = int(math.ceil(asc + desc)) + 2 * pad
        im = Image.new("RGBA", (max(2, w), max(2, h)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = float(pad)
        for ch, cw in zip(text, ws):
            d.text((x, pad), ch, font=fnt, fill=col, stroke_width=stroke, stroke_fill=sfill)
            x += cw + tracking * fnt.size
    else:
        l, t, r, b = probe.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
        w = int(math.ceil(r - l)) + 2 * pad
        h = int(math.ceil(b - t)) + 2 * pad
        im = Image.new("RGBA", (max(2, w), max(2, h)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - l, pad - t), text, font=fnt, fill=col, stroke_width=stroke, stroke_fill=sfill)
    bb = im.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    return im.crop(bb) if bb else im


# --------------------------------------------------------------------------- brand typography map
# Brand key -> dict(head=display font, sub=secondary font, accent=tertiary, italic=bool, caps=bool, tracking=...)
# Fonts chosen to echo each brand's real signage/packaging/advertising letterforms.
BRAND_FONTS: dict[str, dict] = {
    # --- retail / stores
    "konzum": dict(head="poppins_xb", sub="poppins_sb", accent="poppins_b"),
    "lidl": dict(head="barlow_c_eb", sub="barlow_sb", accent="barlow_c_b"),
    "spar": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_b"),
    "tommy": dict(head="poppins_xb", sub="poppins_sb", accent="poppins_b"),
    "dm": dict(head="nunito_xb", sub="nunito_b", accent="quicksand_b"),
    "plodine": dict(head="robotoslab_blk", sub="robotoslab_b", accent="lato_b"),
    "kaufland": dict(head="archivo_blk", sub="inter_b", accent="inter_sb"),
    "nama": dict(head="poppins_xb", sub="poppins_sb", accent="poppins_b"),
    "harvey_norman": dict(head="robotoslab_blk", sub="lato_b", accent="robotoslab_b"),
    "emmezeta": dict(head="baloo2_xb", sub="nunito_b", accent="nunito_xb"),
    "lesnina": dict(head="baloo2_xb", sub="nunito_b", accent="nunito_xb"),
    "muller": dict(head="outfit_xb", sub="outfit_b", accent="outfit_m"),
    "pepco": dict(head="baloo2_b", sub="nunito_b", accent="baloo2_xb"),
    "tisak": dict(head="poppins_xbi", sub="barlow_c_bi", accent="poppins_bi"),
    "studenac": dict(head="rubik_b", sub="rubik_m", accent="rubik_xb"),
    "hervis": dict(head="barlow_c_bi", sub="barlow_c_b", accent="kanit_b"),
    "sport_vision": dict(head="saira_c_blk", sub="saira_c_b", accent="barlow_eb"),
    "zara": dict(head="bodonimoda_b", sub="playfair_r", accent="playfair_b"),
    "hm": dict(head="playfair_blk", sub="playfair_b", accent="dmserif"),
    "adidas": dict(head="archivo_blk", sub="inter_b", accent="inter_sb"),
    "nike": dict(head="barlow_c_bi", sub="barlow_c_eb", accent="barlow_c_b"),
    "sport_duo": dict(head="barlow_c_bi", sub="saira_c_b", accent="barlow_eb"),
    "reprezentacija": dict(head="russo", sub="barlow_b", accent="barlow_c_blk"),
    "dinamo": dict(head="archivo_blk", sub="inter_b", accent="barlow_c_blk"),
    "hajduk": dict(head="saira_c_blk", sub="barlow_b", accent="barlow_c_eb"),
    "pleter": dict(head="cinzel_b", sub="playfair_b", accent="lato_b"),
    # --- banks
    "zaba": dict(head="mont_xb", sub="mont_m", accent="mont_b"),
    "pbz": dict(head="mont_b", sub="mont_m", accent="inter_b"),
    "erste": dict(head="outfit_b", sub="outfit_m", accent="nunito_xb"),
    "otp": dict(head="rubik_b", sub="rubik_m", accent="rubik_xb"),
    "raiffeisen": dict(head="mont_xb", sub="mont_sb", accent="barlow_eb"),
    "hpb": dict(head="playfair_b", sub="lato_b", accent="librebask_b"),
    "addiko": dict(head="poppins_b", sub="poppins_m", accent="poppins_xb"),
    "agram": dict(head="cinzel_b", sub="lato_b", accent="playfair_b"),
    "imex": dict(head="lato_b", sub="lato_r", accent="librebask_b"),
    "banka": dict(head="mont_b", sub="mont_m", accent="inter_b"),
    # --- fuel
    "ina": dict(head="barlow_blk", sub="barlow_sb", accent="barlow_c_eb"),
    "petrol": dict(head="kanit_eb", sub="kanit_sb", accent="barlow_c_blk"),
    "lukoil": dict(head="oswald_b", sub="oswald_m", accent="barlow_c_eb"),
    "tifon": dict(head="mont_xb", sub="mont_sb", accent="barlow_c_eb"),
    # --- food & drink
    "cockta": dict(head="pacifico", sub="poppins_sb", accent="kaushan"),
    "ozujsko": dict(head="alfaslab", sub="breeserif", accent="robotoslab_b"),
    "karlovacko": dict(head="librebask_b", sub="librebask_i", accent="playfair_b"),
    "badel": dict(head="cinzel_b", sub="librebask_i", accent="playfair_b"),
    "jamnica": dict(head="yeseva", sub="poppins_sb", accent="playfair_bi"),
    "cedevita": dict(head="baloo2_xb", sub="nunito_b", accent="quicksand_b"),
    "kras": dict(head="abril", sub="robotoslab_b", accent="breeserif"),
    "ledo": dict(head="baloo2_xb", sub="nunito_xb", accent="quicksand_b"),
    "dukat": dict(head="poppins_xb", sub="poppins_sb", accent="quicksand_b"),
    "vindija": dict(head="russo", sub="barlow_b", accent="barlow_eb"),
    "podravka": dict(head="breeserif", sub="breeserif", accent="robotoslab_b"),
    "zvijezda": dict(head="robotoslab_blk", sub="lato_b", accent="breeserif"),
    "franck": dict(head="dmserif", sub="playfair_r", accent="librebask_i"),
    "gavrilovic": dict(head="librebask_b", sub="librebask_i", accent="cinzel_b"),
    "viro": dict(head="breeserif", sub="lato_b", accent="robotoslab_b"),
    # --- telecom / post / energy / transport
    "ht": dict(head="mont_xb", sub="mont_sb", accent="mont_blk"),
    "a1": dict(head="rubik_xb", sub="rubik_m", accent="rubik_blk"),
    "telemach": dict(head="archivo_blk", sub="inter_b", accent="oswald_b"),
    "hrvatska_posta": dict(head="mont_b", sub="mont_m", accent="poppins_b"),
    "hep": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_c_eb"),
    "hzpp": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_c_eb"),
    "hac": dict(head="barlow_eb", sub="barlow_b", accent="barlow_c_eb"),
    "croatia_airlines": dict(head="lato_b", sub="lato_r", accent="outfit_b"),
    "jadrolinija": dict(head="outfit_b", sub="outfit_m", accent="lato_b"),
    "zet": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_c_b"),
    "luka_rijeka": dict(head="outfit_b", sub="lato_b", accent="barlow_eb"),
    "nova_tv": dict(head="mont_xb", sub="mont_m", accent="mont_b"),
    "rtl": dict(head="inter_blk", sub="inter_sb", accent="archivo_blk"),
    "hrt": dict(head="lato_b", sub="lato_r", accent="merriweather_b"),
    "ljekarna": dict(head="poppins_sb", sub="rubik_m", accent="rubik_b"),
    "hzjz": dict(head="mont_b", sub="mont_m", accent="lato_b"),
    "osiguranje": dict(head="inter_b", sub="inter_sb", accent="mont_b"),
    "mup": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_c_blk"),
    "policija": dict(head="barlow_eb", sub="barlow_sb", accent="barlow_c_blk"),
    "crveni_kriz": dict(head="mont_xb", sub="mont_m", accent="inter_b"),
    "htz": dict(head="playfair_xb", sub="lobster", accent="mont_sb"),
    # --- sport orgs / auto / misc
    "hns": dict(head="russo", sub="barlow_b", accent="barlow_c_blk"),
    "hoo": dict(head="righteous", sub="barlow_b", accent="barlow_c_blk"),
    "rimac": dict(head="spacegrotesk_b", sub="spacegrotesk_m", accent="outfit_b"),
    "porsche": dict(head="oswald_b", sub="barlow_sb", accent="barlow_c_eb"),
    "volkswagen": dict(head="outfit_b", sub="outfit_m", accent="inter_b"),
    "toyota": dict(head="inter_b", sub="inter_r", accent="archivo_blk"),
    "skoda": dict(head="barlow_b", sub="barlow_sb", accent="inter_b"),
    "hyundai": dict(head="spacegrotesk_b", sub="spacegrotesk_m", accent="outfit_b"),
    "auto": dict(head="inter_b", sub="inter_sb", accent="mont_b"),
    "grobnik": dict(head="oswald_b", sub="barlow_b", accent="archivo_blk"),
    "alma": dict(head="poppins_sb", sub="poppins_m", accent="mont_b"),
    "koncar": dict(head="outfit_b", sub="outfit_m", accent="inter_b"),
    "default": dict(head="mont_b", sub="mont_m", accent="barlow_eb"),
}


def brand_style(key: str) -> dict:
    return BRAND_FONTS.get(key, BRAND_FONTS["default"])


def guess_brand_key(advertiser: str | None, brand: str | None = None) -> str:
    """Best-effort mapping from an advertiser/brand label to a typography key."""
    s = ((advertiser or "") + " " + (brand or "")).lower()
    table = [
        ("konzum", "konzum"), ("lidl", "lidl"), ("spar", "spar"), ("tommy", "tommy"), ("dm ", "dm"), ("dm", "dm"),
        ("plodine", "plodine"), ("kaufland", "kaufland"), ("nama", "nama"), ("harvey", "harvey_norman"),
        ("emmezeta", "emmezeta"), ("lesnina", "lesnina"), ("müller", "muller"), ("muller", "muller"),
        ("pepco", "pepco"), ("tisak", "tisak"), ("studenac", "studenac"), ("hervis", "hervis"),
        ("sport vision", "sport_vision"), ("zara", "zara"), ("h&m", "hm"), ("adidas", "adidas"), ("nike", "nike"),
        ("reprezentacija", "reprezentacija"), ("vatreni", "reprezentacija"), ("dinamo", "dinamo"), ("hajduk", "hajduk"),
        ("pleter", "pleter"), ("zaba", "zaba"), ("zagrebačka banka", "zaba"), ("pbz", "pbz"), ("privedna", "pbz"),
        ("erste", "erste"), ("otp", "otp"), ("raiffeisen", "raiffeisen"), ("hpb", "hpb"), ("poštanska banka", "hpb"),
        ("addiko", "addiko"), ("agram", "agram"), ("imex", "imex"), ("ina", "ina"), ("petrol", "petrol"),
        ("lukoil", "lukoil"), ("tifon", "tifon"), ("cockta", "cockta"), ("ožujsko", "ozujsko"), ("ozujsko", "ozujsko"),
        ("karlovačko", "karlovacko"), ("karlovacko", "karlovacko"), ("badel", "badel"), ("jamnica", "jamnica"),
        ("cedevita", "cedevita"), ("kraš", "kras"), ("kras", "kras"), ("ledo", "ledo"), ("dukat", "dukat"),
        ("vindija", "vindija"), ("podravka", "podravka"), ("zvijezda", "zvijezda"), ("franck", "franck"),
        ("gavrilović", "gavrilovic"), ("gavrilovic", "gavrilovic"), ("viro", "viro"), ("hrvatski telekom", "ht"),
        ("ht –", "ht"), (" ht", "ht"), ("a1", "a1"), ("telemach", "telemach"), ("pošta", "hrvatska_posta"),
        ("hep", "hep"), ("hž", "hzpp"), ("hzpp", "hzpp"), ("autoceste", "hac"), ("hac", "hac"),
        ("croatia airlines", "croatia_airlines"), ("jadrolinija", "jadrolinija"), ("zet", "zet"), ("luka rijeka", "luka_rijeka"),
        ("nova tv", "nova_tv"), ("rtl", "rtl"), ("hrt", "hrt"), ("ljekarna", "ljekarna"), ("hzjz", "hzjz"),
        ("zavod za javno", "hzjz"), ("osiguranje", "osiguranje"), ("mup", "mup"), ("policija", "policija"),
        ("crveni križ", "crveni_kriz"), ("crveni kriz", "crveni_kriz"), ("htz", "htz"), ("turistička", "htz"),
        ("hns", "hns"), ("olimpijski", "hoo"), ("rimac", "rimac"), ("porsche", "porsche"), ("volkswagen", "volkswagen"),
        ("toyota", "toyota"), ("škoda", "skoda"), ("skoda", "skoda"), ("hyundai", "hyundai"), ("grobnik", "grobnik"),
        ("alma", "alma"), ("auto izlog", "auto"), ("premium auto", "auto"), ("müller", "muller"),
        ("končar", "koncar"), ("koncar", "koncar"),
    ]
    low = s.lower()
    for pat, key in table:
        if pat in low:
            return key
    return "default"
