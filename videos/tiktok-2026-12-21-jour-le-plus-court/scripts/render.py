"""Montage TikTok 9:16 — « Le jour le plus court » (Mes Poules au Jardin).
Usage : python3 -I render.py SOURCE.mp4 FONTS_DIR OUT_VIDEO_NOAUDIO.mp4 [--preview T1,T2,...] [--safe]
"""
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FONTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = None
SAFE = "--safe" in sys.argv
if "--preview" in sys.argv:
    PREVIEW = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]

W, H, FPS = 1080, 1920, 30
TOTAL = 22.5
AUDIO_OFFSET = 0.9  # la voix démarre à 1,02 s dans la source : on la cale à 0,12 s
YELLOW = (255, 214, 10)
WHITE = (255, 255, 255)
KEYWORDS = ["lumière", "ponte", "œufs"]

# Zones de sécurité TikTok (1080x1920) : haut 160, bas 380 (légende + musique),
# droite 130 (boutons), gauche 60. Tous les textes restent dans x 130-930, y 860-1420.
SUB_Y = 1250  # centre vertical des sous-titres
TEXT_CX = 530  # légèrement à gauche du centre pour s'éloigner des boutons de droite
TEXT_MAXW = 790

# ---------------------------------------------------------------- plans
# (début sortie, fin sortie, début source, zoom départ, zoom fin, ancre x, ancre y, transition d'entrée)
SHOTS = [
    (0.00, 2.40, 0.00, 1.18, 1.04, 0.50, 0.55, "cut"),   # A poules en mouvement (accroche)
    (2.40, 5.00, 3.90, 1.10, 1.00, 0.50, 0.45, "cut"),   # B le poulailler, jour gris
    (5.00, 7.50, 16.50, 1.00, 1.10, 0.45, 0.50, "fade"),  # C poule qui marche
    (7.50, 10.00, 6.60, 1.10, 1.00, 0.50, 0.45, "cut"),  # D ouverture du pondoir
    (10.00, 12.50, 9.00, 1.00, 1.12, 0.50, 0.40, "fade"),  # E nid de paille (ponte)
    (12.50, 15.20, 12.80, 1.08, 1.00, 0.50, 0.45, "cut"),  # F nid vide, on referme (œufs)
    (15.20, 17.40, 19.70, 1.00, 1.08, 0.55, 0.45, "fade"),  # G la poule arrive
    (17.40, 22.50, 21.90, 1.00, 1.12, 0.40, 0.22, "cut"),  # H gros plan Nuggets (fin)
]
XFADE = 0.24  # durée des fondus

# ---------------------------------------------------------------- voix off
# segments entre pauses (temps source), « | » = changement de bloc de sous-titre
PIECES = [
    (1.02, 1.88, "Bonne nouvelle | si tes"),
    (1.97, 2.73, "poules | ne pondent plus !"),
    (2.87, 4.89, "| Aujourd'hui, c'est | le 21 décembre, | le jour le plus"),
    (5.04, 5.63, "court de l'année."),
    (5.95, 8.15, "| Mais à partir | de maintenant, | les jours | vont rallonger !"),
    (8.47, 9.33, "| La lumière naturelle"),
    (9.44, 10.82, "| stimule les hormones | responsables de la"),
    (10.93, 11.70, "| ponte chez la poule."),
    (11.98, 14.20, "| Il faudra encore | patienter quelques | semaines, voire | quelques"),
    (14.20, 16.31, "mois, | avant de retrouver | davantage d'œufs."),
    (18.63, 20.19, "| Abonne-toi | pour suivre | mes trois poulettes !"),
]
Q1_T = 16.69 - AUDIO_OFFSET  # « Et chez toi, »
Q2_T = 17.35 - AUDIO_OFFSET  # « tes poules pondent encore ? »
CTA_T = 20.19 - AUDIO_OFFSET + 0.05


def syllables(w):
    w = w.lower()
    if re.search(r"\d", w):
        return 3
    return max(1, len(re.findall(r"[aeiouyéèêëàâîïôûùœ]+", w)))


def build_chunks():
    words = []  # (texte, début, fin, nouveau_bloc)
    for s, e, txt in PIECES:
        toks = txt.split()
        items, brk = [], False
        for t in toks:
            if t == "|":
                brk = True
                continue
            items.append((t, brk))
            brk = False
        wts = [0.6 * syllables(t) + 0.4 * len(t) / 3 + (0.5 if t[-1] in ",.!?" else 0) for t, _ in items]
        tot = sum(wts)
        cur = s
        for (t, b), wt in zip(items, wts):
            d = (e - s) * wt / tot
            words.append((t, cur, cur + d, b))
            cur += d
    chunks = []
    for t, s, e, b in words:
        if b or not chunks:
            chunks.append([[t], s, e])
        else:
            chunks[-1][0].append(t)
            chunks[-1][2] = e
    out = []
    for i, (ws, s, e) in enumerate(chunks):
        nxt = chunks[i + 1][1] if i + 1 < len(chunks) else None
        end = nxt if (nxt is not None and nxt - e < 0.7) else e + 0.3
        out.append((" ".join(ws), s - AUDIO_OFFSET - 0.04, end - AUDIO_OFFSET - 0.04))
    return out


