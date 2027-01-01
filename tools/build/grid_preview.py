"""Make a coordinate-grid preview of an image: python grid_preview.py <src.png> <out.png> [step]"""
import sys
from PIL import Image, ImageDraw


def grid(src, dst, step=100):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    ov = im.copy()
    d = ImageDraw.Draw(ov)
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=(255, 0, 255), width=1)
        d.text((x + 3, 2), str(x), fill=(255, 255, 0))
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=(0, 255, 255), width=1)
        d.text((3, y + 2), str(y), fill=(255, 255, 0))
    ov.save(dst)


if __name__ == "__main__":
    grid(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 100)
