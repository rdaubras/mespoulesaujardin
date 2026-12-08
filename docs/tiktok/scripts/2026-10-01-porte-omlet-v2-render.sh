#!/bin/bash
set -e
S=/tmp/claude-0/s/713307403382/scratchpad
IN="/root/.claude/uploads/b75a39cd-5e0e-5012-9824-2b56dd9a5d40/69678443-44c32ad901a74f69a3da4667edf40a61.mp4"
FB=$S/font/Montserrat-Black.ttf
FX=$S/font/Montserrat-ExtraBold.ttf
OUT=${1:-$S/poules-porte-omlet-v2.mp4}
SPEED=1.08
# segments: start end (source time). Hook video uses 0-2.55, hook audio uses 4.60-7.15
SEGS=("7.75 12.98" "13.50 15.95" "16.40 19.05" "19.48 22.85" "23.15 26.27")
TXT="fontcolor=white:borderw=7:bordercolor=black:fontfile=$FB:fontsize=62:x=(w-text_w)/2"
fc="[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30[sc];[1:v]format=rgba,setpts=PTS+17.5/TB[key];"
fc+="[sc][key]overlay=0:0:eof_action=pass:repeatlast=0,split=6[vh][v1][v2][v3][v4][v5];"
fc+="[0:a]aresample=48000,asplit=6[ah][a1][a2][a3][a4][a5];"
# --- HOOK ---
fc+="[vh]trim=0:2.55,setpts=PTS-STARTPTS,split=2[hb][hband];"
fc+="[hband]crop=1080:220:0:1390,boxblur=28:3,eq=brightness=-0.12[hbl];"
fc+="[hb][hbl]overlay=0:1390,"
fc+="drawbox=x=50:y=190:w=980:h=330:color=white:t=fill,"
fc+="drawbox=x=50:y=190:w=980:h=330:color=black:t=6,"
fc+="drawtext=text='TA PORTE AUTO':fontfile=$FB:fontsize=104:fontcolor=black:x=(w-text_w)/2:y=225,"
fc+="drawtext=text='NE S’OUVRE PLUS ?':fontfile=$FB:fontsize=84:fontcolor=0xE0241B:x=(w-text_w)/2:y=380,"
fc+="drawtext=text='PORTE AUTOMATIQUE SANS':$TXT:y=1465:enable='lt(t,0.65)',"
fc+="drawtext=text='BATTERIE,':$TXT:fontcolor=0xFFE600:y=1465:enable='between(t,0.65,1.15)',"
fc+="drawtext=text='ÇA DEVIENT BEAUCOUP':$TXT:y=1465:enable='between(t,1.15,2.15)',"
fc+="drawtext=text='MOINS AUTOMATIQUE.':$TXT:fontcolor=0xFFE600:y=1465:enable='gte(t,2.15)'[vH];"
fc+="[ah]atrim=4.60:7.15,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=2.52:d=0.03[aH];"
# --- BODY ---
cat_in="[vH][aH]"
i=1
for s in "${SEGS[@]}"; do
  set -- $s; a=$1; b=$2; d=$(python3 -c "print(round($b-$a,3))"); fo=$(python3 -c "print(round($b-$a-0.03,3))")
  extra=""
  if [ $i -eq 5 ]; then
    # comment bait tied to top comment topic (panneau solaire)
    extra=",drawbox=x=50:y=1120:w=980:h=250:color=white:t=fill:enable='gte(t,1.1)',drawbox=x=50:y=1120:w=980:h=250:color=black:t=6:enable='gte(t,1.1)',drawtext=text='PILES OU':fontfile=$FB:fontsize=76:fontcolor=black:x=(w-text_w)/2:y=1150:enable='gte(t,1.1)',drawtext=text='PANNEAU SOLAIRE ?':fontfile=$FB:fontsize=76:fontcolor=0xE0241B:x=(w-text_w)/2:y=1255:enable='gte(t,1.1)'"
  fi
  fc+="[v$i]trim=$a:$b,setpts=PTS-STARTPTS$extra[vs$i];"
  fc+="[a$i]atrim=$a:$b,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=$fo:d=0.03[as$i];"
  cat_in+="[vs$i][as$i]"
  i=$((i+1))
done
fc+="${cat_in}concat=n=6:v=1:a=1[vc][ac];"
fc+="[vc]setpts=PTS/$SPEED,fps=30,format=yuv420p[vo];"
fc+="[ac]atempo=$SPEED,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]"
ffmpeg -v error -y -i "$IN" -framerate 30 -start_number 0 -i $S/ko/%04d.png -filter_complex "$fc" -map "[vo]" -map "[ao]" \
  -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
