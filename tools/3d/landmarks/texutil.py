#!/usr/bin/env python3
"""Photo / PIL helpers for RCO landmark texture atlases (Pillow + NumPy)."""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PHOTO_DIR = os.path.join(ROOT, "assets_raw", "photos", "gradovi")


def photo(name):
    return Image.open(os.path.join(PHOTO_DIR, name)).convert("RGB")


def crop(img, box, size, bright=1.0, contrast=1.0, color=1.0):
    c = img.crop(box)
    if isinstance(size, int):
        size = (size, size)
    c = c.resize(size, Image.LANCZOS)
    if bright != 1.0:
        c = ImageEnhance.Brightness(c).enhance(bright)
    if contrast != 1.0:
        c = ImageEnhance.Contrast(c).enhance(contrast)
    if color != 1.0:
        c = ImageEnhance.Color(c).enhance(color)
    return c


def mirror_tile(img):
    """2x2 mirror tile -> seamless-looking wall from a non-seamless crop."""
    w, h = img.size
    out = Image.new("RGB", (w * 2, h * 2))
    out.paste(img, (0, 0))
    out.paste(img.transpose(Image.FLIP_LEFT_RIGHT), (w, 0))
    out.paste(img.transpose(Image.FLIP_TOP_BOTTOM), (0, h))
    out.paste(img.transpose(Image.ROTATE_180), (w, h))
    return out


def tint(img, rgb, amount):
    return Image.blend(img, Image.new("RGB", img.size, rgb), amount)


def add_noise(img, amp=5.0, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.float32)
    n = rng.normal(0.0, amp, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def paste(atlas, img, box):
    """box = (x0, y0, x1, y1) pixels on the atlas."""
    atlas.paste(img.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), (box[0], box[1]))


def new_atlas(w, h, base=(60, 56, 50)):
    return Image.new("RGB", (w, h), base)


