#!/usr/bin/env python3
"""Montage TikTok « La fouine revient chercher l'os » (caméra nuit du 18/12/2026, 03:31).

Usage : python3 build.py <rush.mp4> <dossier_sortie> <dossier_polices>
Le dossier de polices doit contenir Anton-Regular.ttf (Google Fonts, OFL).

Étapes : rendu image par image (recadrage 9:16 qui suit la fouine, punch-zooms,
ralenti, arrêt sur image + flash + secousse), design sonore synthétisé,
sous-titres ASS animés, puis encodage final 1080x1920 30 i/s.
"""
import math
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np

SRC, OUT, FONTS = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
FPS, W, H, FG_H = 30, 1080, 1920, 1760   # la vidéo occupe 1080x1760, le bas fond au noir (zone UI TikTok)
SRC_FPS, SRC_W, SRC_USABLE_H = 25, 1920, 1000  # on exclut le bandeau OSD de la caméra (y > 1000)
AR = FG_H / W
SR = 48000

# ---------------------------------------------------------------- découpage
# cam : images clés (u ∈ [0,1], cx, cy, w) en pixels source ; cy=None => fenêtre calée en bas
SEGMENTS = [
    dict(name="hook",    s0=0.00, s1=0.95,  speed=1.00, punch=0.10, cam=[(0, 880, None, 600), (1, 820, None, 600)]),
    dict(name="fuite",   s0=0.95, s1=2.30,  speed=1.35, punch=0.08, cam=[(0, 700, None, 635), (1, 560, None, 635)]),
    dict(name="retour",  s0=2.30, s1=3.00,  speed=1.00, punch=0.12, cam=[(0, 560, None, 560), (1, 560, None, 560)]),
    dict(name="os",      s0=3.00, s1=4.30,  speed=1.00, punch=0.10, cam=[(0, 560, None, 440), (1, 580, None, 400)]),
    dict(name="ralenti", s0=4.30, s1=4.88,  speed=0.50, punch=0.00, cam=[(0, 680, None, 360), (1, 470, None, 360)],
         freeze=0.50),
    dict(name="butin",   s0=4.88, s1=6.50,  speed=1.30, punch=0.08, cam=[(0, 480, None, 635), (1, 300, None, 635)]),
    dict(name="encore",  s0=7.90, s1=10.28, speed=1.15, punch=0.10, cam=[(0, 470, None, 560), (1, 470, None, 500)]),
]
t = 0.0
for s in SEGMENTS:
    s["t0"] = t
    s["run"] = (s["s1"] - s["s0"]) / s["speed"]
    s["dur"] = s["run"] + s.get("freeze", 0.0)
    t += s["dur"]
TOTAL = t
NFRAMES = int(round(TOTAL * FPS))
print(f"durée totale {TOTAL:.2f}s, {NFRAMES} images")

# ---------------------------------------------------------------- lecture du rush (niveaux de gris)
def read_frames():
    cmd = ["ffmpeg", "-v", "error", "-i", str(SRC), "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (SRC_W * 1080)
    return np.frombuffer(raw, np.uint8).reshape(n, 1080, SRC_W)

FR = read_frames()

def src_frame(ts):
    """Image source au temps ts, avec fondu entre images voisines (ralenti plus doux)."""
    f = ts * SRC_FPS
    i = int(math.floor(f)); a = f - i
    i0 = min(max(i, 0), len(FR) - 1); i1 = min(i0 + 1, len(FR) - 1)
    if a < 0.05 or i0 == i1:
        return FR[i0].astype(np.float32)
    return FR[i0].astype(np.float32) * (1 - a) + FR[i1].astype(np.float32) * a

def ease(u):
    return u * u * (3 - 2 * u)

def cam_at(seg, u):
    ks = seg["cam"]
    for (u0, x0, y0, w0), (u1, x1, y1, w1) in zip(ks, ks[1:]):
        if u0 <= u <= u1:
            k = ease((u - u0) / (u1 - u0 or 1))
            return x0 + (x1 - x0) * k, None, w0 + (w1 - w0) * k
    return ks[-1][1], None, ks[-1][3]

# vignette + dégradé de raccord (calculés une fois)
yy, xx = np.mgrid[0:FG_H, 0:W].astype(np.float32)
VIG = 1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - FG_H * 0.45) / (FG_H * 0.6)) ** 2)
VIG = np.clip(VIG, 0.55, 1)
BLEND0, BLEND1 = 1620, 1760
_r = np.clip((np.arange(H, dtype=np.float32) - BLEND0) / (BLEND1 - BLEND0), 0, 1)
ramp = (_r * _r * (3 - 2 * _r))[:, None]  # 0 = image nette, 1 = fond sombre

