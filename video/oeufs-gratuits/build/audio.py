"""Builds the soundtrack: edited voice-over + synthesized (royalty-free) music & SFX.

Outputs (48 kHz stereo float WAV, before loudness normalisation):
  out/mix.wav          voix + musique + bruitages
  out/mix_nomusic.wav  voix + bruitages (pour ajouter un son tendance dans l'appli)
"""
import os, subprocess, wave
import numpy as np
from timeline import PIECES, DURATION, CUES, SRC, PAUSE1, ROOT

SR = 48000
rng = np.random.default_rng(7)
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)
N = int(DURATION * SR) + SR // 10


def load(src):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC[src], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def t(n):
    return np.arange(n) / SR


def env_exp(n, tau):
    return np.exp(-t(n) / tau)


def place(buf, sig, at, gain=1.0, pan=0.0):
    i = int(round(at * SR))
    if sig.ndim == 1:
        l, r = sig * np.sqrt(0.5 * (1 - pan)), sig * np.sqrt(0.5 * (1 + pan))
        sig = np.stack([l, r], 1) * np.sqrt(2)
    j = min(len(buf), i + len(sig))
    if j > i:
        buf[i:j] += sig[: j - i] * gain


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y


def fft_band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    return np.fft.irfft(X * m, len(x))


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


# ------------------------------------------------------------------ voice
def build_voice():
    srcs = {"A": load("A"), "B": load("B")}
    out = np.zeros(N)
    pos = 0
    fade = int(0.012 * SR)
    for p in PIECES:
        if p[0] == "sil":
            pos += int(round(p[1] * SR))
            continue
        a = srcs[p[0]][int(round(p[1] * SR)): int(round(p[2] * SR))].copy()
        a[:fade] *= np.linspace(0, 1, fade)
        a[-fade:] *= np.linspace(1, 0, fade)
        out[pos: pos + len(a)] += a[: len(out) - pos]
        pos += len(a)
    # light high-pass (remove rumble) via FFT
    X = np.fft.rfft(out)
    f = np.fft.rfftfreq(len(out), 1 / SR)
    X *= 1 / np.sqrt(1 + (70 / np.maximum(f, 1)) ** 4)
    out = np.fft.irfft(X, len(out))
    return norm(out, 0.7)


# ------------------------------------------------------------------ SFX
def bell(f0, dur, partials=((1, 1, 1), (2.01, .55, .7), (2.76, .45, .5), (3.52, .3, .35), (5.1, .18, .25)), tau=0.5):
    n = int(dur * SR)
    tt = t(n)
    s = sum(a * np.sin(2 * np.pi * f0 * r * tt + rng.uniform(0, 6)) * np.exp(-tt / (tau * d)) for r, a, d in partials)
    s *= np.minimum(1, tt / 0.002)
    return s


def noise_burst(dur, lo, hi, tau):
    n = int(dur * SR)
    return fft_band(rng.normal(0, 1, n), lo, hi) * env_exp(n, tau)


def kaching():
    out = np.zeros(int(1.4 * SR))
    # mechanical "ka" (drawer clack) : two clicks + rattle
    for at, g in ((0.0, 1.0), (0.045, 0.7)):
        c = noise_burst(0.05, 800, 6000, 0.008)
        i = int(at * SR); out[i:i + len(c)] += norm(c, 0.8) * g
    rat = noise_burst(0.25, 1500, 7000, 0.06) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t(int(0.25 * SR))))
    i = int(0.06 * SR); out[i:i + len(rat)] += norm(rat, 0.25)
    # "ching" : two bright bells
    for at, f0, g in ((0.11, 2093, 1.0), (0.125, 2637, 0.7), (0.14, 3136, 0.4)):
        b = bell(f0, 1.2, tau=0.55)
        i = int(at * SR); out[i:i + len(b)] += norm(b, 0.6) * g
    return norm(out, 0.9)


def coins(n_coins=7, spread=0.55):
    out = np.zeros(int((spread + 0.5) * SR))
    for k in range(n_coins):
        at = spread * k / n_coins + rng.uniform(0, 0.04)
        f0 = rng.uniform(3200, 5200)
        b = bell(f0, 0.35, partials=((1, 1, 1), (1.47, .5, .6), (2.32, .3, .4)), tau=0.09)
        tick = noise_burst(0.02, 3000, 9000, 0.003) * 0.4
        i = int(at * SR)
        out[i:i + len(b)] += norm(b, 0.5) * rng.uniform(0.6, 1)
        out[i:i + len(tick)] += tick / (np.max(np.abs(tick)) + 1e-9) * 0.25
    return norm(out, 0.8)