def _noise_field(rng, w, h, cells, size=None):
    size = size or (w, h)
    lo = rng.normal(0.0, 1.0, (cells, cells)).astype(np.float32)
    lo = (lo - lo.min()) / (np.ptp(lo) + 1e-6)
    im = Image.fromarray((lo * 255).astype(np.uint8)).resize(size, Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


def stone_wall(w, h, base=(160, 148, 128), seed=0, courses=6, mortar=(66, 58, 48), mortar_px=2,
               jitter=0.10, warm=0.18, base_warm=(190, 150, 104), block_h_var=0.25, block_w=(0.8, 1.9),
               rough=0.10, stain=0.35, photo=None, photo_mix=0.0, bright=1.0):
    """Procedural limestone ashlar wall tile (Roman/Croatian stone blocks) with per-block colour
    jitter, mortar joints, bevels, weathering stains and optional photo luminance overlay."""
    rng = np.random.default_rng(seed)
    base = np.array(base, dtype=np.float32)
    base_warm = np.array(base_warm, dtype=np.float32)
    mortar = np.array(mortar, dtype=np.float32)
    img = np.zeros((h, w, 3), dtype=np.float32)
    img[:] = mortar
    # course heights
    hs = rng.uniform(1.0 - block_h_var, 1.0 + block_h_var, courses)
    hs = hs / hs.sum() * h
    y = 0.0
    ys = []
    for i, ch in enumerate(hs):
        c0, c1 = int(round(y)) + (mortar_px if i else 0), int(round(y + ch)) - (mortar_px if i < courses - 1 else 0)
        ys.append((c0, c1))
        y += ch
    for (c0, c1) in ys:
        ch = c1 - c0
        if ch <= 2:
            continue
        x = 0.0
        while x < w - 1:
            bw = ch * rng.uniform(*block_w)
            x0, x1 = int(round(x)) + (mortar_px if x > 0 else 0), int(round(x + bw)) - (mortar_px if x + bw < w else 0)
            if x1 <= x0:
                x += bw
                continue
            x1 = min(x1, w)
            # block colour
            col = base * (1.0 + rng.normal(0.0, jitter))
            if rng.random() < warm:
                col = col * 0.45 + base_warm * (1.0 + rng.normal(0.0, jitter * 0.8)) * 0.55
            col = col + rng.normal(0.0, 3.5, 3)
            img[c0:c1, x0:x1] = col
            # bevel: light top/left, dark bottom/right
            img[c0:c0 + 1, x0:x1] = np.clip(col * 1.14, 0, 255)
            img[c0:c1, x0:x0 + 1] = np.clip(col * 1.10, 0, 255)
            img[c1 - 1:c1, x0:x1] = np.clip(col * 0.78, 0, 255)
            img[c0:c1, x1 - 1:x1] = np.clip(col * 0.82, 0, 255)
            x += bw
    # edge mortar so the tile joints line up when repeated on neighbouring cells
    if mortar_px > 0:
        img[0:mortar_px, :] = mortar
        img[h - mortar_px:h, :] = mortar
        img[:, 0:mortar_px] = mortar
        img[:, w - mortar_px:w] = mortar
    # smooth weathering clouds + fine grain
    n1 = _noise_field(rng, w, h, 6)
    n2 = _noise_field(rng, w, h, 18)
    n3 = _noise_field(rng, w, h, 64)
    mod = 1.0 + rough * ((n1 - 0.5) * 1.3 + (n2 - 0.5) * 0.9 + (n3 - 0.5) * 0.6)
    img *= mod[..., None]
    grain = rng.normal(0.0, 4.0, (h, w, 1)).astype(np.float32)
    img += grain
    # dark stains / lichen streaks
    if stain > 0:
        st = _noise_field(rng, w, h, 5)
        st2 = _noise_field(rng, w, h, 12, size=(w, h))
        dark = np.clip((st - 0.62) * 4.0, 0, 1) * (0.55 + 0.45 * st2)
        dark_img = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 90.0))).astype(np.float32) / 255.0
        img *= (1.0 - stain * 0.55 * dark_img[..., None])
    # photo luminance overlay
    if photo is not None and photo_mix > 0:
        ph = np.asarray(photo.resize((w, h), Image.LANCZOS).convert("L")).astype(np.float32)
        ph = ph / max(ph.mean(), 1.0)
        img *= (1.0 - photo_mix) + photo_mix * ph[..., None]
    img *= bright
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def roof_tiles(w, h, base=(150, 86, 62), seed=0, rows=10, cols=8, jitter=0.14, gap=(40, 26, 20), highlight=1.25, bright=1.0, photo=None, photo_mix=0.0, moss=0.0):
    """Rows of clay roof tiles (terracotta or slate/copper via base colour)."""
    rng = np.random.default_rng(seed)
    base = np.array(base, dtype=np.float32)
    img = np.zeros((h, w, 3), dtype=np.float32)
    img[:] = gap
    rh, cw = h / rows, w / cols
    for r in range(rows):
        y0, y1 = int(round(r * rh)), int(round((r + 1) * rh))
        off = (cw * 0.5) if r % 2 else 0.0
        x = -off
        while x < w:
            x0, x1 = int(round(x)) + 1, int(round(x + cw)) - 1
            col = base * (1.0 + rng.normal(0.0, jitter)) + rng.normal(0.0, 4.0, 3)
            if moss > 0 and rng.random() < moss:
                col = col * 0.6 + np.array([96, 100, 62], dtype=np.float32) * 0.4
            a0, a1 = max(0, x0), min(w, x1)
            if a1 > a0:
                img[y0:y1 - 1, a0:a1] = col
                img[y0:y0 + 2, a0:a1] = np.clip(col * 0.82, 0, 255)          # shadow under the row above
                img[y0 + 2:y0 + 4, a0:a1] = np.clip(col * highlight, 0, 255)  # top highlight
                img[y1 - 2:y1, a0:a1] = np.clip(col * 0.7, 0, 255)           # tile lip shadow
            x += cw
    n1 = _noise_field(rng, w, h, 8)
    n2 = _noise_field(rng, w, h, 32)
    img *= (1.0 + 0.10 * (n1 - 0.5) + 0.08 * (n2 - 0.5))[..., None]
    if photo is not None and photo_mix > 0:
        ph = np.asarray(photo.resize((w, h), Image.LANCZOS).convert("L")).astype(np.float32)
        ph = ph / max(ph.mean(), 1.0)
        img *= (1.0 - photo_mix) + photo_mix * ph[..., None]
    img *= bright
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def tile_paving(w, h, base=(170, 162, 148), seed=0, cells_x=8, cells_y=4, jitter=0.07, joint=(64, 58, 50),
                joint_px=2, rough=0.09, stain=0.25, photo=None, photo_mix=0.0, bright=1.0):
    """Square/rectangular stone paving slabs (polished Roman peristyle or square cobbles)."""
    rng = np.random.default_rng(seed)
    base = np.array(base, dtype=np.float32)
    joint = np.array(joint, dtype=np.float32)
    img = np.zeros((h, w, 3), dtype=np.float32)
    img[:] = joint
    cw, ch = w / cells_x, h / cells_y
    for ry in range(cells_y):
        off = (cw * 0.5) if ry % 2 else 0.0
        x = -off
        while x < w:
            x0, x1 = int(round(x)) + joint_px, int(round(x + cw)) - joint_px
            y0, y1 = int(round(ry * ch)) + joint_px, int(round((ry + 1) * ch)) - joint_px
            col = base * (1.0 + rng.normal(0.0, jitter)) + rng.normal(0.0, 3.0, 3)
            a0, a1 = max(0, x0), min(w, x1)
            if a1 > a0 and y1 > y0:
                img[y0:y1, a0:a1] = col
                img[y0:y0 + 1, a0:a1] = np.clip(col * 1.1, 0, 255)
                img[y1 - 1:y1, a0:a1] = np.clip(col * 0.86, 0, 255)
            x += cw
    n1 = _noise_field(rng, w, h, 6)
    n2 = _noise_field(rng, w, h, 24)
    img *= (1.0 + rough * ((n1 - 0.5) * 1.2 + (n2 - 0.5) * 0.8))[..., None]
    img += rng.normal(0.0, 3.0, (h, w, 1)).astype(np.float32)
    if stain > 0:
        st = np.clip((_noise_field(rng, w, h, 5) - 0.6) * 4.0, 0, 1)
        img *= (1.0 - stain * 0.5 * st[..., None])
    if photo is not None and photo_mix > 0:
        ph = np.asarray(photo.resize((w, h), Image.LANCZOS).convert("L")).astype(np.float32)
        ph = ph / max(ph.mean(), 1.0)
        img *= (1.0 - photo_mix) + photo_mix * ph[..., None]
    img *= bright
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def painted_bay(w, h, bg_img, tiers, shadow_rgb=(40, 34, 28), y_stretch=1.0, blur=1.2, depth_light=0):
    """Painted arcade bay for far LODs (used on a curved LOD2/3 wall).
    tiers: list of (y_crown_frac, y_bottom_frac, n_openings, width_frac_of_bay, kind) where
    kind is 'arch' (semicircular head; y_crown is the top of the head) or 'rect'.
    y_stretch = (horizontal px per m) / (vertical px per m) so an arch head is a true semicircle
    in world space despite the non-square bay tile."""
    img = bg_img.resize((w, h), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for t in tiers:
        y0f, y1f, n, wf, kind = t
        y0, y1 = int(y0f * h), int(y1f * h)
        bay_w = w / n
        for k in range(n):
            cx = (k + 0.5) * bay_w
            ow = bay_w * wf
            x0, x1 = int(cx - ow / 2), int(cx + ow / 2)
            if kind == "arch":
                rad = (x1 - x0) // 2
                ry = rad * y_stretch
                d.rectangle([x0, int(y0 + ry), x1, y1], fill=shadow_rgb + (240,))
                d.pieslice([x0, int(y0), x1, int(y0 + 2 * ry)], 180, 360, fill=shadow_rgb + (240,))
                if depth_light > 0:
                    # inner lighter rim on the left side of the opening (suggests pier depth)
                    d.arc([x0, int(y0), x1, int(y0 + 2 * ry)], 180, 270, fill=(200, 182, 150, 160), width=max(1, depth_light))
            else:
                d.rectangle([x0, y0, x1, y1], fill=shadow_rgb + (240,))
                if depth_light > 0:
                    d.rectangle([x0, y0, x0 + depth_light, y1], fill=(200, 182, 150, 140))
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    return img
