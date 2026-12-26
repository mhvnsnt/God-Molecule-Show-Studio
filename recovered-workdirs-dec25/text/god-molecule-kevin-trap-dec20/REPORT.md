# God Molecule Kevin top-of-shoulder / clavicle / trapezius triangles fix Dec 20

Owner exact area: TOP of shoulder above clavicle to trapezius neck-shoulder
connection. Prior B2 lane smoothed the shoulder/sleeve band and excluded the
neck center and the Arm-dominant shoulder cap; that was the wrong area and
the triangles stayed. This lane fixes the exact region. No random changes:
Mars untouched (out of this closeup frame only), Kevin voice locked and not
used here (no speech, labels only, no subtitles needed), rest pose unchanged.

## Root causes found (measured, in the exact region)
1. KEVIN_head part carries 32 stray Arm=1.0 verts at the trap ridge
   (z 0.619-0.625, |y| 0.105-0.11) plus 352 Shoulder=1.0 verts up the neck
   sides. They fly with the arm/shrug as a dashed strip above the shoulder
   line. This was the visible floating strip.
2. Body shoulder cap at the very top (z 0.60-0.626, |y| 0.098-0.178,
   2,468 verts) is Arm-dominant while trap-slope neighbours are
   Spine2/Shoulder: spike triangles along the top shoulder line, cap verts
   flying 55mm laterally arms-down.
3. Isolated Head=1.0 body verts embedded in the trap slope, Neck weight
   only ~0.1 in the neck column: head turn tore the neck-shoulder join.

## Fix (build_weights.py)
- Head part: Arm/Shoulder weight transferred to Head (top) / Neck (low) by
  height, smoothed over head-part edges z<0.66. Stray verts 384 -> 0.
- Body: authored Arm/ForeArm weight cap on the top surface (cap grows with
  lateral distance, excess to same-side Shoulder/Spine2), Laplacian
  smoothing x30 alpha 0.5 over the full neck-trap-clavicle band INCLUDING
  the cap, authored Neck/Head falloff in the neck column, cap re-applied,
  re-smooth x12. Outside the treatment band weights byte-identical to B2.
- Clavicle follow corrective kept at B2 -0.18 (swept 0/-0.10/-0.18/-0.25/
  -0.35/+0.10, -0.18 best balanced). Neck-follow corrective tested and
  rejected: head-turn stretch got worse.

## Deliverables (your_files)
- god-molecule-kevin-trap-clavicle-closeup-dec20.mp4, 10.0s, 1280x360
  (640x360 halves), 24fps, H.264+AAC silent, faststart (moov before mdat),
  decode checked, 1,359,402 B.
  sha256 e23e2e5a01a1995fea1edecfc32f00de310c427ce69035dabedfbdfaa0f4dba0
  Left BEFORE (B2 static_v2), right AFTER (static_v4), identical
  choreo/camera/env/grade, closeup on neck/shoulders: arms down, raise to
  T, lower, head turn both ways, shrug, raise with head turn, settle.
- god-molecule-kevin-trap-clavicle-sheet-dec20.jpg, matched before/after
  neck-shoulder crops at 0.5/2.75/5.5/6.8s, eye checked: before shows
  spike strip and jagged top line, after top line smooth in all four.
  sha256 2aebd8f81e1df1b39748e66d1024535aa375285e3a2015c85cb568c782ab9750

## Gate (gate.json, exact region z 0.50-0.635, |y| 0.03-0.32, cap included,
## 23,112 verts / 68,128 edges; edge stretch vs basis)
- Arms down (+B2 solver): p99 2.630 -> 1.601, p99.9 4.867 -> 2.252,
  frac>2x 0.02134 -> 0.00197, frac>3x 0.00646 -> 0.00012.
- Raise: p99 1.703 -> 1.251, p99.9 3.997 -> 1.560,
  frac>2x 0.00625 -> 0.00018, frac>3x 0.00219 -> 0.
- Head turn (yaw 0.55): p99 4.001 -> 1.639, p99.9 27.403 -> 2.292,
  frac>2x 0.03593 -> 0.00241, frac>3x 0.01666 -> 0.00012.
- Head nod: p99.9 14.843 -> 2.252, frac>3x 0.01227 -> 0.00012.
- Shrug (+0.30): p99.9 6.044 -> 1.739, frac>2x 0.01776 -> 0.00025,
  frac>3x 0.00677 -> 0.00001.
- Weight gradient exact region: mean 0.0365 -> 0.0224, p99 0.297 -> 0.118,
  p99.9 1.812 -> 0.194.
- Head-part stray Arm/Shoulder verts: 384 at weight 1.0 -> 0.
- Self-collision penetration over the 240-frame proof choreo (B2 occupancy
  method, rebuilt per weights, B2 delta schedule): max 0mm, 0 vert-frames
  >2mm before and after. B2 penetration 0 kept.

## Honest limits, not claimed
- Residual stretch remains at the extreme tail (max edge 5.03x arms-down,
  frac>2x ~0.2% in region); top line reads smooth in proof but the mesh is
  not stretch-free.
- Weights only: no geometry, texture, shirt cloth sim, or bone changes.
  Shirt still does not drape; B2 pose-space solver limits unchanged.
- Penetration gate is the B2 4mm occupancy method on every 3rd arm vert,
  sleeve root excluded, not triangle-triangle intersection.
- Landable pack in workspace/god-molecule-kevin-trap-dec20
  (build_weights.py, common.py, common2.py, choreo.py, gate.py,
  render_closeup.py, gate.json, kevin_body_weights_v4_trap.npy
  sha256 74f837b27acdb9f8cdf9b647526d46a8a0c7988f719cedec0f59b50009b78846,
  kevin_head_weights_v4.npy
  sha256 ff9813539c6278043953eb09aad1c425ef3043f04c853608ac8c4130127a8160,
  static_v4/, MANIFEST.sha256). Repo main landing is parent PR route,
  NOT claimed landed here. Episode scenes still reference B2 static_v2
  until parent swaps in static_v4.
