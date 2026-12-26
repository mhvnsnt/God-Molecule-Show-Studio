# Western Heart facing fix Dec 20 (lane C)

Owner exact only: Cape newest default rig facing Pantera, cloth collision,
arms down default, torso/shoulders fixed, Western Heart crowd/ring physics,
keep rest exact. Checked against bible
`god-molecule-ep1/cameo/CROSSOVER-BIBLE-AND-INVENTORY-DEC19.md`.

## Source truth used
- Cape rig: `god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  sha256 1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd
  (matches bible approved-perfect new default; old bent/campy rig/clips not used;
  campy walk removed, bible: option only never default).
- Pantera: `pantera/classic_V6_warpfix.glb`
  sha256 4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a (matches bible).
- Canon: Mars leaves them to fight (ship departure first 3s, as gapC chunk02).

## Facing gate (measured yaw sweep, yaw-sweep.png)
Cape front=yaw180, right=yaw270, left=yaw90. Pantera front=yaw0, right=yaw90,
left=yaw270. Old gapC Cape yaw125-150 = back/away from Pantera (the defect).
New: Cape yaw210-245 (facing Pantera, right 3/4), Pantera yaw300-335 (facing
Cape, left 3/4); wave/win both front to crowd (Cape 180, Pantera 0).

## Exact changes only (rest = gapC chunk02 beats/clips/arena)
- Facing yaws corrected as above. Same clip sequence, compressed 18s to 12s.
- Cape idle = idle_default_masc arms-down default (open + close), walk =
  walk_default_masc. No hunched/campy/bent-arm clips.
- Cape cloth: XPBD 11x8 (cape-source-cloth-dec19/cloth_retarget.py), body
  capsule collision + self + ground, gate measured every frame (gate.json).
  Cloth resets on clip change (no explosion), clip time wrapped to duration.
- Crowd: colored billboard quads replaced with pre-rendered sprites of the
  held rigged Pantera GLB (6 clip/tint variants, upper body, bobbing on tiers).
  Honest state: no held unique crowd GLB found (maxdepth-3 search); these are
  rigged-model sprites, not unique skinned crowd meshes, not 2K26 crowd.
- Ring: foreground ropes are spring-simulated (sag + impulse bounce on the
  heavy hit), fighters clamped inside ropes, spacing gate measured.
- Native 24fps, 640x360, Nosferatu t01 bed (same as gapC), title only
  "God Molecule" at end, no subtitle, no em dash.

## Animation sources exact (held GLB clips, no hand-tooled named as source)
Cape (frontfix GLB): idle_default_masc, stance_jojo_point_r7,
stance_jojo_leanback_armsfolded_r7, walk_clean_r6_clothsim,
stance_hunchforward_armsfolded_r7, walk_default_masc, wave_r7.
Pantera (classic_V6_warpfix GLB): intro_a, t3_dash_fwd, t3_light, t3_block,
t3_medium, t3_sidestep_a, t3_heavy, win_a, neutral.
Tekken 7 dnc bank not used in this scene (kept exact from chunk02; fixed reel
cape-tekken-fix-dec19 remains the Tekken proof). No WWE 2K26 clip claimed.

## Defects / honest limits
- Arena is gapC 3D geometry (checker canvas, posts, ropes, tiers, truss),
  not 2K26 arena assets; no held Western Heart arena GLB wired here.
- Shoulder helpers in held clips are not separately driven (girdle solver
  exists in pose_fix.py for authored poses; arms-down default is clean, point
  clip shoulder travel is clip-authored only).
- Cape suit grade is pinkish-white under arena grade, desaturated toward
  clean white; eye-check on sheet.
- CPU raster, vertex-cluster decimated meshes (render speed), 640x360.

## Landing
Video + before/after sheet in your_files; script/report/gate in
workspace/god-molecule-western-heart-dec20. Repo main landing = parent PR
route (no local god-molecule clone used), not claimed landed.

## Gate numbers (final render, 288 frames)
Cloth max penetration 0.00688 m, max structural stretch 1.197, frames 288.
Scene min fighter spacing 160px, max rope deflection 5.75px, ring clamp events 0.
Video 640x360 native 24fps, 12.0s, H264+AAC, decode verified.
