#!/usr/bin/env bash
# Montage reel "Cendres de poêle & poules" avec voix off — 1080x1920, 30 fps, 24,2 s
set -euo pipefail
S=/tmp/claude-0/-home-user-mespoulesaujardin/0aa33a94-e1eb-5cb4-918e-042cfb395bdf/scratchpad
U=/root/.claude/uploads/0aa33a94-e1eb-5cb4-918e-042cfb395bdf
A=$U/029e901e-20261128_100759.mp4      # poêle -> seau
B=$U/7e0fc0c0-lv_0_20261129184055.mp4  # jardin -> poules
VO=$U/b8d4b615-MyRec_1129_1903.m4a     # voix off
OV=${OV:-$S/ov}
OUT=${1:-$S/out/cendres-poules-reel-vo.mp4}
mkdir -p "$(dirname "$OUT")"

# input start dur overlay fade(0/1) speed
SEGS=(
  "1 12.3 1.40 hook1 1 1"      # 0.00 flash-forward nuage de cendres  | « Stop, ne jette plus… »
  "0 0.30 1.10 hook1 0 1"      # 1.40 pelle dans le poêle
  "0 1.40 1.15 hook2 0 1"      # 2.50 (suite du plan)                 | « …si tu as des poules »
  "0 3.80 3.20 s1 1 1"         # 3.65 cendres dans le seau            | « Récupère-les bien froides… »
  "0 9.00 3.75 s2 1 1"         # 6.85 gros plan cendres               | « Seulement du bois non traité… »
  "1 0.50 2.20 s3 1 1"         # 10.60 vers le poulailler             | « Ensuite, direction le poulailler »
  "1 11.00 3.20 s4 1 1"        # 12.80 on verse                       | « Verse-les dans leur coin… »
  "1 18.40 2.85 s5 1 1"        # 16.00 les poules                     | « Elles vont s'y rouler… »
  "1 18.40 3.10 END 1 1.7258"  # 18.85 carte de fin (ralenti, flou)   | « Gratuit, écolo… Enregistre l'astuce »
)
N=${#SEGS[@]}
V="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1"
FC=""; IMGS=(); ii=3; i=0
for s in "${SEGS[@]}"; do
  read -r inp st du ov fade sp <<<"$s"
  if [ "$ov" = END ]; then
    FC+="[$inp:v]trim=start=$st:duration=$du,setpts=$sp*(PTS-STARTPTS),$V,boxblur=12:2,eq=brightness=-0.06[v$i];"
    # révélation progressive synchronisée avec la voix (secondes depuis le début du plan)
    prev="v$i"; k=0
    for stage in "end1 0 0.62" "end2 0.62 1.68" "end3 1.68 2.84" "end 2.84 99"; do
      read -r png t0 t1 <<<"$stage"
      IMGS+=(-loop 1 -framerate 30 -i "$OV/$png.png")
      FC+="[$prev][$ii:v]overlay=0:0:shortest=1:enable='between(t,$t0,$t1)'[e$i$k];"
      prev="e$i$k"; ii=$((ii+1)); k=$((k+1))
    done
    FC+="[$prev]null[w$i];"
  else
    FC+="[$inp:v]trim=start=$st:duration=$du,setpts=PTS-STARTPTS,$V[v$i];"
    IMGS+=(-loop 1 -framerate 30 -i "$OV/$ov.png")
    F=""; [ "$fade" = 1 ] && F=",fade=t=in:st=0:d=0.18:alpha=1"
    FC+="[$ii:v]format=rgba$F[o$i];[v$i][o$i]overlay=0:0:shortest=1[w$i];"
    ii=$((ii+1))
  fi
  i=$((i+1))
done
CAT=""; for j in $(seq 0 $((N-1))); do CAT+="[w$j]"; done
FC+="${CAT}concat=n=$N:v=1:a=0,fade=t=out:st=23.9:d=0.3,format=yuv420p[vo];"

# Ambiance : son d'origine des plans, très bas sous la voix
AFC=""; i=0
for s in "${SEGS[@]}"; do
  read -r inp st du ov fade sp <<<"$s"
  if [ "$ov" = END ]; then
    AFC+="anullsrc=r=48000:cl=stereo,atrim=duration=$(echo "$du*$sp"|bc -l)[a$i];"
  else
    AFC+="[$inp:a]atrim=start=$st:duration=$du,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=$(echo "$du-0.08"|bc):d=0.08[a$i];"
  fi
  i=$((i+1))
done
CAT=""; for j in $(seq 0 $((N-1))); do CAT+="[a$j]"; done
AFC+="${CAT}concat=n=$N:v=0:a=1,highpass=f=80,loudnorm=I=-20:TP=-2,volume=0.28[amb];"
# Voix : prise 1 jusqu'à « poux rouges » (0.45–19.25 s), puis 2e prise de la fin (23.75 s → fin)
AFC+="[2:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[va][vb];"
AFC+="[va]atrim=start=0.45:end=19.25,asetpts=PTS-STARTPTS,afade=t=out:st=18.72:d=0.08[v1];"
AFC+="[vb]atrim=start=23.75,asetpts=PTS-STARTPTS,afade=t=in:d=0.05[v2];"
AFC+="[v1][v2]concat=n=2:v=0:a=1,highpass=f=90,afftdn=nr=10:nf=-40,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7,apad[voice];"
AFC+="[voice][amb]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.89,afade=t=out:st=23.6:d=0.6[ao]"

ffmpeg -v error -y -i "$A" -i "$B" -i "$VO" "${IMGS[@]}" -filter_complex "$FC$AFC" \
  -map "[vo]" -map "[ao]" -c:v libx264 -preset slow -crf 23 -maxrate 8M -bufsize 16M -profile:v high -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 24.2 "$OUT"
echo "$OUT"
