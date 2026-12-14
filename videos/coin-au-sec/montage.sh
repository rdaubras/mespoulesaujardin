#!/usr/bin/env bash
# Montage « Le coin que je garde au sec » — 14 s, 1080x1920, 30 fps
# Usage : ./montage.sh <rush.mp4> <dossier_cartons_png> <sortie.mp4>
set -euo pipefail
SRC="$1"; OV="$2"; OUT="$3"
V="scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p"
MI="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"

ffmpeg -y -hide_banner -loglevel error -i "$SRC" \
  -loop 1 -framerate 30 -t 14 -i "$OV/t1.png" \
  -loop 1 -framerate 30 -t 14 -i "$OV/t2.png" \
  -loop 1 -framerate 30 -t 14 -i "$OV/t3.png" -filter_complex "
  [0:v]trim=20.00:21.00,setpts=PTS-STARTPTS,$V[a];
  [0:v]trim=10.60:11.60,setpts=PTS-STARTPTS,$V[b];
  [0:v]trim=1.45:5.15,setpts=PTS-STARTPTS,reverse,setpts=PTS/0.74,$MI,$V,trim=0:5[c];
  [0:v]trim=14.90:16.40,setpts=PTS-STARTPTS,setpts=PTS/0.75,$MI,$V,trim=0:2[d];
  [0:v]trim=25.65:28.10,setpts=PTS-STARTPTS,setpts=PTS/0.49,$MI,$V,trim=0:5,fade=t=out:st=4.5:d=0.5[e];
  [a][b][c][d][e]concat=n=5:v=1:a=0,tpad=stop_mode=clone:stop_duration=0.2[base];

  [1:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st=1.8:d=0.2:alpha=1[t1];
  [2:v]format=rgba,fade=t=in:st=2:d=0.3:alpha=1,fade=t=out:st=6.75:d=0.25:alpha=1[t2];
  [3:v]format=rgba,fade=t=in:st=7:d=0.3:alpha=1,fade=t=out:st=13.5:d=0.5:alpha=1[t3];
  [base][t1]overlay=x=0:y='40*(1-min(t/0.25,1))':enable='between(t,0,2)':eof_action=pass[v1];
  [v1][t2]overlay=x=0:y='40*(1-min((t-2)/0.3,1))':enable='between(t,2,7)':eof_action=pass[v2];
  [v2][t3]overlay=x=0:y='40*(1-min((t-7)/0.3,1))':enable='gte(t,7)':eof_action=pass,format=yuv420p[vout];

  [0:a]atrim=20.00:21.00,asetpts=PTS-STARTPTS[aa];
  [0:a]atrim=10.60:11.60,asetpts=PTS-STARTPTS[ab];
  [0:a]atrim=1.45:6.45,asetpts=PTS-STARTPTS[ac];
  [0:a]atrim=14.90:16.90,asetpts=PTS-STARTPTS[ad];
  [0:a]atrim=23.10:28.10,asetpts=PTS-STARTPTS[ae];
  [aa][ab][ac][ad][ae]concat=n=5:v=0:a=1,highpass=f=90,loudnorm=I=-20:TP=-2:LRA=11,
    afade=t=in:d=0.15,apad,afade=t=out:st=13.4:d=0.6,aresample=48000[aout]
" -map "[vout]" -map "[aout]" -t 14 \
  -c:v libx264 -preset slow -crf 21 -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -movflags +faststart "$OUT"
