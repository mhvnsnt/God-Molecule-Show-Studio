# God Molecule Kevin safeguard + environment quality Dec 20 2026

## 1. Kevin APPROVED / old SUPERSEDED (safeguard first)
Owner: trap/clavicle fix GOOD, save NEW Kevin only, delete/supersede old;
safeguard: verify ALL fixed stuff before supersede.
- Registry: `~/workspace/god-molecule-kevin-trap-dec20/REGISTRY_SUPERSEDE_DEC20.md`
  sha256 `d906859042f22f914f3dc59c8f3874b458fa2846d836ee348068eb2feb2d3ef1`
  APPROVED `static_v4/skin.bin` sha256
  `478a6fe8ffd6a59502ede363d007f917f59cd7860d4b7c658b2b4797d35640f0`;
  SUPERSEDED `static_v2/skin.bin` sha256
  `79b5e13ebf9dd0c0d1ddf8baaa46b29b79f3b9b0351da44181b5602f2560fd09`
  + 4 older statics named/hashed in registry. No files deleted here;
  parent lands repo deletion/supersede + repoints episode renders.
- Safeguard checklist PASS (binary compare v2 vs v4): geometry basis,
  normals, tri/cols/lv/meta/skin.json IDENTICAL; 25 shape keys/dials
  (Kevin blink_L/R, AA, OH, EE, MM, FV, smile + Mars set) IDENTICAL;
  65 bones (Kevin 53 incl jaw/eyes) + rest_inv + parts IDENTICAL;
  ONLY weight tables differ (873,597 -> 889,602 influences);
  283,048/323,966 body verts byte-identical outside trap band.
  Voice not in model: locked Kokoro am_michael untouched.
- Safeguard proof: `your_files/kevin-v4-safeguard-proof-dec20.mp4`
  640x360 12fps 6.0s decode OK sha256
  `2a9fbe33dd1fd74b39f9eb8ec4e99242239adb889cb4c295d4945798743a7035`;
  sheet `kevin-v4-safeguard-sheet-dec20.jpg` sha256
  `f31f0e46404ab789ecd54110e89708ee2be20d50f5bdc90676e8434fc619a732`
  eye-checked (AA/jaw, blink visible; other visemes subtle).

## 2. Environment: sun/god rays/atmosphere/weather restored, no flatten
Base: mountain-depth pack (real heightfield, Mars foreground exact
chunk02 performance/lip-sync/subtitles/audio kept, mountains far
background never covering Mars). Renderer: `terrain_raster2.c`
(CPU raster, chunked 3x69/68/69 frames, -O3 fast-math).
- Sun: visible disc + halo upper-left, in-scene sun direction drives
  warm diffuse; god rays: angular sky streaks + radial post rays
  occluded by terrain depth; lit fbm clouds, faint stars.
- Atmosphere/weather: height fog + aerial perspective, drifting mist
  band over shore, subtler rain, moving cloud shadows on ground,
  hemisphere violet/green ambient, ridge backscatter rim, vignette.
- Mountains: detail-normal perturbation, strata banding, broken snow
  line, valley AO — relief instead of washed flat slopes.
- Trees: REAL geometry — Poly Haven CC0 `fir_sapling` (official API,
  MD5 verified) variant A, needle geometry 156,856 tris decimated by
  vertex clustering to 1,197+40 tris, 250 clustered instances 13-24m,
  wind sway. Not crossed quads/lollipops.
- Birds: 21-bird V flock, body/tail/flapping wings, crosses frame.
- Ground: dual-scale anti-tile PBR kept (grass_path_3/forrest_ground_01
  4K CC0 + held rocky_terrain_03), moss/dry patch variation, no big
  square seams in sheet. Water: deeper violet-blue, sun glitter path.

## Deliverables (your_files, decode checked, faststart)
- `god-molecule-env-quality-dec20.mp4` side-by-side LEFT current
  mountain-depth clean | RIGHT restored/upgraded, 1280x360, 12fps,
  17.167s, same audio, sha256
  `bd5d646c66c66de8667d36a21c856f1aaa5f84fe30aef54e9d2a308e2fbe62b6`
- `god-molecule-env-quality-clean-dec20.mp4` AFTER clean 854x480,
  17.167s, sha256
  `7ee82e3d892aa7ce367a19a07691532a9d9e7fb75f3cd6bbee5b98652e9cc919`
- `god-molecule-env-quality-sheet-dec20.jpg` 3/8/13s before|after,
  eye-checked: Mars in front, mountains far, sun/rays/birds present,
  subtitles exact. sha256
  `c78ef96f37c52c7209ab23d48b019e5734bd75514e4f2f23f57922fc54dfea33`

## Flatness/atmosphere gate vs before (metrics.py, gate_metrics.json,
## frames 2/6/10/14s, before=mountain-depth clean, after=env-quality)
- saturation mean 0.463 -> 0.486 (up, no flatten)
- highlight fraction (sun/rays) 0.0058 -> 0.0135 (2.3x)
- luminance std 0.198 -> 0.198 (contrast held), p95 0.772 -> 0.782
- mean luminance 0.491 -> 0.383 (dusk depth, less washed)
- colorfulness 0.304 -> 0.252 (down: garish flat purple water/ground
  reduced — honest, not claimed as win)
- edge energy 0.054 -> 0.045 (down: softer fog/mist; Mars identical)
Eye gate is decisive: before = pale flat mountains, no sun, flat green
ground, garish water; after = sun disc+rays, cloud-lit sky, relief
mountains with snow, tree clusters, bird flock, glitter water, mist.

## Sources (lawful, named/hashed; no GTA/NMS meshes claimed)
- Poly Haven CC0 fir_sapling 1k glTF via api.polyhaven.com/files,
  MD5 verified vs API: gltf md5 `7b1a5ceae7be69954510b5a5c719b4fb`,
  bin md5 `b329143a90d95201891afc52daeb9698`, branches diff md5
  `84f1d40b80a015d65c0ded042a10765b`, twigs diff md5
  `cd218269e0b34bd1bdb48a8daf21be67` (assets/fir_sapling/).
  fir_tree_01/pine_tree_01 rejected: 478MB/949MB bins.
- Held from mountain-depth pack: grass_path_3 + forrest_ground_01 4K
  CC0, fern_02 + grass_medium_01 CC0 geometry, rocky_terrain_03 2K.
- Heightfield/mountains: mountain-depth pack seed 7771 real mesh.

## Honest defects
- CPU raster: no shadows, no normal-map detail; trees sparse-needle
  silhouettes at distance, ground mid-distance still tan-pink under
  dusk fog (greener than v1 wash, not lush), 12fps exact chunk rate.
- Sun disc is stylized large; god rays screen-space, not volumetric.
- Repo landing parent route, NOT claimed landed. No git push here.

## Landing pack (this folder)
REPORT.md, terrain_raster2.c, patch_raster.py, prep_scene.py,
composite_mars.py, metrics.py, gate_metrics.json, scene2.bin,
world2.mp4, out-after2.mp4, assets/fir_sapling/ (+ *.files.json API
records), check-world2-mid.jpg, MANIFEST.sha256.
Kevin pack additions: REGISTRY_SUPERSEDE_DEC20.md, render_safeguard.py,
kevin-v4-safeguard-proof-dec20.mp4, kevin-v4-safeguard-sheet-dec20.jpg.
