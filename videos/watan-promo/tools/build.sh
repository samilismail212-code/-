#!/usr/bin/env bash
# Rebuild: clips -> music/analysis -> frames -> motion-blurred 60fps MP4.
# Put your own vertical clips in ../source/clips/ (mp4/mov); otherwise stand-ins are cut from ../watan/watan-initiative.mp4.
set -e; cd "$(dirname "$0")/.."
rm -rf assets/clips; mkdir -p assets/clips; i=0
SRC=$(ls ../source/clips/*.{mp4,mov,MP4,MOV} 2>/dev/null || true)
if [ -n "$SRC" ]; then for f in $SRC; do d=assets/clips/$(printf c%02d $i); mkdir -p $d
  ffmpeg -loglevel error -ss ${CLIP_START:-0.5} -t 3 -i "$f" -vf "fps=30,scale=540:960:force_original_aspect_ratio=increase,crop=540:960" -q:v 4 $d/%03d.jpg; i=$((i+1)); done
else for s in 1 12 18.5 24 29 38 46 3 9 16 20 26 33 41; do d=assets/clips/$(printf c%02d $i); mkdir -p $d
  ffmpeg -loglevel error -ss $s -t 3 -i ../watan/watan-initiative.mp4 -vf "fps=30,scale=540:960" -q:v 4 $d/%03d.jpg; i=$((i+1)); done; fi
python3 - <<'PY'
import os,json
b='assets/clips';L=[{'dir':f'{b}/{d}','frames':len(os.listdir(f'{b}/{d}'))} for d in sorted(os.listdir(b))]
n=len(L); car=[k%n for k in [0,3,5,7,9,10,12,13,1,6]]
cfg={'list':L,'hero':int(os.environ.get('HERO',3))%n,'winners':[int(x)%n for x in os.environ.get('WINNERS','2,8,11').split(',')],'carousel':list(dict.fromkeys(car))}
open('clips.js','w').write('window.CLIPS='+json.dumps(cfg)+';')
PY
python3 tools/music.py audio && python3 tools/analyze.py audio/music.wav audio/grid.json >/dev/null
python3 -c "import json;d=json.load(open('audio/grid.json'));open('audio/grid.js','w').write('window.GRID='+json.dumps({'beat':d['beat'],'phase':d['phase'],'drop':d['drop_t']})+';')"
python3 tools/mix.py
ffmpeg -loglevel error -y -i audio/mix.wav -af loudnorm=I=-14:TP=-1:LRA=11,aresample=48000 -ac 2 audio/final.wav
F=${TMPDIR:-/tmp}/watan-sub; rm -rf $F; mkdir -p $F; N=1200; W=${WORKERS:-4}
for k in $(seq 0 $((W-1))); do START=$((k*N/W)) END=$(((k+1)*N/W)) node tools/render.js index.html $F & done; wait
ffmpeg -loglevel error -y -framerate 180 -i $F/f%05d.jpg -i audio/final.wav -filter_complex "[0:v]tmix=frames=3,select='eq(mod(n\,3)\,2)',setpts=N/60/TB,fps=60,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 17 -c:a aac -b:a 192k -movflags +faststart -shortest watan-promo.mp4
echo done
