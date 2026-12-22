#!/usr/bin/env bash
# God Molecule promo assembly — light ffmpeg only. INTERNAL proof (test voice CC BY-NC-SA).
# Usage: ./assemble_promo.sh [repo_dir]   MUSIC=/path/track.mp3 ./assemble_promo.sh
set -euo pipefail
cd "$(dirname "$0")"
REPO="${1:-repo}"
OUT=out; SEG=$OUT/seg; mkdir -p "$SEG"
DIVE="$REPO/world/god_molecule_nested/renders/god_molecule_dive.mp4"
KEVIN="$REPO/assets/characters/kevin/face_rig/renders/kevin_line01_talking.mp4"
MARS=$(find "$REPO" -name 'mars_line01_talk.mp4' | head -1)
FONT=$(fc-match -f '%{file}' 'DejaVu Sans:bold' 2>/dev/null || echo /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf)
VF="scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24,format=yuv420p"
GRADE="eq=saturation=1.15:contrast=1.06"
: > "$OUT/probe_report.txt"
for f in "$DIVE" "$KEVIN" "$MARS"; do
  [ -f "$f" ] || { echo "MISSING: $f" | tee -a "$OUT/probe_report.txt"; exit 1; }
  echo "== $f" >> "$OUT/probe_report.txt"
  ffprobe -v error -show_entries format=duration -show_entries stream=codec_type,width,height,r_frame_rate \
    -of default=noprint_wrappers=1 "$f" >> "$OUT/probe_report.txt"
done
card () { # $1=file $2=text $3=dur $4=size
  ffmpeg -y -v error -f lavfi -i color=c=black:s=1920x1080:r=24:d="$3" \
    -f lavfi -i anullsrc=r=48000:cl=stereo -t "$3" \
    -vf "drawtext=fontfile=$FONT:text='$2':fontcolor=white:fontsize=$4:x=(w-text_w)/2:y=(h-text_h)/2,fade=t=in:st=0:d=0.4,fade=t=out:st=$(awk "BEGIN{print $3-0.4}"):d=0.4,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 18 -c:a aac -shortest "$1"
}
clip () { # $1=in $2=out $3=start $4=dur $5=extra_vf $6=audio_filter
  ffmpeg -y -v error -ss "$3" -i "$1" -t "$4" -vf "$VF,$5" -af "$6" \
    -c:v libx264 -preset veryfast -crf 18 -c:a aac -ar 48000 -ac 2 "$2"
}
dur () { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
DD=$(dur "$DIVE"); KD=$(dur "$KEVIN"); MD=$(dur "$MARS")
card "$SEG/1_title.mp4" "TRIPPEDD Production Studios presents" 2 54
clip "$DIVE" "$SEG/2_dive_hook.mp4" 0 6 "$GRADE" "volume=0"   # music bed added at concat if MUSIC set
clip "$MARS" "$SEG/3_mars.mp4" 0 "$MD" "null" "loudnorm"
clip "$KEVIN" "$SEG/4_kevin.mp4" 0 "$KD" "null" "loudnorm"
clip "$DIVE" "$SEG/5_dive_climax.mp4" "$(awk "BEGIN{print $DD-6}")" 6 "$GRADE" "volume=0"
card "$SEG/6_end.mp4" "GOD MOLECULE" 2 96
printf "file '%s'\n" "$PWD"/$SEG/*.mp4 > "$OUT/concat.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$OUT/concat.txt" -c copy "$OUT/god_molecule_promo_internal.mp4"
if [ -n "${MUSIC:-}" ] && [ -f "$MUSIC" ]; then
  ffmpeg -y -v error -i "$OUT/god_molecule_promo_internal.mp4" -i "$MUSIC" \
    -filter_complex "[1:a]volume=0.25[bg];[0:a][bg]amix=inputs=2:duration=first[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -shortest "$OUT/god_molecule_promo_internal_music.mp4"
fi
ffmpeg -y -v error -i "$OUT/god_molecule_promo_internal.mp4" \
  -vf "fps=1/2,scale=320:180,tile=5x4" -frames:v 1 "$OUT/contact_sheet.jpg"
echo "DONE: $OUT/god_molecule_promo_internal.mp4 ($(dur "$OUT/god_molecule_promo_internal.mp4")s) + contact_sheet.jpg"
echo "INTERNAL ONLY — test voice CC BY-NC-SA. Real voice required before public release."
