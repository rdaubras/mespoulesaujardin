"""Montage TikTok vertical 1080x1920 : fouine + piège (caméra IR, nuit du 24/12/2026).

Usage : python3 render.py SOURCE.mp4 OVERLAYS_DIR OUT.mp4 WORKDIR
"""
import math
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OVD, OUT, WORK = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
SW, SH, SFPS = 1920, 1080, 25
BASE_W = SH * W / H  # 607.5 : largeur source visible à zoom 1

# ---------------------------------------------------------------- source vidéo (gris)
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
    check=True, capture_output=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW)
NSRC = len(frames)

# léger contraste en S pour donner du relief à l'image IR
lut = np.clip(255 * (0.5 + 0.5 * np.tanh(2.2 * (np.arange(256) / 255 - 0.5)) / np.tanh(1.1)), 0, 255).astype(np.uint8)


def src_frame(ts):
    """Image source au temps ts (s), avec fondu entre images pour les ralentis."""
    f = min(max(ts * SFPS, 0), NSRC - 1)
    i = int(f)
    a = f - i
    if a < 0.02 or i + 1 >= NSRC:
        return frames[i]
    return (frames[i] * (1 - a) + frames[i + 1] * a).astype(np.uint8)


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- découpage
# chaque segment : (src_debut, src_fin ou None si arrêt sur image, durée de sortie, caméra(u) -> cx, cy, z)
SEGS = [
    # A — approche, accélérée ×1,3
    dict(name="A", s0=0.0, s1=6.70, dur=6.70 / 1.3,
         cam=lambda u: (lerp(840, 720, ease(u)), 540, lerp(1.0, 1.1, u))),
    # B — tête dans la cage, ralenti ×0,3 + zoom serré
    dict(name="B", s0=6.70, s1=7.12, dur=0.42 / 0.3,
         cam=lambda u: (lerp(720, 640, ease(u)), lerp(540, 530, u), lerp(1.1, 1.7, ease(u)))),
    # C — CLAC en vitesse réelle : flash + secousse + dézoom
    dict(name="C", s0=7.12, s1=7.40, dur=0.28,
         cam=lambda u: (560, 560, lerp(1.3, 1.0, 1 - (1 - u) ** 3)), shake=14, flash=True),
    # D — ralenti de l'évasion
    dict(name="D", s0=7.00, s1=7.28, dur=0.28 / 0.3,
         cam=lambda u: (lerp(600, 540, u), 560, 1.0)),
    # E — arrêt sur image, fouine cerclée
    dict(name="E", s0=7.28, s1=None, dur=1.0,
         cam=lambda u: (lerp(540, 440, ease(u)), lerp(560, 690, ease(u)), lerp(1.0, 1.15, ease(u))), ring=True),
    # F — la cage vide, zoom lent sur le piège
    dict(name="F", s0=7.30, s1=10.30, dur=3.0,
         cam=lambda u: (lerp(560, 650, ease(u)), lerp(560, 500, ease(u)), lerp(1.0, 1.3, ease(u)))),
]
t = 0.0
for s in SEGS:
    s["t0"] = t
    t += s["dur"]
TOTAL = t
seg_start = {s["name"]: s["t0"] for s in SEGS}
seg_end = {s["name"]: s["t0"] + s["dur"] for s in SEGS}

# textes : (fichier, début, fin, animation d'entrée)
mid_a = seg_start["A"]
TEXTS = [
    ("a1", 0.0, 1.9, "pop"),
    ("a2", 1.9, 3.6, "pop"),
    ("a3", 3.6, seg_end["A"], "pop"),
    ("b", seg_start["B"], seg_end["B"], "pop"),
    ("c", seg_start["C"], seg_end["C"] + 0.12, "slam"),
    ("d", seg_start["D"], seg_end["D"], "pop"),
    ("e", seg_start["E"], seg_end["E"], "pop"),
    ("f1", seg_start["F"], seg_start["F"] + 1.4, "pop"),
    ("f2", seg_start["F"] + 1.4, TOTAL, "pop"),
    ("wm", 0.0, TOTAL, None),
]
OV = {}
for name, *_ in TEXTS:
    im = Image.open(f"{OVD}/{name}.png").convert("RGBA")
    bbox = im.getbbox()
    OV[name] = (im.crop(bbox), bbox)

# vignette
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1.0 - 0.45 * np.clip(d - 0.55, 0, None) ** 1.5, 0, 1).astype(np.float32)

random.seed(7)


def camera_rect(cx, cy, z):
    w, h = BASE_W / z, SH / z
    x0 = min(max(cx - w / 2, 0), SW - w)
    y0 = min(max(cy - h / 2, 0), SH - h)
    return x0, y0, x0 + w, y0 + h


def anim_scale(kind, age):
    if kind == "pop":
        if age < 0.10:
            return lerp(0.55, 1.08, age / 0.10)
        if age < 0.18:
            return lerp(1.08, 1.0, (age - 0.10) / 0.08)
        return 1.0
    if kind == "slam":
        return 1.0 if age > 0.08 else lerp(1.9, 1.0, age / 0.08)
    return 1.0


def paste_overlay(canvas, name, scale):
    im, (x0, y0, x1, y1) = OV[name]
    if abs(scale - 1) > 1e-3:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.BILINEAR)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
     "-pix_fmt", "yuv420p", f"{WORK}/video_only.mp4"], stdin=subprocess.PIPE)

