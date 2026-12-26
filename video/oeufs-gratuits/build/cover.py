"""Covers 1080x1920 for « Des œufs gratuits toute l'année ? » (real frames + video title style)."""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from video import title, sticker, coin_sprite, render_line, shadow, F_TITLE, YELLOW, W, H, OUT
from timeline import SRC


def grab(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC[src], "-frames:v", "1",
                          "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3))


def zoom(im, z, cx, cy):
    cw, ch = W / z, H / z
    x = min(max(cx * W, cw / 2), W - cw / 2); y = min(max(cy * H, ch / 2), H - ch / 2)
    return im.resize((W, H), Image.LANCZOS, box=(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2))


def grade(im):
    im = ImageEnhance.Color(im).enhance(1.15)
    return ImageEnhance.Contrast(im).enhance(1.05)


def darken_band(im, y0, y1, a=120):
    """soft dark gradient behind the text for readability"""
    g = np.zeros((H, 1), np.float32)
    ys = np.arange(H)
    mid, half = (y0 + y1) / 2, (y1 - y0) / 2
    g[:, 0] = np.clip(1 - (np.abs(ys - mid) - half) / 260, 0, 1) * a
    mask = Image.fromarray(np.repeat(g, W, 1).astype(np.uint8))
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    black.putalpha(mask)
    out = im.convert("RGBA")
    out.alpha_composite(black)
    return out


def place(canvas, img, cx, cy):
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def coin(d, rot):
    c = coin_sprite(118).resize((d, d), Image.LANCZOS)
    return shadow(c, off=(0, 6), blur=6, alpha=0.4, pad=16).rotate(rot, resample=Image.BICUBIC, expand=True)


def cover_eggs():
    im = grade(zoom(grab("A", 0.033), 1.12, 0.47, 0.55))
    im = darken_band(im, 470, 1290, 110)
    place(im, title([("DES ŒUFS", 0.9), ("*GRATUITS*", 1.3), ("TOUTE L'ANNÉE ?", 0.9)], 165, sw=14), 540, 760)
    place(im, title([("VRAIMENT ? 🤔", 1.0)], 120, sw=12, rotate=-6), 540, 1215)
    for d, x, y, r in ((120, 150, 430, 18), (100, 930, 400, -22), (90, 950, 1390, 12), (110, 140, 1420, -14)):
        place(im, coin(d, r), x, y)
    return im.convert("RGB")


def cover_nuggets():
    im = grade(zoom(grab("B", 19.8), 1.55, 0.52, 0.22))
    im = darken_band(im, 980, 1420, 120)
    place(im, title([("DES POULES", 1.0), ("*RENTABLES* ?", 1.15)], 150, sw=14), 540, 1110)
    place(im, sticker("Nuggets, à la retraite 😂", size=54, rotate=-3), 540, 1385)
    return im.convert("RGB")


if __name__ == "__main__":
    for name, fn in (("couverture_oeufs", cover_eggs), ("couverture_nuggets", cover_nuggets)):
        p = os.path.join(OUT, name + ".jpg")
        fn().save(p, quality=94)
        print(p)
