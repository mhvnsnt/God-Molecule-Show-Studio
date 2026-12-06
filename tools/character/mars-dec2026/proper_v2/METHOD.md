# God Molecule — Mars head, proper v2: mouth + eyes fitted, full rig

Plain-terms version of what was done, what was measured, what failed
along the way and got fixed, and what is still not perfect. All scripts
are my own, written for this job; no repo build script was executed.
Blender 5.2.4 LTS, headless. No trimesh, no face-delete cuts, no glowing
spheres, nothing hidden because it occluded.

## Base (do not rebuild)

`../proper_v1/MARS_LOD2_proper.blend`, object `MARS_LOD2_proper`:
161,032 verts / 161,034 faces (quads), boundary 0, non-manifold 0,
volume 0.2569 m³, bounds 0.978 × 0.976 × 0.843 m. Voxel-remeshed clean
head (plain Decimate failed on the source). Known flaws carried over:
fine detail softer than source (forehead triangle circles blobby, dreads
partly fused), texture blotchy/speckled on the face and dark in dread
tangles, normal map nearly flat.

## Step 2a — aperture cuts (`scripts/build_a_cuts.py`)

Method, NOT face-delete: a prism cutter is built from the **measured
contour loop** (mouth = 20-pt inner-lip loop; eyes = 28-pt ellipses from
the 4 measured points per eye), Blender Exact boolean DIFFERENCE, then
delete ONLY the faces the boolean cutter itself created (tunnel walls +
back cap — identified because every one of their verts lies on the cutter
prism surface). The cut edge is therefore the boolean intersection, a
smooth loop at ~2 mm mesh density. The rim is lightly relaxed (2
iterations, 0.35) and given a short inward wall for lip/lid thickness
(mouth 5 mm, cavity material; eyes 3 mm, skin material).

- Mouth: rim 238 verts. Frame origin (-0.0319, -0.4095, 0.2291);
  inner-lip aperture 0.212 m wide × 0.0156 m tall (closed slit).
