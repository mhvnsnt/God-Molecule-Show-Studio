#!/bin/bash
cd ~/workspace/god-molecule-world-v2-dec20
export OMP_NUM_THREADS=1
for s in 20261 20262 20263 20264 20265 20266; do
  ( ./out/render planet out/raw $s 36 2>out/log_$s.txt | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p out/seg_$s.mp4; echo "done $s $(cat out/log_$s.txt)" ) &
done
wait
./out/render splat out/raw 36 2>out/log_splat.txt | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p out/seg_splat.mp4
echo "done splat $(cat out/log_splat.txt)"
echo DONE_ALL
