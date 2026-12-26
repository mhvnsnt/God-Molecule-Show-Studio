#!/bin/bash
# Leonida living-world render: 18s @12fps = 216 frames, 640x360, chunked/resumable
cd ~/workspace/god-molecule-leonida-living-dec20
GODOT=~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64
for c in 0 1 2 3 4 5; do
  a=$((c*36)); b=$((a+36))
  mkdir -p godot/chunk$c
  n=$(ls godot/chunk$c/*.png 2>/dev/null | wc -l)
  if [ "$n" -ge 36 ]; then echo "chunk$c done ($n) skip"; continue; fi
  echo "chunk$c range $a:$b start $(date +%T)"
  timeout 5400 xvfb-run -a $GODOT --path godot --fixed-fps 12 \
    --write-movie chunk$c/f.png -- --fps=12 --range=$a:$b > chunk$c.log 2>&1
  echo "chunk$c exit=$? frames=$(ls godot/chunk$c/*.png 2>/dev/null | wc -l) $(date +%T)"
  grep LIVING_METRICS chunk$c.log | head -3
done
echo ALL_CHUNKS_DONE $(date +%T)
