#!/bin/bash
cd ~/workspace/god-molecule-godot-world-v2-dec21
G=~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64
timeout 1500 xvfb-run -a -s "-screen 0 1280x720x24" $G --path project --rendering-driver opengl3 --resolution 1280x720 -- --shots-all > shots.log 2>&1; echo shots_exit=$?
grep -E "GM_FLORA|GM_FOREGROUND|GM_PLANET|GM_SHOT|SCRIPT ERROR" shots.log
cp project/telemetry.json telemetry_shots.json
timeout 2400 xvfb-run -a -s "-screen 0 1280x720x24" $G --path project --rendering-driver opengl3 --resolution 1280x720 --write-movie proof.avi --fixed-fps 24 -- --proof-cycle > movie.log 2>&1; echo movie_exit=$?
grep -E "GM_PRESET|SCRIPT ERROR" movie.log | head -n 20
cp project/telemetry.json telemetry_proof.json
ls -lh proof.avi shot_*.png
