#!/bin/bash
set -e
cd ~/workspace/god-molecule-promo-redo/work
true
ffmpeg -y -v error -f concat -safe 0 -i seg/concat.txt -c copy seg/video_only.mp4
mkdir -p ~/workspace/your_files
ffmpeg -y -v error -i seg/video_only.mp4 \
  -i ~/workspace/god-molecule-wave4d/work/mastered/mars_promo_sequence_mastered.wav \
  -vf "ass=promo.ass" -map 0:v -map 1:a -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart \
  ~/workspace/your_files/god-molecule-promo-real3d-dec19.mp4
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of default=noprint_wrappers=1 ~/workspace/your_files/god-molecule-promo-real3d-dec19.mp4
sha256sum ~/workspace/your_files/god-molecule-promo-real3d-dec19.mp4
