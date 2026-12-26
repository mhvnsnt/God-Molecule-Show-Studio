#!/bin/bash
set -e
cd ~/workspace/god-molecule-leonida-living-dec20
rm -rf frames_all && mkdir frames_all
i=0
for c in 0 1 2 3 4 5; do
  for f in $(ls godot/chunk$c/f*.png | sort | head -36); do
    printf -v n "%08d" $i; cp "$f" "frames_all/frame$n.png"; i=$((i+1))
  done
done
echo "frames collected: $i"
[ "$i" -eq 216 ] || { echo "FAIL frames=$i"; exit 1; }
# clean new only 640x360, exact dec20b audio
ffmpeg -y -v error -framerate 12 -i frames_all/frame%08d.png \
  -i ~/workspace/god-molecule-leonida-upgrade-dec20b/after_only.mp4 \
  -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart clean_new.mp4
cp clean_new.mp4 ~/workspace/your_files/god-molecule-leonida-living-clean-dec20.mp4
# side-by-side: LEFT dec20b after, RIGHT living, 1280x360 @12fps
ffmpeg -y -v error -i ~/workspace/god-molecule-leonida-upgrade-dec20b/after_only.mp4 -i clean_new.mp4 -filter_complex \
  "[0:v]fps=12,scale=640:360[left];[1:v]scale=640:360[right];[left][right]hstack=inputs=2[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart \
  ~/workspace/your_files/god-molecule-leonida-living-dec20.mp4
ffmpeg -y -v error -i ~/workspace/your_files/god-molecule-leonida-living-dec20.mp4 \
  -vf "select='eq(n\,36)+eq(n\,90)+eq(n\,126)+eq(n\,180)',scale=960:270,tile=1x4" \
  -frames:v 1 ~/workspace/your_files/god-molecule-leonida-living-dec20-sheet.jpg
for v in ~/workspace/your_files/god-molecule-leonida-living-dec20.mp4 \
         ~/workspace/your_files/god-molecule-leonida-living-clean-dec20.mp4; do
  ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,width,height,r_frame_rate \
    -of default=noprint_wrappers=1 "$v"
  ffmpeg -v error -i "$v" -f null - && echo "DECODE_OK $v"
done
sha256sum ~/workspace/your_files/god-molecule-leonida-living-dec20.mp4 \
  ~/workspace/your_files/god-molecule-leonida-living-clean-dec20.mp4 \
  ~/workspace/your_files/god-molecule-leonida-living-dec20-sheet.jpg
