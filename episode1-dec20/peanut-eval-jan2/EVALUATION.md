# Peanut mouth dents / inner tearing evaluation Jan 2 2027, Muse Fringe
EVALUATION ONLY. No model changes landed as new base. NOT APPROVED.
Base PR #175 main 9dbdcb9 release peanut-mouthretopo-jan2-2027-01-02 blend sha256 52f22061 verified.
Owner: two dents sides of top lip, one each side; inner mouth tearing poly/triangle issues; close, do not make worse.

## Defect 1 DENT-TOPLIP-R / DENT-TOPLIP-L (geometry, not texture, not weights)
Visible rest+talk+OO textured AND clay renders (proof/contact.jpg): ring/notch patch
at each mouth corner, top-lip side, below mustache. Clay proves geometry, not UV/texture.
Measured deep-vertex clusters (neighbor-centroid inward offset): R x 105-121mm,
z -238..-231mm, 37 verts >1.5mm in region; L x -121..-116mm, z -238..-232mm,
45 verts >1.5mm. Secondary lip-edge cluster x +/-49-76mm z -254..-248mm.
Region topology R: 3265 verts, boundary 27, non-manifold 1, sliver tris 2.76%.
L: 3594 verts, boundary 50, non-manifold 2, sliver 2.77%.
Jaw weight gradient dent regions p95 0.0 max 0.004-0.007: NOT a weight-paint dent.
Cause: duplicated/opposite-normal shell patch geometry at corner (mouth-wide
opposite-normal near-duplicate pairs 776) + delta discontinuity in talk:
R delta-jump >5mm edges talk 204 max 37.1mm, stretch talk p95 2.11 max 17.2;
L jumps 219 max 37.0mm, stretch p95 2.23 max 30.7. Rest dent is basis geometry;
talk makes it tear because patch deltas disagree with surrounding skin.

## Defect 2 INNER-TEAR (inner mouth poly/triangle)
Talk inner zoom: jagged lower-lip/inner edge, dark voids beside sock, torn corner edges.
Inner region: 1542 verts, boundary edges 320, non-manifold 2, sliver 2.13%,
jaw weight gradient p95 0.0498 max 0.2133, talk stretch p95 1.449 max 12.1,
delta-jump >5mm 186 max 18.3mm. Mouth ROI overall boundary 317, non-manifold 5,
sliver 1.97%, talk stretch p95 1.908 max 30.7, jumps 1878 max 37.1mm.
Skin-to-sock distance min 1.05mm, 0 verts <1mm: NOT sock intersection/seating.
Cause: open boundary loops + opposite-normal duplicate shells (776 pairs) +
shape-key delta discontinuity across short edges. GNM seating is not the cause.

## Mars standard comparison
Mars MARS_rig_v2: 161,528 verts one welded skin, weight sum 0.9995-1.0,
mouth/jaw weights exact copied, single deform path, jaw driver verbatim.
Peanut dent regions already weight-clean (grad ~0); gap vs Mars is shell
duplication + delta discontinuity, not weights. Fix must not touch weights
in dent region or GNM seating.

## Industry fix proposal, per defect, pilot-gated, nothing locked changes
LOCKED: GNM teeth/sock/gums/tongue/eyes seating exact, mustache/source detail,
original texture/UV, outside-mouth rest shape.
1. DENT patches: Blender 5.3.1 select opposite-normal duplicate shell faces in
   corner patch only, delete duplicate shell, bridge edge loops / grid fill to
   surrounding skin, delta+weight transfer from surrounding skin (DataTransfer),
   vertices_smooth basis+keys patch only below mustache. Risk: hole if shell
   is load-bearing (seen before); pilot one corner first, side-by-side rest/talk
   vs base, discard if hole/regression. Gate: dent cluster verts >1.5mm -> near 0,
   opposite pairs down, delta-jump max down, mustache intact, GNM hashes identical.
2. INNER-TEAR: Blender merge by distance inner boundary only, dissolve degenerate,
   recalculate normals, bridge boundary loops to sock edge without moving sock,
   delta discontinuity repair across short edges (blend deltas where jump >2mm),
   corrective smooth live modifier mouth ROI. Risk: lip edge shape change;
   pilot talk/OO/EE zooms vs base. Gate: boundary down, jumps >5mm down,
   stretch max down, sock distance min stays >0, GNM hashes identical.
No pilot was landed as base in this evaluation; owner picks pilot corner first.
Proof: proof/contact.jpg rest/talk/OO dentR/dentL/inner tex+clay.
