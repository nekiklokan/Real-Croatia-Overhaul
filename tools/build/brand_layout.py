"""Layout-aware brand texture composer for Real Croatia Overhaul.

Instead of replacing a whole texture with a generic brand card (which destroys pump
machinery, canopies, ATM screens and clips artwork on meshes that map only part of the
texture), this module starts from the RFO source image (the game's own texture with the
Florida brand baked in) and:
  * recolours the source brand's dominant colours to the Croatian brand's colours
    (shading preserved, so dirt/grime/panels keep their look), and
  * paints over the exact brand boxes/panels the source used, with our logo fitted
    inside the same rectangle with margins and preserved aspect ratio.
Everything is drawn inside rectangles that the original artwork used, so it fits the
mesh UVs the same way the original did.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\real_croatia_overhaul")
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "vise_stream"))
import rco_tex  # noqa: E402
import dgtex_preview  # noqa: E402
import brand_fonts as bf  # noqa: E402

# default font aliases (brand_fonts) for secondary text painted over RFO source slates
FONT_BOLD = "barlow_c_eb"
FONT_REG = "barlow_sb"
FONT_BLACK = "barlow_c_blk"
FONT_ITAL = "barlow_c_bi"
SRC_CACHE = ROOT / "build" / "src_png"


def hexrgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ----------------------------------------------------------------------------- colour
def recolor(img: Image.Image, pairs: list[tuple[str, str, int]]) -> Image.Image:
    """Map pixels close to src colour to dst colour, preserving shading.

    pairs: list of (src_hex, dst_hex, tolerance) where tolerance is the max per-channel distance.
    Applied sequentially on RGB arrays.
    """
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    for src_hex, dst_hex, tol in pairs:
        src = np.array(hexrgb(src_hex), dtype=np.float32)
        dst = np.array(hexrgb(dst_hex), dtype=np.float32)
        dist = np.max(np.abs(arr - src), axis=2)
        soft_end = tol * 1.45
        mask = dist <= soft_end
        if not mask.any():
            continue
        px = arr[mask]
        ratio = (px @ weights) / max(1.0, float(src @ weights))
        ratio = np.clip(ratio, 0.0, 1.35)
        mapped = np.clip(dst[None, :] * ratio[:, None], 0, 255)
        # soft weight: 1 inside tol, fading to 0 at soft_end
        w = np.ones(px.shape[0], dtype=np.float32)
        fade = (dist[mask] - tol) / max(1.0, soft_end - tol)
        w = np.where(fade > 0, np.clip(1.0 - fade, 0.0, 1.0), 1.0)
        arr[mask] = px * (1.0 - w[:, None]) + mapped * w[:, None]
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), "RGB")


# ----------------------------------------------------------------------------- logos
_logo_cache: dict[tuple[str, str | None], Image.Image] = {}


def get_logo(rel: str, tint: str | None = None) -> Image.Image:
    key = (rel, tint)
    if key not in _logo_cache:
        im = rco_tex.load_logo(rel)
        if im.mode != "RGBA":
            im = im.convert("RGBA")
        if tint:
            rgb = hexrgb(tint)
            a = im.getchannel("A")
            out = Image.new("RGBA", im.size, rgb + (0,))
            out.putalpha(a)
            im = out
        _logo_cache[key] = im
    return _logo_cache[key]


def paste_logo(canvas: Image.Image, rel: str, box, *, tint: str | None = None, margin: float = 0.08,
               valign: str = "center", max_height_frac: float = 1.0, allow_upscale: bool = True) -> tuple[int, int, int, int]:
    """Paste logo fitted into box keeping aspect; returns pasted rectangle."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    bw, bh = x1 - x0, y1 - y0
    aw, ah = bw * (1 - 2 * margin), bh * (1 - 2 * margin) * max_height_frac
    logo = get_logo(rel, tint)
    lw, lh = logo.size
    s = min(aw / lw, ah / lh)
    if not allow_upscale:
        s = min(s, 1.0)
    nw, nh = max(1, int(round(lw * s))), max(1, int(round(lh * s)))
    im = logo.resize((nw, nh), Image.LANCZOS)
    px = x0 + (bw - nw) // 2
    if valign == "top":
        py = y0 + int(round(bh * margin))
    elif valign == "bottom":
        py = y1 - nh - int(round(bh * margin))
    else:
        py = y0 + (bh - nh) // 2
    canvas.paste(im, (px, py), im)
    return (px, py, px + nw, py + nh)


