"""Génère le fichier ASS (sous-titres dynamiques mot par mot, compteur 0 €, CTA)
pour la vidéo « Mon astuce à 0 € pour occuper mes poules ».
Usage : python3 make_subs.py words.json offset out.ass
words.json : liste [debut, fin, mot] issue de la transcription de la voix off.
offset     : décalage (s) à soustraire aux horodatages de la voix off."""
import json, sys

words_path, offset, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
raw = json.load(open(words_path))

# Palette de la charte (docs/IRIS-design-system.md), en BGR pour ASS
def c(hexrgb):
    r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]
    return f"&H00{b}{g}{r}&".upper()
MIEL, TERRE, TERRA, CREME, FORET, MENTHE = (c(x) for x in
    ("F0B860", "2A1F16", "D4724A", "FAF6EF", "2C5F4A", "A8D5BA"))

# 1) fusion des fragments (l + 'argent, Abonne + -toi …)
words = []
for s, e, w in raw:
    w = w.strip()
    if words and (w.startswith("'") or w.startswith("-")):
        words[-1][1] = e; words[-1][2] += w
    else:
        words.append([s - offset, e - offset, w])
for w in words:
    w[2] = w[2].strip(".,").upper()
words[9][2] += " !"    # « POULES ! » — accroche

KEYWORDS = {"DÉPENSER", "L'ARGENT", "FEUILLES", "MORTES", "GRATTER", "FOUILLER",
            "RIEN", "COÛTÉ", "GRATUITES", "ABONNE-TOI"}

# 2) découpage en blocs de sens (nombre de mots par bloc), ≤ 17 caractères
SIZES = [2, 2, 2, 2, 2,  3, 1, 2, 2, 2,  3, 2, 2, 3, 3,  2, 2, 1, 3,  4, 2,  2, 2, 2, 2]
assert sum(SIZES) == len(words), (sum(SIZES), len(words))
chunks, i = [], 0
for n in SIZES:
    chunks.append(words[i:i + n]); i += n

