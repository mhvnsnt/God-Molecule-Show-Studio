# Peanut/Galactus top-level topology fix Jan 2 2027, Muse Fringe, NOT APPROVED

Owner Jan 2: patching decimated soup making worse, smoothing away source
mustache/detail. Top-level fix = topology transfer/wrap, stop patching soup.

## GNM wrap pilot: FAILED gate, stopped, not batched
GNM v4 OpenXR clean topology (17,821 verts, quads, Apache-2.0, sha256 verified
92b12b27...) landmark TPS warp + Blender shrinkwrap/corrective smooth onto
Peanut source. Pilot rest drifted badly: face collapsed/narrow, likeness,
mustache lines and forehead symbol lost (contact panel "GNM wrap pilot FAIL").
Cause measured: Peanut stylized proportions vs GNM human template (eye centers
x +/-0.134 vs GNM +/-0.031, mouth half-width 0.120 vs 0.024, head height ratio
2.868 vs width 2.51), shrinkwrap nearest-surface collapses across eye/mouth
apertures. GNM wrap on this head needs Faceform-class landmark registration
(paid Wrap, no owner money word) - not faked with handmade solver.

## Route taken: Instant Meshes quad retopology on source surface
Instant Meshes (ETH, free, Modo algorithm) batch: -d -b -r4 -p4 -v4000 -S6
on source skin OBJ. Result pure quad topology on Peanut's own shape:
15,484 verts, 15,334 polys, 100% quads, non-manifold edges 0, boundary 292
(eye/mouth/ear/top loops). Surface distance to source mean 0.015mm p95
0.0007mm max 10.2mm (aperture verts), trimesh closest-point.
Texture/detail: Blender smart unwrap + Cycles bake selected-to-active diffuse
+ normal from source (1024 pilot bake). Mustache lines, forehead symbol,
likeness preserved in rest render vs source same camera.
Shape keys/weights: 21 talk/blink/brow keys transferred from existing Peanut
by trimesh closest-face barycentric data transfer; head/jaw weights Blender
DataTransfer, normalize + limit total 4, weight sum 1.0. Corrective Smooth
modifier live. GNM teeth/eyes/tongue kept, sock widened x1.28/gums x1.12 to
fill corner, teeth unchanged. Mouth boundary loop smoothed in place.

## Gates
Stretch talk (jaw 0.7 + AA 0.8) edge ratio p95 1.015, max 6.88, >5x: 3 edges.
Compare flapweld soup: stretch talk p95 2.155 max 10.4, >5x 59, non-manifold 25.
Blink closes with small white slit. Talk/OO/corner zooms in proof.

## Remaining defects plain
Mouth corner dark notch/void right corner talk (sock/gum behind aperture),
texture bake 1024 soft/blocky at mouth zoom (2048+ rebake owed), blink white
slit, ear/top boundary loops open, interior brain/skull PR125 not in base,
only 21 of 74 keys transferred. NOT APPROVED, owner verdict owed.
