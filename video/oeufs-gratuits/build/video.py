"""Renders the 1080x1920 video frames (shots, zooms, titles, subtitles, particles) and muxes the audio.

usage: python video.py [--preview t1,t2,...] [--out name] [--audio mix|mix_nomusic]
"""
import os, sys, math, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from timeline import SHOTS, SUBS, T, CUES, DURATION, SRC, FPS, W, H, M, PAUSE1, ROOT

OUT = os.path.join(ROOT, "out")
F_TITLE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_SUB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WHITE = (255, 255, 255, 255)
YELLOW = (255, 212, 0, 255)
BLACK = (0, 0, 0, 255)
SAFE_W = 800                      # 12 % side margins -> 821 px usable, keep a little room
SUB_Y = 1345                      # subtitle centre (bottom safe limit = 1536)

_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or ch in "❤"


_emoji_cache = {}


def emoji_img(ch, height):
    k = (ch, height)
    if k not in _emoji_cache:
        ef = ImageFont.truetype(F_EMOJI, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch + ("\ufe0f" if ch == "❤" else ""), font=ef, embedded_color=True)
        im = im.crop(im.getbbox())
        s = height / im.height
        _emoji_cache[k] = im.resize((max(1, int(im.width * s)), height), Image.LANCZOS)
    return _emoji_cache[k]


def runs_from_markup(text, base=WHITE, hi=YELLOW):
    """'a *b c* d' -> [(word, color), ...] keeping spaces inside words list."""
    out, on = [], False
    for part in text.split("*"):
        if part:
            out.append((part, hi if on else base))
        on = not on
    return out


def line_width(runs, size, path, sw):
    f = font(path, size)
    w = 0
    for txt, col in runs:
        for seg, emo in split_emoji(txt):
            w += emoji_img(seg, int(size * 0.95)).width + 6 if emo else f.getlength(seg)
    return w + 2 * sw


def split_emoji(txt):
    segs, cur = [], ""
    for ch in txt:
        if ch == "\ufe0f":
            continue
        if is_emoji(ch):
            if cur:
                segs.append((cur, False)); cur = ""
            segs.append((ch, True))
        else:
            cur += ch
    if cur:
        segs.append((cur, False))
    return segs


def render_line(runs, size, path, sw):
    f = font(path, size)
    asc, desc = f.getmetrics()
    w = int(math.ceil(line_width(runs, size, path, sw))) + 4
    h = asc + desc + 2 * sw
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = sw
    for txt, col in runs:
        for seg, emo in split_emoji(txt):
            if emo:
                e = emoji_img(seg, int(size * 0.95))
                im.alpha_composite(e, (int(x) + 3, max(0, sw + asc - e.height + int(size * 0.08))))
                x += e.width + 6
            else:
                d.text((x, sw + asc), seg, font=f, fill=col, anchor="ls", stroke_width=sw, stroke_fill=BLACK)
                x += f.getlength(seg)
    return im


