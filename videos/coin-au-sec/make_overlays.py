"""Génère les 3 cartons texte (PNG transparents 1080x1920) aux couleurs du site.
Usage : python3 make_overlays.py <dossier_fonts> <dossier_sortie>
Fonts attendues : Nunito.ttf (variable) et chicken512.png (emoji Twemoji 🐔 rendu en PNG)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
CREME, FORET, TERRA = (250, 246, 239), (44, 95, 74), (212, 114, 74)

def font(size, weight=b"Black"):
    f = ImageFont.truetype(f"{FONTS}/Nunito.ttf", size)
    f.set_variation_by_name(weight)
    return f

EMOJI = Image.open(f"{FONTS}/chicken512.png").convert("RGBA")

def card(lines, name, bg, fg, y_center, size=78, emoji_last=False):
    f = font(size)
    pad_x, pad_y, gap = 54, 34, 14
    emoji_px = int(size * 1.3)
    widths = []
    for i, l in enumerate(lines):
        w = f.getbbox(l)[2]
        if emoji_last and i == len(lines) - 1:
            w += 18 + emoji_px
        widths.append(w)
    asc, desc = f.getmetrics()
    line_h = asc + desc
    box_w = max(widths) + 2 * pad_x
    box_h = len(lines) * line_h + (len(lines) - 1) * gap + 2 * pad_y
    x0 = (W - box_w) // 2
    y0 = y_center - box_h // 2

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # ombre douce
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 10, x0 + box_w, y0 + box_h + 10], 38, fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], 38, fill=bg + (242,))
    y = y0 + pad_y
    for i, l in enumerate(lines):
        lx = (W - widths[i]) // 2
        d.text((lx, y), l, font=f, fill=fg)
        if emoji_last and i == len(lines) - 1:
            em = EMOJI.resize((emoji_px, emoji_px), Image.LANCZOS)
            ex = lx + f.getbbox(l)[2] + 18
            ey = y + (line_h - emoji_px) // 2 + 2
            img.alpha_composite(em, (ex, ey))
        y += line_h + gap
    img.save(f"{OUT}/{name}.png")

card(["Le coin que je garde", "au sec"], "t1", CREME, FORET, 520, size=84, emoji_last=True)
card(["Sous la bâche,", "elles ont un endroit", "à l’abri."], "t2", CREME, FORET, 520, size=76)
card(["Abonne-toi pour suivre", "leur hiver"], "t3", TERRA, CREME, 520, size=80, emoji_last=True)
