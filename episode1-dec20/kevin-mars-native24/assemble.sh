#!/bin/bash
# Assemble native24 proof: Kevin locked Kokoro line first sentence at 1.2s,
# exact subtitle (clean text, no strip, no em dash), faststart small MP4.
# Plus side-by-side vs the 12fps Kevin proof (first 12s, labelled).
set -e
D=/home/hatch/workspace/god-molecule-native24-kevin-mars-dec20
Y=/home/hatch/workspace/your_files
WAV=/home/hatch/workspace/god-molecule-wave4c/work/kevin_am_michael_16k.wav
cat > $D/out/subs.ass <<'ASS'
[Script Info]
ScriptType: v4.00+
PlayResX: 854
PlayResY: 480

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,DejaVu Sans,30,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,26

[Events]
Format: Layer, Start, End, Style, Text
Dialogue: 0,0:00:01.30,0:00:05.80,Sub,Hey. Hi. I'm Kevin. I live in here now.
ASS
ffmpeg -y -v error -i $D/out/native24-raw.mp4 -ss 0 -t 4.75 -i $WAV \
  -filter_complex "[0:v]ass=$D/out/subs.ass[v];[1:a]aresample=48000,adelay=1200|1200,apad,atrim=0:12[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 128k -movflags +faststart -t 12 \
  $Y/god-molecule-kevin-mars-native24-dec20.mp4
# Side by side: BEFORE 12fps (top, first 12s) / AFTER native 24fps (bottom)
ffmpeg -y -v error -t 12 -i $Y/god-molecule-kevin-fullanim-dec20.mp4 \
  -i $Y/god-molecule-kevin-mars-native24-dec20.mp4 \
  -filter_complex "[0:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='BEFORE 12fps Kevin proof':x=10:y=8:fontsize=20:fontcolor=white:borderw=2[v0];[1:v]scale=640:360,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='AFTER native 24fps Kevin + Mars':x=10:y=8:fontsize=20:fontcolor=white:borderw=2[v1];[v0][v1]vstack=inputs=2[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 128k -movflags +faststart -t 12 \
  $Y/god-molecule-kevin-mars-native24-sidebyside-dec20.mp4
cp $D/out/contact.jpg $Y/god-molecule-kevin-mars-native24-contact-dec20.jpg
ls -lh $Y/god-molecule-kevin-mars-native24*
