# God Molecule upgrade D2, Leonida LIVE in-world, Dec 20 2026

## What was wrong before (lane D)
Prior lane D shipped plates: `assemble_after.py` cropped/zoomed still plates
(`plates_after/p*.jpg`), pasted a ship sprite over them and drew 2D rain lines.
No live world, no parallax, no moving crowd/traffic in frame. The Blender scene
(`scene_leonida_textured.py`) existed but was not what shipped; its camera was
static per beat (push-in only), 4 pedestrians, 10 cars, UV facades.

## What D2 is
Live in-world render, Godot 4.7.2 gl_compatibility, native 24fps, 18.0s,
432 frames, chunk-native 640x360. Continuous traversal camera dollies through
the street (parallax against lamps, palms, crowd, traffic, towers), descending
from above rooftops to street level. Exact chunk beats kept: ship side 0-6s,
back-3/4 6-9s, straight back 9-12s, side opposite 12-18s. Title only
"God Molecule" 16.4-18.0s, exact prior audio track copied unchanged, no
subtitles in this chunk (none existed), no grade/upscale swap.

Held truth: Leonida layout only, 40,750 footprints in `leonida.npz`.
No GTA meshes or textures held or claimed. Lawful held/open assets only:
original PBR facade/storefront maps, CC0 Poly Haven asphalt_03/concrete,
held CC0 hero ship glTF, held Pond rig clones (placeholder casting, named).

## Gate counts (printed by scene, render_full.log)
- buildings_in_crop = 1891 (of 40,750 held footprints, 520m crop)
- rooftops_parapet_ac = 90 near tall roofs with parapet rims + AC units
- road_segs = 822 held road graph segments, wet triplanar asphalt + sidewalks
- crowd_rigged_walkers = 12 rigged Pond clones, bone-animated walk
  (thigh/shin/foot/upper_arm/forearm swing), both sidewalks, facing = velocity
- traffic_cars_moving = 14 cars, both lanes, head/tail emissive, wet smear
- puddles = 80 near-mirror wet discs; streetlights_point = 8 real point lights
- rain_streaks = 1400 falling streak instances, wrap loop
- Facades, storefronts, roofs, streets: PBR triplanar (box/world projection)
  diffuse + roughness (+ normal on facades), lit windows, wet coat/roughness cut

## Method notes / defects named, not hidden
- Blender Eevee route (`scene_leonida_live.py`, adapted lane D script with
  traversal camera, 16 walkers, 14 cars, triplanar facades) is in the pack but
  could not finish under parallel-lane CPU/memory load (OOM kills, load 25-40
  on 1.5 shared cores). Godot live render is what shipped.
- Ship (457,560 tris) and Pond (65,684 tris) vertex-cluster decimated for the
  live render (ship 45,482, Pond 22,290) via `decimate_gltf.py`; originals
  untouched in their held homes. Ship glTF embedded camera removed (it was
  hijacking the render camera). Backdrop/black nodes dropped.
- Crowd is Pond placeholder casting, same as lane D; final casting is owner call.
- Roofs read green-brown wet concrete; facade windows are lit but stylised,
  not GTA-class. This is a live-world proof chunk, not final quality.
- Godot editor import hung/OOM under load; assets load at runtime
  (Image/GLTFDocument), no import step needed to re-render.

## Files
- Side-by-side playable: `~/workspace/your_files/god-molecule-upgradeD2-leonida-live-dec20.mp4`
  (left = prior plate chunk, right = D2 live, same 18s/audio)
- Sheet: `~/workspace/your_files/god-molecule-upgradeD2-leonida-live-sheet-dec20.jpg`
- Pack: `~/workspace/god-molecule-upgradeD2-dec20/` (godot project, data,
  decimator, Blender live script, assemble.sh, logs, beat stills)
- Re-render: `xvfb-run -a Godot --path godot --resolution 640x360
  --fixed-fps 24 --write-movie $PWD/frames/frame.png` then `assemble.sh`

## Landing state
Landable pack ready in workspace. NOT claimed on origin/main: no repo push
verified this lane. Parent to land (fewest taps, batched) and verify.
