set -e
D=~/workspace/god-molecule-upgradeB2-dec20
Y=~/workspace/your_files
cat > $D/subs.ass << 'ASS'
[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 360

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,DejaVu Sans,26,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,2,40,40,18
Style: Lab,DejaVu Sans,24,&H00FFFFFF,&H00000000,&H00000000,-1,1,2,1,8,40,40,12

[Events]
Format: Layer, Start, End, Style, Text
Dialogue: 0,0:00:00.10,0:00:13.00,Lab,BEFORE                                                                 AFTER
Dialogue: 0,0:00:05.00,0:00:08.80,Sub,Hey. Hi. I'm Kevin. I live in here now.
Dialogue: 0,0:00:08.80,0:00:13.05,Sub,It's honestly not bad. The rent is zero and the view is mostly thoughts.
ASS
ffmpeg -y -v error -i $D/b2-before-video.mp4 -i $D/b2-after-video.mp4 \
  -i ~/workspace/god-molecule-wave4c/work/kevin_am_michael_16k.wav \
  -filter_complex "[0:v]scale=640:360[l];[1:v]scale=640:360[r];[l][r]hstack,ass=$D/subs.ass[v];[2:a]aresample=48000,adelay=5000|5000,apad,atrim=0:13.1[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 128k -movflags +faststart -t 13.1 \
  $Y/god-molecule-upgradeB2-kevin-selfcollision-dec20.mp4
# contact sheet: matched beats before/after + Kevin crops
for t in 0.5 2.75 4.6 8.0; do
  ffmpeg -y -v error -ss $t -i $D/b2-before-video.mp4 -frames:v 1 $D/sheet_before_$t.jpg
  ffmpeg -y -v error -ss $t -i $D/b2-after-video.mp4 -frames:v 1 $D/sheet_after_$t.jpg
done
ffmpeg -y -v error \
  -i $D/sheet_before_0.5.jpg -i $D/sheet_after_0.5.jpg -i $D/sheet_before_2.75.jpg -i $D/sheet_after_2.75.jpg \
  -i $D/sheet_before_4.6.jpg -i $D/sheet_after_4.6.jpg -i $D/sheet_before_8.0.jpg -i $D/sheet_after_8.0.jpg \
  -filter_complex "[0:v]crop=430:480:424:0,scale=320:357[a];[1:v]crop=430:480:424:0,scale=320:357[b];[2:v]crop=430:480:424:0,scale=320:357[c];[3:v]crop=430:480:424:0,scale=320:357[d];[4:v]crop=430:480:424:0,scale=320:357[e];[5:v]crop=430:480:424:0,scale=320:357[f];[6:v]crop=430:480:424:0,scale=320:357[g];[7:v]crop=430:480:424:0,scale=320:357[h];[a][b][c][d][e][f][g][h]xstack=inputs=8:layout=0_0|320_0|640_0|960_0|0_357|320_357|640_357|960_357" \
  -frames:v 1 $Y/god-molecule-upgradeB2-kevin-selfcollision-sheet-dec20.jpg
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1 $Y/god-molecule-upgradeB2-kevin-selfcollision-dec20.mp4
ffmpeg -v error -i $Y/god-molecule-upgradeB2-kevin-selfcollision-dec20.mp4 -f null - && echo DECODE_OK
sha256sum $Y/god-molecule-upgradeB2-kevin-selfcollision-dec20.mp4 $Y/god-molecule-upgradeB2-kevin-selfcollision-sheet-dec20.jpg
