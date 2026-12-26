#!/bin/bash
set -x
cd ~/workspace/god-molecule-godot-world-v2-dec21
G=~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64
xvfb-run -a -s "-screen 0 1280x720x24" $G --headless --import --path project > import.log 2>&1; echo import_exit=$?
timeout 1800 xvfb-run -a -s "-screen 0 1280x720x24" $G --path project --rendering-driver opengl3 --resolution 1280x720 -- --shots-all > shots.log 2>&1; echo shots_exit=$?
grep -E "GM_|ERROR|SCRIPT" shots.log | head -n 60
