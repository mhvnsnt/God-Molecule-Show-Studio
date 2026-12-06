# God Molecule — Mars hair physics (proper v2 + hair)

Plain-terms version of what was done, what was measured, what failed
along the way and got fixed, and what is still not perfect. Blender
5.2.4 LTS, headless. Workspace only, no push, no mouth/eye changes,
no Scene 001 re-render.

## Starting point (measured, not assumed)

`MARS_proper_v2.blend`: the dreads are part of the single 161,528-vert
statue mesh, fused to the scalp. Six single dread bones
(`dread_T/L/R/BL/BR/B`, all children of `head`), each region weighted
a flat 0.4 to its bone and 0.6 to `head`. No constraints, no physics.
The v2 proof clip's dread sway was one rigid bone rotation per region
with hand-set lag — the baseline to beat.

## Why NOT cloth (decided, not forced)

Cloth simulation is the wrong tool for this mesh:

- The dreads are not a separate object — they are fused to the scalp
  and face in one mesh. Cloth on the whole head would simulate the
  face too, and would fight the armature modifier and deform the
  mouth/eye cuts Marquis just approved.
- Cutting the dreads out into their own cloth object would mean
  face-delete cuts through the mesh — not allowed on this job.
- The dreads are thick fused locks, not a sheet of cloth; cloth wants
  thin surfaces and would need pinning at every scalp root anyway.

What fits instead is the industry-standard approach for mesh hair on
a head: **spring-bone (jiggle-bone) secondary motion** — bone chains
with weights graded along each strand, driven by a real
spring-damper simulation. That is what this job does. It is NOT cloth
physics and is not presented as such.

## What was built (`MARS_proper_v2_hair.blend`)

`scripts/build_hair.py` — chains + weights only, no animation:

- One child tip bone per region (`dread_X_tip`), so each region is
  now a 2-bone chain: root bone (the original) + tip bone. Tip bones
  point along the strand fall direction, measured from the mesh:
  side/back dreads point down along the hanging strands; the top cap
  points up-back along the cap. Tip bone heads sit mid-strand, tails
  near the tips.
- Weights re-graded along each strand (t = distance down the strand
  from the scalp anchor, 0 at the roots, 1 at the tips): roots keep
  the v2 weights (head 0.6 / root bone 0.4, so nothing can detach
  from the scalp); tips go to 100% tip bone; smooth blend between.
  62,945 dread verts re-weighted. Total weight per vert still sums
  to 1.
- Safety check in the script: zero verts carry both jaw and dread
  weights, so the mouth rig cannot be affected by the re-weighting.
- 18 bones total now (12 + 6 tip bones). Everything else untouched:
  same 14 objects, same shape keys, same jaw/eye bones, same drivers.

Rest-pose check (measured): the hair file at rest is identical to
the v2 file — max vertex displacement 0.0001 mm over all 161,528
verts. The rest stills also match the v2 stills pixel-for-pixel
within Cycles noise (mean pixel difference 0.75 out of 255).

## The movement (`MARS_proper_v2_hair_clip.blend`)

`scripts/bake_hair_clip.py` — head performance + spring bake:

- Head performance, 96 frames @ 24 fps (4 s): turns left 18°,
  then right 18°, back to centre, plus a nod down 10° and up 6°.
  Jaw stays closed, eyes forward — the eye/mouth rig is not animated
  or changed.
- Spring-damper simulation, one per dread bone per axis (pitch +
  yaw): angle'' = -k·angle - c·angle' - gain·(head angular
  acceleration). The acceleration is sampled from the actual
  keyframed head motion, not guessed. Root segments are stiff
  (k=200, peak lag ~3.3°), tip segments soft (k=90, peak lag
  ~8–12°), so each strand bends: roots follow the head, tips trail,
  overshoot past the stop, then settle. Gains auto-scale from the
  measured acceleration peaks (pitch 3.49, yaw 12.72 rad/s²).
- The lag is baked as bone-local rotation keyframes only — no
  location keyframes, so bone heads ride exactly on their parents
  and nothing can translate away from the head. Every dread keyframe
  comes out of the spring integration; nothing on the dreads is
  hand-keyframed.

Measured from the deformed mesh (tip-centroid tracking,
`scripts/measure_hair.py`):

