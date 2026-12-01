#!/usr/bin/env python3
"""Sous-titres pour les vidéos verticales (Reels / TikTok) de Mes Poules au Jardin.

Entrée : un fichier JSON décrivant la voix off phrase par phrase
(voir jours/jour01.json). Sortie : un .ass (incrusté avec ffmpeg) et un .srt
(à téléverser tel quel sur YouTube / Facebook si besoin).

Le calage se fait sans transcription automatique : chaque phrase est déjà
placée dans la vidéo (position_video). À l'intérieur d'une phrase, les
morceaux de texte sont répartis au prorata du nombre de caractères puis
recalés sur les pauses réellement détectées dans l'enregistrement.

Usage :
    python3 sous_titres.py jours/jour01.json sortie/jour01
    -> sortie/jour01.ass et sortie/jour01.srt
Incrustation :
    ffmpeg -i video.mp4 -vf "subtitles=sortie/jour01.ass:fontsdir=/usr/share/fonts/opentype/inter" ...
"""
import json
import math
import struct
import subprocess
import sys

TRAME = 0.025          # analyse du volume par fenêtres de 25 ms
SEUIL_PAROLE = -36     # dB : au-dessus = on parle
SEUIL_PAUSE = -38      # dB : en dessous = pause
PAUSE_MIN = 0.12       # s : durée mini d'une pause exploitable
ACCROCHE = 0.45        # s : distance max pour recaler une coupure sur une pause
MAX_CARACTERES = 26    # découpage auto quand un morceau n'est pas fourni

# Style : blanc, gros contour noir, au-dessus de la zone des boutons Instagram/TikTok
ENTETE_ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SousTitre,Inter ExtraBold,72,&H00FFFFFF,&H00FFFFFF,&H50000000,&H00000000,0,0,0,0,100,100,0,0,3,16,0,2,90,90,500,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def volume_db(fichier):
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", fichier, "-ac", "1", "-ar", "16000",
         "-af", "highpass=f=120", "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    n = len(pcm) // 2
    ech = struct.unpack("<%dh" % n, pcm)
    w = int(16000 * TRAME)
    out = []
    for i in range(0, n - w, w):
        s = ech[i:i + w]
        r = math.sqrt(sum(x * x for x in s) / w)
        out.append(20 * math.log10(r / 32768 + 1e-9))
    return out


def analyse_phrase(db, debut, fin):
    """Renvoie (début parole, fin parole, [pauses]) en secondes dans l'enregistrement."""
    lo, hi = int(debut / TRAME), min(int(fin / TRAME), len(db))
    actif = [i for i in range(lo, hi) if db[i] > SEUIL_PAROLE]
    if not actif:
        return debut, fin, []
    pauses, run = [], 0
    for i in range(actif[0], actif[-1]):
        if db[i] < SEUIL_PAUSE:
            run += 1
        else:
            if run * TRAME >= PAUSE_MIN:
                pauses.append((i - run / 2) * TRAME)
            run = 0
    return actif[0] * TRAME, (actif[-1] + 1) * TRAME, pauses


def decoupe_auto(texte):
    mots, morceaux, cour = texte.split(), [], ""
    for m in mots:
        if cour and len(cour) + 1 + len(m) > MAX_CARACTERES:
            morceaux.append(cour)
            cour = m
        else:
            cour = (cour + " " + m).strip()
        if cour.endswith((".", "!", "?", "…", ",", ":")) and len(cour) > 12:
            morceaux.append(cour)
            cour = ""
    if cour:
        morceaux.append(cour)
    return morceaux


def temps_ass(t):
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def temps_srt(t):
    t = max(t, 0)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def calcule(config):
    db = volume_db(config["voix"])
    lignes = []
    phrases = config["phrases"]
    for k, p in enumerate(phrases):
        morceaux = p["texte"] if isinstance(p["texte"], list) else decoupe_auto(p["texte"])
        s, e, pauses = analyse_phrase(db, p["debut_rec"], p["fin_rec"])
        poids = [max(len(m), 4) for m in morceaux]
        total = sum(poids)
        bornes, cumul = [s], 0
        libres = list(pauses)
        for w in poids[:-1]:
            cumul += w
            ideal = s + (e - s) * cumul / total
            proche = min(libres, key=lambda x: abs(x - ideal), default=None)
            prevu = (e - s) * w / total  # durée prévue du morceau
            if (proche is not None and abs(proche - ideal) <= ACCROCHE
                    and proche - bornes[-1] >= 0.6 * prevu):
                bornes.append(proche)
                libres.remove(proche)
            else:
                bornes.append(ideal)
        bornes.append(e + 0.25)
        decal = p["position_video"] - p["debut_rec"]
        limite = phrases[k + 1]["position_video"] if k + 1 < len(phrases) else None
        for j, m in enumerate(morceaux):
            a, b = bornes[j] + decal, bornes[j + 1] + decal
            if limite is not None:
                b = min(b, limite - 0.02)
            if lignes:
                a = max(a, lignes[-1][1])
            lignes.append((a, max(b, a + 0.5), m))
    return lignes


def ecrit(lignes, prefixe):
    with open(prefixe + ".ass", "w", encoding="utf-8") as f:
        f.write(ENTETE_ASS)
        for a, b, t in lignes:
            f.write(f"Dialogue: 0,{temps_ass(a)},{temps_ass(b)},SousTitre,,0,0,0,,"
                    + "{\\fad(60,60)}" + t.replace("\n", "\\N") + "\n")
    with open(prefixe + ".srt", "w", encoding="utf-8") as f:
        for n, (a, b, t) in enumerate(lignes, 1):
            f.write(f"{n}\n{temps_srt(a)} --> {temps_srt(b)}\n{t}\n\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    res = calcule(cfg)
    ecrit(res, sys.argv[2])
    for a, b, t in res:
        print(f"{a:6.2f} -> {b:6.2f}  {t}")
