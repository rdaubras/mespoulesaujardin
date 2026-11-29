#!/usr/bin/env bash
# Montage reel "Cendres de poêle & poules" — 1080x1920, 30 fps
set -euo pipefail
S=/tmp/claude-0/-home-user-mespoulesaujardin/0aa33a94-e1eb-5cb4-918e-042cfb395bdf/scratchpad
U=/root/.claude/uploads/0aa33a94-e1eb-5cb4-918e-042cfb395bdf
A=$U/029e901e-20261128_100759.mp4   # poêle -> seau
B=$U/7e0fc0c0-lv_0_20261129184055.mp4  # jardin -> poules
OUT=${1:-$S/out/cendres-poules-reel.mp4}
mkdir -p "$(dirname "$OUT")"

# seg: input start dur
SEGS=(
  "1 12.3 1.4"   # flash-forward : nuage de cendres (accroche)
  "0 0.3 2.6"    # pelle dans le poêle
  "0 3.8 3.4"    # cendres dans le seau
  "0 9.0 3.2"    # gros plan cendres
  "1 0.5 3.0"    # vers le poulailler
  "1 10.8 4.2"   # on verse
  "1 18.3 3.2"   # les poules
  "1 19.5 2.0"   # fond carte de fin (ralenti x1.6)
)
OVS=(hook1 hook2 s1 s2 s3 s4 s5 end)

V="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1"
FC=""; i=0
for s in "${SEGS[@]}"; do
  read -r inp st du <<<"$s"
  if [ $i -eq 7 ]; then
    FC+="[$inp:v]trim=start=$st:duration=$du,setpts=1.6*(PTS-STARTPTS),$V,boxblur=12:2,eq=brightness=-0.06[v$i];"
    FC+="anullsrc=r=48000:cl=stereo,atrim=duration=3.2[a$i];"
  else
    FC+="[$inp:v]trim=start=$st:duration=$du,setpts=PTS-STARTPTS,$V[v$i];"
    FC+="[$inp:a]atrim=start=$st:duration=$du,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=$(echo "$du-0.08"|bc):d=0.08[a$i];"
  fi
  # overlay (images inputs start at index 2)
  oi=$((i+2))
  if [ $i -eq 1 ]; then FADE=""; else FADE=",fade=t=in:st=0:d=0.18:alpha=1"; fi
  FC+="[$oi:v]format=rgba$FADE[o$i];[v$i][o$i]overlay=0:0:shortest=1[w$i];"
  i=$((i+1))
done
# hook1 stays visible on segment 1 under hook2 (hook2 png already contains hook1)
CAT=""; for j in $(seq 0 7); do CAT+="[w$j][a$j]"; done
FC+="${CAT}concat=n=8:v=1:a=1[vc][ac];"
FC+="[vc]fade=t=out:st=23.9:d=0.3,format=yuv420p[vo];"
FC+="[ac]highpass=f=80,loudnorm=I=-20:TP=-2:LRA=11,afade=t=out:st=23.6:d=0.6[ao]"

IMGS=(); for o in "${OVS[@]}"; do IMGS+=(-loop 1 -framerate 30 -i "$S/ov/$o.png"); done

ffmpeg -v error -y -i "$A" -i "$B" "${IMGS[@]}" -filter_complex "$FC" \
  -map "[vo]" -map "[ao]" -c:v libx264 -preset slow -crf 19 -profile:v high -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 24.2 "$OUT"
echo "$OUT"
