#!/bin/bash
# Resume-aware chunk render: keeps partial frames, renders only missing tail.
cd ~/workspace/god-molecule-leonida-upgrade-dec20b
GODOT=~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64
for pass in 1 2 3 4 5 6; do
  all=1
  for c in 0 1 2 3 4 5; do
    a=$((c*36)); b=$((a+36))
    mkdir -p godot/chunk$c
    n=$(ls godot/chunk$c/*.png 2>/dev/null | wc -l)
    [ "$n" -gt 36 ] && n=36
    if [ "$n" -ge 36 ]; then echo "chunk$c complete"; continue; fi
    all=0
    start=$((a+n))
    echo "pass$pass chunk$c have=$n range $start:$b $(date +%T)"
    mkdir -p godot/chunk${c}_tail
    rm -f godot/chunk${c}_tail/*.png godot/chunk${c}_tail/*.wav
    timeout 3600 xvfb-run -a $GODOT --path godot --fixed-fps 12 \
      --write-movie chunk${c}_tail/f.png -- --fps=12 --range=$start:$b > chunk$c.log 2>&1
    echo "chunk$c exit=$? tail=$(ls godot/chunk${c}_tail/*.png 2>/dev/null | wc -l) $(date +%T)"
    python3 - "$c" "$n" <<'PYEOF'
import glob, os, shutil, sys
c, n = sys.argv[1], int(sys.argv[2])
tail = sorted(glob.glob(f"godot/chunk{c}_tail/f*.png"))
for i, f in enumerate(tail[:36-n]):
    shutil.move(f, f"godot/chunk{c}/f{n+i:08d}.png")
print(f"chunk{c} now", len(glob.glob(f"godot/chunk{c}/*.png")))
PYEOF
  done
  [ "$all" = 1 ] && break
done
echo RESUME_DONE $(date +%T)
for c in 0 1 2 3 4 5; do echo "chunk$c $(ls godot/chunk$c/*.png 2>/dev/null | wc -l)"; done
