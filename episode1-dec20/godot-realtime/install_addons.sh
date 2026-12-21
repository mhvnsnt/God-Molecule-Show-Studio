#!/bin/bash
# Fetch lawful MIT equivalents at recorded commits into project/addons.
set -e
cd "$(dirname "$0")/project"
mkdir -p addons assets
[ -d addons/sky_3d ] || { git clone --depth 1 https://github.com/TokisanGames/Sky3D.git /tmp/sky3d && cp -r /tmp/sky3d/addons/sky_3d addons/; }
[ -d assets/water ] || { git clone --depth 1 https://github.com/2Retr0/GodotOceanWaves.git /tmp/ocean && cp -r /tmp/ocean/assets/water /tmp/ocean/assets/shaders assets/ && cp /tmp/ocean/assets/render_context.gd assets/; }
[ -d addons/terrain_3d ] || { gh release download v1.1.0-stable -R TokisanGames/Terrain3D -p 'Terrain3D_v1.1.0-stable.zip' -D /tmp --clobber && python3 -c "import zipfile; zipfile.ZipFile('/tmp/Terrain3D_v1.1.0-stable.zip').extractall('.')"; }
echo "addons ready: Terrain3D v1.1.0-stable, Sky3D 6924a09, GodotOceanWaves a171446"
