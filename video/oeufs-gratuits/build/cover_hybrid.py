"""Hybrid cover: real footage + warm 'wooden sign / chalkboard' design (no AI imagery)."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from cover import grab, zoom
from video import shadow, OUT, W, H, ROOT

FD = os.path.join(ROOT, "fonts")
F_SLAB = os.path.join(FD, "AlfaSlabOne-Regular.ttf")
F_HAND = os.path.join(FD, "Caveat[wght].ttf")
rng = np.random.default_rng(4)
BROWN = (62, 32, 14, 255)
RED = (205, 28, 28, 255)


def slab(size):
    return ImageFont.truetype(F_SLAB, size)


def hand(size, weight="Bold"):
    f = ImageFont.truetype(F_HAND, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def warm_grade(im):
    im = ImageEnhance.Color(im).enhance(1.22)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Brightness(im).enhance(1.06)
    a = np.asarray(im).astype(np.float32)
    a *= np.array([1.06, 1.0, 0.9])
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a *= (1 - 0.28 * np.clip((r - 0.6) / 0.8, 0, 1) ** 1.5)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def wood(w, h):
    """plank texture with grain, rounded/rough edges"""
    base = np.zeros((h, w, 3), np.float32)
    n = rng.normal(0, 1, (h // 3 + 1, w // 40 + 2))
    grain = np.array(Image.fromarray(((n - n.min()) / (np.ptp(n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    fine = rng.normal(0, 1, (h, w // 6 + 1))
    fine = np.array(Image.fromarray(((fine - fine.min()) / np.ptp(fine) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
    col = np.array([214, 163, 104], np.float32)
    shade = 0.78 + 0.22 * grain + 0.08 * (fine - 0.5)
    base[:] = col * shade[..., None]
    planks = 3
    for k in range(1, planks):
        y = int(h * k / planks) + rng.integers(-4, 4)
        base[y - 3:y + 3] *= 0.55
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    pts = []
    for i in range(41):  # rough outline
        pts.append((i * w / 40, rng.uniform(0, 10)))
    for i in range(1, 21):
        pts.append((w - rng.uniform(0, 10), i * h / 20))
    for i in range(39, -1, -1):
        pts.append((i * w / 40, h - rng.uniform(0, 10)))
    for i in range(19, 0, -1):
        pts.append((rng.uniform(0, 10), i * h / 20))
    md.polygon(pts, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    # darker burnt edge
    edge = mask.filter(ImageFilter.MinFilter(25))
    e = np.asarray(mask, np.float32) - np.asarray(edge.filter(ImageFilter.GaussianBlur(10)), np.float32)
    arr = np.asarray(im).astype(np.float32)
    arr[..., :3] *= (1 - 0.45 * np.clip(e / 255, 0, 1))[..., None]
    im = Image.fromarray(arr.astype(np.uint8))
    im.putalpha(mask)
    return im


def rope(d, x, y0, y1):
    for y in range(y0, y1, 14):
        d.ellipse((x - 9, y, x + 9, y + 18), fill=(176, 138, 82, 255), outline=(110, 80, 40, 255), width=2)


def brush_band(w, h, color=RED):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = [(x, rng.uniform(4, 22)) for x in np.linspace(10, w - 10, 30)]
    bot = [(x, h - rng.uniform(4, 22)) for x in np.linspace(w - 10, 10, 30)]
    d.polygon([(0, h * 0.45)] + top + [(w, h * 0.55)] + bot, fill=color)
    return im.filter(ImageFilter.GaussianBlur(0.8))


def text_img(txt, f, fill, stroke=0, sfill=None):
    bb = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im


def fit(txt, path_fn, maxw, start):
    s = start
    while path_fn(s).getlength(txt) > maxw and s > 20:
        s -= 2
    return path_fn(s)


def sign():
    w, h = 960, 560
    pad = 60
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    canvas.alpha_composite(wood(w, h), (pad, pad))
    cx = pad + w // 2
    t1 = text_img("Des œufs", fit("Des œufs", slab, 760, 150), BROWN)
    canvas.alpha_composite(t1, (cx - t1.width // 2, pad + 40))
    f2 = fit("GRATUITS", slab, 700, 170)
    t2 = text_img("GRATUITS", f2, (255, 255, 255, 255), stroke=4, sfill=(120, 10, 10, 255))
    band = brush_band(t2.width + 110, t2.height + 50)
    by = pad + 205
    canvas.alpha_composite(band, (cx - band.width // 2, by - 25))
    canvas.alpha_composite(t2, (cx - t2.width // 2, by))
    t3 = text_img("toute l'année ?", fit("toute l'année ?", slab, 820, 130), BROWN)
    canvas.alpha_composite(t3, (cx - t3.width // 2, pad + h - t3.height - 38))
    # little red "attention" strokes
    d = ImageDraw.Draw(canvas)
    for a in (-35, -10, 15):
        r0, r1 = 40, 80
        ax, ay = pad + 70, by + 30
        ang = math.radians(180 + a)
        d.line((ax + r0 * math.cos(ang) + 60, ay + r0 * math.sin(ang), ax + r1 * math.cos(ang) + 60, ay + r1 * math.sin(ang)),
               fill=RED, width=9)
    return canvas


def tag(text, rot):
    f = slab(92)
    t = text_img(text, f, (255, 255, 255, 255))
    band = brush_band(t.width + 90, t.height + 70)
    im = Image.new("RGBA", band.size, (0, 0, 0, 0))
    im.alpha_composite(band)
    im.alpha_composite(t, ((band.width - t.width) // 2, (band.height - t.height) // 2 - 4))
    d = ImageDraw.Draw(im)
    d.line((60, band.height - 30, band.width - 70, band.height - 36), fill=(255, 212, 0, 255), width=8)
    return shadow(im, off=(0, 10), blur=10, alpha=0.5).rotate(rot, resample=Image.BICUBIC, expand=True)


def chalkboard():
    w, h = 470, 470
    fr = 26
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.alpha_composite(wood(w, h))
    inner = np.full((h - 2 * fr, w - 2 * fr, 3), (40, 46, 44), np.float32)
    inner += rng.normal(0, 5, inner.shape[:2])[..., None]
    smear = np.array(Image.fromarray(rng.integers(0, 255, (12, 12), dtype=np.uint8)).resize((w - 2 * fr, h - 2 * fr), Image.BICUBIC)) / 255.0
    inner += (smear * 14)[..., None]
    board = Image.fromarray(np.clip(inner, 0, 255).astype(np.uint8)).convert("RGBA")
    im.alpha_composite(board, (fr, fr))
    d = ImageDraw.Draw(im)
    f = hand(68)
    chalk = (242, 242, 236, 255)
    y = fr + 30
    for item in ("Graines", "Poulailler", "Équipements", "Entretien", "…"):
        if item != "…":
            x0 = fr + 26
            d.rectangle((x0, y + 14, x0 + 40, y + 54), outline=chalk, width=4)
            d.line((x0 + 6, y + 34, x0 + 18, y + 48, x0 + 44, y + 6), fill=chalk, width=6, joint="curve")
            d.text((x0 + 60, y + 2), item, font=f, fill=chalk)
        else:
            d.text((fr + 90, y - 10), item, font=f, fill=chalk)
        y += 76
    return shadow(im.rotate(4, resample=Image.BICUBIC, expand=True), off=(0, 14), blur=14, alpha=0.55)


def coin_stack(n, d=110):
    th = 13
    ry = d * 0.28
    h = int(n * th + 2 * ry + 4)
    im = Image.new("RGBA", (d + 4, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for k in range(n):
        y = h - ry * 2 - 2 - k * th
        jitter = rng.uniform(-3, 3)
        dr.rectangle((2 + jitter, y + ry, d + jitter, y + ry + th), fill=(176, 122, 14, 255))
        dr.ellipse((2 + jitter, y + th, d + jitter, y + th + 2 * ry), fill=(176, 122, 14, 255))
        for s in range(0, d, 6):
            dr.line((2 + jitter + s, y + ry + 2, 2 + jitter + s, y + ry + th), fill=(150, 100, 8, 255), width=1)
        top_col = (246, 196, 52, 255) if k == n - 1 else (226, 170, 30, 255)
        dr.ellipse((2 + jitter, y, d + jitter, y + 2 * ry), fill=top_col, outline=(160, 110, 10, 255), width=2)
    dr.ellipse((d * 0.22, h - n * th - 2 * ry + 6, d * 0.78, h - n * th - ry * 0.6), outline=(205, 150, 20, 255), width=3)
    return im


def polaroid():
    src = grab("A", 0.033)
    ph = src.crop((60, 300, 1000, 1240)).resize((400, 400), Image.LANCZOS)
    ph = ImageEnhance.Color(ph).enhance(1.15)
    w, h = 450, 560
    im = Image.new("RGBA", (w, h), (250, 248, 240, 255))
    im.alpha_composite(ph.convert("RGBA"), (25, 25))
    d = ImageDraw.Draw(im)
    f = hand(110)
    d.text((w // 2, 490), "€ ?", font=f, fill=RED, anchor="mm")
    return shadow(im.rotate(-7, resample=Image.BICUBIC, expand=True), off=(0, 14), blur=14, alpha=0.55)


def shifted_bg(src, t, dy):
    """move the real photo down by dy px; the top is filled with a blurred mirror (sits behind the sign)."""
    im = grab(src, t)
    out = Image.new("RGB", (W, H))
    out.paste(im, (0, dy))
    top = im.crop((0, H - dy, W, H)).filter(ImageFilter.GaussianBlur(22))  # grass, out of focus
    out.paste(ImageEnhance.Brightness(top).enhance(0.8), (0, 0))
    fade = Image.linear_gradient("L").resize((W, 160)).transpose(Image.FLIP_TOP_BOTTOM)
    band = out.crop((0, dy, W, dy + 160)).filter(ImageFilter.GaussianBlur(22))
    band = ImageEnhance.Brightness(band).enhance(0.8)
    out.paste(band, (0, dy), fade)  # soft seam: blurred at the top, sharp below
    return out


def main():
    out = warm_grade(shifted_bg("A", 3.3, 400))
    d = ImageDraw.Draw(out)
    s = sign()
    s = s.resize((int(s.width * 0.9), int(s.height * 0.9)), Image.LANCZOS)
    sx, sy = (W - s.width) // 2, 175
    rope(d, 215, 0, sy + 80)
    rope(d, W - 215, 0, sy + 80)
    out.alpha_composite(shadow(s, off=(0, 16), blur=16, alpha=0.5, pad=20), (sx - 20, sy - 20))
    t = tag("VRAIMENT ?", -7)
    t = t.resize((int(t.width * 0.82), int(t.height * 0.82)), Image.LANCZOS)
    out.alpha_composite(t, (W - t.width - 20, 655))
    cb = chalkboard()
    cb = cb.resize((int(cb.width * 0.9), int(cb.height * 0.9)), Image.LANCZOS)
    out.alpha_composite(cb, (20, 1190))
    pol = polaroid()
    pol = pol.resize((int(pol.width * 0.85), int(pol.height * 0.85)), Image.LANCZOS)
    out.alpha_composite(pol, (W - pol.width + 10, 1165))
    for n, x, yb in ((8, 470, 1650), (5, 575, 1662), (3, 410, 1675)):
        st = shadow(coin_stack(n, 96), off=(0, 8), blur=8, alpha=0.45, pad=16)
        out.alpha_composite(st, (x - 16, yb - st.height + 16))
    p = os.path.join(OUT, "couverture_hybride.jpg")
    out.convert("RGB").save(p, quality=94)
    print(p)


if __name__ == "__main__":
    main()
