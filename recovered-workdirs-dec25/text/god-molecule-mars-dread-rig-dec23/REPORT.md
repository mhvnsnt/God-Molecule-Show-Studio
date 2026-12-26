# Mars dread strand/clump rig — God Molecule (Dec 23, 2026)

Candidate NOT APPROVED, pending owner verdict. Episode 1 untouched.
Mars floating head only, no body. Double-head background kept as the
canon thought-projection feature in the proof.

## Source used
`static_v6_approved` Mars extract (`mars_rig.npz`, MARS_rig_v2):
head+dreads mesh 161,528 verts / 322,615 tris, eyes/teeth/gums/tongue/
mouth-sock parts, blink + AA/OH/EE/MM/smile + tongue keys, existing
12-bone rig (root/neck/head/jaw/eye.L/eye.R + 6 dread bones).

## Segmentation measurements (why sensing hair was hard — measured)
- Head+dreads is ONE connected component. The painted hair (6 dread
  vertex groups) is 62,945 verts (39% of the mesh) in ONE fused
  component (62,741 verts + one 204-vert island). There are no
  separable strand tubes in the topology: individual dreads are
  sculpted relief on one fused mass, welded to the scalp and to
  each other. True per-strand rigging is impossible on this source
  without remodelling the hair as separate tubes.
- Vertex colour does not segment hair: hair median colour
  (0.001, 0.045, 0.402) vs skin median (0.001, 0.042, 0.386) —
  the same cobalt. The indigo-violet read must come from material,
  so the rig bakes canon tint into vertex colour by measured hair
  mask (cobalt skin, indigo-violet dreads); geometry/keys untouched.
- Existing dread bones cap at exactly 0.4 weight (head keeps 0.6 on
  every hair vert), so the old spring-lag could only ever drag the
  hair mass at 40% — the measured reason strands never moved right.
- Hair region: z 0.35–0.84, azimuth −135°..+135° around the head
  (0° = back), face is −Y. Geodesic distance from the hair/skin
  boundary: median 0.15 m, p90 0.36 m. Boundary: 2,780 edges.

## Rig built (clump level, honest)
- 18 azimuth clumps (15° sectors, −135°..+135°) × 3-bone chains
  (root/mid/tip) = 54 dread bones + root/neck/head/jaw/eye.L/eye.R
  = 60 bones. Chain anchors are measured clump centroids in three
  height bands (scalp z≈0.73, mid z≈0.58, tip z≈0.42).
- Weights: azimuth blend between neighbouring clumps × along-chain
  t (0 scalp → 1 tip, from height + distance off the head surface).
  Head weight decays 0.95 → 0.05 down the chain, so roots stay
  welded to the scalp and tips are free. Non-hair verts keep source
  head/jaw weights exactly (max change 0.0005 from renormalisation):
  face, talk and blink cannot regress from this rig.
- Simulation (`mars_dread_rig.py`, engine-agnostic): verlet
  spring-bones per clump — root pinned to head, distance
  constraints, gravity, world-space inertia, shape spring to rest
  (stiff root, loose tip), damping, ellipsoid head collision
  (centre (−0.02,0,0.42), radii (0.335,0.355,0.40), particles held
  at ≥1.02× surface). Floating head: no shoulder/floor collision.
  Same method family as Unreal AnimDynamics / VRChat PhysBones.
- Deliverables: full-res rig `.blend` (161k mesh, baked proof
  animation), proxy `.blend` render scene (49k, 9 mm cluster,
  hair/skin clustered separately, morph peaks preserved exactly),
  skinned+morph+animated `.glb` for Godot (top-4 influences),
  sim/weights/gates JSON + Python source.

## Gates (measured, sampled frames)
- Clumps/bones: 18 clumps, 54 dread bones, 60 total.
- Lag: mean clump tip angle vs rest peaks 0.123 rad on the fast
  head swing (frame 89); tip speed peak 0.30 m/s.
- Settle: last-12-frame tip speed max 0.017 m/s; residual 0.077 rad
  is gravity sag equilibrium, not oscillation.
- Stretch: chain segment length error max 1.2%.
- Crush/stretch on mesh: hair edge length vs gravity-equilibrium
  frame, p0.1–p99.9 within 0.959–1.056 worst frame (fast swing),
  typically ±2%.
- Penetration: sim particles never inside 1.02× head ellipsoid;
  skinned tip verts (t>0.8) move at most 0.036 ellipsoid units
  (≈12 mm, p0.1) inward from rest — inside the sculpted hair mass
  clearance, no scalp poke-through seen on proof frames.
- Face preservation: non-hair weights unchanged; morph peaks
  preserved exactly in proxy (blink_L 32.07 mm, blink_R 28.29 mm).

## Proof
10 s, 854×480, 24 fps: bob/idle, turn, fast swing with dread lag
(side closeup), back three-quarter, talk with jaw+visemes+blink,
settle. Background double head present, silent, phase-offset.
Workbench vertex-colour render (EEVEE software render too slow on
this VM); materials in the .blend/GLB carry emission eyes for
EEVEE/Godot. Eye-checked contact sheet.

## Honest limits / defects
- Clump rig, not true strands: neighbouring sculpted dreads inside
  a 15° sector move together; they cannot separate, cross, or
  collide with each other. Fix requires remodelling hair as
  separate tubes (ranked next #1).
- No dread-vs-dread or dread-vs-face self-collision beyond the head
  ellipsoid; extreme head motion could push tips into the beard/
  cheek sculpt. Proof motion stays clear.
- Talk in proof is authored jaw+viseme cycle (no owner Mars audio
  in this lane; Mars voice remains owner-recorded only).
- Proxy render softens fine sculpt vs full-res rig.

## Ranked next
1. Remodel dreads as separate tube meshes over the measured clump
   anchors (same 18 chains drive them) for true strand separation.
2. Wire the GLB + sim parameters into the Godot Kevin/Mars scene,
   replacing the 6-bone 0.4-weight dread springs.
3. Dread-vs-dread collision capsules per clump if tube remodel lands.
4. Owner verdict on lag/stiffness feel; tune gravity/stiffness
   constants in `mars_dread_rig.py` (single place).

- Eye-check Dec 23 (restart lane): contact sheet confirms floating head,
  double-head background, indigo dreads, forehead portal, white eyes,
  turn/talk/settle readable. Visible defect: horizontal tint banding
  across dreads (pink upper / blue tips) from proxy vertex-colour bake;
  fix in EEVEE/Godot material pass, not geometry.