- Eyes: cut in the **level gaze frame** (horizontal into-head axis),
  NOT the tilted lid-plane normal. First pass cut with the tilted plane
  (SVD normal, up to 10 mm off the measured top lid); the tilted prism
  shifted the hole down off the iris, so the iris sat hidden behind the
  upper lid and the corners showed black void. Gaze-frame cut puts the
  hole centred on the aperture centre, so the iris sits in the middle
  of the opening.
  - negX eye (Mars's left): centre (-0.1497, -0.2561, 0.4313),
    fissure 0.0994 m, opening 0.0258 m, rim 114 verts.
  - posX eye (Mars's right): centre (0.1000, -0.2531, 0.4475),
    fissure 0.1065 m, opening 0.0202 m, rim 107 verts.
  - The eyes are genuinely asymmetric (different centres, fissures,
    openings) — that is the measurement, not a mistake.
- After cuts + walls: 161,528 verts / 161,207 faces, boundary 459
  (= 3 inner wall edges), non-manifold 465 (all boundary, as expected
  for real apertures). No bevel on the rim and no remesh after the cut
  yet — the rim reads smooth in closeup, so neither was needed; if a
  future closeup shows a sharp rim, a 1–2 mm bmesh bevel is the
  candidate fix.
- Measurement note (Marquis, Dec 6, 2026): eye placement was measured
  with the human-face method (MediaPipe 478-pt landmarks + ortho
  raycast, `derived/rig_measure/face_anatomy.json` — the consistent
  file; `derived/renders/_rig_measure/face_anatomy.json` is internally
  inconsistent, its eye corners belong to the opposite eye from its
  top/bottom points, and must not be used). Mars is a human head
  technically, just redesigned — the measurement fits it.
- v2 glowing-orb offset (for the measurement job): v2 orbs sat at
  (-0.157, -0.2408, 0.427) and (0.102, -0.2388, 0.448), r 45 mm,
  emission 2.0. The GNM ball centres here are ~22–27 mm further back
  into the head (Y) and ~4–8 mm different in X/Z — v2's orbs sat too
  far forward / proud of the face.

## Step 2b — GNM fit (`scripts/build_b_fit.py`)

Donor: Google GNM Head v3 (Apache-2.0), `gnm/gnm_head.npz`
(17,821 verts); oral donor `derived/gnm_oral_donor/oral_donor.npz`
(4,219 verts).

- Oral: arch-anchored similarity transform through the measured mouth
  frame, scale **2.85**, fitted arch 0.2007 m. Teeth bbox x -0.128..0.072
  (inside the mouth corners -0.145..0.089); upper teeth z 0.204..0.257,
  lower teeth z 0.177..0.229. Objects `MARS_TEETH_UPPER/LOWER`
  (934 verts each), `MARS_GUMS_UPPER/LOWER` (702 each),
  `MARS_TONGUE` (933 verts), `MARS_MOUTH_SOCK` (339 verts / 612 tris).
  Lower gums flare to x -0.148..0.094 — 3 mm past the mouth corners,
  behind the lips; reads fine in closeup.
- **Mouth sock: fitted, front cap CUT AWAY (67 of 406 verts deleted,
  depth < 20 mm behind the lip plane), 339 verts remain — an open
  pocket lining the cavity, NOT hidden.** Its front cap was at depth
  -7 mm (poking 7 mm through the lips) — that is why v2 hid it.
  The sock is dark red, inside the mouth, behind the teeth/tongue.
- Eyeballs: real GNM eyeballs, sphere-fit from the donor (not guessed,
  not the repo eye script's bbox-diagonal bug, which would give 50 mm
  eyeballs). GNM sphere radius 0.0145 m, iris disc 10.5 mm, pupil
  5.2 mm, iris centre 13.1 mm forward of the sphere centre (just
  inside the front pole).
  - negX: eyeball Ø **79.5 mm**, iris Ø 28.8 mm, pupil Ø 14.3 mm,
    scale 2.741, centre depth 37.6 mm, ball centre
    (-0.1485, -0.2185, 0.4313).
  - posX: eyeball Ø **85.2 mm**, iris Ø 30.8 mm, pupil Ø 15.3 mm,
    scale 2.936, centre depth 41.4 mm, ball centre
    (0.1035, -0.2118, 0.4475).
  - Centre depth D = sqrt(r² − (opening/2)²), so the lid rim touches
    the sphere and the cornea sits just at the lid plane — NOT the
    0.34×diameter guess, which would leave the pole ~14 mm proud.
  - Materials per face by vertex class: sclera off-white, iris warm
    brown, pupil near-black; no emission. Sclera 1,089 faces, iris 192,
    pupil 120 per eye.
- **Cornea dome removed.** GNM's eyeball has a clear cornea dome
  bulging ~1.7 mm in front of the sclera sphere (fwd 15.9–16.2 mm vs
  sphere 14.5 mm). It is part of the GNM eye group, so the first pass
  kept it — classified sclera (opaque white) — where it covered the
  iris completely (measured: the ray to the iris centre hit eyeball
  surface 4.8 mm in front of the iris; renders showed white slits
  with no iris). Its faces are dropped (42 verts / 111 faces per eye);
  the iris disc sits right behind them and fills the opening. The
  cornea is clear in real life, so removing it does not change the
  look from the front.
- Socket: flat backing disc (dark, r 80 mm, 85 mm behind the aperture)
  plus a **socket cup** — a dark-flesh shell (r 52 mm) wrapping the
  back half of the eyeball, front cap removed. The eyeball (80 mm) is
  narrower than the fissure (100 mm), so the aperture corners showed
  black void past the ball; the cup fills those sightlines with dark
  flesh (0.35, 0.15, 0.12) instead of a hole into the head.
- Tongue shape keys: `tongue_up` (+15 mm at tip), `tongue_out`
  (-25 mm forward at tip), falloff over the front 60 mm.

## Step 3 — full rig (`scripts/build_c_rig.py`)

Armature `MARS_rig_v2`, **12 bones**: `root`, `neck`, `head`, `jaw`,
`eye.L`, `eye.R`, `dread_T`, `dread_L`, `dread_R`, `dread_BL`,
`dread_BR`, `dread_B`. **Rigify was NOT used** — it is a full-body
metarig and there is no body here; a floating statue head gets a
standard Blender armature + shape keys, which is the standard facial-rig
approach for a head-only asset. (Deliberate deviation, documented.)

- Jaw: hinge at the condyle **(-0.03, -0.13, 0.35)** (ear level), bone
  points straight down so local X = world X. Jaw 100% = 15° rotation.
  One custom property **`arm["jaw_open"]` 0..1** drives BOTH the jaw
  rotation (0..15°) and a forward condyle slide (0..45 mm) via drivers
  — a same-bone driver (location driven by the bone's own rotation)
  never fired, Blender drops it as a dependency cycle (measured:
  location stayed 0 at 15°). Measured, drivers on: open 0.5 → chin
  drop 40.7 mm, chin back +21.8 mm, lip drop 34.5 mm; open 1.0 →
  chin drop **75.3 mm**, chin back **+48.5 mm**, lip drop 66.6 mm,
  lower teeth z [0.111, 0.202] (rest [0.177, 0.229]).
  Rotation alone swings the chin ~94 mm back; the 45 mm forward slide
  cancels about half of that. Increasing the slide to 60 mm would cut
  the back-swing to ~33 mm but push the lower teeth ~15 mm forward of
  the uppers; 45 mm is kept — the 3/4 view reads fine.
- Bone parenting (operator `parent_set(type='BONE')`, active bone set
  in OBJECT mode — manual `matrix_parent_inverse` was wrong by each
  bone's tail−head vector and shifted teeth/eyeballs): upper teeth/gums
  → `head`; lower teeth/gums + tongue → `jaw`; eyeballs → `eye.L/R`;
  socket discs + cups → `head`. Head mesh + sock get an Armature
  modifier and are object-parented to the armature (needed for GLB
  skin export).
- **Weights — the "weighted shard" story.** A face that is fine at rest
  gets stretched into a spike when the jaw opens, anywhere weights are
  badly blended. This was measured, not guessed
  (`scripts/diag_deform.py`: rest vs jaw-open per-vertex deformation,
  per-face edge stretch, per-edge displacement jump).
  - First pass: a hard 0/1 split on a 6 mm band around the lip line
    (midline test, where the upper/lower contours are only 1–4 mm
    apart) put neighbouring verts on opposite sides of the jaw — the
    jaw-100 closeup showed long vertical skin spikes hanging from the
    upper lip. Measured then: mouth-zone edge jump up to ~75 mm.
  - Second pass (bug): the midline was computed mixing world-z of the
    upper contour against frame-lz of the lower contour, putting the
    "midline" ~117 mm above the real lip line — the whole lower face
    (nose bridge, cheeks) got jaw weight 1. Measured: max face stretch
    8.1x, 598 faces over 2.5x, worst at the nose.
  - Final: weights ramp smoothly across the lip line in mouth-frame
    coords — the lip margin splits by nearest contour (upper → 0,
    lower → 1, 1.5 mm blend; the two rim halves share no face, so this
    split cannot spike), the surrounding skin ramps 0 at 8 mm above
    the midline to 1 at 8 mm below it, and BOTH transitions widen near
    the mouth corners (surface ramp to 30 mm, margin split to 13.5 mm)
    because the upper and lower lips meet at a single corner vertex
    that can only carry one weight. Measured now: max face stretch
    **3.6x** (161 of 161,207 faces over 2.5x, all at the lip line /
    corners where tissue must stretch), worst edge jump 13.3 mm,
    mouth-zone edge jump 11.2 mm, mean stretch 1.009x. The jaw-100
    renders show smooth lip tissue, no spikes — the visual check is
    the gate, and it passes.
  - Jaw verts > 0.5: 10,842. Dreads: 62,945 verts, 0.4 to the nearest
    dread bone, 0.6 head.
- Hair / dreads: the dreads are part of the single statue mesh (voxel
  remesh fused some together) — NOT separated into a new object. They
  are weighted 0.4 to 6 dread bones (anchors: top (0, 0.02, 0.60),
  L/R (±0.34, 0.02, 0.52), back-L/R (±0.22, 0.28, 0.50), back
  (0, 0.34, 0.42)), all children of `head`, so they follow the head
  and can sway. No hair invented from scratch.
- Shape keys on the head mesh: `Basis`, `blink_L`, `blink_R`, `AA`,
  `OH`, `EE`, `MM`, `smile`. Blink: upper lid drops 24 mm, lower
  rises 8 mm, upper rolls back 4 mm over the ball — nearly closes the
  25.8 mm opening. Mouth keys: AA (upper +6 mm, lower -12 mm), OH
  (purse forward 8 mm, corners in 10 mm), EE (corners out 12 mm), MM
  (press 4 mm), smile (corners up 10 mm). The mouth-key falloff is
  measured from the **lip line** (3D distance to the inner-lip loop),
  not from the mouth centre — the centre-based falloff (radius 0.10 m)
  put the mouth corners outside the falloff, so EE/smile barely moved
  anything (measured max 1.9 mm / 1.0 mm); now EE moves 1,592 verts
  max 12.0 mm and smile 691 verts max 10.0 mm.
- Tongue keys: `tongue_up`, `tongue_out` (see Step 2b).
- Eye look: verified by iris world position — eye Z +15° looks left,
  -15° looks right (confirmed in renders, not assumed). Head yaw
  15° about local Y.

## Visual gate (looked at, not just measured)

All 16 stills rendered Cycles 32 sp, 960×720, AgX, wide framing
(head fills ~45% of frame height; dreads top + chin in frame).
`renders/`: `jaw000/050/100_front`, `jaw000/050/100_threequarter`,
`blink_front`, `look_left/right_front`, `headturn_left`,
`mouth_closeup_jaw100/jaw000`, `eyes_closeup_open/blink`,
`aa_front`, `oh_front`. Plus `diag_eye_left_tight.png` (tight
on-axis eye closeup).

- Mouth: jaw 0/50/100 clearly different — closed thin dark line,
  half open, wide open (~83 mm opening at 100%). Lip edges smooth,
  no spikes, no jagged rim. Teeth read as teeth (upper row + lower
  row), tongue pink and visible in the middle, gums/sock dark red
  around the edges. Corners read as natural creases.
- Eyes: brown iris + black pupil visible in both eyes, seated behind
  the lids, lids rolling over the ball. Blink nearly closes the eyes
  (thin slit remains). Eyes look left/right together, correct
  directions. Right eye's opening is narrower (20.2 mm vs 25.8 mm,
  measured) so it reads slightly more closed than the left — that is
  the measured asymmetry.
- Head turn: 15° yaw, dreads move with the head, nothing floats.
- AA vs OH are clearly different shapes (wide open vs pursed round).
- Clip: `renders/mars_proper_v2_proof.mp4` (72 frames @ 24 fps,
  480×270, Cycles 16 sp) — head turns left/right, jaw opens wide then
  closes, eyes look around, a blink, a short AA talking pulse, dreads
  sway with a lag. Keyframed rig in
  `MARS_proper_v2_clip.blend`. Contact sheet:
  `renders/contact_sheet.png` (16 stills, 4×4).

## Deliverables

- `MARS_proper_v2.blend` — rigged head (24 MB), `MARS_proper_v2.glb`
  (GLB export OK, Blender 5.2; the v1 GLB exporter bug in Blender 4.0
  does not apply). Saved at rest (jaw_open 0).
- `MARS_proper_v2_clip.blend` — same rig + the proof-clip keyframes.
- `METHOD.md` (this file). Scripts + logs in `scripts/`:
  `build_a_cuts.py`, `build_b_fit.py`, `build_c_rig.py`,
  `render_stills.py`, `render_clip.py`, `diag_deform.py`,
  `diag_weights.py`, `diag_eyes.py`, `diag_aperture.py`,
  `diag_eye_render.py`, `*_log.json`. Intermediates:
  `_work_cut.blend`, `_work_fitted.blend`.
- Do NOT re-render Scene 001 until Marquis says the mouth is good
  enough. Do NOT push to GitHub.
- Animation-research-library consultation (per `show-studio/AGENTS.md`
  Animation Laws) was NOT done for this job — the clip is a proof
  test, not a show shot; consult the library before animating Scene 001.
- Claude Code handoff documents (mouth work, "where it was doing the
  mouth correctly before it started messing it up"): checked Dec 6,
  2026 at 11:04 CST — NO handoff documents in GitHub yet
  (God-Molecule-Show-Studio main still f37dd782 Nov 22,
  God-molecule-production-stage main still f4788867 Nov 22,
  TRIPPEDD-Animation-Studio main Nov 22, TRIPPEDD-Production-studios-
  last commit Nov 27, open PRs still only #34/#35/#37 and #20 from
  Nov 27; GitHub code search for "weighted shard" found no mhvnsnt
  hit). This job proceeded on its own measurements instead.

## Still wrong / known flaws (honest list)

- **Tongue looks flat and a bit square/blocky** in the mouth closeup
  — it is the GNM tongue, low-poly, and at jaw 100 it sits low in the
  mouth. It reads as a tongue, but it is the weakest interior piece.
- **Small dark gaps at the eye corners** (canthi) where the ball does
  not fill the aperture — the socket cup is dark flesh there, so they
  read as shadowed corners, not holes. Acceptable; a caruncle (the
  pink bit at the inner corner) would finish it.
- **Right eye reads slightly more closed / sleepy than the left** —
  measured asymmetry (opening 20.2 mm vs 25.8 mm), not a rig error.
- **Residual face stretch at the lip line**: max 3.6x on 161 faces
  (0.1%) at the lip line/corners. Lip tissue has to stretch when the
  mouth opens 75 mm; the renders show smooth tissue, no spikes.
  If a future shot opens the jaw wider than 15°, re-measure.
- **Chin swings back 48.5 mm at full open** — the condyle slide
  cancels about half the rotation back-swing. Reads fine in 3/4 view;
  a 60 mm slide would cut it to ~33 mm at the cost of the lower teeth
  pushing ~15 mm forward.
- **Blink leaves a thin slit** (~2–3 mm) rather than fully closing —
  the upper lid drops 24 mm against a 25.8 mm opening. A full close
  would need ~28 mm of lid travel.
- **Texture flaws carried over from proper_v1**: blotchy/speckled
  face texture, dark dread tangles, nearly flat normal map, soft
  forehead detail. Not re-broken, not fixed — that is a texture job,
  not a rig job.
- **No bevel / remesh after the aperture cuts** — the rim reads
  smooth in closeup, so neither was needed; revisit if a closer shot
  shows a sharp rim.
- **EE/smile move the corners well now, but there is no full
  phoneme set** (only AA/OH/EE/MM + smile) — a talking show needs
  more mouth shapes.
- **GLB verified**: re-imported into an empty scene — all 13 meshes,
  12 bones, head vertex groups, head + tongue shape keys, and the
  Armature modifier (1 skin) survive the round trip. (The importer
  shows a stray 42-vert 'Icosphere' object; it is NOT in the .glb
  file — checked the JSON chunk — it is an importer artifact.)

## Eyes fixed — Dec 6, 2026 (`MARS_proper_v2_eyes_fixed.blend`)

Plain terms: the eyes were sitting a little too low in the white part
of the eye, and the file opened with the eyes shut. Both are fixed in
the new file. The mouth was NOT changed — Marquis said it looks good.

- **Measured on the real model** (full numbers in
  `../eye_measurement/eye_placement_proper_v2.json`): MediaPipe 478/478
  on an orthographic front render, raycast onto the surface, cross-checked
  against the aperture rim (the actual cut hole) and the iris discs.
  The iris sat ~4 mm too low on the image-left eye and ~2 mm too low
  on the image-right eye, measured against the centre of the white almond
  shape. Left-right and depth were already right, so nothing moved there.
- **Moved:** image-left eye (bone `eye.L`) straight UP 4 mm, to centre
  (-0.1485, -0.2185, 0.4353); image-right eye (bone `eye.R`) straight UP
  2 mm, to (0.1035, -0.2118, 0.4495). Socket cups moved up with the balls
  by the same amount. The balls stay seated just as deep as before
  (front of the ball ~3 mm behind the lids), so the lids still roll over
  them. After the move the top of the iris sits just under the upper lid
  (about a sixth of it covered, like a real eye) and a little white shows
  below the iris too — the iris sits in the middle of the white almond
  instead of low in it.
- **Two eye looks in the one file:**
  - DEFAULT / WANTED: all-white glowing eyes — objects
    `MARS_EYE_WHITE_L/R`, material `MARS_EYE_WHITE_GLOW` (white
    emission, strength 2.0), collection `Eyes_DEFAULT_WhiteGlow`.
    These are the ones visible when the file opens.
  - OPTION only: eyes with black pupils — the original objects
    `MARS_EYE_L/R` (brown iris + black pupil), collection
    `Eyes_OPTION_Pupil`, hidden on load (`hide_render` + `hide_viewport`).
  - To switch: hide the white pair and unhide the pupil pair (or the
    other way back). The armature carries a custom property `eyes_look`
    = `WHITE_GLOW_DEFAULT` saying which look is on. Both pairs follow
    the eye bones, so look-around works with either look.
- **Blink — lid only, both lids (researched, not guessed):** the blink
  was checked, not assumed. The eyeball centre moves 0.0 mm from open
  to half to fully closed, and the eye bones stay at 0 — the eyeball
  never moves to close the eye; only the lids move. Both lids move:
  the top lid comes down up to 24 mm and the bottom lid lifts up to
  8 mm, meeting in the middle with the top lid overlapping the bottom
  one — that is how real eyelids close (upper lid does most of the
  up-down travel; the lower lid lifts and slides slightly inward; the
  lids meet with the upper overlapping the lower, not edge to edge).
  `blink_L` moves only the image-left eye, `blink_R` only the
  image-right eye.
- **Blink roll fix (this job):** the first blink check found the blink
  did NOT actually close the eyes — a front-raycast over the eye
  opening showed 47% of rays (image-left eye) and 21% (image-right)
  still hitting the eyeball at blink 1.0. Cause: the original keys
  rolled the upper lid 4 mm BACKWARD (into the head) as it descended,
  so the lid slid behind the front of the eyeball instead of over it.
  Fixed in `scripts/fix_blink_roll.py` + `fix_blink_roll2.py`: the upper
  lid now rolls 8 mm FORWARD as it descends, hugging the front of the
  ball like a real lid rolling over the cornea. Travel is unchanged
  (upper down 24 mm, lower up 8 mm). After the fix the same raycast
  reads 3% / 0% ball visible at full blink (half blink: 34% / 21% —
  a real half-closed eye). The image-left eye still shows a small
  white crescent at the very top from a tight close-up angle (the
  ball's upper cap peeking over the lid line); from the front it is
  2–3% of the eye area. Fully removing it would need the brow/lid
  fold remodelled — the brow skin sits behind the ball's front, so no
  lid-key tweak can cover the cap. Left as a known limit; see
  `../eye_measurement/eye_placement_proper_v2.json`.
- **Saved-rest bug fixed:** the old file had ALL shape keys saved at
  1.0, so opening it showed the eyes closed and the mouth in every
  mouth shape at once (the proof renders only looked right because the
  render script reset the keys). The fixed file saves every shape key
  at 0, `jaw_open` 0 — it opens at rest, eyes open, mouth closed.
- **How the move was done (so it can be repeated):** eye bones moved
  in Edit mode (+Z only). Bone-parented eyeballs do NOT follow an
  Edit-mode bone move (their stored parent offset cancels it), so the
  pupil eyeballs were moved by translating their mesh verts +Z in
  world space and verified by their iris-disc centres (image-left iris
  0.4310 → 0.4350, image-right 0.4472 → 0.4492). The white-glow copies
  were duplicated after the bone move, so they followed the bones.
- **Proofs:** `../eye_measurement/proper_v2/` — `fixed_white_front`,
  `_side`, `_threequarter`, `fixed_white_eyes_closeup` (default look),
  `fixed_pupil_front`, `_threequarter`, `_eyes_closeup` (option look),
  blink sequence `fixed_blink_open/half/closed_closeup` + `half/closed_front`
  (eyeball centre identical in all three — printed in the render log),
  `fixed_white_ortho_front` + `fixed_pupil_ortho_front` + marked
  comparison `fixed_pupil_ortho_marked.png`, plus the test render
  `test_closed_pupil_closeup.png` (pupil look, blink 1.0 — proves the
  white in the closed closeup is the ball's top crescent, not the lid).
- **Mouth:** untouched in this job — no mesh, weight, or shape-key change.
