# Script de montage utilisé pour le Jour 1 (référence / modèle pour les jours suivants).
# Les chemins S/IMG/VOICE pointent vers la session Claude d origine : à adapter.
#!/usr/bin/env python3
"""Montage Jour 1 v2 - recalé sur la voix off."""
import subprocess, os, sys

S = "/tmp/claude-0/-home-user-mespoulesaujardin/fada3b75-4b9c-553a-aee6-0d27b28d16df/scratchpad"
IMG = "/tmp/claude-0/-home-user-mespoulesaujardin/fada3b75-4b9c-553a-aee6-0d27b28d16df/images"
VOICE = "/root/.claude/uploads/fada3b75-4b9c-553a-aee6-0d27b28d16df/f326434b-MyRec_1201_1229.m4a"
W = f"{S}/work"
SEG = f"{W}/seg2"
os.makedirs(SEG, exist_ok=True)
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-an"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[-1500:]); print(r.stderr[-3000:]); sys.exit(1)


def caption(text, idx, y="h*0.13", size=80, start=0.15):
    tf = f"{SEG}/t{idx}.txt"
    open(tf, "w").write(text)
    a = f"if(lt(t,{start}),0,if(lt(t,{start}+0.25),(t-{start})/0.25,1))"
    return (f",drawtext=fontfile={FONT}:textfile={tf}:fontsize={size}:fontcolor=white"
            f":borderw=7:bordercolor=0x7a0c12:shadowx=0:shadowy=5:shadowcolor=black@0.45"
            f":x=(w-text_w)/2:y={y}:alpha='{a}':line_spacing=12")


# ---------- VIDEO ----------
# (type, ...) ; durées calées sur les phrases de la voix
plan = [
    ("TITLE", 3.0),
    ("A", 0.0, 1.1, "Ce matin au poulailler...", "h*0.13"),
    ("A", 1.9, 3.9, "Un colis mystère !", "h*0.13"),
    ("A", 4.4, 6.3, "Inspection en cours...", "h*0.13"),
    ("B", 0.0, 1.2, None, None),
    ("A", 7.3, 8.7, None, None),
    ("A", 9.6, 11.0, "Surprise !", "h*0.13"),
    ("B", 1.3, 2.5, "Une lettre du Père Noël", "h*0.13"),
    ("LETTER", 4.2),
    ("B", 2.7, 4.2, None, None),
    ("B", 5.8, 8.5, "2 lutins farceurs !", "h*0.13"),
    ("A", 22.6, 24.6, "Les filles valident ?", "h*0.13"),
    ("B", 11.7, 16.7, None, None),
    ("END", 22.6, 24.2, 3.65, 2.9),
]

segs = []
for i, c in enumerate(plan):
    out = f"{SEG}/{i:02d}.mp4"
    kind = c[0]
    if kind == "TITLE":
        d = c[1]
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{IMG}/2.webp", "-t", str(d), "-filter_complex",
             f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
             f"zoompan=z='1.06-0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1080x1920:fps=30,"
             f"fade=t=in:st=0:d=0.3,format=yuv420p[v]", "-map", "[v]", *ENC, out])
    elif kind == "LETTER":
        d = c[1]
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{IMG}/1.webp", "-t", str(d), "-filter_complex",
             "[0:v]split[a][b];"
             "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.12[bg];"
             "[b]scale=1010:-1[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=2160:3840,"
             f"zoompan=z='1+0.0011*on':x='iw/2-(iw/zoom/2)':y='ih*0.30-(ih/zoom*0.30)':d={int(d*30)}:s=1080x1920:fps=30,"
             "format=yuv420p[v]", "-map", "[v]", *ENC, out])
    elif kind == "END":
        _, st, en, hold, cap_at = c
        d = en - st + hold
        cap = caption("À demain\npour le Jour 2 !", f"{i}", y="h*0.78", size=88, start=cap_at)
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-t", str(en - st), "-i", f"{W}/B.mp4", "-filter_complex",
             f"[0:v]setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold}{cap},"
             f"fade=t=out:st={d - 0.5}:d=0.5,format=yuv420p[v]", "-map", "[v]", "-t", str(d), *ENC, out])
    else:
        src, st, en, cap, y = c
        vf = "setpts=PTS-STARTPTS" + (caption(cap, i, y=y) if cap else "") + ",format=yuv420p"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-t", str(en - st), "-i", f"{W}/{src}.mp4",
             "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", *ENC, out])
    segs.append(out)

lst = f"{SEG}/list.txt"
open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
vid = f"{SEG}/video.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid],
                            capture_output=True, text=True).stdout)
print("video", vdur)

# ---------- VOIX ----------
# (début dans l'enregistrement, fin, position dans la vidéo)
phrases = [
    (0.33, 3.12, 0.15),   # Jour 1 du calendrier...
    (3.12, 5.95, 3.05),   # Ce matin, un colis mystère...
    (5.95, 9.30, 6.00),   # Nuggets, Bouton d'Or et Tenders...
    (9.30, 11.33, 9.40),  # On ouvre... et surprise !
    (11.33, 16.75, 11.80),  # Une lettre du Père Noël...
    (16.75, 20.85, 17.40),  # Mais attention... lutins farceurs
    (20.85, 22.38, 21.80),  # Les filles, vous validez ?
    (22.38, 27.35, 23.70),  # Et ce n'est pas tout...
    (27.35, 31.80, 28.80),  # Qu'est-ce que les lutins... Jour 2 !
]
import array
clean = f"{SEG}/voice_clean.raw"
run(["ffmpeg", "-v", "error", "-y", "-i", VOICE, "-af",
     "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2",
     "-ac", "1", "-ar", "48000", "-f", "s16le", clean])
src = array.array("h"); src.frombytes(open(clean, "rb").read())
SR = 48000
outbuf = array.array("h", bytes(2 * int(vdur * SR)))
for a, b, at in phrases:
    sa, sb, o = int(a * SR), int(b * SR), int(at * SR)
    n = sb - sa
    fi, fo = int(0.03 * SR), int(0.06 * SR)
    for k in range(n):
        if o + k >= len(outbuf): break
        g = 1.0
        if k < fi: g = k / fi
        elif k > n - fo: g = (n - k) / fo
        outbuf[o + k] = int(src[sa + k] * g)
track = f"{SEG}/voice_track.raw"
open(track, "wb").write(outbuf.tobytes())
final = f"{S}/jour1_final.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", track, "-i", vid,
     "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-ac", "2",
     "-map", "1:v", "-map", "0:a", "-vf", f"subtitles={S}/jour01.ass:fontsdir=/usr/share/fonts/opentype/inter", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", final])
print("FINAL", final)