def pop(pitch=1.0):
    n = int(0.16 * SR)
    tt = t(n)
    f = (900 * np.exp(-tt / 0.03) + 180) * pitch
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt / 0.045)
    s += noise_burst(0.16, 2000, 8000, 0.004) * 0.08
    return norm(s, 0.9)


def thump(pitch=1.0):
    """punchy 'boom' for list items"""
    n = int(0.35 * SR)
    tt = t(n)
    f = (160 * np.exp(-tt / 0.05) + 55) * pitch
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12)
    s += noise_burst(0.35, 100, 3000, 0.02) * 0.3
    return norm(s, 0.9)


def whoosh(dur=0.45, up=True):
    n = int(dur * SR)
    x = rng.normal(0, 1, n)
    # sweep a resonant band-pass (state variable filter)
    tt = np.linspace(0, 1, n)
    fc = (400 + 4000 * tt ** 1.5) if up else (4400 - 4000 * tt ** 0.7)
    y = np.zeros(n); low = band = 0.0
    q = 0.35
    for k in range(n):
        f = 2 * np.sin(np.pi * fc[k] / SR)
        low += f * band
        high = x[k] - low - q * band
        band += f * high
        y[k] = band
    e = np.sin(np.pi * tt) ** 1.5
    return norm(y * e, 0.8)


def brass(freq, dur):
    n = int(dur * SR)
    tt = t(n)
    s = np.zeros(n)
    for h in range(1, 14):
        s += np.sin(2 * np.pi * freq * h * tt * (1 + 0.002 * np.sin(2 * np.pi * 5 * tt))) / h * np.exp(-h * 0.18)
    a = np.minimum(1, tt / 0.03) * np.exp(-np.maximum(0, tt - dur * 0.6) / (dur * 0.25))
    return s * a


def surprise():
    """'Dun dun duuun' dramatic sting"""
    notes = [(0.0, 196.0, 0.2), (0.26, 196.0, 0.2), (0.52, 155.56, 1.1)]
    out = np.zeros(int(1.8 * SR))
    for at, f, d in notes:
        s = brass(f, d) + 0.6 * brass(f * 2, d) + 0.5 * brass(f * 1.5, d)
        i = int(at * SR); out[i:i + len(s)] += s
    tim = noise_burst(1.0, 60, 400, 0.25)  # timpani-ish rumble on the last note
    i = int(0.52 * SR); out[i:i + len(tim)] += norm(tim, 0.5)
    return norm(out, 0.9)


def boing():
    n = int(0.5 * SR)
    tt = t(n)
    f = 220 + 160 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt / 0.25) + 120 * tt
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.2)
    return norm(s, 0.8)


def crickets(dur):
    n = int(dur * SR)
    out = np.zeros((n, 2))
    for f0, pan, period, off in ((4300, -0.5, 0.62, 0.0), (4700, 0.5, 0.74, 0.31), (4050, 0.1, 0.95, 0.5)):
        at = off
        while at < dur:
            chirp = np.zeros(int(0.12 * SR))
            for k in range(3):
                pn = int(0.018 * SR)
                ps = np.sin(2 * np.pi * f0 * t(pn)) * np.sin(np.pi * np.arange(pn) / pn) ** 2
                j = int(k * 0.032 * SR); chirp[j:j + pn] += ps
            i = int(at * SR)
            j = min(n, i + len(chirp))
            g = rng.uniform(0.5, 1.0)
            out[i:j, 0] += chirp[: j - i] * g * np.sqrt(0.5 * (1 - pan))
            out[i:j, 1] += chirp[: j - i] * g * np.sqrt(0.5 * (1 + pan))
            at += period * rng.uniform(0.9, 1.1)
    # faint night air
    air = onepole_lp(rng.normal(0, 1, n), 600)
    out += np.stack([air, air], 1) * 0.02
    e = np.minimum(1, t(n) / 0.4) * np.minimum(1, (dur - t(n)) / 0.5)
    return out * e[:, None] * 0.5


def chime():
    out = np.zeros(int(1.6 * SR))
    for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
        b = bell(f, 1.2, partials=((1, 1, 1), (2.0, .3, .5), (3.0, .1, .3)), tau=0.45)
        i = int(k * 0.07 * SR); out[i:i + len(b)] += b * 0.8
    return norm(out, 0.8)


# ------------------------------------------------------------------ music
def ks_pluck(freq, dur, bright=0.5):
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    buf = onepole_lp(buf, 3000 + 6000 * bright) if p > 4 else buf
    y = np.zeros(n)
    for k in range(n):
        i = k % p
        y[k] = buf[i]
        buf[i] = 0.5 * (buf[i] + buf[(i + 1) % p]) * 0.996
    return y


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
    pc, octv = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((names[pc] + 12 * (octv + 1) - 69) / 12)


_pluck_cache = {}


