#!/bin/sh
# usage: prep.sh <original.mp4> <project-dir>
ffmpeg -y -i "$1" -an -vf "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.06:gamma=0.99,colorbalance=rs=0.02:bs=-0.03:rm=0.01:bm=-0.02,vignette=PI/5" -c:v libx264 -crf 17 "$2/assets/footage.mp4"
ffmpeg -y -i "$1" -vn -af "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,loudnorm=I=-16:TP=-1.5" -ar 44100 "$2/assets/voice.wav"