- While the head is turning fast, dread tips trail where they would
  be if rigidly attached by up to ~20 mm.
- After the head stops (frame 68, head back at centre), the tips are
  still 8–20 mm off rest — the overshoot — then decay to 3–8 mm by
  frame 76, 1–4 mm by frame 84, ~1 mm by frame 95. They keep moving
  after the head stops, then settle. Not frozen, not jittery.
- No detachment, no explosion: the largest tip offset anywhere in
  the clip is ~21 mm.

## The v1 bake bug (found by measuring, fixed, file discarded)

The first bake set each dread bone's full armature-space matrix with
the lag rotation applied about the world origin instead of about the
bone. That moved bone heads by up to ~70 mm and made tip centroids
swing up to ~110 mm with the head at rest. The measurement caught
it; that clip file was thrown away and re-baked with the lag applied
as bone-local rotations only (orientation, no translation). The
numbers above are from the corrected bake.

## Visual gate (looked at, not just measured)

Cycles stills in `renders/`, 960×720:

- `hair_rest_front`, `hair_rest_threequarter` — at rest, identical
  to the v2 stills. Dreads hang naturally on both sides, nothing
  floating, mouth closed as in v2.
- `hair_swing_front` (frame 28), `hair_swing_threequarter`
  (frame 50) — mid-turn: head turned, dreads trailing behind the
  turn, tips swung out from the head. Roots stay attached at the
  scalp, no clipping through the face or neck, no kinks.
- `hair_swing_back` (frame 28) — from behind: the long back strands
  lean with the turn as one mass, tips swung to the side. A faint
  horizontal band across the strands mid-length is a pre-existing
  texture/remesh seam, not from this job.
- `hair_overshoot_front` (frame 68) — head already back to centre,
  dreads still mid-swing (the overshoot is mostly forward/back, so
  it reads subtly from the front; it is clearest in the clip).
- Clip: `renders/mars_hair_proof.mp4` (96 frames @ 24 fps, Cycles
  16 sp, 480×270), frames in `renders/hair_clip_frames/`. Eevee
  was tried first and fails headless on this machine (no GPU/EGL),
  so the clip is Cycles, same as the v2 proof clip.
- Clip frames checked: dreads follow the head turns with a visible
  lag, swing past centre when the head stops, and settle — no
  detaching, no face/neck clipping, no jitter, no frozen poses.

## Deliverables

- `MARS_proper_v2_hair.blend` — rigged head + dread chains, saved
  at rest (jaw_open 0). Use this as the new base for hair work.
- `MARS_proper_v2_hair_clip.blend` — same + the baked 96-frame
  head-turn performance.
- `HAIR_METHOD.md` (this file). Scripts + logs in `scripts/`:
  `build_hair.py`, `bake_hair_clip.py`, `measure_hair.py`,
  `render_hair_stills.py`, `render_hair_clip.py`,
  `build_hair_log.json`, `bake_hair_log.json`,
  `measure_hair_log.json`.
- Renders in `renders/`: `hair_rest_front`,
  `hair_rest_threequarter`, `hair_swing_front`,
  `hair_swing_threequarter`, `hair_swing_back`,
  `hair_overshoot_front`, `mars_hair_proof.mp4`,
  `hair_clip_frames/`.

## Still not done / honest list

- All six regions share the same spring settings, so the lag timing
  is uniform — the strands differ in shape and direction, but they
  all swing on the same beat. Per-region tuning (softer back dreads,
  stiffer top cap) would make it less uniform.
- The overshoot is mostly a forward/back swing, so it reads subtly
  from the front view; the 3/4 and back views show it best.
- The strands bend at one point mid-strand (2-bone chain). A
  3-bone chain would curl more smoothly, but the strands are short
  and the graded weights already spread the bend.
- The faint horizontal seam band across the back strands is a
  pre-existing texture/remesh flaw from proper_v1, not fixed here.
- Hair is still the fused statue mesh — true strand-by-strand cloth
  or hair curves would need the dreads separated into their own
  geometry, which is a bigger rebuild, not this job.
- No Scene 001 re-render, nothing pushed to GitHub. Eyes/mouth
  untouched (blink/eye work belongs to the separate eye job; the
  both-lids-move correction is noted for that job, not done here).
