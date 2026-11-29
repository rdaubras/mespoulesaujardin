"""Generate transparent 1080x1920 text overlays for the ash reel."""
import re, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
FONTDIR = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920

FOREST = (44, 95, 74); TERRA = (212, 114, 74); MIEL = (240, 184, 96)
CREME = (250, 246, 239); TERRE = (42, 31, 22); WHITE = (255, 255, 255)

def font(weight, size):
    return ImageFont.truetype(f"{FONTDIR}/nunito-latin-{weight}-normal.woff2", size)

EMOJI_FONT = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
EMOJI_RE = re.compile("([\U0001F000-\U0001FAFF☀-➿⭐✅❌⚠][️]?)")

def emoji_img(ch, size):
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMOJI_FONT, embedded_color=True)
    im = im.crop(im.getbbox())
    r = size / im.height
    return im.resize((max(1, int(im.width * r)), size), Image.LANCZOS)

def runs(text):
    return [p for p in EMOJI_RE.split(text) if p]

def line_width(text, f):
    w = 0
    for p in runs(text):
        if EMOJI_RE.fullmatch(p):
            w += int(f.size * 1.05) + 6
        else:
            w += f.getlength(p)
    return int(w)

def draw_line(img, x, y, text, f, fill, hl=None):
    """hl: list of words rendered in accent colour (tuple (word, colour))."""
    d = ImageDraw.Draw(img)
    asc, desc = f.getmetrics()
    for p in runs(text):
        if EMOJI_RE.fullmatch(p):
            e = emoji_img(p.replace("️", ""), int(f.size * 1.0))
            img.alpha_composite(e, (int(x) + 3, int(y + (asc - e.height) * 0.75)))
            x += int(f.size * 1.05) + 6
        else:
            # split for highlighted words
            parts = [(p, fill)]
            for word, col in (hl or []):
                new = []
                for seg, c in parts:
                    if c != fill:
                        new.append((seg, c)); continue
                    bits = seg.split(word)
                    for i, b in enumerate(bits):
                        if b: new.append((b, c))
                        if i < len(bits) - 1: new.append((word, col))
                parts = new
            for seg, c in parts:
                d.text((x, y), seg, font=f, fill=c)
                x += f.getlength(seg)

def box(img, cx, top, lines, bg, pad_x=46, pad_y=30, radius=36, shadow=True, gap=10):
    """lines: list of (text, font, colour, hl). Returns bottom y."""
    widths = [line_width(t, f) for t, f, _, _ in lines]
    heights = [sum(f.getmetrics()) for _, f, _, _ in lines]
    bw = max(widths) + 2 * pad_x
    bh = sum(heights) + gap * (len(lines) - 1) + 2 * pad_y
    x0 = int(cx - bw / 2)
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, top + 12, x0 + bw + 6, top + bh + 12), radius, fill=(0, 0, 0, 90))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(img).rounded_rectangle((x0, top, x0 + bw, top + bh), radius, fill=bg)
    y = top + pad_y
    for (t, f, c, hl), w, h in zip(lines, widths, heights):
        if c is not None:
            draw_line(img, cx - w / 2, y, t, f, c, hl)
        y += h + gap
    return top + bh

def badge(img, cx, cy, n, r=62):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TERRA, outline=CREME, width=8)
    f = font(900, 78)
    w = f.getlength(str(n)); a, de = f.getmetrics()
    d.text((cx - w / 2, cy - (a + de) / 2 - 2), str(n), font=f, fill=WHITE)

def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def save(img, name):
    img.save(f"{OUT}/{name}.png")

F_HOOK = font(900, 84); F_BIG = font(900, 70); F_MED = font(800, 54); F_SM = font(800, 44)

# --- Hook (part 1 and part 2 stacked)
im = new()
b = box(im, W / 2, 250, [("Ne jette PLUS", F_HOOK, WHITE, [("PLUS", MIEL)]),
                         ("les cendres de", F_HOOK, WHITE, None),
                         ("ton poêle 🔥", F_HOOK, WHITE, None)], FOREST + (245,), pad_y=36)
save(im, "hook1")
box(im, W / 2, b + 26, [("…si tu as des poules ! 🐔", F_BIG, TERRE, [("poules", TERRA)])], CREME + (250,))
save(im, "hook2")

# --- Steps
def step(name, n, title, sub, top=300, title_font=F_BIG):
    im = new()
    lines = [(t, title_font, TERRE, hl) for t, hl in title]
    b = box(im, W / 2, top, lines, CREME + (250,), pad_y=40)
    if n: badge(im, W / 2, top, n)
    if sub:
        box(im, W / 2, b + 22, [(s, F_SM, WHITE, None) for s in sub], TERRA + (240,), pad_y=22, radius=28)
    save(im, name)

step("s1", 1, [("Récupère les cendres", None), ("bien FROIDES", [("FROIDES", TERRA)])],
     ["Attends 48 h : zéro braise !"])
step("s2", None, [("⚠️ Bois NON traité", [("NON", TERRA)]), ("uniquement", None)],
     ["Pas de charbon, ni allume-feu,", "ni bois peint ou vernis"])
step("s3", 2, [("Direction", None), ("le poulailler 🐔", None)], None)
step("s4", 3, [("Verse-les dans leur", None), ("bain de poussière", [("bain de poussière", TERRA)])],
     ["Mélange avec de la terre ou du sable"])
step("s5", None, [("Elles s'y roulent =", None), ("stop aux poux rouges", [("stop aux poux rouges", TERRA)]),
                  ("& parasites ✨", None)], None, top=260)

# --- End card, revealed in 4 stages synced with the voice-over
def end_card(stage):
    im = new()
    vis = lambda k: TERRE if stage >= k else None
    b = box(im, W / 2, 330, [("✅ Gratuit", F_BIG, vis(1), None), ("✅ Écolo", F_BIG, vis(2), None),
                             ("✅ Parfait en hiver", F_BIG, vis(3), None)], CREME + (250,), pad_y=40, gap=18)
    if stage >= 4:
        box(im, W / 2, b + 40, [("📌 Enregistre l'astuce", F_MED, WHITE, None),
                                ("& envoie-la à un ami", F_MED, WHITE, None),
                                ("qui a des poules !", F_MED, MIEL, None)], FOREST + (245,), pad_y=34)
    box(im, W / 2, 1580, [("Mes Poules au Jardin", F_SM, WHITE, None)], TERRA + (235,), pad_y=18, radius=40, shadow=False)
    save(im, "end" if stage == 4 else f"end{stage}")
for k in (1, 2, 3, 4):
    end_card(k)
print("ok")