def _draw_centered_block(canvas, rect, lines, *, margin=0.04, line_gap=1.06, font=None, tracking=0.0):
    """lines: list of (text, color, rel_size[, font_alias[, tracking]]) where rel_size is fraction of
    the height budget.  Fonts are brand_fonts aliases (not one shared Arial)."""
    x0, y0, x1, y1 = rect
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(canvas)
    base_font = font or FONT_BOLD
    # find font size such that each line fits its width and total height fits
    def layout(size):
        out = []
        hsum = 0
        for ls in lines:
            text, color, relsize = ls[0], ls[1], ls[2]
            f_alias = ls[3] if len(ls) > 3 and ls[3] else base_font
            trk = ls[4] if len(ls) > 4 else tracking
            fs = max(6, int(round(size * relsize)))
            fnt = bf.font(f_alias, fs)
            if trk:
                l, t, r, b = d.textbbox((0, 0), text, font=fnt)
                tw = sum(d.textlength(ch, font=fnt) for ch in text) + trk * fs * max(0, len(text) - 1)
                r = l + tw
            else:
                l, t, r, b = d.textbbox((0, 0), text, font=fnt)
            out.append((text, color, fnt, r - l, b - t, l, t, fs, trk))
            hsum += fs * line_gap
        return out, hsum
    scale = bh
    for _ in range(28):
        out, hsum = layout(scale)
        fits = hsum <= bh * (1 - 2 * margin) and all(it[3] <= bw * (1 - 2 * margin) for it in out)
        if fits:
            break
        scale *= 0.92
    out, hsum = layout(scale)
    # recompute the exact height using glyph boxes for vertical centering
    y = y0 + (bh - hsum) / 2
    for (text, color, fnt, tw, th, l, t, fs, trk) in out:
        col = hexrgb(color) if isinstance(color, str) else color
        if trk:
            x = x0 + (bw - tw) / 2
            yc = y + fs * line_gap / 2
            for ch in text:
                d.text((x, yc), ch, font=fnt, fill=col, anchor="lm")
                x += d.textlength(ch, font=fnt) + trk * fs
        else:
            x = x0 + (bw - tw) / 2 - l
            ty = y + (fs * line_gap - th) / 2 - t
            d.text((x, ty), text, font=fnt, fill=col)
        y += fs * line_gap


def _fill(canvas, rect, bg, radius=0):
    d = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    if radius:
        d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=int(radius), fill=hexrgb(bg) if isinstance(bg, str) else bg)
    else:
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=hexrgb(bg) if isinstance(bg, str) else bg)


def _gradient_fill(canvas, rect):
    """Fill rect with a horizontal interpolation between the pixels just outside its left/right edges."""
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    arr = np.asarray(canvas.convert("RGB")).astype(np.float32)
    W = arr.shape[1]
    xl = max(0, x0 - 3)
    xr = min(W - 1, x1 + 2)
    left = arr[y0:y1, max(0, xl - 2):xl + 1].mean(axis=1)   # (h,3)
    right = arr[y0:y1, xr:min(W, xr + 3)].mean(axis=1)
    t = np.linspace(0.0, 1.0, max(1, x1 - x0), dtype=np.float32)[None, :, None]
    grad = left[:, None, :] * (1 - t) + right[:, None, :] * t
    arr[y0:y1, x0:x1] = grad
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), "RGB")


