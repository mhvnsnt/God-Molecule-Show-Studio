# Peanut bake sock + dent/lip fix Jan 2 2027, Muse Fringe
Owner Jan 2 09:40 CST: sock looking better, bake it, bake what needs baked to not move approved til targeted. Fix rest still messed up.
Base PR #178 sockfit main 886857a, release peanut-sockfit-jan2-2027-01-02, blend sha256 8cddf38b...
BAKED/LOCKED (hashes basis+all keys, unchanged this lane):
GNM_MouthSock b63aa9d76b7f6bc53400d60bfc103afe319fbb73e370ab79125bb86d0c03a64b
GNM_Teeth d706430f456fd8e57e7935891e0b3a8b770522a79202547d5012195b0dc436d0
GNM_Gums 47864f2b00d49c12027b096cfa3167ece0796af10d2b921746638aafd07e7398
GNM_Tongue d825ce889f932d996ff8867d2bb894143a30f06151ecaa434d7812d3a13a876d
GNM_Eye_L fba69617121b875275e6595faa8918050f9d5da02ae1ffc57a1936b4eb2e2ec2
GNM_Eye_R 6d943c3f9275b52bfdff00a57402266069314cf86ad26e5d002da1a91c5bda84
Mustache/source detail pinned, outside-mouth rest unchanged.
Pilots discarded plain: (1) Blender topology ops ROI corrupted shape keys talk stretch max 311x. (2) QuadWild-BiMDF corner patch 6,487 quad faces integrated: UV seam cracks, boundary 685->1426, stretch worse. (3) aperture loop relax worsened edge CV/stretch.
Kept: dent correction toward Laplacian-smoothed surface below mustache, cap 2mm, correction field smoothed, applied basis+every key. Pilot right corner visual ring reduced, no cracks, then full both sides.
Metrics before->after: dent deep>1.5mm R 214->179 max 10.09->9.84mm, L 201->189 max 13.99->13.33mm; aperture edges 332, mean 2.72->2.71mm CV 0.897->0.893; sharp tris ROI 789->784; sliver 380->370; boundary 685, non-manifold 4 unchanged; talk stretch p95 1.914->1.993 max 11.43->11.59; jumps>5mm 511->538 max 10.97 unchanged. Named worse: stretch p95/jump count slight.
Remaining: dent wrinkle cluster both top-lip sides reduced not gone, inner lower-lip jagged/sharp aperture tris remain, interior PR125 not in base.
NOT APPROVED, owner verdict owed.
