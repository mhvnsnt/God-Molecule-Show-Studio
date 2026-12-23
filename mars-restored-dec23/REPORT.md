# Mars rig RESTORED — dread physics only (Dec 23, 2026)

Candidate NOT APPROVED, pending owner verdict. Episode 1 untouched.
This pack SUPERSEDES the held Dec 23 dread pack (`mars-dread-rig-dec23/`,
never landed): that pack is held/replaced by this corrected one, do not land it.

Mars floating head only, no body, cobalt skin, indigo dreads, glowing white
eyes, forehead symbol portal. Double-head background kept as the canon
thought-projection feature in the proof.

## Perfect prior talk rig restored (exact version)
- `MARS_rig_v2` extract `mars_rig.npz` (Dec 19 promo-redo / wave4A rig),
  sha256 `431c8000dc4e2cd2d528f62f290fecd1098086178f87461d5f56b29d7cf81e93`.
- Head+dreads 161,528 verts / 322,615 tris; eyes/teeth/gums/tongue/mouth-sock;
  keys blink_L/R, AA/OH/EE/MM/smile, tongue_up/out + 8 gnm tongue keys;
  12 bones root/neck/head/jaw/eye.L/eye.R + 6 dread bones.
- Prior jaw driver restored verbatim: `rotation_euler.x = jaw_open * 0.261799`,
  `location.z = -0.045 * jaw_open`. Mars voice remains owner-recorded, never TTS.

## Root cause of the dread-proof regression (measured)
1. **Mouth/jaw weird — jaw rotated the wrong way.** The dread bake replaced the
   prior driver with a world-X rotation `-0.30*jaw_a` and no location drop.
   Chin displacement vs prior: prior jaw_open 0.6 moves chin DOWN 50.2 mm;
   dread bake jaw_a 0.65 moves chin UP 72.7 mm (jaw_a 0.85: up 96.9 mm),
   plus a hard-switched 0.85 viseme stacked on top. Jaw was closing into the
   head while visemes opened the lips.
2. **Forehead indentations — the delivered proof/rig was a decimated proxy.**
   The dread `.blend`/GLB shipped the 49,006-vert / 98,689-tri 9 mm-cluster
   proxy (the full-res `_full.blend` was never in the pack). Forehead verts
   displaced mean 3.10 mm / p95 5.26 mm / max 7.39 mm from the prior surface;
   mouth/jaw mean 3.11 mm / max 8.01 mm. Workbench cavity shading
   (ridge 1.5) on that clustered mesh accentuated the dents.
3. **Hairline step.** Boundary hair verts (1,420, touching skin) carried mean
   0.82 / max 0.95 dread weight against 0.0 on the adjacent skin verts, so
   lagging clumps dragged the hairline away from the forehead skin.
4. **Pink tint band.** Vertex colour was re-baked with a hair/skin split
   (hair x[2.4,0.55,1.7], skin x[0.5,0.85,1.75], clipped) — the pink/blue
   banding across the dreads and hairline. Prior hair/skin colour is the same
   cobalt (medians (0.001,0.045,0.402) vs (0.001,0.042,0.386)).
5. Weights were also quantised to 0.01 in vertex groups (jaw-weight error up
   to 0.005, 376 jaw verts dropped at <=0.005).

Non-hair weights in the dread lane were in fact near-exact (max diff 0.0005,
237 verts) — the regression came from the proxy mesh, jaw sign, tint bake and
boundary weights, not from face weight edits.

## Restore (only hair/dread physics changed)
- Full-res prior mesh/keys/colours byte-exact from the extract above; no proxy
  anywhere in the deliverable or proof face; cavity shading off.
- Non-hair verts: head/jaw weights copied exact, zero dread weight.
- Hair: 18 azimuth clumps x 3-bone chains (54 dread bones, 60 total) with
  verlet spring-bone sim (root pinned, distance constraints, gravity, inertia,
  shape spring, ellipsoid head collision), weights confined by geodesic
  distance from the hair/skin boundary: dread weight is 0 at the boundary,
  welds in over 55 mm, prior 0.40 baseline at roots, up to ~0.61 only at low
  tips far from the boundary. Front/high hair (forehead hairline) dread
  weight mean 0.29, max 0.40 — forehead skin cannot indent.
- Vertex colour: prior exact in `Col_prior_exact`; display attribute is one
  uniform gamma for every vert, no hair/skin tint split, no pink band.
- Talk: prior jaw driver only, jaw_open 0..0.55 smooth, visemes crossfaded
  <=0.75, blink exact keys. Authored cycle only (no owner audio in this lane).

## Identity gates (measured)
- Non-hair verts 98,583: changed head/jaw weights **0**, max diff **0.0**,
  dread weight max **0.0**. Forehead ROI 6,282 verts changed **0**;
  mouth/jaw ROI 13,680 verts changed **0**.
- Boundary hair 1,420 verts: dread weight max **0.0** (was mean 0.82).
- Shape keys: exact prior deltas, full-res (blink_L peak 32.07 mm etc.).
- Side-by-side stills prior vs restored, same pose values: rest/forehead and
  talk AA pixel max diff **1/255, 0 changed pixels**; blink+smile 1 changed
  pixel of 409,600. The face is the prior face.
- Weight sums 0.9995..1.0 (prior range preserved).

## Proof
8 s, 768x432, 24 fps, full-res: idle/turn, swing with dread sway, talk
(jaw+visemes+blink, jaw opening DOWN), settle; double-head background
phase-offset, silent. Plus labelled prior-vs-restored side-by-side sheet
(forehead closeup, talk, blink). Eye-checked zoomed: smooth forehead, no
pink band, teeth/lips natural, dreads cobalt-indigo as prior.

## Honest limits / defects (unchanged from dread lane, named)
- Clump rig, not true strands: hair is one fused sculpted mass (62,945 verts,
  no separable tubes); dreads in a 15-degree sector move together and cannot
  separate/cross. True strands need remodelling hair as separate tubes.
- No dread-vs-dread collision; ellipsoid head collision only.
- Talk is an authored jaw/viseme cycle, not owner audio.
- Workbench vertex-colour render; EEVEE/Godot materials carry emission eyes.

## Ranked next
1. Owner verdict on restored face + dread sway feel (stiffness constants in
   `build_weights_sim.py`).
2. Remodel dreads as separate tubes over the 18 measured chains for true
   strand separation + dread-vs-dread collision.
3. Wire GLB + sim into the Godot Kevin/Mars scene.
