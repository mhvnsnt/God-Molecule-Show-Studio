# Peanut topology cure: weld + stitch + flips + orientation + seal skirt (Dec 23, 2026)

Owner still saw tears/holes/deforming triangles at mouth corners/lips in
talk/OO on the mouthclamp candidate. This lane does the real topology cure
on the skin, measured/computed, no hand-tooling, texture/UV/likeness kept.
Teeth/gums/tongue/sock/eyes/socket fillers/brain/skull untouched. Teeth
size unchanged 179.37 x 163.68 x 56.16mm. Episode 1 untouched. Voice
unassigned. NOT owner-approved; remaining defects named below.

Base: `god-molecule-peanut-mouthclamp-dec23/rig/peanut_mouthclamp_rig.blend`
New: `rig/peanut_topology_rig.blend` + `rig/peanut_topology_rigged.glb`
(local-active binaries, hashes in MANIFEST.sha256; pack landed in repo).

## Measured root causes
- Skin was 211-component decimated soup: 106,164 verts, 8,801 duplicate-
  position groups (18,019 verts). In pose the duplicates separated:
  tear gap in mouth ROI max 5.18mm talk, 7.50mm OO, 3.33mm AA.
- After exact weld only 4 components remained: main head 94,488, a left
  mouth/cheek patch 1,238 separated by a tear (78% of its boundary within
  2mm of main boundary), a closed side piece 1,204 (kept), and a 16-vert
  lip-slit strip.
- 459 triangles had flipped winding (shading tears). Mouth boundary
  939 edges / corner 712; corner sliver (aspect>4) rest 4.02%, talk
  5.96%, OO 8.02%; corner stretch p95 talk 1.77, OO 2.02.

## Fix
1. Exact weld (0.01mm grid): 106,164 -> 96,946 verts; deltas/weights
   duplicate-averaged. Tear gap 0 by construction.
2. Left mouth patch stitched to main: 181 greedy boundary merges
   (median 0.57mm, max 1.82mm); lip-slit/inner-lip rim left open (real
   mouth opening). 16-vert lip-slit strip deleted. Components 211 -> 2
   (main + closed side piece).
3. Mouth nonmanifold cleanup (4 tris), then 3,163 Delaunay-aspect edge
   flips in mouth ROI (loop UV carried per corner) + tangential
   relaxation capped 0.5mm, boundary fixed.
4. Duplicate/nonmanifold repair after flips (31+29 tris), orientation
   propagation flipping 459 winding-inconsistent tris, 14 true small
   holes ear-clip filled (30 tris).
5. Anchored Laplacian delta/weight smoothing on the true welded graph
   (mouth ROI, ROI mean preserved, blink/brow/nostril keys unsmoothed;
   extra 60-iter pass kept only because measured stretch improved).
   Jaw-weight gradient p95 0.057 -> 0.049 dW/edge.
6. PSD lip-teeth re-solve for OO (smoothing had put 58 verts up to
   14.9mm into teeth): smoothed push field into mouth_OO key until
   penetration 0, worst clearance -1.19mm.
7. Mouth seal skirt: inward ring (18mm center lip -> 40mm corners)
   from aperture + inner-cheek boundary loops, deltas/weights/UV copied
   from rim verts so it moves exactly with skin. 551 verts / 1,102 tris.
8. Skin mesh rebuilt in Blender with same material, UVMap, 73 shape keys
   in original order, head/jaw groups, jaw_weight_viz, armature +
   weighted-normal modifiers, and all 72 shape-key drivers restored.

## Gate before -> after (11 poses, gate.json)
- Components 211 -> 2; boundary edges 19,470 -> 1,234 (remaining =
  mouth aperture 314 + eye sockets 278/266 + inner rims + skirt ring);
  mouth boundary 939 -> 651, corner 712 -> 443; nonmanifold mouth 0->3
  (22 total, mostly outside mouth).
- Corner sliver fraction: rest 4.02 -> 1.44%, talk 5.96 -> 1.88%,
  OO 8.02 -> 2.09%, AA 5.16 -> 1.52%, EE 5.87 -> 2.02%.
  Corner aspect p95 rest 3.57 -> 1.93.
- Corner edge-stretch p95: talk 1.771 -> 1.777 (same), OO 2.018 ->
  1.683, EE 1.379 -> 1.321, MM 1.042 -> 1.029, FV 1.055 -> 1.040,
  smile 1.424 -> 1.320; jaw1 1.446 -> 1.480 and AA 1.423 -> 1.455
  slightly worse (edge set changed by flips; reported honestly).
- Lip-teeth penetration >0.5mm: 0 verts every pose before and after.
- Blink eye delta max unchanged 61.17mm; blink proof closed.
  Chin travel jaw1 +23.05/-39.67 -> +23.14/-39.61mm; talk
  +39.56/-61.05 -> +39.53/-60.81mm. Teeth bbox unchanged exactly.

## Honest remaining defects (eye-checked, contact + video)
- Black triangular gap still opens at both mouth corners in talk
  (smaller, hanging flap triangles gone). It is the corner seam between
  cheek and lower-lip sheets separating in pose; seal skirt did not
  close it. Full cure likely needs corner sheet re-bridge/retopo of
  that seam or sock corner extension matched in pose.
- Wrinkly patch outline still reads at upper-lip corners in talk/OO/EE
  extreme closeup; OO cheek slit lines remain. OO aperture still
  wider than tall, small teeth show through upper corner in OO.
- Nonmanifold edges 22 total (3 in mouth ROI). Side closed component
  (1,204 verts, x +0.264) kept as-is.
- Binaries local-active (blend ~90MB, GLB ~67MB); repo pack carries
  scripts/report/gate/proof/manifest with binary hashes + rebuild route
  (extract -> solve -> solve2 -> solve3_repair -> solve5 -> solve6 ->
  apply), not chunked binaries.

## Ranked next
1. Owner verdict on contact/video vs mouthclamp.
2. Corner seam re-bridge (measured boundary-pair bridge in talk pose)
   if black corner gap must go.
3. Interior_Mouth merge decision (still NOT APPROVED candidate).

## Finish addendum (Dec 23, continuation lane)
- Contact eye-checked again: AFTER talk corner R/L black triangular gap
  still opens (smaller, hanging flaps gone), wrinkly upper-lip corner
  patch in talk/OO/EE closeup, OO cheek slit lines, blink closed,
  EE/MM/FV cleaner. Matches defects above; NOT APPROVED pending owner.
- Corner seam re-bridge measured, NOT attempted (not measured-safe):
  corner-ROI boundary verts L228/R282; nearest-neighbor in talk
  L p50 1.59mm/p90 4.32mm/max 22.40mm, R p50 1.23/p90 2.66/max 10.30mm;
  61% (L) / 82% (R) already <2mm from a neighbor (aperture rim that must
  stay open). No clean 1-to-1 seam loop exists in the data; blind
  bridging would seal the mouth aperture or web across it with stretched
  tris. Cure remains corner sheet retopo/re-bridge with pose-matched
  sock extension, as its own lane.
- Talk proof video: `proof/peanut_topology_talk.mp4` (448x448, 24fps,
  6s, normal speed: rest/talk-AA/OO/EE/AA, corner R+L closeups in talk,
  OO/EE, blink, rest; labeled). Frames swept after encode verify.
- Pack landing verified from origin/main after landing (prior report
  claim "pack landed" was premature; verified this lane).
