# Mars per-strand dreadlock physics — restored rig kept exact (Dec 23, 2026)

Candidate NOT APPROVED, pending owner verdict. Episode 1 untouched, Mars voice
owner-recorded never TTS, floating head only, double-head background feature kept.
Builds on restored candidate PR #127 (merge 2f97e1c): face/forehead/mouth/talk/
blink are the restored rig exact; ONLY hair changed. Supersedes the 18-clump
verlet (clumps could not separate, no dread-dread collision).

## Hair sensing (measured from geometry, not the old weight paint)
- Prior dread-weight mask (62,945 verts) is a horizontal cut at z~0.35: the
  lower dread lengths/tips were rigid with the head in every prior rig.
- Relief field: 40-iteration Laplacian smoothing residual along vertex normals
  (ridge crests +7mm / grooves -7mm) + curvature, over the full 161,528-vert mesh.
- Expanded hair region grown from the lower cut boundary only (869 seeds,
  geodesic <=0.42, jaw-weight and front-face verts excluded, flat neck cut
  excluded): +50,999 lower-dread/inner-shell verts = 113,944 hair verts.
  Forehead/face/mouth are not in the grown set (eye-checked mask renders).
- Root-to-tip scalar: geodesic distance from scalp root set (top scalp +
  high hairline boundary); flow field = its tangent-projected mesh gradient.
- 52 strand seeds: farthest-point sampling over ridge-crest candidates
  (relief >2mm), anisotropic geodesic clustering: edge cost x(1+6(1-|align|))
  across-flow penalty, x(1+3 groove penalty) so borders settle in the sculpted
  grooves between dreads. Top-2 labels kept per vertex for guide interpolation.
  Strand sizes 704 / 2,035 median / 4,704 verts.
- Guide per strand: 5 stations at root-to-tip geodesic quantile bins, centroid
  fitted to its sculpted dread, lightly smoothed; segment lengths median
  57-62mm, tube radius (p60 vertex distance) median 31-42mm, vertex distance
  to own guide median 29mm / p90 57mm (inner shell farthest, weight-attenuated).
  Strand colour map eye-checked front/side/back/top: borders follow individual
  dreads, back stripes vertical, front dreads individually separated.

## Rig + weights (hair only)
- 52 strands x 4 segment bones + root/neck/head/jaw/eye.L/eye.R = 214 bones.
  Prior jaw driver verbatim (`jaw_open*0.261799`, `-0.045*jaw_open`), shape
  keys blink/AA/OH/EE/MM/smile + tongue exact, vertex colour prior exact
  (`Col_prior_exact`, one uniform display gamma, no tint split, no pink band).
- Dread weight: 0 at hairline boundary, welds in over 55mm geodesic, 0.40
  root baseline, up to 0.92 at free tips, attenuated for inner-shell verts far
  from their guide. Primary/secondary strand softmax blend + Gaussian segment
  blend along guide arc. Max 10 influences/vert (head+jaw+2 strands x4);
  GLB exporter prunes to 4 — .blend is the full-fidelity rig.
- Identity gates: non-hair 47,584 verts head/jaw weights changed **0**
  (max diff 0.0), non-hair dread weight max **0.0**, forehead ROI 6,282
  changed **0**, mouth/jaw ROI 13,091 changed **0**, weight sums
  0.99950..1.0 (prior range). Tiny prior jaw weight on grown hair verts
  preserved exact (max 0.001).

## XPBD strand sim (192 frames, same head motion/talk as restored proof)
- Per strand 5 particles, root welded to head transform, tips free; 4 substeps
  x 12 iterations: distance constraints, bending shape spring to groomed rest
  (stiffness 0.70/0.52/0.34/0.20 root-to-tip), damping 0.16..0.07, gravity
  (0.26 g effective dread mass), wind gust frames 40-122 hair-only, head
  inertia from the restored yaw/pitch/bob swing.
- Head/face collision: ellipsoid + mesh SDF (nearest non-hair vertex, signed
  by normal, near-surface only), no-deeper-than-rest so the groomed silhouette
  is preserved and strands cannot clip deeper into face/head than rest.
- Dread-dread collision: particle pairs across strands, radius = measured
  tube radius capped by rest spacing (median 22.7mm), soft correction.
- Gates: max segment strain **6.1%**, residual dread-dread penetration after
  solve **0.17mm** max (sampled), 893 contact resolutions, 4,169 head-collision
  corrections, tip travel vs rest p95 14.5mm / max 64mm.

## Proof
8s 768x432 24fps: idle, swing + wind gust with per-strand separation, talk
(jaw down, visemes, blink), settle; double-head background phase-offset,
silent. Software-rasterised from the exact skinned vertices (Workbench EGL
unavailable in this session; .blend carries Cycles settings). Contact sheet +
prior/restored/strand side-by-side (rest forehead, swing, talk) eye-checked
zoomed: smooth forehead + portal symbol, no hairline step, no pink band,
teeth/lips natural, dread tips separate individually. Talk-frame face ROI vs
prior rigid: 31 changed pixels of 53,000 (hair edge only).

## Honest limits
- Hair is still one fused sculpted mesh: strands are guide-driven skinning
  regions, not remodelled separate tubes; separation stretches the fused
  surface between guides (bounded by secondary-strand blend + attenuation).
- Guide centroids sit inside the fused mass; collision is no-deeper-than-rest
  + spacing-capped radii, not true tube-vs-tube against the sculpt surface.
- Talk is the restored authored jaw/viseme cycle, not owner audio.
- Sim constants (shape/damping/gravity/wind) are tuned candidates in
  `src/sim.py`, owner feel verdict pending.

## Ranked next
1. Owner verdict on strand separation/sway feel + face identity.
2. Wire GLB/sim into Godot Kevin/Mars scene (214 joints; prune influences).
3. If approved: remodel outer dreads as true tubes over these 52 guides.
