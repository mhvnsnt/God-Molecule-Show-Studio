# Peanut / Galactus square flap weld + Mars-standard audit, Jan 1 2027, Muse Fringe

Owner Jan 1 21:14 CST: still skin tears/defects. Owner 22:26 CST: lots of
holes/tears/weight painting/skin/bone weight issues, use industry standard
fix done on Mars head. Cleanup in place on tearfix model (PR #170), no mouth
rebuild/retopo/hand-tool substitute, GNM teeth/eyes/interior/jaw/blink
untouched. NOT APPROVED until owner verdict.

## Mars standard applied (repo docs, mars-restored-dec23 PR #127)
Mars: MARS_rig_v2 full-res 161,528 verts / 322,615 tris, one welded skin,
measured smooth head/jaw weights (weight sum 0.9995-1.0, nonhair changed 0),
single deform path, jaw driver rotation+drop, corrective keys, gates.
Mars tar in releases was flagged execution-risk in this lane, not extracted;
numbers above from repo REPORT.md/weight_gates.json/analysis.json read as text.
Peanut before: 97,246 verts, weight sum 1.0, jaw gradient p95 0.0510.
Peanut after: 97,059 verts, weight sum 1.0, jaw gradient p95 0.0499.

## Audit labeled, before
- HOLES: boundary 885 edges, 15 components: mouth roll loop 309, eye loops
  278/269 (legit openings), 12 tiny loops 3-5 edges (degenerate 2-edge loops).
- TEARS: square flap right corner geometry (clay render same, rest+talk),
  short-edge delta jump talk 12 edges >5mm max 5.6mm.
- WEIGHT-PAINT: sums normalized 1.0 all verts, no zero/unnormalized;
  jaw gradient p95 0.0510 p99 0.0979 max 0.218, 5 edges >0.2.
- FLIPPED/duplicate shells: ROI inward-radial faces 3,015/35,500 (includes
  legit inner lip roll), opposite-normal near-duplicate pairs ROI 1,430
  (2mm centroid metric), cornerR inward 703.
- NON-MANIFOLD 13, SLIVER-TRI ROI rest 4.72%, TRI-STRETCH talk p95 2.669
  max 53x, 233 tris >5x; OO max 65.7x; EE max 49.4x.
- Components 2: main 96,042 + side shell 1,204 at x+264mm (marking/arc,
  10mm off skin, no jaw weight, left alone).

## Fix, Blender 5.3.1 standard ops, in place
- delete_loose, dissolve_degenerate, normals_make_consistent outside.
- bmesh remove_doubles mouth ROI dist 0.4mm (187 verts welded).
- vertex_group_smooth ALL 0.5x5, normalize_all, limit_total 4.
- Patch delta/weight transfer both mouth corners: patch verts take
  inverse-distance ring deltas/weights (852 patch / 1,505 ring verts).
- vertices_smooth basis both corner patches factor 0.5 repeat 30 (1,043
  verts): this removed the square flap geometry.
- Delta discontinuity repair all face keys, short-edge jump >1.5mm blended
  to neighbor mean, basis untouched.
- Corrective Smooth modifier factor 0.9, 50 iter (was 0.7/25).
- holes_fill tiny loops <=8 edges: 1 face filled, rest degenerate 2-edge.
Rejected with evidence: patch delete+fill (hole worse), corner weld 4mm
(flap back, lips collapsed), delta transfer alone (flap is basis geometry).

## Gates before -> after
- Square flap: visible rest/talk/OO/EE zoom -> GONE talk/OO/EE/rest zoom,
  textured and clay, eye-checked.
- TRI-STRETCH talk p95 2.669->2.155 max 53->10.4x tris>5x 233->59;
  OO p95 1.507->1.388 max 65.7->5.4 >5x 50->2; EE p95 2.102->1.633
  max 49.4->6.6 >5x 151->2.
- Delta jump short-edge >5mm talk 12->0 max 5.6->3.5mm; OO/EE 0.
- HARD-WEIGHTS jaw p95 0.0510->0.0499 max 0.218->0.205, edges>0.2 5->2.
  Weight sums 1.0 both, zero unnormalized.
- Boundary 885->881, mouth loop 309->301, eye loops unchanged, tiny
  degenerate loops remain. NON-MANIFOLD 13->25 (weld artifact, named).
- Opposite-normal pairs ROI 1,430->1,168; inward ROI 3,015->2,894;
  cornerR inward 703->672. SLIVER rest 4.72->4.65%.
- REST-DRIFT nearest mean 0.044mm p95 0.0mm (patch smooth local).
- GNM teeth/gums/tongue/sock/eyes basis byte-identical True all.
- LIP-TEETH trimesh ray (rtree installed): talk 14/7000 inside, OO 3,
  EE 17. Not zero, named; roll overlap by design, open teeth mesh parity.
- Blink closed in proof full face.

## Remaining defects, plain, NOT fixed
- Mouth corner notch/void both corners talk (commissure opening, lips do
  not meet at corners), cheek sliver wrinkles, lower-lip sawtooth, nose-wing
  shading tears reduced not gone.
- Tiny degenerate boundary loops and non-manifold 25 remain.
- Interior brain/skull PR #125 still not in base, owner call.

Proof: talk video full + cornerR held, contact before/after same
poses/angles/scale, corner zooms. Sign: Muse Fringe. NOT APPROVED.
