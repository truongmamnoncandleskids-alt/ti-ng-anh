#!/bin/bash
# usage: mixmusic.sh BODY_BASENAME OUT_FINAL   (cần BODY.v.mp4, BODY.a.wav, music.wav trong v11/out)
set -e
cd /tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v11/out
B=$1; OUT=$2
ffmpeg -v error -y -i $B.a.wav -i music.wav -filter_complex \
 "[0]asplit=2[v][sc];[1]volume=-12dB,afade=t=in:d=1.0[m];[m][sc]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500:makeup=1[md];[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11" \
 -ar 48000 $B.mix.wav
ffmpeg -v error -y -i $B.v.mp4 -i $B.mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ${B}_music.mp4
python3 /home/user/ti-ng-anh/.claude/skills/edit-page-sep/scripts/append_outro.py ${B}_music.mp4 $OUT | tail -1
ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT
ffmpeg -nostats -i $OUT -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
