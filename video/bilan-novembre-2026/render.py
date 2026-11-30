#!/usr/bin/env python3
"""Rendu de la vidéo TikTok « Bilan de novembre 2026 » (1080x1920, 30 fps).

Usage : python3 render.py <dossier_images> <sortie.mp4> [dossier_vignettes] [voix_off.m4a]
  dossier_images doit contenir nuggets.jpg, tenders.jpg, boutondor.jpg
"""
import math
import subprocess
import tempfile
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
IMG_DIR = Path(sys.argv[1])
OUT = sys.argv[2]

# Palette de la charte (docs/IRIS-design-system.md)
FORET = (44, 95, 74)
MENTHE = (168, 213, 186)
TERRA = (212, 114, 74)
MIEL = (240, 184, 96)
CREME = (250, 246, 239)
TERRE = (42, 31, 22)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/montserrat/"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fonts = {}


def font(size, weight="Black"):
    key = (size, weight)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(f"{FONT_DIR}Montserrat-{weight}.ttf", size)
    return _fonts[key]


_emoji_cache = {}


def emoji(ch, size):
    """Emoji couleur (Noto ne se rend qu'en 109 px, on redimensionne)."""
    key = (ch, size)
    if key not in _emoji_cache:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        r = size / max(im.size)
        _emoji_cache[key] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _emoji_cache[key]


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def prog(t, start, dur):
    return clamp((t - start) / dur)


# ---------- helpers de dessin ----------
def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def photo_bg(img, t, dur, zoom_from=1.0, zoom_to=1.12, focus_y=0.5):
    """Photo plein écran avec effet Ken Burns."""
    z = zoom_from + (zoom_to - zoom_from) * clamp(t / dur)
    base = cover(img, int(W * 1.15), int(H * 1.15))
    cw, ch = int(W / z * 1.0), int(H / z * 1.0)
    cx = (base.width - cw) // 2
    cy = int((base.height - ch) * focus_y)
    return base.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR).convert("RGBA")