nout = int(round(TOTAL * FPS))
for k in range(nout):
    tt = k / FPS
    seg = next(s for s in SEGS if s["t0"] <= tt < s["t0"] + s["dur"] + 1e-9) if tt < TOTAL else SEGS[-1]
    u = (tt - seg["t0"]) / seg["dur"]
    ts = seg["s0"] if seg["s1"] is None else lerp(seg["s0"], seg["s1"], u)
    cx, cy, z = seg["cam"](u)
    if seg.get("shake"):
        amp = seg["shake"] * (1 - u)
        cx += random.uniform(-amp, amp)
        cy += random.uniform(-amp, amp)
    rect = camera_rect(cx, cy, z)

    g = Image.fromarray(lut[src_frame(ts)], "L")
    g = g.transform((W, H), Image.Transform.EXTENT, rect, Image.BICUBIC)
    arr = np.asarray(g, np.float32) * VIG
    if seg.get("flash"):
        a = max(0.0, 1 - (tt - seg["t0"]) / 0.14) * 0.9
        arr = arr * (1 - a) + 255 * a
    if seg["name"] == "E":  # léger assombrissement pendant l'arrêt sur image
        arr *= 0.82
    rgb = np.repeat(np.clip(arr, 0, 255).astype(np.uint8)[:, :, None], 3, axis=2)
    canvas = Image.fromarray(rgb, "RGB").convert("RGBA")

    if seg.get("ring"):
        # cercle rouge autour de la fouine (coordonnées source -> sortie)
        fx, fy, rx, ry = 320, 860, 150, 150
        sx = W / (rect[2] - rect[0])
        ox, oy = (fx - rect[0]) * sx, (fy - rect[1]) * sx
        grow = ease(min(1, (tt - seg["t0"]) / 0.25))
        ring = Image.new("RGBA", (W, H))
        dr = ImageDraw.Draw(ring)
        R = (rx * sx * (1.4 - 0.4 * grow), ry * sx * (1.4 - 0.4 * grow))
        dr.ellipse([ox - R[0], oy - R[1], ox + R[0], oy + R[1]], outline=(255, 59, 48, int(255 * grow)), width=12)
        canvas.alpha_composite(ring)

    for name, a0, a1, kind in TEXTS:
        if a0 <= tt < a1:
            paste_overlay(canvas, name, anim_scale(kind, tt - a0))

    enc.stdin.write(canvas.convert("RGB").tobytes())
enc.stdin.close()
enc.wait()

# ---------------------------------------------------------------- audio
SR = 48000


def clip(a0, a1, filt):
    p = f"{WORK}/a_{a0:.2f}_{a1:.2f}.raw"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-af",
                    f"atrim={a0}:{a1},asetpts=PTS-STARTPTS,{filt},aresample={SR}",
                    "-ac", "1", "-f", "f32le", p], check=True)
    return np.fromfile(p, np.float32)


def fit(a, dur):
    n = int(dur * SR)
    return np.pad(a, (0, max(0, n - len(a))))[:n]


AV = 0.15  # le son du claquement arrive ~0,15 s après l'image
tracks = [
    fit(clip(0.0, 6.70, "atempo=1.3"), SEGS[0]["dur"]),
    fit(clip(6.70 + AV, 7.12 + AV, "atempo=0.5,atempo=0.6,volume=0.6"), SEGS[1]["dur"]),
    fit(clip(7.12 + AV, 7.45 + AV, "volume=1.6"), SEGS[2]["dur"]),
    fit(clip(7.00 + AV, 7.28 + AV, "asetrate=16000*0.3,aresample=16000,volume=1.4"), SEGS[3]["dur"]),
    np.zeros(int(SEGS[4]["dur"] * SR), np.float32),
    fit(clip(7.30, 10.30, "volume=0.9"), SEGS[5]["dur"]),
]
audio = np.concatenate(tracks)
audio = np.pad(audio, (0, max(0, int(TOTAL * SR) - len(audio))))[: int(TOTAL * SR)]
rng = np.random.default_rng(3)


def add(sig, at, gain=1.0):
    i = int(at * SR)
    j = min(len(audio), i + len(sig))
    audio[i:j] += gain * sig[: j - i]


def thump(f=55, dur=0.25):
    tt = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * np.exp(-tt * 18)).astype(np.float32)


# battements de cœur pendant le suspense (B)
b0, b1 = seg_start["B"] - 0.6, seg_end["B"]
tb, gap = b0, 0.55
while tb < b1 - 0.1:
    add(thump(52), tb, 0.55)
    add(thump(48), tb + 0.16, 0.4)
    tb += gap
    gap = max(0.32, gap * 0.85)

# BOOM sur le claquement (C)
tt = np.arange(int(1.4 * SR)) / SR
boom = np.sin(2 * np.pi * 42 * tt * (1 - 0.25 * tt)) * np.exp(-tt * 3.2)
noise = rng.standard_normal(len(tt)) * np.exp(-tt * 28)
add((0.9 * boom + 0.35 * noise).astype(np.float32), seg_start["C"])

# whoosh "retour arrière" au début du ralenti (D)
n = int(0.35 * SR)
wn = rng.standard_normal(n).astype(np.float32)
wn = np.convolve(wn, np.ones(24) / 24, mode="same")
env = np.sin(np.linspace(0, np.pi, n)) ** 2
add((wn * env * 1.2).astype(np.float32), seg_start["D"] - 0.15)

# impact sourd sur l'arrêt sur image (E)
add(thump(70, 0.5) * 0.8, seg_start["E"])

audio = np.tanh(audio * 1.2) / np.tanh(1.2)
pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
with wave.open(f"{WORK}/audio.wav", "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/video_only.mp4", "-i", f"{WORK}/audio.wav",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT],
               check=True)
print(f"OK {OUT}  durée {TOTAL:.2f}s  ({nout} images)")
for s in SEGS:
    print(f"  {s['name']}: {s['t0']:.2f} → {s['t0'] + s['dur']:.2f}")
