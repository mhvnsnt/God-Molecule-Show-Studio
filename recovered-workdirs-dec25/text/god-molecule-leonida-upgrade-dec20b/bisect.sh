#!/bin/bash
cd ~/workspace/god-molecule-leonida-upgrade-dec20b
for v in "lite:--noprobe --noglow --noshadow --noatmo --nodetail" "full:"; do
  name=${v%%:*}; flags=${v#*:}
  mkdir -p stills_$name
  echo "== $name $flags $(date +%T)"
  timeout 600 xvfb-run -a ~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --path godot --resolution 640x360 --fixed-fps 24 --write-movie stills_$name/f.png -- --start=240 $flags > still_$name.log 2>&1
  echo "== $name exit=$? $(date +%T)"; ls stills_$name
done
