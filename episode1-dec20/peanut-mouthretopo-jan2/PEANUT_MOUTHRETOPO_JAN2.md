# Peanut mouth retopo cleanup Jan 2 2027, Muse Fringe, NOT APPROVED
Owner route Jan 2 01:29 CST: collision-jaw Dec22 base (cleanest), simple cleanup,
retopology around mouth like source, WITHOUT changing seating of teeth/mouth sock,
bake/preserve all GNM positioning unless owner says change.
Base: collision tar rig/peanut_collision_rig.blend. Regressed retopo/finish/flapweld UNUSED, not built on.
Job narrow mouth ROI only (|x|<0.175, z -0.39..-0.13, y<-0.15): Blender 5.3.1
remove_doubles 0.4mm, dissolve_degenerate, tris_convert_to_quads ROI, jaw weight
smooth ROI renormalized, delta discontinuity repair ROI, corner patch smooth below
mustache (basis+keys). No sock widening, no teeth reseat, no bake redo, original
4096 texture/UV preserved, mustache lines intact eye-checked.
GNM LOCKED: teeth/sock/gums/tongue/eyes basis+keys sha256 identical before/after
(teeth ec1c937a29a7b5de, sock 38cde1d71f7cd269, gums d4cd0651099b9aca,
tongue 759539a0b7bc0245, eyeL 2d457cd52955986b, eyeR 5612e1dac286f1bb).
Outside ROI basis verts missing 0/90444, rest drift outside ROI 0.
Gates before->after: verts 106164->104806, ROI polys 28160->21925, ROI quads
0%->27.06%, ROI boundary edges 2651->317, non-manifold ROI 1->5, stretch talk
p95 2.309->2.385 max 82.44->36.01, delta jump AA >5mm 605->652 max 10.48->21.95mm
(named worse, weld-edge artifact), blink closed proof.
Remaining plain: small corner ring/notch still visible right corner talk zoom,
corner wrinkles, lower-lip sawtooth, delta-jump gate worse. NOT APPROVED owner verdict.
Release peanut-mouthretopo-jan2-2027-01-02 blend+GLB hashes in MANIFEST.
