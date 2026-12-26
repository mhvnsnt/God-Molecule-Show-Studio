#!/bin/bash
set -e
cd ~/workspace/god-molecule-upgradeD2-dec20
# exact audio from prior lane D chunk (music/title timing unchanged, no subtitles in chunk)
ffmpeg -y -v error -framerate 24 -i frames/frame%08d.png \
  -i ~/workspace/your_files/god-molecule-leonida-textured-after-laneD-dec20.mp4 \
  -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart live_only.mp4
# side-by-side: BEFORE = left half of prior before/after (plate chunk), AFTER = D2 live
ffmpeg -y -v error -i ~/workspace/your_files/god-molecule-leonida-before-after-laneD-dec20.mp4 \
  -i live_only.mp4 -filter_complex \
  "[0:v]crop=640:360:0:0,scale=640:360[before];[1:v]scale=640:360[after];[before][after]hstack=inputs=2[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
  -c:a copy -shortest -movflags +faststart \
  ~/workspace/your_files/god-molecule-upgradeD2-leonida-live-dec20.mp4
# contact sheet: 4 beats side-by-side rows
ffmpeg -y -v error -i ~/workspace/your_files/god-molecule-upgradeD2-leonida-live-dec20.mp4 \
  -vf "select='eq(n\,72)+eq(n\,180)+eq(n\,252)+eq(n\,360)',scale=854:240,tile=1x4" \
  -frames:v 1 ~/workspace/your_files/god-molecule-upgradeD2-leonida-live-sheet-dec20.jpg
ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 ~/workspace/your_files/god-molecule-upgradeD2-leonida-live-dec20.mp4
ls frames/*.png | wc -l