def ts(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

ev = []
def add(layer, start, end, style, text):
    ev.append(f"Dialogue: {layer},{ts(start)},{ts(end)},{style},,0,0,0,,{text}")

# 3) sous-titres : un événement par mot actif
for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else ch[-1][1] + 0.4
    end_chunk = min(nxt, ch[-1][1] + 0.45)
    for wi, w in enumerate(ch):
        st = w[0] if wi else w[0]
        en = ch[wi + 1][0] if wi + 1 < len(ch) else end_chunk
        parts = []
        for k, x in enumerate(ch):
            if k == wi:
                parts.append(r"{\c" + MIEL + r"\fscx112\fscy112}" + x[2] + r"{\r}")
            elif x[2].rstrip(" !") in KEYWORDS:
                parts.append(r"{\c" + MENTHE + "}" + x[2] + r"{\r}")
            else:
                parts.append(x[2])
        pop = r"{\fscx70\fscy70\t(0,90,\fscx100\fscy100)}" if wi == 0 else ""
        add(1, st, en, "Sub", pop + " ".join(parts))

# 4) compteur « 0 € » (badge haut, permanent jusqu'au CTA)
def pill(w, h, r):
    """Rectangle arrondi en dessin ASS (coordonnées positives : libass le centre via \\an5)."""
    x0, y0, x1, y1 = 0, 0, w, h
    k = r * 0.55
    return (f"m {x0+r} {y0} l {x1-r} {y0} b {x1-r+k} {y0} {x1} {y0+r-k} {x1} {y0+r} "
            f"l {x1} {y1-r} b {x1} {y1-r+k} {x1-r+k} {y1} {x1-r} {y1} "
            f"l {x0+r} {y1} b {x0+r-k} {y1} {x0} {y1-r+k} {x0} {y1-r} "
            f"l {x0} {y0+r} b {x0} {y0+r-k} {x0+r-k} {y0} {x0+r} {y0}")

BADGE_Y, BADGE_END = 250, 20.0
def W(word, after=None):  # horodatage d'un mot (après un autre, si précisé)
    i0 = 0 if after is None else words.index(W(after))
    return next(w for w in words[i0:] if w[2].rstrip(" !") == word)
pulses = [W("DÉPENSER")[0], W("D'ACHETER")[0], W("ACCESSOIRES")[0]]
anim = r"\fscx0\fscy0\t(0,180,\fscx115\fscy115)\t(180,300,\fscx100\fscy100)"
for p in pulses:
    a = int((p - 0.25) * 1000)
    anim += rf"\t({a},{a+120},\fscx118\fscy118)\t({a+120},{a+260},\fscx100\fscy100)"
add(2, 0.25, BADGE_END, "Badge",
    r"{\an5\pos(540," + str(BADGE_Y) + r")\p1\bord0\shad0\c" + TERRA + anim + "}" + pill(440, 124, 62))
add(3, 0.25, BADGE_END, "Badge",
    r"{\an5\pos(540," + str(BADGE_Y + 2) + ")" + anim + r"}COÛT : {\c" + MIEL + "}0 €")

# 5) gros « 0 € » sur « Et ça ne m'a rien coûté »
t0 = W("ET", after="DEDANS")[0] - 0.05
t1 = W("COÛTÉ")[1] + 0.35
add(4, t0, t1, "Big",
    r"{\an5\pos(540,860)\fscx0\fscy0\frz-12\t(0,160,\fscx125\fscy125\frz4)"
    r"\t(160,320,\fscx100\fscy100\frz-3)\t(" + str(int((t1-t0)*1000)-180) + "," +
    str(int((t1-t0)*1000)) + r",\fscx0\fscy0\alpha&HFF&)}0 €")
add(4, t0 + 0.12, t1, "BigLabel",
    r"{\an5\pos(540,1080)\alpha&HFF&\t(0,150,\alpha&H00&)}DÉPENSÉ")

# 6) CTA final, après la voix off
cta0 = W("POULAILLER")[1] + 0.05
add(5, cta0, 20.0, "Badge",
    r"{\an5\pos(540,1360)\p1\bord0\shad0\c" + FORET +
    r"\fscx0\fscy0\t(0,180,\fscx110\fscy110)\t(180,300,\fscx100\fscy100)"
    r"\t(1100,1300,\fscx106\fscy106)\t(1300,1500,\fscx100\fscy100)}" + pill(760, 230, 50))
add(6, cta0, 20.0, "Cta",
    r"{\an5\pos(540,1325)\fscx0\fscy0\t(0,180,\fscx110\fscy110)\t(180,300,\fscx100\fscy100)"
    r"\t(1100,1300,\fscx106\fscy106)\t(1300,1500,\fscx100\fscy100)}ABONNE-TOI")
add(6, cta0 + 0.15, 20.0, "CtaSmall",
    r"{\an5\pos(540,1415)\alpha&HFF&\t(0,200,\alpha&H00&)}mes astuces gratuites au poulailler")

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Nunito Black,90,{CREME},{CREME},{TERRE},&H96000000&,0,0,0,0,100,100,0,0,1,8,3,2,60,60,560,1
Style: Badge,Nunito Black,74,{CREME},{CREME},{TERRE},&H96000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Big,Nunito Black,330,{MIEL},{MIEL},{TERRE},&H96000000&,0,0,0,0,100,100,0,0,1,14,6,5,0,0,0,1
Style: BigLabel,Nunito Black,90,{CREME},{CREME},{TERRE},&H96000000&,0,0,0,0,100,100,6,0,1,7,3,5,0,0,0,1
Style: Cta,Nunito Black,104,{CREME},{CREME},{TERRE},&H00000000&,0,0,0,0,100,100,2,0,1,0,0,5,0,0,0,1
Style: CtaSmall,Nunito Black,50,{MIEL},{MIEL},{TERRE},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, "w").write(head + "\n".join(ev) + "\n")
print("chunks:", [" ".join(x[2] for x in ch) for ch in chunks])
