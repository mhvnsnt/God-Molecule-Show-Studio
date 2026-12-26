#!/bin/bash
set -e
cd ~/workspace/god-molecule-charfix-dec20
Y=~/workspace/your_files
# main proof wave: Kevin interaction + full back scene, exact order, no grade change
ffmpeg -y -v error -i $Y/god-molecule-charfix-kevin-dec20.mp4 -i $Y/god-molecule-charfix-back-full-dec20.mp4 \
 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 24 -c:a aac -b:a 128k -movflags +faststart \
 $Y/god-molecule-ep1-character-fix-wave-dec20-v2.mp4
# side-by-side pairs, same framing both sides, labels only on proof
mkpair(){ # before after out dur labelcrop
 ffmpeg -y -v error -i "$1" -i "$2" -filter_complex \
 "[0:v]scale=427:240,drawtext=text=BEFORE:x=8:y=6:fontsize=16:fontcolor=white:borderw=2[a];[1:v]scale=427:240,drawtext=text=AFTER:x=8:y=6:fontsize=16:fontcolor=white:borderw=2[b];[a][b]hstack[v]" \
 -map "[v]" -map 1:a? -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 24 -c:a aac -b:a 128k -movflags +faststart "$3"; }
mkpair sbs-shirt-before.mp4 sbs-shirt-after.mp4 pair-shirt.mp4
mkpair sbs-kevin-before.mp4 sbs-kevin-after.mp4 pair-kevin.mp4
mkpair sbs-back-before.mp4 sbs-back-after.mp4 pair-back.mp4
ffmpeg -y -v error -i pair-shirt.mp4 -i pair-kevin.mp4 -i pair-back.mp4 \
 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]" -map "[v]" \
 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 24 -movflags +faststart \
 $Y/god-molecule-charfix-sidebyside-dec20.mp4
# contact sheet from main wave
ffmpeg -y -v error -i $Y/god-molecule-ep1-character-fix-wave-dec20-v2.mp4 \
 -vf "select='eq(n\,120)+eq(n\,240)+eq(n\,480)+eq(n\,720)+eq(n\,960)+eq(n\,1140)',scale=426:240,tile=3x2" -vsync vfr -frames:v 1 \
 $Y/god-molecule-ep1-character-fix-wave-dec20-v2-contact.jpg
for f in $Y/god-molecule-charfix-kevin-dec20.mp4 $Y/god-molecule-charfix-back-full-dec20.mp4 $Y/god-molecule-ep1-character-fix-wave-dec20-v2.mp4 $Y/god-molecule-charfix-sidebyside-dec20.mp4; do
 echo "$f"; ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,avg_frame_rate -of default=noprint_wrappers=1 "$f"; sha256sum "$f"; done
echo ASSEMBLED
