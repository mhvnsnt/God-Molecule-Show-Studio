# God Molecule Promo REDO — real 3D rig performance (2026-12-19)

**Status: v1 SUPERSEDED (oral defect, below); v2 PENDING OWNER VERDICT.** This cut replaces the wave4D promo
(NOT APPROVED, unapproved draft concept only — see
`docs/APPROVAL_REGISTRY.md`). Nothing here claims approval; the owner
judges this cut. Judged under `docs/REAL_3D_MODEL_PERFORMANCE_GATE.md`.

## What this is
Mars L1–L4 owner-recorded voice (mastered sequence, 116.45s, −14.13 LUFS)
performed on the **real Mars 3D rig** (wave4A build base) in the real
dive world, 854×480, 24fps, 2867 frames, 119.45s with title tail.
Kevin appears on his real rig (thoughts/ideas beat + fears loom beat,
head/torso framing; Kevin shirt gate still FAIL, unchanged). Kevin voice
lock (Kokoro `am_michael`) untouched — Kevin does not speak in the promo.
Mars voice = owner recorded lines, never TTS.

## Method (no 2D cutout, no fake blink, no plate warp)
1. **Rig extraction (Blender 5.3.1, once):** evaluated-rest geometry,
   shape-key deltas (blink_L/R, AA, OH, EE, MM, smile, tongue_up),
   vertex weights, bone rest matrices, per-loop colours sampled from the
   real materials/textures — for Mars (9 parts, 185,099 verts, 367,829
   tris) and Kevin (8 parts, 389,329 verts).
2. **Validated numpy/C skinning:** FK pose matrices + linear blend
   skinning + shape deltas reproduce Blender's evaluated mesh.
   Gate: max vertex error **0.22 mm** (Mars head; oral/eye parts 0.0 mm)
   across two posed test frames (jaw+AA+blink+tongue+head/eye/dread
   rotations); Kevin max 0.14 mm (body corrective-smooth not replicated).
   Pose-matrix error < 1e-7. Head bone local axes proven by axis test
   (x=pitch, y=yaw, z=roll) before transfer.
3. **Performance:** Rhubarb cues (459, offsets L1 0 / L2 23.95 / L3 57.7 /
   L4 91.3) → cue→pose map from `perform_line.py` (A MM.8, B EE.45+jaw.08,
   C EE.35+AA.3+jaw.25, D AA.8+jaw.5, E OH.7+jaw.25, F OH1+jaw.08,
   G MM.35+EE.3, H EE.3+AA.25+jaw.2+tongue_up.8, X rest), 60ms
   coarticulation smoothing, jaw driver 15° + location drop, seeded
   blinks every 2.6–4.8s (real lid geometry), head float + audio-RMS
   nods, look-around eye/head targets per beat, saccades, dread spring
   bones (k120 c9, gravity sag) driven by head angular acceleration.
4. **Render:** custom C rasterizer (z-buffer, 3-light rig, geometry-alpha
   feathered composite over graded dive-world frames — no black-key
   edges, no square window), camera per beat (front / three-quarter /
   push-in / pull-back / profile look-backs), 13+ scene beats reusing
   wave4D beat/grade table only. Subtitles (36, from promo timeline) +
   title burned in post. Sequence audio as mastered.

## Gates checked by eye (contact sheets, per line)
- Blink: lid geometry closes over glowing eyes, no white at peak,
  reopens clean (frames 125/127/129, 2692/2694/2696).
- Visemes distinct: AA open with teeth/tongue interior, OH, EE, MM
  closed; jaw travel visible; sync spot-checked against cue frames.
- Dreads travel with head turns (spring lag), no rigid helmet.
- Kevin: real rig, arms down/gesture, blink, head sway; torso framing
  on loom (shirt gate FAIL not hidden, just not featured).
- No square crop window, no black-key fringe; geometry alpha only.

## Known limits (honest)
- Software rasterizer shading (per-vertex, 3 lights), not Eevee/Cycles;
  no shadows/AO. Mars blue grade is his material under this light rig.
- Dive background itself contains nested Mars/Kevin figures (the dive
  world); foreground performance is the real rig, background is graded
  down. This is the infinite-nesting world, not a plate substitution.
- Kevin body corrective-smooth modifier not replicated in skinning
  (≤0.14mm in test pose; arm poses from wave4A world-axis method
  converted to channel eulers).
- Eyes are emissive white slits by design on this rig; blink reads via
  lid closure.

## Files
- Proof: `god-molecule-promo-real3d-dec19.mp4` (sha256 in manifest below,
  delivered to owner; repo copy under `promo/` if size allows, else
  manifest + rebuild route here).
- Code: `promo/redo-real3d-dec19/` (extract.py, rig.py, performance.py,
  render.py, raster3.c, prep_static.py, prep_skin.py, kevin_poses.py).
- Inputs: wave4A blends (`mars_wave4a_final.blend`, `kevin_wave4a.blend`),
  wave4D mastered audio + Rhubarb cues + dive frames + promo timeline.

## Manifest
- `god-molecule-promo-real3d-dec19.mp4`: 119.46s, 854×480, 24fps, 2867 frames,
  60,993,746 bytes, sha256 `7b2a5b466153fcfc45a60115dec3870a46a62df68effa2480632d84136d6f724`.
  Delivered to owner as proof file; binary not pushed via connector
  (UTF-8 snapshot limit) — rebuild route is the code in
  `promo/redo-real3d-dec19/` + wave4A blends + wave4D audio/cues/dive.

## v2 oral-rig fix (2026-12-19, owner defect 14:07/14:17 CST)
Owner: teeth/gums/tongue floated horizontally, poking/clipping out of
cheeks on each side on every head turn. Root cause: Mars oral parts are
both bone-parented and armature-weighted; renderer applied both transforms
(double head/jaw; up to 514mm displacement at gate extremes). v1 gate
compared against Blender evaluated mesh, which double-transforms too.
Fix: single deform path in `prep_skin.py`/`rig.py` (upper oral rigid head,
lower oral/tongue rigid jaw=head+jaw driver, sock blended, eyes parent-only).
Gate `oral_gate.py` PASS: 67 poses both yaw directions, rigid deviation
0.0001mm, cheek margins L145mm/R160mm, zero cheek clip; gate sheet
eye-checked at yaw/pitch extremes. Proof v2:
`god-molecule-promo-real3d-v2-dec19.mp4` 119.46s 854x480 24fps 2867f
66,310,565 bytes sha256
`3b6ce7c5ceb146e825dfab0637944c0524cdfe4b21c772aeb87298f900af2a43`
(binary delivered to owner, not snapshot-pushed; rebuild route as v1).
