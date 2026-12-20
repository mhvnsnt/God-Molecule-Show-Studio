# God Molecule upgrade B2 Dec 20, Kevin self-collision exact

Read first: god-molecule-ep1/CONTEXT_AUDIT_DEC20.md. Owner confirmed defects
only: Kevin arms phase through shirt, arms down sides clip through him, shirt
lifting at shoulders jagged triangles weighting issue. No random changes.
Mars floating head canon kept (no body), double-head feature untouched (not
in this scene), Kevin voice locked Kokoro am_michael untouched, exact
subtitles, no em dash. Prior charfix lane fixed shirt weights only and said
plainly self-collision was not solver-based; this lane adds the solver.

## Deliverables (your_files)
- god-molecule-upgradeB2-kevin-selfcollision-dec20.mp4, 13.1s, 1280x360,
  24fps, H.264+AAC, faststart, decode checked, 2,453,531 B.
  sha256 0413798184fa3acdb3478ba81e121161d85ccaaf2403a48857c941bd15c469b3
  Left BEFORE (charfix static_fixed, no solver), right AFTER, identical
  choreo/framing/env/grade: arms down hold, raise to T, lower, then talking
  locked line at 5.0s with Rhubarb lip sync, Mars floating head beside him.
- god-molecule-upgradeB2-kevin-selfcollision-sheet-dec20.jpg, matched
  before/after Kevin crops at 0.5/2.75/4.6/8.0s, eye checked.
  sha256 2017b26127f7b57b12040c9be72a33198ba61be09fab07b23812b83d52f53b98

## Solver (exact, measured on skinned mesh)
- Torso/shirt occupancy volume built from posed torso surface verts
  (dominant Hips/Spine/Spine1/Spine2/Shoulder, 4mm cells, slice fill,
  EDT depth). Arm verts = dominant Arm/ForeArm/Hand/fingers, sleeve-root
  junction (|y|<0.21 basis) excluded as connected by construction.
- Per frame, per side: smallest abduction push-out delta (Arm+ForeArm
  euler comp0, 0.025 rad steps, cap 0.35) with zero arm verts inside the
  shirt volume; max-dilate temporal smoothing so transitions never dip.
  Delta max 0.25 rad both sides (arms-down), mean 0.060/0.060 rad,
  0 during raise, ~0.025 during talking gesture. deltas.npz saved.
- Shoulder jagged fix: Laplacian weight smoothing x6 alpha 0.45 restricted
  to shoulder/sleeve band (z 0.30-0.64, |y| 0.08-0.40) on top of charfix
  weights, prune/renormalize, static_v2 rebuilt (skin.bin only change).
  Clavicle follow corrective on raise: Shoulder comp0 = -0.18 x raise
  beyond relaxed (sign measured; positive sign made stretch worse and
  was rejected).

## Gate (314 frames, every 3rd arm vert, gate.json)
- Penetration BEFORE: max 6.93mm, 83,071 vert-frames >2mm, 683 >5mm,
  264/314 frames with penetration. Worst t=1.04s and 3.96-4.08s (down).
- Penetration AFTER: max 0mm, 0 vert-frames >2mm, 0 >5mm, 0/314 frames.
  Zero penetration gate PASS on measured frames.
- Shoulder band edge stretch raise: p99 1.922 -> 1.769, p99.9 4.379 ->
  2.566, frac>2x 0.00765 -> 0.00472, frac>3x 0.0022 -> 0.00039.
- Shoulder band stretch arms-down+solver: p99.9 13.435 -> 4.006,
  frac>3x 0.00508 -> 0.00347 (p99 2.279 -> 2.353, named residual).
- Weight gradient band: mean 0.0359 -> 0.0321, p99 0.685 -> 0.412.

## Honest limits, not claimed
- Pose-space solver (abduction push-out), not cloth simulation: shirt
  itself does not drape/react; arms rest just outside the shirt volume,
  arms-down reads as a slight natural A instead of pressed to his sides.
- Occupancy gate is 4mm-cell volume depth on every 3rd arm vert, sleeve
  root excluded; not a full triangle-triangle intersection test.
- Env/framing/grade unchanged from charfix/gapB3d exact-fixes order.
- Landable pack in workspace/god-molecule-upgradeB2-dec20 (render_b2.py,
  gate.py, collision.py, build_static_v2.py, deltas.npz, gate.json,
  kevin_body_weights_v2.npy, static_v2/, MANIFEST.sha256). Repo main
  landing is parent PR route, NOT claimed landed here.
