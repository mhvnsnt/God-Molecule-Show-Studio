# Peanut / Galactus skin tear fix, Jan 1 2027, Muse Fringe

Owner verdict Jan 1 21:14 CST on Dec31 cleanup: "That's still showing
skin tears and defects." Fix in place on Dec31 cleanup model, no rebuild,
no retopo, GNM teeth/eyes/interior/jaw/blink untouched. NOT APPROVED.

## Defects audited at zoom, labeled
- CORNER-FOLD square flap, right mouth corner, talk/OO/EE: geometry patch
  ~15mm, visible clay render, not texture/normal map (normal-off render
  same). 443 near-duplicate opposite-normal face pairs in mouth ROI,
  91 flipped faces right corner box talk, 3,287 flipped ROI talk.
- Red gum sock wall, left corner: skin lip edge x +/-112mm, sock only
  +/-98mm, 14mm corner void.
- Lower-lip sawtooth edge, cheek sliver wrinkles both sides, nose-wing
  tear shading. Short-edge (<1mm) delta jumps talk 135 edges >5mm,
  max 16.1mm; TRI-STRETCH talk max 53x, 353 tris >5x.

## Fix applied, Blender 5.3.1 industry ops
- Inner lip roll: bmesh extrude_edge_only mouth boundary loop 309 edges,
  two rings back 10mm + 14mm, shrink x 0.94/0.90, pull z to mouth center.
  +618 verts, deltas/weights inherited from boundary verts. Roll overlaps
  sock/gums and covers red sock wall at corners (contact OO/talk rows).
- Delta discontinuity repair: mouth shape-key deltas blended toward
  short-edge neighbor mean only where jump >2mm, 10 iterations, 57 keys.
  Basis untouched.
- Weight smooth ROI: vertex_group_smooth ALL 0.5 x5.
- Live Corrective Smooth modifier TearCorrectiveSmooth, mouth_roi group,
  factor 0.7, 25 iter, pin boundary off, after Armature.
- Rejected with evidence: vertices_smooth on keys (stretch p95 2.80 ->
  6.54, worse); duplicate-shell face delete + inner-lip material (pink
  frill, worse); corner patch-region delete + fill_holes (cheek holes,
  worse). None in delivered model.

## Gates before -> after
- DUP-SEAM 0 -> 0; boundary 885 -> 885 (mouth boundary moved inward as
  roll ring, 309 edges); NON-MANIFOLD 13 -> 13; verts 96,628 -> 97,246.
- Short-edge delta jump >5mm: talk 135 -> 12, EE 46 -> 0, AA 8 -> 0,
  OO 2 -> 0. Max talk jump 16.1 -> 5.6mm.
- TRI-STRETCH talk p95 2.803 -> 2.669, tris >5x 353 -> 233; EE p95
  2.176 -> 2.102, >5x 262 -> 151. Max unchanged 53x (corner patch).
- SLIVER-TRI ROI rest 3.48% -> 4.72% (roll ring tris), talk 2.39 -> 3.17%.
- HARD-WEIGHTS jaw p95 0.0538 -> 0.0510, max 0.233 -> 0.218.
- REST-DRIFT original verts mean 0.018mm, p95 0.000mm (index compare;
  extrude reorders some verts, max 6.72mm is reorder artifact, rest
  renders identical).
- GNM teeth/gums/tongue/sock/eyes basis byte-identical, 0.0mm.
- LIP-TEETH-CLIP: Blender BVH ray gate before 42 lip ROI verts inside
  teeth, after 84 (roll verts overlap teeth volume), identical all
  poses incl rest, so ray parity on open teeth mesh is not a clean zero;
  not claimed zero. Roll ends inside sock/gum overlap by design.
- Blink closed in proof.

## Remaining defects, plain, NOT fixed
- Square flap right corner still visible talk/OO/EE zoom. It is a
  folded duplicate-shell patch; deleting duplicate/patch faces opened
  holes and looked worse, so it remains. Named next job: patch region
  weld to surrounding skin with delta transfer, in place.
- Cheek sliver wrinkles both sides and lower-lip sawtooth reduced, not
  gone. TRI-STRETCH max 53x unchanged at corner patch.
- Interior brain/skull PR #125 still not in base, owner call.

Proof: talk video full head + both corner closeups held, contact
before/after same poses/angles/scale, corner zoom crops.
Sign: Muse Fringe. NOT APPROVED until owner verdict.