CHUNKS = build_chunks()
# le dernier bloc « mes trois poulettes ! » s'efface quand le CTA arrive
CHUNKS[-1] = (CHUNKS[-1][0], CHUNKS[-1][1], CTA_T)

# ---------------------------------------------------------------- texte
F_SUB = ImageFont.truetype(f"{FONTS}/Poppins-ExtraBold.ttf", 90)
F_Q = ImageFont.truetype(f"{FONTS}/Poppins-ExtraBold.ttf", 80)
F_CTA = ImageFont.truetype(f"{FONTS}/Poppins-ExtraBold.ttf", 78)
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)


def color_runs(word):
    """Découpe un mot en morceaux (texte, couleur) : mots-clés en jaune."""
    low = word.lower()
    for k in KEYWORDS:
        i = low.find(k)
        if i >= 0:
            runs = []
            if i:
                runs.append((word[:i], WHITE))
            runs.append((word[i:i + len(k)], YELLOW))
            if i + len(k) < len(word):
                runs.append((word[i + len(k):], WHITE))
            return runs
    return [(word, WHITE)]


def layout_lines(text, font, maxw):
    words = text.split()
    if font.getlength(text) <= maxw:
        return [words]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        m = max(font.getlength(a), font.getlength(b))
        if m <= maxw and (best is None or m < best[0]):
            best = (m, [words[:i], words[i:]])
    if best:
        return best[1]
    lines, cur = [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and font.getlength(trial) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    return lines


def render_subtitle(text):
    """Texte blanc, contour noir épais + ombre douce, mots-clés en jaune."""
    font, stroke = F_SUB, 9
    lines = layout_lines(text, font, TEXT_MAXW)
    asc, desc = font.getmetrics()
    lh = asc + desc - 8
    space = font.getlength(" ")
    widths = [sum(font.getlength(w) for w in ln) + space * (len(ln) - 1) for ln in lines]
    pad = 40
    iw, ih = int(max(widths)) + 2 * pad, lh * len(lines) + 2 * pad
    img = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(shadow)
    for li, ln in enumerate(lines):
        x = pad + (iw - 2 * pad - widths[li]) / 2
        y = pad + li * lh
        for w in ln:
            for part, col in color_runs(w):
                ds.text((x + 4, y + 8), part, font=font, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
                d.text((x, y), part, font=font, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
                x += font.getlength(part)
            x += space
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    return Image.alpha_composite(shadow, img)


def rounded_box(size, radius, fill, shadow=True):
    w, h = size
    pad = 30
    img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + w, pad + h + 10), radius, fill=(0, 0, 0, 110))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(12)))
    box = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((pad, pad, pad + w, pad + h), radius, fill=fill)
    return Image.alpha_composite(img, box), pad


def render_question(lines_on):
    """Carte question : fond blanc arrondi, texte sombre."""
    lines = ["Et chez toi,", "ça pond encore ?"]
    font = F_Q
    asc, desc = font.getmetrics()
    lh = asc + desc
    wmax = max(font.getlength(l) for l in lines[:lines_on])
    bw, bh = int(wmax + 90), int(lh * lines_on + 50)
    img, pad = rounded_box((bw, bh), 46, (255, 255, 255, 240))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        if i >= lines_on:
            break
        x = pad + (bw - font.getlength(l)) / 2
        y = pad + 22 + i * lh
        d.text((x, y), l, font=font, fill=(28, 28, 28, 255))
    return img