def shade(canvas, top=0.0, bottom=0.65):
    """Dégradé sombre pour lisibilité du texte."""
    grad = Image.new("L", (1, H))
    for y in range(H):
        a = top + (bottom - top) * (y / H) ** 1.6
        grad.putpixel((0, y), int(255 * a))
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    overlay.putalpha(grad.resize((W, H)))
    return Image.alpha_composite(canvas, overlay)


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def paste_scaled(canvas, layer, cx, cy, scale, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    lw, lh = max(1, int(layer.width * scale)), max(1, int(layer.height * scale))
    l2 = layer.resize((lw, lh), Image.BILINEAR)
    if alpha < 1:
        a = l2.getchannel("A").point(lambda v: int(v * alpha))
        l2.putalpha(a)
    canvas.alpha_composite(l2, (int(cx - lw / 2), int(cy - lh / 2)))


def label(text, size, fg=WHITE, bg=None, pad=(36, 18), radius=28, weight="Black",
          stroke=0, emo=None, emo_size=None):
    """Construit un calque texte (+ emoji optionnel) avec pastille de fond."""
    f = font(size, weight)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    b = tmp.textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = b[2] - b[0], b[3] - b[1]
    e = emoji(emo, emo_size or int(size * 1.05)) if emo else None
    gap = int(size * 0.3) if e else 0
    ew = e.width if e else 0
    w = tw + gap + ew + pad[0] * 2
    h = max(th, e.height if e else 0) + pad[1] * 2
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if bg:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=bg)
    d.text((pad[0] - b[0], (h - th) // 2 - b[1]), text, font=f, fill=fg,
           stroke_width=stroke, stroke_fill=(0, 0, 0))
    if e:
        layer.alpha_composite(e, (pad[0] + tw + gap, (h - e.height) // 2))
    return layer


def pop(canvas, layer, cx, cy, t, start, dur=0.35, exit_at=None):
    p = prog(t, start, dur)
    s = ease_back(p) if p < 1 else 1.0
    a = clamp(p * 3)
    if exit_at is not None and t > exit_at:
        q = prog(t, exit_at, 0.25)
        s *= 1 - 0.3 * q
        a *= 1 - q
    paste_scaled(canvas, layer, cx, cy, s, a)


def progress_bar(canvas, t, total):
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, 0, W, 10), fill=(255, 255, 255, 60))
    d.rectangle((0, 0, int(W * clamp(t / total)), 10), fill=MIEL)


def brand(canvas):
    d = ImageDraw.Draw(canvas)
    s = "@mespoulesaujardin"
    f = font(30, "Bold")
    d.text(((W - text_w(d, s, f)) // 2, H - 120), s, font=f, fill=(255, 255, 255, 200))


# ---------- données ----------
POULES = {
    "tenders": dict(nom="TENDERS", oeufs=30, img="tenders.jpg"),
    "bouton": dict(nom="BOUTON D'OR", oeufs=2, img="boutondor.jpg"),
    "nuggets": dict(nom="NUGGETS", oeufs=0, img="nuggets.jpg"),
}
MOIS = [("NOV\n25", 4), ("DÉC", 23), ("JAN", 27), ("FÉV", 27), ("MAR", 26), ("AVR", 30),
        ("MAI", 36), ("JUIN", 49), ("JUIL", 22), ("AOÛT", 31), ("SEPT", 38), ("OCT", 42), ("NOV", 32)]

imgs = {k: Image.open(IMG_DIR / v["img"]).convert("RGB") for k, v in POULES.items()}


class Clip:
    """Lit une vidéo image par image (en boucle), recadrée en 1080x1920."""

    def __init__(self, path):
        vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-i", str(path),
                                   "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE)

    def next(self):
        return Image.frombytes("RGB", (W, H), self.p.stdout.read(W * H * 3)).convert("RGBA")


# Plans vidéo par scène : (fichier dans sources/, début, fin, vitesse, recadrage éventuel).
# rushs-B.mp4 est en bandes noires à partir de 13,1 s : on recadre la zone utile 9:16.
LB = "crop=960:1704:0:108"
SCENE_CLIPS = {
    "recolte": [("rushs-B.mp4", 14.6, 18.4, 1.0, LB)],          # œuf au nid, main qui le prend
    "tenders": [("rushs-A.mp4", 14.6, 17.6, 1.0, None),
                ("rushs-B.mp4", 2.0, 3.8, 1.0, None)],
    "bouton": [("rushs-A.mp4", 18.0, 21.6, 1.0, None)],
    "nuggets": [("rushs-A.mp4", 11.4, 14.2, 0.62, None)],       # léger ralenti
    "fin": [("rushs-A.mp4", 0.0, 4.9, 1.0, None)],              # œuf en main, poules derrière
}
TMP = Path(tempfile.mkdtemp())


def build_clip(key, segs):
    """Assemble les plans d'une scène en un fichier 1080x1920 30 i/s."""
    out = TMP / f"{key}.mp4"
    inputs, chains = [], []
    for i, (f, a, b, speed, crop) in enumerate(segs):
        inputs += ["-i", str(IMG_DIR / f)]
        pre = f"{crop}," if crop else ""
        chains.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{speed},{pre}"
                      f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v{i}]")
    fc = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[v]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", str(out)], check=True)
    return out


clips = {}
for key, segs in SCENE_CLIPS.items():
    if all((IMG_DIR / sg[0]).exists() for sg in segs):
        clips[key] = Clip(build_clip(key, segs))


def background(key, t, dur, zoom_from, zoom_to, focus_y, fallback="tenders"):
    if key in clips:
        return clips[key].next()
    return photo_bg(imgs.get(key, imgs[fallback]), t, dur, zoom_from, zoom_to, focus_y)

# ---------- timeline (secondes) ----------
# Voix off : on garde ces morceaux de l'enregistrement (secondes), ce qui supprime
# le blanc de tête, le faux départ « 10 œufs de moins… » et le « mais 387 œufs » dit deux fois.
VO_KEEP = [(0.6, 17.35), (18.95, 22.88), (24.55, 31.65)]
S1, S2, S3, S4, S5, S6, END = 0.0, 3.8, 8.6, 12.2, 16.75, 23.1, 28.0


def scene_hook(t):
    """0-3 s : accroche immédiate (le décrochage d'octobre était à 0:02)."""
    c = background("recolte", t, 3.0, 1.18, 1.05, 0.55)
    c = shade(c, 0.1, 0.8)
    pop(c, label("BILAN NOVEMBRE", 54, TERRE, MIEL, emo="🥚"), W / 2, 230, t, 0.0, 0.3)
    # gros chiffre
    n = int(round(32 * ease_out(prog(t, 0.1, 0.9))))
    big = label(f"{n} ŒUFS", 190, WHITE, None, pad=(10, 0), stroke=6)
    pop(c, big, W / 2, 1120, t, 0.05, 0.35)
    l1 = label("dont 30 pondus par", 62, WHITE, None, pad=(10, 0), weight="ExtraBold", stroke=4)
    l2 = label("UNE SEULE POULE", 82, WHITE, TERRA, emo="🤯")
    pop(c, l1, W / 2, 1310, t, 1.3, 0.3)
    pop(c, l2, W / 2, 1420, t, 1.9, 0.35)
    return c


def scene_poule(key, t, dur, line1, line1_emo, line2, line2_bg, rank_txt, zoom=(1.02, 1.14)):
    p = POULES[key]
    c = background(key, t, dur, zoom[0], zoom[1], 0.45)
    c = shade(c, 0.0, 0.8)
    pop(c, label(rank_txt, 44, TERRE, MENTHE, weight="ExtraBold"), W / 2, 960, t, 0.1, 0.3)
    pop(c, label(p["nom"], 96, WHITE, FORET), W / 2, 1090, t, 0.2, 0.35)
    n = int(round(p["oeufs"] * ease_out(prog(t, 0.4, 1.2))))
    cnt = label(f"{n}", 200, MIEL, None, pad=(6, 0), stroke=7, emo="🥚", emo_size=170)
    pop(c, cnt, W / 2, 1300, t, 0.35, 0.35)
    pop(c, label(line1, 52, WHITE, None, pad=(10, 0), weight="ExtraBold", stroke=4, emo=line1_emo),
        W / 2, 1470, t, 1.2, 0.3)
    if line2:
        pop(c, label(line2, 40, WHITE, line2_bg, weight="Bold", pad=(28, 12)), W / 2, 1565, t, 1.8, 0.3)
    return c


def scene_chart(t):
    """Histogramme mensuel : novembre recule par rapport à octobre."""
    c = Image.new("RGBA", (W, H), CREME + (255,))
    d = ImageDraw.Draw(c)
    pop(c, label("UN AN DE PONTE", 64, WHITE, FORET), W / 2, 220, t, 0.0, 0.3)
    pop(c, label("nov. 2025 → nov. 2026", 44, (122, 98, 80), None, pad=(10, 0), weight="ExtraBold"),
        W / 2, 330, t, 0.3, 0.3)
    x0, x1, yb, ytop = 70, W - 70, 1350, 520
    n = len(MOIS)
    slot = (x1 - x0) / n
    bw = slot * 0.68
    mx = 50
    fv = font(34, "ExtraBold")
    fm = font(24, "Bold")
    for i, (m, v) in enumerate(MOIS):
        grow = ease_out(prog(t, 0.05 + i * 0.06, 0.45))
        h = (yb - ytop) * v / mx * grow
        xc = x0 + slot * (i + 0.5)
        last = i == n - 1
        prev_oct = i == n - 2
        col = TERRA if last else (MIEL if prev_oct else (FORET if v != 49 else (74, 140, 111)))
        if h > 1:
            d.rounded_rectangle((xc - bw / 2, yb - h, xc + bw / 2, yb), radius=10, fill=col)
        if grow > 0.95:
            s = str(v)
            d.text((xc - text_w(d, s, fv) / 2, yb - h - 46), s, font=fv, fill=TERRE)
        for j, part in enumerate(m.split("\n")):
            d.text((xc - text_w(d, part, fm) / 2, yb + 16 + j * 28), part, font=fm,
                   fill=TERRA if last else (122, 98, 80))
    d.line((x0, yb, x1, yb), fill=(122, 98, 80), width=3)
    # voix : « 10 œufs de moins qu'en octobre… jours raccourcissent… mue » puis « 387 œufs en un an »
    pop(c, label("Octobre 42 → Novembre 32", 50, TERRE, MIEL, weight="ExtraBold"), W / 2, 1520, t, 0.3, 0.3,
        exit_at=3.7)
    pop(c, label("-24 % : jours courts + mue", 46, WHITE, TERRA, weight="ExtraBold", emo="🍂"),
        W / 2, 1640, t, 1.8, 0.3, exit_at=3.7)
    pop(c, label("387 ŒUFS EN 1 AN", 72, WHITE, FORET, emo="🥚"), W / 2, 1570, t, 3.95, 0.35)
    return c


def scene_cta(t):
    """Fin : question pour booster les commentaires."""
    if "fin" in clips:
        c = shade(clips["fin"].next(), 0.15, 0.85)
    else:
        c = Image.new("RGBA", (W, H), FORET + (255,))
    pop(c, label("ET TOI ?", 120, MIEL, None, pad=(10, 0), stroke=6), W / 2, 1000, t, 0.3, 0.35)
    pop(c, label("Combien d'œufs en novembre", 52, WHITE, None, pad=(10, 0), weight="ExtraBold", stroke=4),
        W / 2, 1150, t, 0.6, 0.3)
    pop(c, label("chez tes poules ?", 52, WHITE, None, pad=(10, 0), weight="ExtraBold", stroke=4, emo="👇"),
        W / 2, 1225, t, 0.7, 0.3)
    pop(c, label("Abonne-toi pour le bilan de décembre", 40, TERRE, CREME, weight="Bold", pad=(30, 16)),
        W / 2, 1400, t, 1.6, 0.3)
    return c


def frame(t):
    if t < S2:
        c = scene_hook(t - S1)
    elif t < S3:
        c = scene_poule("tenders", t - S2, S3 - S2, "la machine à œufs", "🏆",
                        "23 en sept. → 27 en oct. → 30 en nov.", FORET, "N°1 DU POULAILLER")
    elif t < S4:
        c = scene_poule("bouton", t - S3, S4 - S3, "elle est en pleine mue", "🪶",
                        "15 œufs/mois avant… pause plumes !", TERRA, "N°2")
    elif t < S5:
        c = scene_poule("nuggets", t - S4, S5 - S4, "jamais pondu depuis 1 an", "👵",
                        "retraitée… mais la plus aimée", TERRA, "LA RETRAITÉE")
    elif t < S6:
        c = scene_chart(t - S5)
    else:
        c = scene_cta(t - S6)
    # petit fondu blanc entre scènes
    for b in (S2, S3, S4, S5, S6):
        dt = abs(t - b)
        if dt < 0.08:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - dt / 0.08))))
            c = Image.alpha_composite(c, fl)
    progress_bar(c, t, END)
    if t >= S6:
        brand(c)
    return c.convert("RGB")


def audio_args():
    """Voix off : blanc de tête coupé, passe-haut, volume normalisé, fondu de fin."""
    if len(sys.argv) > 4:
        n = len(VO_KEEP)
        parts = [f"[1:a]asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
        for i, (a, b) in enumerate(VO_KEEP):
            parts.append(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.2f}:d=0.03[k{i}]")
        parts.append("".join(f"[k{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=80,"
                     f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100,apad,"
                     f"afade=t=out:st={END - 0.4}:d=0.4[a]")
        return ["-i", sys.argv[4], "-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]"]
    return ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]


def main():
    nframes = int(END * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           *audio_args(),
           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    checks = {int(s * FPS) for s in (0.5, 3.0, 6.0, 10.0, 14.0, 17.5, 21.0, 26.0)}
    for i in range(nframes):
        f = frame(i / FPS)
        proc.stdin.write(f.tobytes())
        if i in checks and len(sys.argv) > 3:  # vignettes de contrôle
            f.save(f"{sys.argv[3]}/check_{i / FPS:04.1f}.jpg", quality=85)
    proc.stdin.close()
    proc.wait()
    for c in clips.values():
        c.p.kill()


if __name__ == "__main__":
    main()
