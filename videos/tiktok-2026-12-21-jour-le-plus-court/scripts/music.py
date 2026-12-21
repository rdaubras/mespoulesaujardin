"""Synthèse d'une musique douce et optimiste (libre de droits, générée).
Progression C - G - Am - F, 100 BPM, guitare pincée (Karplus-Strong), nappe, basse, shaker léger."""
import sys
import numpy as np
import wave

SR = 44100
BPM = 100.0
BEAT = 60.0 / BPM
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 23.0
N = int(SR * (DUR + 2))
rng = np.random.default_rng(7)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq, dur, amp=0.3, bright=0.5):
    n = int(SR * dur)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p) * amp
    # adoucir l'excitation pour un son plus "nylon"
    for _ in range(int(3 * (1 - bright)) + 1):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n)
    decay = 0.996
    for i in range(n):
        v = buf[i % p]
        out[i] = v
        buf[i % p] = decay * 0.5 * (v + buf[(i + 1) % p])
    env = np.minimum(1, np.arange(n) / (0.003 * SR))
    return out * env


def pad(freqs, dur, amp=0.05):
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.12):
            s += np.sin(2 * np.pi * (f * (1 + det / 100)) * t)
            s += 0.3 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return s * env * amp / len(freqs)


def bass(freq, dur, amp=0.18):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 2 * freq * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 1.6)
    return s * env * amp


def shaker(dur=0.06, amp=0.025):
    n = int(SR * dur)
    x = rng.normal(0, 1, n)
    x = np.diff(np.concatenate([[0], x]))  # passe-haut grossier
    env = np.exp(-np.arange(n) / (0.012 * SR))
    return x * env * amp


def add(dst, src, start):
    i = int(start * SR)
    j = min(len(dst), i + len(src))
    if i < len(dst):
        dst[i:j] += src[: j - i]


L = np.zeros(N)
R = np.zeros(N)

# accords : (fondamentale basse, notes d'arpège)
chords = [
    (48, [60, 64, 67, 72]),  # C
    (43, [59, 62, 67, 71]),  # G
    (45, [60, 64, 69, 72]),  # Am
    (41, [60, 65, 69, 72]),  # F
]
bar = 4 * BEAT
pattern = [0, 1, 2, 3, 2, 1, 2, 3]  # arpège en croches
melody = [76, None, 74, 72, 74, None, 79, None, 76, None, 72, None, 72, 74, 76, None]

t0 = 0.0
k = 0
while t0 < DUR + 0.5:
    root, notes = chords[k % 4]
    # nappe
    p = pad([midi(n) for n in notes[:3]], bar + 0.4)
    add(L, p, t0)
    add(R, p, t0)
    # basse
    add(L, bass(midi(root), bar), t0)
    add(R, bass(midi(root), bar), t0)
    # arpège guitare, légèrement panoramiqué
    for i, idx in enumerate(pattern):
        st = t0 + i * BEAT / 2
        s = pluck(midi(notes[idx]), 1.4, amp=0.22 if i % 2 == 0 else 0.16)
        pan = 0.35 + 0.3 * (idx / 3)
        add(L, s * (1 - pan), st)
        add(R, s * pan, st)
    # petite mélodie "clochette" à partir de la 2e mesure
    if k >= 1:
        for i in range(8):
            m = melody[(k * 8 + i) % len(melody)]
            if m is None or i % 2:
                continue
            st = t0 + i * BEAT / 2
            n = int(SR * 0.9)
            tt = np.arange(n) / SR
            bell = (np.sin(2 * np.pi * midi(m) * tt) + 0.2 * np.sin(2 * np.pi * 3 * midi(m) * tt)) * np.exp(-tt * 4) * 0.05
            add(L, bell * 0.6, st)
            add(R, bell * 0.4, st)
    # shaker sur les contretemps
    for i in range(8):
        st = t0 + i * BEAT / 2 + (BEAT / 4 if i % 2 else 0)
        sh = shaker(amp=0.02 if i % 2 else 0.012)
        add(L, sh * 0.4, st)
        add(R, sh * 0.6, st)
    t0 += bar
    k += 1

st = np.stack([L, R], 1)[: int(SR * DUR)]
# fondu d'entrée court et fondu de sortie
fi = int(0.3 * SR)
fo = int(2.0 * SR)
st[:fi] *= np.linspace(0, 1, fi)[:, None]
st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st /= np.max(np.abs(st)) + 1e-9
st *= 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", DUR)
