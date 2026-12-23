# Peanut mouth clamp + weighting/gums/interior clean (Dec 23, 2026)

Owner Dec 23 10:40 CST: mouth edges/lips/corners clamped up, topology
deforming away from source not clean, industry-standard measured fix, eyes
looking better, show improved versions. Added: skin weighting + mouth
interior + top gums stretch + weight mapping clean to Mars standard; teeth
size perfect, measured/fitted, do not resize teeth.

Base: Dec 23 mouth rig (PR #122 collision/jaw + mouth lane). Merged in:
eye lane socket fillers + reseated globes (PR #123), interior lane
brain/skull appended inside head (render-hidden, x-ray toggle).
Interior_Mouth NOT merged: duplicate wall vs mouth sock would z-fight and
that candidate is NOT APPROVED; sock interior cleaned instead (below).
Episode 1 posted cut untouched. Voice unassigned.

## Measured root causes
- Skin is decimated soup: 211 components, 9,084 duplicate-position groups
  (18,620 verts). Talk-key deltas/weights were discontinuous across
  component seams at identical positions -> wrinkly corner triangles/notch.
  Corner sliver (aspect>4) fraction rest 5.26%, talk 8.22%, OO 11.95%;
  corner edge-stretch p95 talk 1.84, OO 2.43.
- Corner flap = 14 thin sliver-strip components (1,556 verts) at both
  mouth corners moving on their own deltas, plus corner interior gap
  (black slit) where sock rim (x +/-118mm) sat behind the skin corner.
- Top gums/teeth: already skull-rigid (head weight 1, morph delta 0,
  displacement 0.0mm every pose) - verified, kept exact. The rubber
  stretch was LOWER gum/teeth: non-rigid residual morphs on top of the jaw
  bone, edge-stretch p95 jaw1 gum 1.11 / teeth 1.08, talk 1.15 / 1.11.
- Mouth interior sock: jaw-weight gradient p95 dW/edge 0.27, max 0.97 ->
  interior wall stretch p95 talk 1.49, max ~3.2.
- Skin jaw-weight gradient itself was already smooth (p95 dW 0.061/edge);
  the seam duplicates were the discontinuity, not the ramp.

## Fix (measured/computed, no hand-tooling, texture/UV untouched)
1. Welded graph (duplicate positions merged, 96,628 groups): anchored
   Laplacian smoothing of every talk/corrective key delta in mouth ROI,
   duplicate-averaged, ROI mean delta preserved (pose/volume kept).
   Basis clamp smoothing in ROI capped 3mm (mean move 1.16mm), same move
   under all keys. Blink/brow/nostril deltas byte-identical.
2. Corner strips clamped to surrounding surface: strip deltas/weights
   replaced 80% by inverse-distance-weighted large-component neighbours;
   strip basis restored to source + surrounding offset (a stronger strip
   flatten was tried, measured worse slivers, reverted).
3. Skin weights: duplicate-averaged + ROI Laplacian smoothing, upper lip
   jaw-weight clamped to 0 (never added), chin verts w>0.95 exact.
   Weight gradient p95 0.061 -> 0.056 dW/edge, max 0.279 -> 0.272
   (remaining max is the anatomical upper/lower lip contact seam).
   jaw_weight_viz color attribute added (blue=head/skull, red=jaw);
   weight-map renders in proof 15-17.
4. Teeth/gums rigid: teeth basis untouched, size unchanged
   179.37 x 163.68 x 56.16mm (upper 172.37x163.68x31.79, lower
   179.37x140.84x29.50). Upper gum/teeth static head-weighted, delta 0.
   Lower gum/teeth morphs replaced by Kabsch rigid-fit residual of the
   intended morph+bone motion (fit resid mean 0.2-2.7mm by key), so the
   lower arch moves as one rigid body with the jaw bone, fitted around
   the correct teeth size. Lower stretch p95 -> 1.000 every pose
   (talk 1.002 combined-key approx).
5. Interior sock: anatomical smoothstep jaw-weight falloff (90mm band
   about mouth plane, palate=head / floor=jaw) + Laplacian smoothing,
   rim blended to lip seal; corner seal expansion tried, measured worse
   (dark crescent), reverted. Weight gradient
   p95 0.270 -> 0.094, max 0.972 -> 0.258; sock stretch p95 talk
   1.49 -> 1.23, jaw1 1.39 -> 1.19.
6. Tongue morph deltas Laplacian-smoothed (centroid preserved);
   tongue stretch p95 talk 1.33 -> 1.29.
7. PSD corrective re-solve: ray-cast lip vs teeth/gums/tongue front
   surface every named pose, smoothed push field (+1.2mm clearance)
   added to primary key until clean. (Smoothing alone had put 125 OO
   verts into teeth; re-solve cleared it.)

## Gate before -> after (12 poses: rest/jaw/AA/talk/OH/OO/EE/MM/FV/smile/upperlip/blink)
- Lip-teeth penetration >0.5mm: 0 verts every pose, before and after.
  Worst clearance after: OO within 0.5mm gate, smile -2.64,
  talk -7.36, rest -7.27mm.
- Corner sliver fraction: rest 5.26 -> 3.61%, talk 8.22 -> 5.59%,
  OO 11.95 -> 7.64%, smile 7.29 -> 5.52%.
- Corner stretch p95: talk 1.84 -> 1.78, OO 2.43 -> 2.02, smile
  1.57 -> 1.43, EE 1.27 -> 1.21, MM 1.07 -> 1.04. Lip stretch p95
  talk 1.58 -> 1.51, OO 2.18 -> 1.84.
- Upper gum + upper teeth displacement: 0.0mm every pose (rigid).
  Lower gum/teeth stretch p95 1.000 (was up to 1.15/1.11).
- Blink deltas byte-identical; blink proof closed. Chin travel
  unchanged: jaw1 +23.1 back / -39.7 down mm, talk +39.5 / -61.0mm
  (before/after within 0.01mm).
- Teeth dimensions before = after exactly (above).

## Honest remaining defects
- Corner stretch p95 still 1.76 talk / 2.01 OO and slivers 5.6%/7.6%:
  mouth opening genuinely stretches corner skin and the source is
  211-component decimated soup; clean retopo is the real cure, not
  claimed here. Small corner fold remnant may still read in extreme
  closeup - owner eye decides.
- OO aperture still wider than tall; tongue still visible pink floor
  in wide AA (smaller/darker/deeper from mouth lane).
- Sock stretch p95 talk 1.23 remains (cheek wall must follow jaw).
- Brain/skull merged render-hidden; interior mouth wall candidate
  (NOT APPROVED) not merged. Voice unassigned.
- Binaries local-active (blend ~95MB, GLB ~64MB); pack in repo.

## Ranked next
1. Owner verdict on corner closeups + weight maps.
2. Clean skin retopo (kills soup seams/slivers at source) if wanted.
3. Interior_Mouth merge decision once owner approves that candidate.
