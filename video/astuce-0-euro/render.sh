#!/usr/bin/env bash
# Montage « Mon astuce à 0 € pour occuper mes poules » — 1080x1920, 30 i/s, 20 s.
# Usage : render.sh RUSH.mp4 VOIX_OFF.m4a SUBS.ass FONTS_DIR OUT_DIR
set -euo pipefail
SRC="$1"; VO="$2"; ASS="$3"; FONTS="$4"; OUT="$5"
mkdir -p "$OUT"
# plan : début source, fin source, vitesse (1 = temps réel)
SEGS=(
  "19.8 21.8 1"     # 0–2 s   Tenders fouille dans les feuilles (accroche)
  "0.0 2.0 0.6667"  # 2–5 s   mains + seau de feuilles (léger ralenti)
  "2.0 6.0 1"       # 5–9 s   dépôt des feuilles
  "7.6 9.6 1"       # 9–11 s  la poule arrive sur le tas
  "22.2 23.6 1"     # 11–12.4 elle gratte et regarde la caméra
  "14.0 15.6 1"     # 12.4–14 fouille
  "28.4 29.4 1"     # 14–15   fouille
  "39.3 40.2 1"     # 15–15.9 gros plan
  "40.9 42.95 0.5"  # 15.9–20 meilleur gros plan, ralenti x0.5 + CTA
)
fc=""; cat=""; i=0
for s in "${SEGS[@]}"; do
  read -r a b sp <<<"$s"
  d=$(python3 -c "print(($b-$a)/$sp)")
  fo=$(python3 -c "print(max($d-0.02,0))")
  fc+="[0:v]trim=$a:$b,setpts=(PTS-STARTPTS)/$sp,fps=30,scale=1080:1920,setsar=1[v$i];"
  fc+="[0:a]atrim=$a:$b,asetpts=PTS-STARTPTS,atempo=$sp,afade=t=in:d=0.02,afade=t=out:st=$fo:d=0.02[a$i];"
  cat+="[v$i][a$i]"; i=$((i+1))
done
fc+="${cat}concat=n=$i:v=1:a=1[vc][bed];"
# étalonnage léger (temps couvert) + sous-titres
fc+="[vc]eq=contrast=1.06:saturation=1.18:gamma=0.98,unsharp=5:5:0.4,ass='$ASS':fontsdir='$FONTS'[vout];"
# voix off : démarre à 0,25 s, nettoyée et compressée
fc+="[1:a]atrim=start=0.55,asetpts=PTS-STARTPTS,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,adelay=250|250,apad=whole_dur=20,asplit[vo1][vo2];"
# ambiance (bruit des feuilles) : remontée puis baissée sous la voix
fc+="[bed]highpass=f=60,loudnorm=I=-21:TP=-4:LRA=11,aresample=48000[bedn];"
fc+="[bedn][vo1]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350:makeup=1[bedd];"
fc+="[bedd][vo2]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89,atrim=0:20[aout]"
ffmpeg -v error -y -i "$SRC" -i "$VO" -filter_complex "$fc" -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset slow -crf 19 -maxrate 16M -bufsize 32M -profile:v high -pix_fmt yuv420p -r 30 -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -t 20 "$OUT/astuce-0-euro-poules.mp4"
echo OK
