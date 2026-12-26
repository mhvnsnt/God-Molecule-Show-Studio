#!/bin/bash
# Finish A2 from existing state: partial composite frames 0-141 already rendered
# (out/upgradeA2-video-only.mp4, 142 frames) + tail frames 142-181
# (out/upgradeA2-video-tail142.mp4, composite_characters.py 142 ...).
# Exact subtitles: existing gapB3d chunk04 .ass unchanged.
# Exact audio: stream copy from prior chunk04 final (Kevin locked am_michael
# at 3.2s, limiter chain already applied; Mars God chains never touch Kevin).
set -euo pipefail
A2="$HOME/workspace/god-molecule-upgradeA2-dec20"
E="$HOME/workspace/god-molecule-ep1"
Y="$HOME/workspace/your_files"
ASS="$E/gapB/god-molecule-gapB3d-chunk04-kevin-interaction.ass"
BEFORE="$E/gapB/god-molecule-gapB3d-chunk04-kevin-interaction-video.mp4"
AUDIO_SRC="$Y/god-molecule-gapB3d-chunk04-kevin-interaction.mp4"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf

# After-only clean chunk (854x480, subs burned, exact audio copy)
ffmpeg -y -v error \
  -i "$A2/out/upgradeA2-video-only.mp4" \
  -i "$A2/out/upgradeA2-video-tail142.mp4" \
  -i "$AUDIO_SRC" \
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,ass=$ASS[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
  -r 12 -c:a copy -movflags +faststart -frames:v 182 -t 15.2 \
  "$A2/out/upgradeA2-after.mp4"

# Side-by-side proof: BEFORE prior 2D planetgen plate | AFTER live Godot 3D world
# Same Mars/Kevin rigs, poses, lip-sync, camera, grade, subtitles, audio both sides.
ffmpeg -y -v error \
  -i "$BEFORE" \
  -i "$A2/out/upgradeA2-video-only.mp4" \
  -i "$A2/out/upgradeA2-video-tail142.mp4" \
  -i "$AUDIO_SRC" \
  -filter_complex "[1:v][2:v]concat=n=2:v=1:a=0[after];\
[0:v]ass=$ASS,scale=640:360,drawtext=fontfile=$FONT:text='BEFORE plate':fontsize=20:fontcolor=white:borderw=2:bordercolor=black:x=12:y=10[b];\
[after]ass=$ASS,scale=640:360,drawtext=fontfile=$FONT:text='AFTER live 3D world':fontsize=20:fontcolor=white:borderw=2:bordercolor=black:x=12:y=10[a];\
[b][a]hstack=inputs=2[v]" \
  -map "[v]" -map 3:a -c:v libx264 -preset veryfast -crf 24 -maxrate 1100k -bufsize 2200k \
  -pix_fmt yuv420p -r 12 -c:a copy -movflags +faststart -frames:v 182 -t 15.2 \
  "$Y/god-molecule-upgradeA2-mountains-birds-terrain-dec20.mp4"

# Contact sheet from the finished side-by-side (t=0.5, 5, 9, 14.5)
ffmpeg -y -v error -i "$Y/god-molecule-upgradeA2-mountains-birds-terrain-dec20.mp4" \
  -vf "select='eq(n\,6)+eq(n\,60)+eq(n\,108)+eq(n\,174)',tile=2x2" -frames:v 1 -q:v 3 \
  "$Y/god-molecule-upgradeA2-mountains-birds-terrain-dec20-sheet.jpg"
echo DONE
ls -lh "$A2/out/upgradeA2-after.mp4" \
  "$Y/god-molecule-upgradeA2-mountains-birds-terrain-dec20.mp4" \
  "$Y/god-molecule-upgradeA2-mountains-birds-terrain-dec20-sheet.jpg"
