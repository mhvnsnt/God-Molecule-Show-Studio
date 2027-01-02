# Peanut top retopo tools pull/wire + mouth pilot, Jan 2 2027, Muse Fringe
Owner: top industry tools pulled/wired, no hand/scratch wrong repeatedly.
Base untouched: PR175 mouth retopo; sock-fit lane separate, not overwritten.
Pilot ROI: skin box around teeth/sock from peanut_mouthretopo_final.blend,
16,607 verts, 26,177 polys (5,934 quads / 20,243 tris), boundary 930, non-manifold 1.
- Instant Meshes (BSD, wjakob): -d -b -r4 -p4 -v3000 -S6, 10.6s.
  11,156 quads 100%, welded boundary 1,184, non-manifold 63,
  surface dist to ROI mean 0.067mm p95 0.257mm. Holes at mouth corners visible.
- QuadWild-BiMDF v0.0.2 (GPL-3.0, SIGGRAPH 2021): organic prep + flow_noalign.
  13,120 quads 100%, non-manifold 0, boundary 1,390 (crop+aperture),
  dist mean 0.167mm p95 0.56mm max 2.16mm. Cleanest auto topology.
- Blender 5.3.1 QuadriFlow: CANCELLED, exact warning mesh needs manifold +
  consistent normals. Open aperture ROI fails even after merge/dissolve.
- RetopoFlow 3.4.10 (GPL source) + QRemeshify 1.1.0 (QuadWild addon):
  installed/enabled headless Blender 5.3.1 verified. RetopoFlow/BSurfaces are
  GUI stroke hand-retopo: concentric lip loops are artist-drawn, not headless.
LIMIT PROVEN: auto retopo (Instant/QuadWild/QuadriFlow) gives clean quads,
NOT concentric lip loops, NOT oral sock fit. Aperture ellipse edge stays field-
crossed; corner dents/holes remain. Lip loops + sock fit need guided route:
RetopoFlow/BSurfaces hand loops in GUI, or Faceform Wrap template transfer
(paid, owner money word), then DataTransfer keys/weights + bake.
Paid named only, none bought: Faceform Wrap Indie $570 perpetual / Pro $1,070;
ZBrush $39.99/mo or $399/yr ZRemesher; TopoGun 3 $149.99 node-locked Win/Mac;
Quad Remesher $15.99/mo; RetopoFlow store $59.99 (GPL source free, installed).
