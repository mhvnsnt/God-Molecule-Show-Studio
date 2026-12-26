#!/bin/bash
cd ~/workspace/god-molecule-leonida-upgrade-dec20b
for f in 72 240 400; do
  echo "still $f $(date +%T)"
  timeout 900 xvfb-run -a ~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --path godot --fixed-fps 24 --write-movie stills/f$f.png -- --start=$f > still$f.log 2>&1
  echo "still $f exit=$? $(date +%T)"; grep recorded still$f.log
done