def pluck(name, dur):
    key = (name, round(dur, 3))
    if key not in _pluck_cache:
        _pluck_cache[key] = ks_pluck(note(name), dur)
    return _pluck_cache[key]


def kick():
    n = int(0.3 * SR); tt = t(n)
    f = 45 + 110 * np.exp(-tt / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.16)


def snare():
    n = int(0.22 * SR); tt = t(n)
    s = fft_band(rng.normal(0, 1, n), 1200, 9000) * np.exp(-tt / 0.06)
    s += 0.4 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / 0.05)
    return norm(s, 0.7)


def hat():
    n = int(0.05 * SR)
    return norm(fft_band(rng.normal(0, 1, n), 7000, 16000) * env_exp(n, 0.012), 0.5)


def groove(dur):
    """Upbeat, light 'ukulele-pop' loop, 116 BPM, C-G-Am-F."""
    bpm = 116; beat = 60 / bpm; e8 = beat / 2
    n = int(dur * SR) + SR
    out = np.zeros((n, 2))
    chords = [["C4", "E4", "G4", "C5"], ["B3", "D4", "G4", "D5"], ["C4", "E4", "A4", "E5"], ["C4", "F4", "A4", "F5"]]
    bass = ["C2", "G2", "A2", "F2"]
    patt = [0, 2, 1, 3, 2, 1, 3, 2]  # arpeggio order (8 eighths per bar)
    K, S, Hh = kick(), snare(), hat()
    bar = 0
    tb = 0.0
    while tb < dur:
        ch = chords[bar % 4]
        for k in range(8):
            at = tb + k * e8
            if at >= dur:
                break
            pl = pluck(ch[patt[k]], 0.6)
            pan = -0.35 if k % 2 == 0 else 0.35
            place(out, pl * 0.28 * (1.0 if k % 2 == 0 else 0.8), at, pan=pan)
            place(out, Hh * (0.12 if k % 2 else 0.07), at + 0.004, pan=0.2)
        # strum chord on beats 2 & 4 (offbeat skank)
        for b in (1, 3):
            for j, nm in enumerate(ch):
                place(out, pluck(nm, 0.35) * 0.11, tb + b * beat + j * 0.012, pan=0.1 * (j - 1.5))
        # drums
        for b in range(4):
            place(out, K * 0.55, tb + b * beat) if b in (0, 2) else None
            place(out, S * 0.22, tb + b * beat) if b in (1, 3) else None
        place(out, K * 0.35, tb + 2.5 * beat)
        # bass
        bn = note(bass[bar % 4])
        for b, ln in ((0, 0.9), (1.5, 0.4), (2, 0.9), (3.5, 0.4)):
            m = int(ln * beat * SR); tt = t(m)
            s = (np.sin(2 * np.pi * bn * tt) + 0.25 * np.sin(4 * np.pi * bn * tt)) * np.minimum(1, tt / 0.005) * np.exp(-tt / 0.35)
            place(out, s * 0.32, tb + b * beat)
        tb += 4 * beat
        bar += 1
    return out[: int(dur * SR)]


def soft(dur):
    """Gentle outro: warm pad + music-box arpeggio, 80 BPM, F-C-Am-G."""
    bpm = 80; beat = 60 / bpm
    n = int(dur * SR) + 2 * SR
    out = np.zeros((n, 2))
    chords = [["F3", "A3", "C4", "F4"], ["E3", "G3", "C4", "E4"], ["E3", "A3", "C4", "E4"], ["D3", "G3", "B3", "D4"]]
    mel = [["A4", "C5", "F5", "C5"], ["G4", "C5", "E5", "C5"], ["A4", "C5", "E5", "A5"], ["G4", "B4", "D5", "G5"]]
    bar = 0; tb = 0.0
    while tb < dur:
        bl = 4 * beat
        m = int((bl + 1.0) * SR); tt = t(m)
        a = np.minimum(1, tt / 0.6) * np.minimum(1, np.maximum(0, (bl + 1.0 - tt)) / 0.9)
        pad = np.zeros(m)
        for nm in chords[bar % 4]:
            f = note(nm)
            for det in (-0.004, 0.004):
                pad += np.sin(2 * np.pi * f * (1 + det) * tt) + 0.3 * np.sin(4 * np.pi * f * (1 + det) * tt)
        place(out, pad * a * 0.035, tb, pan=0)
        for k, nm in enumerate(mel[bar % 4]):
            b = bell(note(nm), 1.6, partials=((1, 1, 1), (2.0, .25, .5), (3.0, .08, .3)), tau=0.7)
            place(out, b * 0.10, tb + k * beat, pan=-0.3 + 0.2 * k)
        bn = note(chords[bar % 4][0]) / 2
        mm = int(bl * SR); tt2 = t(mm)
        place(out, np.sin(2 * np.pi * bn * tt2) * np.minimum(1, tt2 / 0.05) * np.exp(-tt2 / 1.5) * 0.18, tb)
        tb += bl
        bar += 1
    return out[: int(dur * SR)]


