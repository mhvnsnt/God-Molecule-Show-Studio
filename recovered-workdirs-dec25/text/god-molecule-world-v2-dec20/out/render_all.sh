#!/bin/bash
cd ~/workspace/god-molecule-world-v2-dec20
export OMP_NUM_THREADS=4
for s in 20261 20262 20263 20264 20265 20266; do
  echo "SEED $s $(date +%T)"
  ./out/render planet out/raw $s 72 2>out/log_$s.txt | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p out/seg_$s.mp4
  cat out/log_$s.txt
done
echo "SPLAT $(date +%T)"
./out/render splat out/raw 72 2>out/log_splat.txt | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p out/seg_splat.mp4
cat out/log_splat.txt
echo DONE_ALL