def render(i):
    to = i / FPS
    seg = next(s for s in SEGMENTS if s["t0"] <= to < s["t0"] + s["dur"] + 1e-9) if to < TOTAL else SEGMENTS[-1]
    lt = to - seg["t0"]
    frozen = lt > seg["run"]
    st = seg["s0"] + min(lt, seg["run"]) * seg["speed"]
    u = min(lt / seg["run"], 1.0)
    cx, _, w = cam_at(seg, u)
    zoom = 1 + seg["punch"] * math.exp(-lt * 9)           # punch-zoom à chaque coupe
    dx = dy = 0.0
    flash = 0.0
    if frozen:                                             # arrêt sur image : flash + secousse + mini zoom
        ft = lt - seg["run"]
        zoom *= 1 + 0.10 * (1 - math.exp(-ft * 14))
        amp = 22 * math.exp(-ft * 7)
        dx = amp * math.sin(ft * 2 * math.pi * 17)
        dy = amp * math.cos(ft * 2 * math.pi * 23)
        flash = 0.85 * math.exp(-ft * 14)
    w = w / zoom
    h = w * AR
    cy = SRC_USABLE_H - h / 2                              # calé en bas : la fouine reste au centre de l'écran
    cx = min(max(cx, w / 2), SRC_W - w / 2)
    s = W / w
    M = np.float32([[s, 0, -(cx - w / 2) * s + dx], [0, s, -(cy - h / 2) * s + dy]])
    # image nette (sans fondu) pour l'arrêt sur image : os de jambonneau bien visible dans la gueule
    img = FR[min(int(round(st * SRC_FPS)), len(FR) - 1)].astype(np.float32) if frozen else src_frame(st)
    fg = cv2.warpAffine(img, M, (W, FG_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # étalonnage : contraste, netteté, vignette
    fg = (fg - 128) * 1.18 + 128 + 4
    blur = cv2.GaussianBlur(fg, (0, 0), 2.2)
    fg = fg + 0.9 * (fg - blur)
    fg = fg * VIG
    fg = fg + flash * 255
    # fond : extension floutée et assombrie
    small = cv2.resize(fg, (W // 12, FG_H // 12), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR) * 0.22
    canvas = bg.copy()
    canvas[:FG_H] = fg * (1 - ramp[:FG_H]) + bg[:FG_H] * ramp[:FG_H]
    canvas[FG_H:] = bg[FG_H:]
    return np.clip(canvas, 0, 255).astype(np.uint8)

def render_video(path):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", str(path)],
                           stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        enc.stdin.write(render(i).tobytes())
    enc.stdin.close(); enc.wait()

# ---------------------------------------------------------------- son
def read_audio():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))

def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f > lo) & (f < hi)), len(x))

def add(buf, t0, sig, gain=1.0):
    a = int(t0 * SR)
    if a < 0:
        sig, a = sig[-a:], 0
    b = min(len(buf), a + len(sig))
    buf[a:b] += gain * sig[: b - a]

def tt(d):
    return np.arange(int(d * SR)) / SR

def thump(f=58, d=0.35):
    x = tt(d); return np.sin(2 * np.pi * f * x * (1 - 0.3 * x)) * np.exp(-x * 18)

def whoosh(d=0.35):
    x = tt(d); n = np.random.randn(len(x))
    env = np.sin(np.pi * x / d) ** 2
    return bandpass(n, 300, 4000) * env * 0.6

def boom():
    x = tt(1.2)
    sub = np.sin(2 * np.pi * (80 * x - 18 * x * x)) * np.exp(-x * 3.2)
    crack = lowpass(np.random.randn(len(x)), 3000) * np.exp(-x * 40) * 0.8
    return sub + crack

def blip(f=1400, d=0.05):
    x = tt(d); return np.sin(2 * np.pi * f * x) * np.exp(-x * 70)

def render_audio(path):
    np.random.seed(7)
    n = int(TOTAL * SR) + SR // 2
    amb = np.zeros(n, np.float32); sfx = np.zeros(n)
    raw = read_audio()
    # ambiance du rush (vitesse suivie, silence pendant l'arrêt sur image)
    for s in SEGMENTS:
        k = np.arange(int(s["run"] * SR))
        idx = (s["s0"] * SR + k * s["speed"]).astype(int)
        idx = idx[idx < len(raw)]
        add(amb, s["t0"], raw[idx])
    amb *= 0.06 / (np.sqrt(np.mean(amb ** 2)) + 1e-9)
    # nappe grave de tension qui monte jusqu'au braquage
    x = tt(TOTAL + 0.5)
    seg5 = SEGMENTS[4]; hit = seg5["t0"] + seg5["run"]
    rise = np.clip(x / hit, 0, 1)
    drone = (np.sin(2 * np.pi * 55 * x) + 0.5 * np.sin(2 * np.pi * 82.5 * x * (1 + 0.04 * rise))) * (0.25 + 0.75 * rise)
    drone *= np.where(x < hit, 1.0, np.exp(-(x - hit) * 1.5) * 0.5 + 0.25)
    drone *= np.clip(x / 0.15, 0, 1)
    sfx[: len(drone)] += drone * 0.10
    # battements de cœur qui accélèrent
    tb, gap = 0.0, 0.55
    while tb < hit - 0.15:
        add(sfx, tb, thump(), 0.55); add(sfx, tb + 0.14, thump(52), 0.35)
        tb += gap; gap = max(0.30, gap * 0.92)
    # whoosh à chaque coupe
    for s in SEGMENTS[1:]:
        add(sfx, s["t0"] - 0.17, whoosh(), 0.5)
    # montée pendant le ralenti
    d = seg5["run"]; xr = tt(d)
    riser = bandpass(np.random.randn(len(xr)), 800, 6000) * (xr / d) ** 2 * 0.35 \
        + np.sin(2 * np.pi * (220 * xr + 300 * xr * xr / d)) * (xr / d) ** 2 * 0.12
    add(sfx, seg5["t0"], riser)
    add(sfx, hit, boom(), 0.9)
    # petits « pop » à l'apparition des sous-titres
    for c in CAPTIONS:
        add(sfx, c[0], blip(), 0.12)
    mix = amb + sfx
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())

