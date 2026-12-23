# Peanut GNM rig redo (Dec 22, 2026)

Owner verdict on first Peanut rig: blink was 2D procedural shells, mouth
cavity same. Redo exactly the Mars way: Google GNM donor + industry mapping,
computing/measuring, no guess hand-tool shortcuts.

## What was removed
- Eyelid ellipsoid shells (deleted, no shell objects in file)
- Ellipsoid mouth cavity, box teeth rows, gaussian-authored shape keys

## Method (Mars exact)
- Measured landmarks by computing, not guessing (`src/measure_peanut.py`):
  texture-white almond clusters L center (0.1276,-0.2425,0.0164) 97x36mm,
  R (-0.1414,-0.2381,0.0185) 105x35mm, nose tip, chin, dark mouth seam
  z=-0.267, mouth width 240mm, lip front y=-0.376 (Blender units).
- GNM OpenXR named expression basis (eyes_closed_l/r, jaw_drop, lip_*,
  brow_*, cheek_raiser, nose_wrinkler) transferred onto Peanut skin by
  normalized-coordinate correspondence inside measured eye/mouth frames,
  scaled by head-height ratio 2.868, Laplacian-smoothed over mesh adjacency
  (`src/gnm_map.py`). 16 skin keys: blink_L/R, jaw_open, AA/OH/OO/EE/MM/FV,
  smile, frown, brow_raise/furrow, squint, cheek_raise, nose_wrinkle.
- Blink: Peanut's own lid skin slides over the donor globe (GNM blink field
  weights a spherical lid-over-globe rotation around measured eyeball
  centers) plus GNM anatomical eyelid skin patches seated in the measured
  almond apertures, alpha-faded edges tucked behind Peanut skin, blink =
  GNM eyes_closed delta on donor topology. Almond apertures cut in skin.
- Mouth: GNM donor mouth_sock cavity liner + white teeth + gums + tongue
  (donor topology exact), fit by measured mouth width, seated behind lip
  plane (teeth front y=-0.355, lip front -0.376, no protrusion). Upper
  teeth/gums rigid zero under jaw_drop (Mars oral-bridge law, verified in
  basis), lower follows GNM jaw_drop on donor topology. Mouth aperture cut.
- Donor eyeballs (GNM left_eye/right_eye) seated in sockets, white glow
  (Mars default), front recessed behind lid plane, eye bones for gaze.
- Armature root->head->jaw/eye_L/eye_R, floating head, no body. Controllers
  are custom properties with drivers (blink master, jaw_open, visemes...).

## Gates (measured)
- Blink closure, white pixels closeup: rest 2439 -> blink 379 (84% closed).
  Full frame rest 640 -> blink 354 (teeth/highlights remain in count).
- Donor protrusion: teeth front -0.355 / sock front -0.354 vs lip plane
  -0.376: all behind, PASS. Eyeball front -0.2396 vs lid plane -0.255: recessed.
- Upper teeth jaw_drop delta exactly 0 in GNM basis; lower mean travel
  0.0174 GNM units. Blink lid margin travel ~38mm max.
- Objects in file: Peanut, PeanutRig, GNM_MouthSock, GNM_Teeth, GNM_Gums,
  GNM_Tongue, GNM_Eye_L/R, GNM_Lid_L/R. No shells/ellipsoids/boxes.

## Files
- rig/peanut_gnm_rig.blend (local-active, sha256 in MANIFEST)
- rig/peanut_gnm_rigged.glb (morphs+skins export)
- proof/peanut_gnm_rig_proof.mp4 (80f, 24fps, blink/brow/talk/wink)
- proof/contact.jpg (11 poses incl. eye/mouth closeups, side)

## Honest defects
- Blink closes 84% by white-pixel gate, small white slit remains at full
  close (Mars blink has the same known limit). Lid folds read crumpled in
  extreme closeup.
- GNM lid patch edges alpha-faded but still faintly visible in closeup.
- Tongue donor reads large/pink in mouth closeup; upper teeth mostly hidden
  behind upper lip at talk range; gums visible at mouth corners.
- Mouth corner skin texture stretches at full jaw+AA stack; talk range
  (jaw 0.6) is clean.
- Voice still unassigned (owner call). Peanut younger celestial, yellow,
  floating head, no body.
