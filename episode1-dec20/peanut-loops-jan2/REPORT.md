# Peanut guided lip loops Jan 2 2027, Muse Fringe
NOT APPROVED, owner verdict owed. Base PR179 bakefix.
Research: concentric orbicularis loops 4-6, innermost roll into mouth bag, teeth/tongue separate, no poles at lip corners (cada-edu face topology guide; threedium facial rig guide).
Method: 9 control loops (outer/nasolabial/lip body/vermilion/aperture + 3 inner lip-roll rings to sock), subdivided 25 rings x160 seg quad patch, shrinkwrap-projected to source surface, Cycles diffuse bake source->patch polar UV 2048 packed, UV/weight/shape-key transfer closest-face barycentric + grid delta smoothing, seam bridge to remaining skin. Pilots discarded: UV atlas streak, vertex-color wash, smaller patch, flipped normals/black bake.
BAKED LOCKED hashes identical before/after: sock b63aa9d7, teeth d706430f, gums 47864f2b, tongue d825ce88, eyes fba69617/6d943c3f.
Metrics before->after: sharp tris ROI 784->281, sliver 370->106, aperture CV 0.893->0.606, dent deep R179->43 L189->16, talk stretch p95 1.993->1.917 max 11.59->17.28, jumps >5mm 538->762 max 10.97->36.39mm (worse, seam), boundary ROI 685->998, nonmanifold 4->30 (worse, seam/soup ring).
Remaining plain: seam line visible around patch, mustache detail reduced under patch, corner seam crack talk, jump/boundary gates worse. Lips/aperture/inner roll cleaner, dents reduced not gone.
GLB export OOM killed on VM, blend release only.
