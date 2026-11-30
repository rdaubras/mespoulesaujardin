#!/usr/bin/env python3
"""Couverture TikTok du bilan de novembre (1080x1920).

Usage : python3 cover.py <image_de_fond> <sortie.jpg>
Le texte reste dans la zone centrale 3:4 (y 240-1680), seule visible dans la grille du profil.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FORET, MIEL, TERRA, TERRE, WHITE = (44, 95, 74), (240, 184, 96), (212, 114, 74), (42, 31, 22), (255, 255, 255)
FONT = "/usr/share/fonts/truetype/montserrat/Montserrat-{}.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def font(size, weight="Black"):
    return ImageFont.truetype(FONT.format(weight), size)


def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    im = im.crop(im.getbbox())
    r = size / max(im.size)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


def label(text, size, fg, bg=None, weight="Black", pad=(40, 20), stroke=0, emo=None, rot=0):
    f = font(size, weight)
    b = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = b[2] - b[0], b[3] - b[1]
    e = emoji(emo, int(size * 1.05)) if emo else None
    gap = int(size * 0.3) if e else 0
    w = tw + gap + (e.width if e else 0) + pad[0] * 2
    h = max(th, e.height if e else 0) + pad[1] * 2
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if bg:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(h * 0.3), fill=bg)
    d.text((pad[0] - b[0], (h - th) // 2 - b[1]), text, font=f, fill=fg, stroke_width=stroke, stroke_fill=(0, 0, 0))
    if e:
        layer.alpha_composite(e, (pad[0] + tw + gap, (h - e.height) // 2))
    return layer.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else layer


def place(canvas, layer, cx, cy, shadow=True):
    x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sh.putalpha(layer.getchannel("A").point(lambda v: int(v * 0.55)))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (x + 6, y + 12))
    canvas.alpha_composite(layer, (x, y))


bg = Image.open(sys.argv[1]).convert("RGB")
r = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * r), round(bg.height * r)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
c = bg.convert("RGBA")

# assombrir le haut et le bas pour le texte, laisser l'œuf lumineux au centre
grad = Image.new("L", (1, H))
for y in range(H):
    t = y / H
    a = 0.62 * max(0, 1 - t / 0.42) ** 1.3 + 0.7 * max(0, (t - 0.62) / 0.38) ** 1.2
    grad.putpixel((0, y), int(255 * min(a, 0.85)))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 255))
ov.putalpha(grad.resize((W, H)))
c = Image.alpha_composite(c, ov)

place(c, label("BILAN DE NOVEMBRE", 56, TERRE, MIEL, emo="🥚"), W / 2, 330)
place(c, label("32 ŒUFS", 210, WHITE, None, pad=(10, 0), stroke=8), W / 2, 560)
place(c, label("dont 30 par", 70, WHITE, None, weight="ExtraBold", pad=(10, 0), stroke=5), W / 2, 1330)
place(c, label("UNE SEULE POULE", 80, WHITE, TERRA, emo="🤯", rot=-3), W / 2, 1470)
c.convert("RGB").save(sys.argv[2], quality=92)