def stack(lines, gap, align="center"):
    w = max(l.width for l in lines)
    h = sum(l.height for l in lines) + gap * (len(lines) - 1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for l in lines:
        im.alpha_composite(l, ((w - l.width) // 2, y))
        y += l.height + gap
    return im


def shadow(im, off=(0, 10), blur=14, alpha=0.55, pad=40):
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255))
    sh.putalpha(a)
    big.alpha_composite(sh, (pad + off[0], pad + off[1]))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    big.alpha_composite(im, (pad, pad))
    return big


def title(lines_spec, max_size=150, sw=12, gap=-6, maxw=SAFE_W, rotate=0):
    """lines_spec: list of (markup_text, size_factor). Each line auto-fits SAFE_W."""
    rendered = []
    for txt, fac in lines_spec:
        runs = runs_from_markup(txt)
        size = int(max_size * fac)
        while line_width(runs, size, F_TITLE, sw) > maxw and size > 30:
            size -= 2
        rendered.append(render_line(runs, size, F_TITLE, sw))
    im = shadow(stack(rendered, gap))
    if rotate:
        im = im.rotate(rotate, resample=Image.BICUBIC, expand=True)
    return im


def sticker(text, size=50, rotate=3):
    f = font(F_SUB, size)
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if line_width([(trial, BLACK)], size, F_SUB, 0) > 700 and cur:
            lines.append(cur); cur = wd
        else:
            cur = trial
    lines.append(cur)
    rl = [render_line([(l, BLACK)], size, F_SUB, 0) for l in lines]
    body = stack(rl, -4)
    pad = 28
    box = Image.new("RGBA", (body.width + 2 * pad, body.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, box.height - 1), radius=26, fill=YELLOW,
                                          outline=BLACK, width=5)
    box.alpha_composite(body, (pad, pad))
    return shadow(box, off=(0, 8), blur=10, alpha=0.45).rotate(rotate, resample=Image.BICUBIC, expand=True)


def subtitle_img(text, size=64, sw=8):
    runs = runs_from_markup(text)
    # tokens (word, color) for wrapping
    toks = []  # each token = list of (text, color) pieces, no inner spaces
    prev_end_space = True
    for txt, col in runs:
        for i, wd in enumerate(txt.split(" ")):
            if not wd:
                continue
            if i == 0 and toks and not prev_end_space:
                toks[-1].append((wd, col))   # glued to previous word (e.g. punctuation)
            else:
                toks.append([(wd, col)])
        prev_end_space = txt.endswith(" ")
    while True:
        lines, cur = [], []
        for tk in toks:
            trial = cur + [tk]
            if cur and line_width(join(trial), size, F_SUB, sw) > SAFE_W:
                lines.append(cur); cur = [tk]
            else:
                cur = trial
        lines.append(cur)
        if len(lines) <= 2 or size < 40:
            break
        size -= 4
    rl = [render_line(join(l), size, F_SUB, sw) for l in lines]
    if size < 64:
        print("subtitle shrunk", size, text)
    return shadow(stack(rl, -8), off=(0, 6), blur=8, alpha=0.5, pad=24)


def join(tokens):
    runs = []
    for i, tok in enumerate(tokens):
        for j, (wd, col) in enumerate(tok):
            s = (" " + wd) if (i > 0 and j == 0) else wd
            if runs and runs[-1][1] == col:
                runs[-1] = (runs[-1][0] + s, col)
            else:
                runs.append((s, col))
    return runs


# ------------------------------------------------------------------ easing
def ease_out_back(x, k=1.9):
    x = min(max(x, 0), 1)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def ease_out_cubic(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def smoothstep(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ overlay elements
class Elem:
    def __init__(self, img, t0, t1, cx, cy, pop=True, pulse=False, slide=0):
        self.img, self.t0, self.t1, self.cx, self.cy = img, t0, t1, cx, cy
        self.pop, self.pulse, self.slide = pop, pulse, slide
        self._cache = {}

    def draw(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = ease_out_back(dt / 0.22) if self.pop else 1.0
        s = 0.55 + 0.45 * s if self.pop else 1.0
        if self.pulse and dt > 0.3:
            s *= 1 + 0.035 * math.sin(2 * math.pi * 1.6 * (dt - 0.3))
        a = min(1.0, dt / 0.07, (self.t1 - t) / 0.07)
        im = self.img
        key = (round(s, 3), round(a, 2))
        if key in self._cache:
            im = self._cache[key]
        else:
            if abs(s - 1) > 1e-3:
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            if a < 0.999:
                im = im.copy()
                im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            if len(self._cache) < 64:
                self._cache[key] = im
        frame.alpha_composite(im, (int(self.cx - im.width / 2), int(self.cy - im.height / 2)))


def coin_sprite(d=118):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d - 1, d - 1), fill=(181, 128, 8, 255))
    dr.ellipse((6, 6, d - 7, d - 7), fill=(247, 196, 45, 255))
    dr.ellipse((16, 16, d - 17, d - 17), outline=(205, 150, 20, 255), width=4)
    dr.text((d / 2, d / 2 + 2), "€", font=font(F_TITLE, int(d * 0.5)), fill=(170, 112, 0, 255), anchor="mm")
    dr.ellipse((22, 14, 46, 30), fill=(255, 240, 170, 160))
    return im


class Coins:
    def __init__(self, t0, t1, origin, n=12, seed=3):
        r = np.random.default_rng(seed)
        self.t0, self.t1, self.ox, self.oy = t0, t1, *origin
        self.sprite = coin_sprite()
        self.c = [dict(b=r.uniform(0, 0.22), vx=r.uniform(-780, 780), vy=r.uniform(-1900, -1300),
                       w=r.uniform(7, 14), ph=r.uniform(0, 6), s=r.uniform(0.6, 1.05)) for _ in range(n)]

    def draw(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        for c in self.c:
            dt = t - self.t0 - c["b"]
            if dt < 0:
                continue
            x = self.ox + c["vx"] * dt
            y = self.oy + c["vy"] * dt + 0.5 * 3300 * dt * dt
            if y > H + 100:
                continue
            sx = max(0.12, abs(math.cos(c["w"] * dt + c["ph"])))
            d = int(self.sprite.width * c["s"])
            im = self.sprite.resize((max(2, int(d * sx)), d), Image.BILINEAR)
            frame.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


class Floaters:
    """Small symbols rising discreetly (€ or ❤️)."""

    def __init__(self, t0, t1, kind, n, seed, alpha=0.7, xs=None):
        r = np.random.default_rng(seed)
        self.t0, self.t1 = t0, t1
        if kind == "euro":
            imgs = []
            for s in (64, 80, 96):
                l = render_line([("€", YELLOW)], s, F_TITLE, 5)
                imgs.append(l)
        else:
            imgs = [emoji_img("❤", s) for s in (52, 64, 76)]
        self.items = []
        for k in range(n):
            im = imgs[k % len(imgs)].copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
            x = xs[k % len(xs)] if xs else r.uniform(90, W - 90)
            self.items.append(dict(im=im, x=x + r.uniform(-30, 30), b=(t1 - t0) * k / n * 0.7,
                                   v=r.uniform(260, 420), ph=r.uniform(0, 6), y0=r.uniform(1450, 1650)))

    def draw(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        for it in self.items:
            dt = t - self.t0 - it["b"]
            if dt < 0:
                continue
            y = it["y0"] - it["v"] * dt
            if y < 250:
                continue
            x = it["x"] + 28 * math.sin(2.2 * dt + it["ph"])
            im = it["im"]
            a = min(1, dt / 0.25)
            if a < 1:
                im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
            frame.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def build_overlays():
    els = []
    # 1. accroche
    els.append(Elem(title([("DES ŒUFS", 0.92), ("*GRATUITS*", 1.25), ("TOUTE L'ANNÉE ?", 0.92)], 150), *T["hook"], 540, 640))
    els.append(Elem(title([("VRAIMENT ?", 1.0)], 170, sw=14, rotate=-5), *T["vraiment"], 540, 700))
    # 2. alimentation
    els.append(Coins(CUES["kaching_graines"], T["graines"][1], (540, 1150)))
    els.append(Elem(title([("LES GRAINES,", 1.0), ("ÇA SE *PAIE* !", 1.0)], 130), *T["graines"], 540, 600))
    # 3. investissement
    for key, txt, y in (("poulailler", "POULAILLER", 500), ("enclos", "ENCLOS", 655), ("equip", "ÉQUIPEMENTS", 810)):
        els.append(Elem(title([(txt, 1.0)], 120, sw=11), *T[key], 540, y))
    # 4. dépenses régulières
    els.append(Elem(title([("ET CE N'EST", 1.0), ("*PAS FINI…*", 1.15)], 130), *T["pasfini"], 540, 620))
    els.append(Floaters(T["pasfini"][0] + 0.1, T["pasfini"][1], "euro", 7, 11, alpha=0.6,
                        xs=[110, 960, 190, 890, 140, 940, 520]))
    # 5. ponte
    els.append(Elem(title([("1 POULE *≠*", 1.0), ("1 ŒUF PAR JOUR", 1.0)], 130), *T["ponte"], 540, 600))
    # 6. Nuggets
    els.append(Elem(title([("ELLE, ELLE PROFITE", 1.0), ("DE LA *RETRAITE* 😂", 1.0)], 110, sw=11), *T["retraite"], 540, 1075))
    els.append(Elem(sticker("P.S. : 3 œufs le 22 décembre… c'était toi, Nuggets ? 👀"), *T["nuance"], 540, 1360))
    # 7. conclusion
    els.append(Elem(title([("PAS FORCÉMENT", 1.0), ("RENTABLE…", 1.0)], 120, sw=11), *T["rentable"], 540, 520))
    els.append(Elem(title([("MAIS TELLEMENT", 1.0), ("DE *BONHEUR* ❤️", 1.0)], 120, sw=11), *T["bonheur"], 540, 790))
    els.append(Floaters(T["bonheur"][0] + 0.2, T["bonheur"][1], "heart", 6, 5, alpha=0.75,
                        xs=[120, 950, 170, 900, 130, 940]))
    # 8. commentaires + abonnement
    els.append(Elem(title([("ET TOI, TES POULES", 1.0), ("SONT-ELLES", 1.0), ("*RENTABLES* ?", 1.1)], 115, sw=11), *T["toi"], 540, 600))
    els.append(Elem(title([("ABONNE-TOI 🐔", 1.0)], 140, sw=13), *T["abonne"], 540, 925, pulse=True))
    # subtitles
    for i, (src, a, b, txt) in enumerate(SUBS):
        t0, t1 = M(src, a), M(src, b)
        if i + 1 < len(SUBS):
            t1 = min(t1, M(SUBS[i + 1][0], SUBS[i + 1][1]))
        els.append(SubElem(subtitle_img(txt), t0, t1))
    return els


class SubElem(Elem):
    def __init__(self, img, t0, t1):
        super().__init__(img, t0, t1, 540, SUB_Y, pop=False)

    def draw(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        dt = t - self.t0
        s = 0.86 + 0.14 * ease_out_cubic(dt / 0.1)
        im = self.img
        if s < 0.999:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
        frame.alpha_composite(im, (int(self.cx - im.width / 2), int(self.cy - im.height / 2)))


# ------------------------------------------------------------------ shots
def decode(src, t0, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.3f}", "-i", SRC[src], "-t", f"{dur + 0.15:.3f}",
           "-vf", f"fps={FPS},scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return fr


def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.42) / (H / 2)) ** 2)
    a = (np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 190).astype(np.uint8)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.putalpha(Image.fromarray(a))
    return im


POP_TIMES = [T[k][0] for k in ("hook", "vraiment", "graines", "poulailler", "enclos", "equip", "pasfini", "ponte",
                                "abonne")]


class ShotRenderer:
    def __init__(self):
        self.cur = None
        self.vig = vignette()

    def load(self, i):
        t0, src, sin, o = SHOTS[i]
        t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DURATION
        sp = o.get("speed", 1.0)
        need = (t1 - t0) * sp
        if "freeze_after" in o:
            need = min(need, o["freeze_after"] - sin)
        self.cur = (i, decode(src, sin, need), t0, t1, sin, o)

    def frame(self, t):
        i = max(k for k in range(len(SHOTS)) if SHOTS[k][0] <= t + 1e-6)
        if self.cur is None or self.cur[0] != i:
            self.load(i)
        _, frames, t0, t1, sin, o = self.cur
        sp = o.get("speed", 1.0)
        dt = t - t0
        ts_rel = dt * sp
        if "freeze_after" in o:
            ts_rel = min(ts_rel, o["freeze_after"] - sin)
        fpos = min(ts_rel * FPS, len(frames) - 1)
        if sp < 0.999:
            k = int(fpos); fr = fpos - k
            k2 = min(k + 1, len(frames) - 1)
            if fr > 0.02 and k2 != k:
                img = (frames[k].astype(np.float32) * (1 - fr) + frames[k2].astype(np.float32) * fr).astype(np.uint8)
            else:
                img = frames[k]
        else:
            img = frames[int(round(fpos)) if fpos < len(frames) - 0.5 else len(frames) - 1]
        # zoom
        u = dt / max(1e-3, t1 - t0)
        z0, z1 = o.get("z0", 1.0), o.get("z1", 1.0)
        if o.get("hook"):
            z = 1.0 + 0.30 * ease_out_cubic(dt / 0.35) + (z1 - 1.3) * u
        elif o.get("ease"):
            z = z0 + (z1 - z0) * smoothstep(u)
        else:
            z = z0 + (z1 - z0) * u
        for tp in POP_TIMES:
            if 0 <= t - tp < 0.4:
                z *= 1 + 0.045 * math.exp(-(t - tp) / 0.1)
        c = o.get("c", (0.5, 0.5))
        if isinstance(c, list):
            st = sin + ts_rel
            if st <= c[0][0]:
                c = c[0][1]
            elif st >= c[-1][0]:
                c = c[-1][1]
            else:
                for (ta, ca), (tb, cb) in zip(c, c[1:]):
                    if ta <= st <= tb:
                        f = (st - ta) / (tb - ta)
                        c = (ca[0] + (cb[0] - ca[0]) * f, ca[1] + (cb[1] - ca[1]) * f)
                        break
        cw, ch = W / z, H / z
        cx = min(max(c[0] * W, cw / 2), W - cw / 2)
        cy = min(max(c[1] * H, ch / 2), H - ch / 2)
        if o.get("shake"):
            amp = 16 * math.exp(-dt / 0.18) / z
            cx += amp * math.sin(dt * 95); cy += amp * math.cos(dt * 71)
            cx = min(max(cx, cw / 2), W - cw / 2); cy = min(max(cy, ch / 2), H - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        im = Image.fromarray(img).resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
        if o.get("vignette"):
            im.alpha_composite(self.vig)
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", default="")
    ap.add_argument("--out", default="oeufs-gratuits_1080x1920.mp4")
    ap.add_argument("--audio", default="mix_norm")
    a = ap.parse_args()
    els = build_overlays()
    sr = ShotRenderer()
    if a.preview:
        os.makedirs(os.path.join(OUT, "preview"), exist_ok=True)
        for ts in [float(x) for x in a.preview.split(",")]:
            fr = sr.frame(ts)
            for e in els:
                e.draw(fr, ts)
            fr.convert("RGB").save(os.path.join(OUT, "preview", f"f_{ts:05.2f}.jpg"), quality=88)
        return
    nfr = int(round(DURATION * FPS))
    out = os.path.join(OUT, a.out)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(OUT, a.audio + ".wav"),
           "-vf", "eq=saturation=1.1:contrast=1.03,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-level", "4.2",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(nfr):
        t = n / FPS
        fr = sr.frame(t)
        for e in els:
            e.draw(fr, t)
        p.stdin.write(fr.convert("RGB").tobytes())
        if n % 150 == 0:
            print(f"frame {n}/{nfr}", flush=True)
    p.stdin.close()
    p.wait()
    print("done", out)


if __name__ == "__main__":
    main()
