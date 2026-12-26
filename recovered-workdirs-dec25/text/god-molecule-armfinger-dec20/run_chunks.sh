#!/bin/bash
cd /home/hatch/workspace/god-molecule-armfinger-dec20
for range in "0 128" "128 256" "256 384"; do
  set -- $range
  for try in 1 2 3; do
    START=$1 END=$2 timeout 2400 python3 render_armfinger.py && break
    echo "chunk $1-$2 try $try failed, retry"
  done
done
printf "file 'armfinger-raw-0-128.mp4'\nfile 'armfinger-raw-128-256.mp4'\nfile 'armfinger-raw-256-384.mp4'\n" > out/concat.txt
ffmpeg -y -v error -f concat -safe 0 -i out/concat.txt -c copy out/armfinger-raw.mp4
bash assemble.sh
echo CHUNKS_DONE