def tape_stop(x, dur=0.45):
    """Slow the end of a stereo buffer down to a halt (classic comedic music cut)."""
    n = int(dur * SR)
    seg = x[-n * 2:]  # source material consumed at decreasing speed
    rate = np.linspace(1, 0, n) ** 1.2
    pos = np.cumsum(rate)
    pos = np.clip(pos, 0, len(seg) - 2)
    i = pos.astype(int); fr = pos - i
    y = seg[i] * (1 - fr)[:, None] + seg[i + 1] * fr[:, None]
    return y * np.linspace(1, 0.2, n)[:, None]


# ------------------------------------------------------------------ mix
def smooth(x, sec):
    k = max(1, int(sec * SR))
    c = np.cumsum(np.insert(x, 0, 0))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.full(k - 1, y[-1])])


def main():
    voice = build_voice()
    vstereo = np.stack([voice, voice], 1)

    # --- music bed
    mus = np.zeros((N, 2))
    cut = CUES["music_cut"]
    g = groove(cut)
    g[-int(0.45 * SR):] = 0
    mus[: len(g)] += g
    ts = tape_stop(g[: -int(0.45 * SR)] if len(g) > SR else g)
    i0 = int((cut - 0.45) * SR)
    mus[i0: i0 + len(ts)] += ts
    s0 = CUES["soft_music"]
    sm = soft(DURATION - s0 + 0.5)
    fi = int(0.8 * SR)
    sm[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(1.6 * SR)
    sm[-fo:] *= np.linspace(1, 0, fo)[:, None]
    place(mus, sm, s0)

    # ducking under the voice
    venv = smooth(np.abs(voice), 0.05)
    active = (venv > 0.02).astype(float)
    duck = 1 - 0.55 * np.clip(smooth(active, 0.25) * 1.6, 0, 1)
    mus *= duck[:, None]
    mus = mus / (np.max(np.abs(mus)) + 1e-9) * 0.28

    # --- SFX
    fx = np.zeros((N, 2))
    place(fx, kaching(), CUES["kaching_hook"], 0.55)
    place(fx, whoosh(0.3, up=True), CUES["pop_vraiment"] - 0.28, 0.25)
    place(fx, thump(1.3), CUES["pop_vraiment"], 0.5)
    place(fx, whoosh(0.4), CUES["whoosh_graines"], 0.22)
    place(fx, kaching(), CUES["kaching_graines"] - 0.1, 0.45)
    place(fx, coins(8, 0.7), CUES["kaching_graines"] + 0.05, 0.3)
    for k, key in enumerate(("pop1", "pop2", "pop3")):
        place(fx, thump(1.0 + 0.18 * k), CUES[key], 0.45)
        place(fx, pop(1.0 + 0.2 * k), CUES[key], 0.2)
    place(fx, whoosh(0.4), CUES["whoosh_pasfini"], 0.22)
    place(fx, coins(5, 0.9), CUES["coins_pasfini"], 0.18)
    place(fx, surprise(), CUES["surprise"], 0.3)
    c0, c1 = CUES["crickets"]
    cr = crickets(c1 - c0)
    # crickets: discreet under the voice, louder during the comic silence
    lvl = np.full(len(cr), 0.35)
    a, b = int((PAUSE1[0] - c0) * SR), int((PAUSE1[1] - c0) * SR)
    lvl[a:b] = 1.7
    lvl = smooth(lvl, 0.2)
    place(fx, cr * lvl[:, None], c0, 0.9)
    place(fx, boing(), CUES["boing_retraite"], 0.22)
    place(fx, chime(), CUES["chime_bonheur"], 0.18)
    place(fx, pop(1.1), CUES["pop_toi"], 0.3)
    place(fx, thump(1.2), CUES["pop_abonne"], 0.4)
    place(fx, chime(), CUES["pop_abonne"] + 0.05, 0.15)

    write_wav(os.path.join(OUT, "stem_music.wav"), mus[: int(DURATION * SR)])
    write_wav(os.path.join(OUT, "stem_fx.wav"), np.clip(fx[: int(DURATION * SR)], -1, 1))
    for name, parts in (("mix", vstereo + mus + fx), ("mix_nomusic", vstereo + fx)):
        x = parts[: int(DURATION * SR)]
        x = x / max(1.0, np.max(np.abs(x)) / 0.98)
        write_wav(os.path.join(OUT, name + ".wav"), x)
        print("wrote", name, x.shape[0] / SR)


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    main()
