#!/usr/bin/env bash
# Rebuild assets/footage.mp4 and assets/voice.wav from the original phone video (not stored here).
# Usage: tools/prep.sh <original.mp4> <project-dir>
set -euo pipefail
IN="$1"; P="$2"; TRF="$(mktemp --suffix=.trf)"
ffmpeg -y -i "$IN" -vf "fps=30,vidstabdetect=shakiness=6:accuracy=12:result=$TRF" -f null -
ffmpeg -y -i "$IN" -vf "fps=30,vidstabtransform=input=$TRF:smoothing=18:zoom=4:optzoom=0:interpol=bicubic,scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0,eq=contrast=1.07:saturation=1.18:gamma=0.98,vignette=PI/5" \
  -an -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -g 30 "$P/assets/footage.mp4"
ffmpeg -y -i "$IN" -vn -af "highpass=f=90,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-16:TP=-2" -ar 48000 -ac 2 "$P/assets/voice.wav"
for t in 3 14 37; do ffmpeg -y -ss $t -i "$P/assets/footage.mp4" -frames:v 1 -q:v 2 "$P/assets/still_$t.jpg"; done