# ---------------------------------------------------------------- sous-titres
Y, R = r"{\c&H00D7FF&}", r"{\c&HFFFFFF&}"      # jaune / blanc (BGR)
POP = r"{\fscx55\fscy55\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)}"
S = {s["name"]: s for s in SEGMENTS}
fz = S["ralenti"]["t0"] + S["ralenti"]["run"]
enc_t0 = S["encore"]["t0"]
CAPTIONS = [  # (début, fin, style, texte, y)
    (0.00, S["fuite"]["t0"], "Main", f"{Y}21 JOURS{R}\\NSANS ELLE…", 600),
    (S["fuite"]["t0"], S["retour"]["t0"], "Main", f"ELLE {Y}S'ENFUIT{R} ?", 600),
    (S["retour"]["t0"], S["os"]["t0"], "Main", f"NON…\\NELLE {Y}REVIENT{R}", 600),
    (S["os"]["t0"], S["ralenti"]["t0"], "Main", f"OBJECTIF :\\N{{\\fs112}}{Y}L'OS DE JAMBONNEAU", 600),
    (S["ralenti"]["t0"], fz, "Main", "ELLE TIRE…", 600),
    (fz, S["butin"]["t0"], "Big", "BRAQUAGE", 545),
    (fz + 0.08, S["butin"]["t0"], "Box", "RÉUSSI !", 735),
    (S["butin"]["t0"], enc_t0, "Main", f"…ET FILE AVEC\\NLE {Y}BUTIN", 600),
    (enc_t0, enc_t0 + 1.0, "Main", f"PUIS REVIENT\\N{Y}EN REDEMANDER", 600),
    (enc_t0 + 1.0, TOTAL, "Main", f"DEMAIN, JE LUI\\NMETS {Y}QUOI{R} ?", 600),
    (enc_t0 + 1.0, TOTAL, "Small", "dis-le en commentaire ↓", 810),
]

def ts(x):
    cs = int(round(x * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"

def write_ass(path):
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2",
        "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Main,Anton,138,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,8,4,5,40,40,0,1",
        "Style: Big,Anton,185,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,10,5,5,40,40,0,1",
        "Style: Box,Anton,135,&H00FFFFFF,&H00FFFFFF,&H002A2AE6,&H00000000,0,0,0,0,100,100,2,0,3,18,0,5,40,40,0,1",
        "Style: Small,DejaVu Sans,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,4,2,5,40,40,0,1",
        "Style: Tag,DejaVu Sans Mono,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1",
        "Style: Rec,DejaVu Sans,34,&H002A2AE6,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for a, b, st, txt, y in CAPTIONS:
        lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\pos(540,{y})}}{POP}{txt}")
    # incrustation « caméra de nuit » permanente + point REC clignotant
    lines.append(f"Dialogue: 0,{ts(0)},{ts(TOTAL)},Tag,,0,0,0,,{{\\pos(98,232)}}REC  CAM NUIT · 18/12 · 03:31 · 8°C")
    k = 0.0
    while k < TOTAL:
        lines.append(f"Dialogue: 0,{ts(k)},{ts(min(k + 0.5, TOTAL))},Rec,,0,0,0,,{{\\pos(60,230)}}●")
        k += 1.0
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- assemblage
if __name__ == "__main__":
    tmp = OUT / "_build"; tmp.mkdir(exist_ok=True)
    write_ass(tmp / "captions.ass")
    render_audio(tmp / "audio.wav")
    render_video(tmp / "video.mp4")
    final = OUT / "fouine-os-jambonneau-tiktok.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "video.mp4"), "-i", str(tmp / "audio.wav"),
                    "-vf", f"subtitles={tmp / 'captions.ass'}:fontsdir={FONTS}",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", "-shortest", str(final)],
                   check=True)
    print("OK ->", final)