def _vtext(canvas, rect, text, color, rotation=90, margin=0.06, font=None):
    """Draw one line of text rotated by `rotation` degrees inside rect."""
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    bw, bh = x1 - x0, y1 - y0
    tmp = Image.new("RGBA", (max(bw, bh) * 3, max(bw, bh) * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    alias = font or FONT_BOLD
    size = 200
    for _ in range(24):
        fnt = bf.font(alias, size)
        l, t, r, b = d.textbbox((0, 0), text, font=fnt)
        if (r - l) <= (bh if rotation % 180 == 90 else bw) * (1 - 2 * margin) * 1.3 and (b - t) <= 260:
            break
        size = int(size * 0.9)
    fnt = bf.font(alias, size)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    tw, th = r - l, b - t
    d.text((-l, -t), text, font=fnt, fill=hexrgb(color) if isinstance(color, str) else color)
    crop = tmp.crop((0, 0, tw, th))
    rot = crop.rotate(rotation, expand=True)
    # scale to fit rect
    s = min((bw * (1 - 2 * margin)) / rot.width, (bh * (1 - 2 * margin)) / rot.height)
    rot = rot.resize((max(1, int(rot.width * s)), max(1, int(rot.height * s))), Image.LANCZOS)
    px = x0 + (bw - rot.width) // 2
    py = y0 + (bh - rot.height) // 2
    canvas.paste(rot, (px, py), rot)


# ------------------------------------------------------------------------------ ops
def apply_op(canvas: Image.Image, op: tuple) -> Image.Image:
    kind = op[0]
    args = op[1] if len(op) > 1 else {}
    if kind == "logo_box":
        rect = args["rect"]
        _fill(canvas, rect, args.get("bg", "FFFFFF"), args.get("radius", 0))
        if args.get("logo"):
            paste_logo(canvas, args["logo"], rect, tint=args.get("tint"), margin=args.get("margin", 0.10),
                       valign=args.get("valign", "center"))
    elif kind == "text":
        rect = args["rect"]
        if args.get("bg"):
            _fill(canvas, rect, args["bg"], args.get("radius", 0))
        lines = args["lines"] if "lines" in args else [(args["text"], args.get("color", "FFFFFF"), 1.0)]
        _draw_centered_block(canvas, rect, lines, margin=args.get("margin", 0.04), line_gap=args.get("line_gap", 1.04),
                             font=args.get("font"), tracking=args.get("tracking", 0.0))
    elif kind == "vtext":
        rect = args["rect"]
        if args.get("bg"):
            _fill(canvas, rect, args["bg"], args.get("radius", 0))
        _vtext(canvas, rect, args["text"], args.get("color", "FFFFFF"), args.get("rotation", 90), args.get("margin", 0.05),
               font=args.get("font"))
    elif kind == "grad_logo":
        rect = args["rect"]
        canvas = _gradient_fill(canvas, rect)
        if args.get("logo"):
            paste_logo(canvas, args["logo"], rect, margin=args.get("margin", 0.04))
    elif kind == "circle_logo":
        cx, cy, r = args["center"]
        d = ImageDraw.Draw(canvas)
        # create an overlay for clean anti-aliased circle at 2x
        S = 2
        size = (r * 2 + 8) * S
        ov = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        rr = r * S
        cc = size // 2
        if args.get("ring"):
            od.ellipse([cc - rr, cc - rr, cc + rr - 1, cc + rr - 1], fill=hexrgb(args["ring"]) + (255,))
            rw = int(args.get("ring_w", 12) * S)
            od.ellipse([cc - rr + rw, cc - rr + rw, cc + rr - rw - 1, cc + rr - rw - 1], fill=hexrgb(args.get("bg", "FFFFFF")) + (255,))
        else:
            od.ellipse([cc - rr, cc - rr, cc + rr - 1, cc + rr - 1], fill=hexrgb(args.get("bg", "FFFFFF")) + (255,))
        ov = ov.resize(((r * 2 + 8), (r * 2 + 8)), Image.LANCZOS)
        canvas.paste(ov, (int(cx - r - 4), int(cy - r - 4)), ov)
        if args.get("logo"):
            box = (cx - r, cy - r, cx + r, cy + r)
            if args.get("sub"):
                box = (cx - r, cy - r * 0.72, cx + r, cy + r * 0.22)
            paste_logo(canvas, args["logo"], box, margin=args.get("margin", 0.20))
            if args.get("sub"):
                sbox = (cx - r * 0.8, cy + r * 0.20, cx + r * 0.8, cy + r * 0.72)
                _draw_centered_block(canvas, sbox, [(args["sub"], args.get("sub_color", "005EB8"), 1.0, args.get("sub_font"), args.get("sub_tracking", 0.0))], margin=0.02)
    elif kind == "oval_logo":
        rect = args["rect"]
        x0, y0, x1, y1 = [int(round(v)) for v in rect]
        S = 2
        w, h = (x1 - x0) * S, (y1 - y0) * S
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        if args.get("ring"):
            od.ellipse([0, 0, w - 1, h - 1], fill=hexrgb(args["ring"]) + (255,))
            rw = int(args.get("ring_w", 14) * S)
            od.ellipse([rw, rw, w - rw - 1, h - rw - 1], fill=hexrgb(args.get("bg", "FFFFFF")) + (255,))
        else:
            od.ellipse([0, 0, w - 1, h - 1], fill=hexrgb(args.get("bg", "FFFFFF")) + (255,))
        ov = ov.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        canvas.paste(ov, (x0, y0), ov)
        if args.get("logo"):
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            lw = (x1 - x0) * args.get("logo_w_frac", 0.62)
            lh = (y1 - y0) * args.get("logo_h_frac", 0.35)
            box = (cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2)
            paste_logo(canvas, args["logo"], box, margin=0.0)
    elif kind == "rect":
        _fill(canvas, args["rect"], args["bg"], args.get("radius", 0))
    else:
        raise ValueError(f"unknown op {kind}")
    return canvas


def poster_grid(specs: list[dict], size: tuple[int, int]) -> Image.Image:
    """Full repaint of an advertising poster sheet with clean Croatian brand panels."""
    W, H = size
    canvas = Image.new("RGB", (W, H), hexrgb("10151C"))
    d = ImageDraw.Draw(canvas)
    for p in specs:
        x0, y0, x1, y1 = [int(round(v)) for v in p["rect"]]
        bg = hexrgb(p["bg"])
        # vertical subtle gradient
        g = Image.new("RGB", (1, max(1, y1 - y0)))
        gp = g.load()
        top = tuple(min(255, int(c * 1.10)) for c in bg)
        bot = tuple(max(0, int(c * 0.88)) for c in bg)
        for y in range(y1 - y0):
            t = y / max(1, y1 - y0 - 1)
            gp[0, y] = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        canvas.paste(g.resize((x1 - x0, y1 - y0)), (x0, y0))
        if p.get("accent"):
            ah = max(4, int((y1 - y0) * 0.035))
            if p.get("accent_pos", "top") == "top":
                d.rectangle([x0, y0, x1, y0 + ah], fill=hexrgb(p["accent"]))
            else:
                d.rectangle([x0, y1 - ah, x1, y1], fill=hexrgb(p["accent"]))
        bx = x0 + int((x1 - x0) * 0.06)
        by = y0 + int((y1 - y0) * 0.08)
        bw = (x1 - x0) * 0.88
        bh = (y1 - y0) * 0.84
        title_h = bh * 0.46
        sub_h = bh * 0.16
        logo_h = bh * 0.26
        lines = []
        for t in p.get("title", []):
            lines.append((t, p.get("fg", "FFFFFF"), 1.0, p.get("title_font", "poppins_xb"), p.get("title_tracking", 0.0)))
        _draw_centered_block(canvas, (bx, by, bx + bw, by + title_h), lines, margin=0.02, line_gap=1.02)
        if p.get("sub"):
            _draw_centered_block(canvas, (bx, by + title_h + bh * 0.01, bx + bw, by + title_h + sub_h),
                                 [(p["sub"], p.get("sub_fg", p.get("fg", "FFFFFF")), 1.0, p.get("sub_font", "poppins_sb"), p.get("sub_tracking", 0.02))], margin=0.03)
        if p.get("logo"):
            by_rel = by - y0
            lb = (bx, y1 - by_rel - logo_h, bx + bw, y1 - by_rel + 4)
            # if logo has its own white/colored plate
            if p.get("logo_plate"):
                _fill(canvas, (lb[0] + bw * 0.12, lb[1] + logo_h * 0.08, lb[2] - bw * 0.12, lb[3] - logo_h * 0.08), p["logo_plate"], radius=12)
                paste_logo(canvas, p["logo"], (lb[0] + bw * 0.14, lb[1] + logo_h * 0.12, lb[2] - bw * 0.14, lb[3] - logo_h * 0.12), margin=0.06)
            else:
                paste_logo(canvas, p["logo"], lb, tint=p.get("logo_tint"), margin=0.04)
    return canvas


def load_source(rfo_name: str, rfo_file: str) -> Image.Image:
    """Decoded RFO source PNG (cached in build/src_png)."""
    SRC_CACHE.mkdir(parents=True, exist_ok=True)
    dst = SRC_CACHE / (rfo_name + ".png")
    if not dst.exists():
        src = ROOT / "test_state" / "baseline_textures" / rfo_file
        dgtex_preview.decode_dgtex(src).convert("RGB").save(dst)
    return Image.open(dst).convert("RGB")


def compose_patched(sp: dict, rfo: dict) -> Image.Image:
    canvas = load_source(sp["rfo"], rfo["file"])
    if sp.get("resize"):
        canvas = canvas.resize(tuple(sp["resize"]), Image.LANCZOS)
    rec = sp.get("recolor") or []
    if rec:
        canvas = recolor(canvas, rec)
    style = bf.brand_style(bf.guess_brand_key(sp.get("brand")))
    for op in sp.get("ops", []):
        if op[0] in ("text", "vtext") and isinstance(op[1], dict):
            op[1].setdefault("font", style["head"] if op[0] == "text" else style["accent"])
        elif op[0] == "circle_logo" and isinstance(op[1], dict) and op[1].get("sub"):
            op[1].setdefault("sub_font", style["sub"])
        canvas = apply_op(canvas, op)
    if sp.get("poster"):
        posters = sp["poster"]
        for p in posters:
            p.setdefault("title_font", sp.get("poster_title_font") or style["head"])
            p.setdefault("sub_font", sp.get("poster_sub_font") or style["sub"])
        canvas = poster_grid(posters, (int(rfo["width"]), int(rfo["height"])))
    if canvas.mode != "RGB":
        canvas = canvas.convert("RGB")
    return canvas
