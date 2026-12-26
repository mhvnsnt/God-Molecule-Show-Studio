# God Molecule mountain depth + ground/plants exact fix Dec 20

Owner defects: mountains top layer covering Mars head (Mars mid/foreground,
mountains far background), mountain pictures/composite plates instead of
real assets, low quality lighting, A2 regression flat boring vs before
colorful atmosphere, ground/plants low-poly big square texture seams.

## Deliverables (your_files)
- god-molecule-mountain-depth-dec20.mp4 side-by-side BEFORE chunk02-systems
  (mountain strip band covering Mars) | AFTER, 1280x360, 17.167s, 12fps,
  decode OK, faststart, sha256
  8db172a67a472ef1a80a38c210ee5019cdb60b72f11934aecc50e138534b175b
- god-molecule-mountain-depth-clean-dec20.mp4 AFTER clean 854x480,
  17.167s, decode OK, sha256
  2e7f3ba75a85177ff0b44d15b516014d2758ba184a2dfb95ccc1ba921ce9960b
- god-molecule-mountain-depth-sheet-dec20.jpg contact 60/120/180 eye-checked:
  Mars fully in front, mountains far background, no band over head.

## What was done
- Exact Mars performance/lip-sync/subtitles/audio from gapA3d chunk02 kept;
  only background replaced. Mars rasterized in front of world frames, depth
  order guaranteed; foreground rain over both.
- Real 3D heightfield mesh (160x160 grid, 50,562 tris, ridged fbm +
  thermal talus erosion, seed 7771), mountains at depth 250-480m, snow
  caps, camera traversal dolly/pan parallax (mountains slow, shore fast).
- Ground PBR triplanar/dual-scale anti-tile, mipmapped: Poly Haven CC0
  grass_path_3 4K + forrest_ground_01 4K pulled via official API Dec 20,
  MD5 verified vs API (assets/), held rocky_terrain_03 2K CC0 for rock
  triplanar. Two scales blended by large noise, no visible tiling/seams
  in sheet; height/slope/snow blends.
- Plants real geometry instanced: Poly Haven CC0 fern_02 + grass_medium_01
  glTF 2K pulled via API, MD5 verified, 1,644 instances of actual
  frond/blade meshes with UV PBR diffuse. No low-poly procedural plants.
- Violet water animated, birds far background, rain volume streaks,
  violet-pink sky/sun glow/fog/saturation restoring before atmosphere
  color/depth, upgraded above plate (real depth, parallax, textured).
- Renderer: custom C terrain rasterizer (terrain_raster.c) after Blender
  Eevee and Godot llvmpipe routes proved too slow/OOM under shared load;
  Godot scene + Blender scene saved in folder as reusable routes.

## Honest sources / not claimed
- No GTA VI / No Man's Sky / WWE 2K26 assets pulled or claimed; those are
  quality standards. Lawful CC0 Poly Haven assets named above are the
  actual pulled material. Held Leonida/GTA material unchanged.
- Defects: CPU raster shading simpler than Eevee/Godot PBR (no normal-map
  detail, no shadows), plants small at distance, ground mid-distance
  softer than 4K source due mip sampling, 12fps exact chunk rate.
- Repo main landing parent PR route, not claimed landed.