def render_cta():
    font = F_CTA
    label = "Abonne-toi"
    tw = font.getlength(label)
    emo = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(emo).text((0, 0), "\U0001F414", font=EMOJI, embedded_color=True)
    emo = emo.crop(emo.getbbox()).resize((92, 92), Image.LANCZOS)
    bw, bh = int(tw + 92 + 40 + 110), 140
    img, pad = rounded_box((bw, bh), 70, (254, 44, 85, 255))
    d = ImageDraw.Draw(img)
    asc, desc = font.getmetrics()
    x = pad + 55
    y = pad + (bh - (asc + desc)) / 2 + 4
    d.text((x, y), label, font=font, fill=WHITE)
    img.alpha_composite(emo, (int(x + tw + 30), pad + (bh - 92) // 2))
    return img


SUB_IMGS = [np.array(render_subtitle(t)) for t, _, _ in CHUNKS]
Q_IMGS = {1: np.array(render_question(1)), 2: np.array(render_question(2))}
CTA_IMG = np.array(render_cta())
Q_CY = 950
CTA_CY = 1250


def ease_out_back(x):
    c1, c3 = 1.70158, 2.70158
    x = min(max(x, 0), 1)
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def paste(frame, rgba, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        rgba = cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = src[..., 3:4] / 255.0 * alpha
    dst = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = (dst * (1 - a) + src[..., :3] * a).astype(np.uint8)


def draw_text(frame, t):
    for img, (txt, s, e) in zip(SUB_IMGS, CHUNKS):
        if s <= t < e:
            k = (t - s) / 0.16
            sc = 0.82 + 0.18 * ease_out_back(k)
            paste(frame, img, TEXT_CX, SUB_Y, sc, min(1, (t - s) / 0.06 + 0.2))
    if t >= Q1_T:
        n = 2 if t >= Q2_T else 1
        k = (t - Q1_T) / 0.22
        paste(frame, Q_IMGS[n], TEXT_CX, Q_CY, 0.75 + 0.25 * ease_out_back(k), min(1, (t - Q1_T) / 0.08))
    if t >= CTA_T:
        k = (t - CTA_T) / 0.25
        pulse = 1 + 0.035 * np.sin(2 * np.pi * 1.2 * max(0, t - CTA_T - 0.4))
        paste(frame, CTA_IMG, TEXT_CX, CTA_CY, (0.6 + 0.4 * ease_out_back(k)) * pulse, min(1, (t - CTA_T) / 0.08))


def draw_safe(frame):
    ov = frame.copy()
    cv2.rectangle(ov, (0, 0), (W, 160), (255, 0, 0), -1)
    cv2.rectangle(ov, (0, H - 380), (W, H), (255, 0, 0), -1)
    cv2.rectangle(ov, (W - 130, 0), (W, H), (255, 0, 0), -1)
    cv2.rectangle(ov, (0, 0), (60, H), (255, 0, 0), -1)
    cv2.addWeighted(ov, 0.35, frame, 0.65, 0, frame)


# ---------------------------------------------------------------- vidéo
def smooth(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


class Shot:
    def __init__(self, i):
        s, e, src, z0, z1, ax, ay, tr = SHOTS[i]
        self.pre = XFADE / 2 if tr == "fade" else 0.0
        nxt = SHOTS[i + 1][7] if i + 1 < len(SHOTS) else "cut"
        self.post = XFADE / 2 if nxt == "fade" else 0.0
        self.ws, self.we = s - self.pre, e + self.post
        self.s, self.e = s, e
        self.src0 = src - self.pre
        self.z0, self.z1, self.ax, self.ay = z0, z1, ax * W, ay * H
        self.fade_in = tr == "fade"
        self.fade_out = nxt == "fade"
        self.proc = None
        self.last = None

    def frame_at(self, t):
        if self.proc is None:
            dur = self.we - self.ws + 0.2
            self.proc = subprocess.Popen(
                ["ffmpeg", "-v", "quiet", "-ss", f"{max(0, self.src0):.3f}", "-i", SRC, "-t", f"{dur:.3f}",
                 "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                stdout=subprocess.PIPE)
        buf = self.proc.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        img = self.last
        u = smooth((t - self.ws) / (self.we - self.ws))
        z = self.z0 + (self.z1 - self.z0) * u
        if self.ws == 0.0:  # accroche : zoom rapide au début du premier plan
            z = self.z1 + (self.z0 - self.z1) * (1 - smooth(t / 1.2)) ** 2 + 0.0
        M = np.float32([[z, 0, self.ax * (1 - z)], [0, z, self.ay * (1 - z)]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.wait()
            self.proc = None


def weight(sh, t):
    w = 1.0
    if sh.fade_in and t < sh.s + XFADE / 2:
        w = min(w, (t - sh.ws) / XFADE)
    if sh.fade_out and t > sh.e - XFADE / 2:
        w = min(w, (sh.we - t) / XFADE)
    return max(0.0, min(1.0, w))


def compose(n, shots):
    t = n / FPS
    active = [sh for sh in shots if sh.ws <= t + 1e-6 and t < sh.we - 1e-6]
    frames = [(sh, sh.frame_at(t)) for sh in active]
    if len(frames) == 1:
        out = frames[0][1].copy()
    else:
        ws = [weight(sh, t) for sh, _ in frames]
        tot = sum(ws) or 1
        out = sum(f.astype(np.float32) * (w / tot) for (_, f), w in zip(frames, ws)).astype(np.uint8)
    for sh in shots:
        if sh.proc and t >= sh.we:
            sh.close()
    draw_text(out, t)
    if SAFE:
        draw_safe(out)
    return out


shots = [Shot(i) for i in range(len(SHOTS))]
NF = int(round(TOTAL * FPS))
if PREVIEW:
    targets = {int(round(p * FPS)) for p in PREVIEW}
    for n in range(NF):
        f = compose(n, shots)
        if n in targets:
            Image.fromarray(f).save(f"{OUT}_{n / FPS:05.2f}.png")
        if n >= max(targets):
            break
    sys.exit(0)

enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
     "-vf", "eq=contrast=1.05:saturation=1.15:brightness=0.015,unsharp=5:5:0.4", "-c:v", "libx264", "-preset", "slow",
     "-crf", "19", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(NF):
    enc.stdin.write(compose(n, shots).tobytes())
enc.stdin.close()
enc.wait()
for t, s, e in CHUNKS:
    print(f"{s:6.2f} {e:6.2f}  {t}")
