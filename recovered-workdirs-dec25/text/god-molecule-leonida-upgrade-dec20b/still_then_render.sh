#!/bin/bash
cd ~/workspace/god-molecule-leonida-upgrade-dec20b
timeout 900 xvfb-run -a ~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --path godot --fixed-fps 24 --write-movie stills/f240.png -- --start=240 > still240.log 2>&1
echo "still240 exit=$? $(date +%T)"; grep recorded still240.log
timeout 900 xvfb-run -a ~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --path godot --fixed-fps 24 --write-movie stills/f400.png -- --start=400 > still400.log 2>&1
echo "still400 exit=$? $(date +%T)"; grep recorded still400.log
./render_chunks.sh
