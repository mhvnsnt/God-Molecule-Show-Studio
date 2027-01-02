# Peanut/Galactus retopo finish Jan 2 2027, Muse Fringe, NOT APPROVED
Base PR #172 Instant Meshes quad retopo. Owner: industry top fix, source
detail incl mustache preserved, no patch soup/hand-tool.
## Done
- Mouth corner void: two inner lip-roll rings extruded from mouth boundary
  (quad, lip material), sock widened x1.16, gums x1.12. Black corner notch
  covered in talk corner zooms; dark sock band behind teeth remains visible.
- Bake 1024 -> 4096 Cycles selected-to-active diffuse+normal from source
  4096 texture, smart unwrap, margin 16. Mustache/forehead sharper at zoom.
- Blink keys delta x1.22 + eye-region closure adjust; small white slit at
  outer corners remains, not zero.
- Ear/top boundary loops closed holes_fill+triangulate+join_triangles;
  boundary 292 -> 144 (mouth roll end 72, eye loops 64, small loops/holes 8).
- All 73 shape keys transferred (74 with Basis) by closest-face barycentric
  data transfer + 73 rig-property drivers copied. Talk/blink/brow/correctives.
- Interior brain/skull PR125 not merged: no compatible binary in base,
  owner call, not forced.
## Gates
Verts 15628 polys 15554, quads 99.83% (26 tris ear/top fill), non-manifold 0,
stretch talk p95 1.021 max 12.0 gt5 5, OO p95 1.005 max 5.0, EE p95 1.007
max 3.85, weight sum 1.0 max groups 2, bake 4096. GNM teeth/eyes identity kept.
## Remaining plain
Blink outer white slit, dark sock band across teeth in talk, corner skin
wrinkle/tear marks at zoom, 26 fill tris, boundary mouth/eyes by design,
interior not merged. NOT APPROVED, owner verdict owed.
