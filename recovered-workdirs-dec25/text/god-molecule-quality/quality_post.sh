#!/bin/bash
# AAA quality post: bloom, ACES-style curve, saturation/contrast, sharpen detail, vignette, grain, chromatic edge
IN="$1"; OUT="$2"
ffmpeg -y -v error -i "$IN" -filter_complex \
"[0:v]split[a][b];[b]gblur=sigma=18,eq=brightness=0.06:saturation=1.3[bloom];[a][bloom]blend=all_mode=screen:all_opacity=0.35,eq=saturation=1.22:contrast=1.08:brightness=0.01,curves=all='0/0 0.25/0.22 0.5/0.52 0.75/0.8 1/0.98',unsharp=5:5:0.7:5:5:0.0,vignette=PI/5,noise=alls=4:allf=t+u,format=yuv420p[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 16 -preset medium -c:a copy -movflags +faststart "$OUT"
