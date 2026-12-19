#!/bin/sh
# God Molecule wave4B proof capture (Godot 4.5.1 held binary, Xvfb + llvmpipe).
# Usage: ./run_capture.sh [frames_dir]
set -e
FRAMES="${1:-/tmp/god-molecule-wave4b-frames}"
GODOT="${GODOT:-$HOME/workspace/tools/godot/Godot_v4.5.1-stable_linux.x86_64}"
mkdir -p "$FRAMES"
cd "$(dirname "$0")"
xvfb-run -a -s "-screen 0 1024x600x24" "$GODOT" --path . \
  --resolution 854x480 --fixed-fps 20 -- \
  --frames="$FRAMES" --total=280 --fps=20
ffmpeg -y -framerate 20 -i "$FRAMES/frame_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -crf 19 -movflags +faststart \
  "$FRAMES/god-molecule-wave4b-nested-world-streaming-dec19.mp4"
echo "video: $FRAMES/god-molecule-wave4b-nested-world-streaming-dec19.mp4"
echo "metrics: $FRAMES/metrics.json"
