# Mouth + eye aperture fix, v3 — PROOF NOTE

## The plan (said up front, as Marquis demanded)

1. Start from a CLEAN head, not the cracked LOD2 v1/v2 — use the clean
   Blender-only head the proper-rebuild job already made, do not re-derive
   a second conflicting head.
2. Cut the mouth and eye apertures cleanly — proper Blender boolean cut on
   the clean manifold mesh, NOT face-delete by triangle centre.
3. Finish the cut properly — clean edge loop, lip thickness / inner lip,
   no jagged triangles, no blue fangs, no slit that stays a slit.
4. Fit the real GNM teeth/gums/tongue and real GNM eyeballs, seated behind
   the eyelids, on top of the actual ball of the eye. Lids must roll over
   the eyeball.
5. Skin weights — proper weight painting for jaw / lower lip / mouth, so
   jaw 0% vs 50% vs 100% actually look different.
6. Visual gate, with eyes — front, side, 3/4, jaw 0/50/100, plus mouth and
   eye close-ups. A render that looks wrong is a FAIL even if numbers pass.

## What was actually done, step by step

### Step 1 — clean head (reused, not re-derived)
Used the proper-rebuild job's clean head: `derived/proper_v1/MARS_LOD2_proper.blend`
(voxel remesh inside Blender 5.2.4 LTS, boundary 0, no cracks) and its
`derived/proper_v2/MARS_proper_v2.blend`, which already had the boolean cuts,
the GNM fit and the rig built on that clean head. No second head was derived.
Note: the task brief named Decimate COLLAPSE via `rederive_lod2_blender.py`
as the shrink method, but the proper v1 METHOD.md records that plain Decimate
COLLAPSE FAILED on this source (boundary 165,361, volume 20% low) and voxel
remesh was the method that passed. The voxel head was used; that conflict is
on the record, not silently ignored.

### Steps 2–4 — cuts, GNM fit, eyeballs (already in proper_v2, verified, not redone)
- Mouth + eye apertures: Blender Exact boolean with a prism cutter built from
  the MEASURED lip / eyelid contour, then only the faces the boolean itself
  created were deleted. Cut edge is the boolean intersection — a smooth loop
  at 4.5 mm mesh density — never a triangle-centre-in-ellipse selection.
  Rim lightly relaxed (2 passes, 0.35) with a short inward lip wall for
  thickness (mouth 5 mm, eyes 3 mm). Mouth rim 238 verts, eyes 109/118.
  No explicit bevel modifier was added — the rim was relaxed, not bevelled;
  see "still not perfect".
- GNM oral parts fitted behind the lip plane (arch-anchored similarity
  transform, scale 2.85; donor `derived/gnm_oral_donor/oral_donor.npz`,
  4,219 verts — NOT re-derived, NOT lost). Sock front cap removed so it is
  an open pocket lining the cavity, not a closed pocket hiding the teeth.
- Real GNM eyeballs (not glowing stand-in spheres): per-eye sphere fit,
  diameter = fissure x 0.80, iris 10.5 mm / pupil 5.2 mm native, both scaled
  by the same factor. Centre depth from the sphere fit so the lid rim
  touches the sphere and the cornea sits just at the lid plane.

### Step 5 — skin weights, and the two real bugs found by looking
The v3 asset went through three rounds, because the first two still failed
the visual gate. Each round was diagnosed by measuring, not by guessing.

- **v3** (`derived/MARS_LOD2_mouth_v3.blend`, SHA256
  `4d1ffae9ccb2d797306d7c4beed794b872a392ce1d728c1bfb5e6ca36df2af23`):
  removed the flaky `jaw_open` drivers (see below) and tightened the jaw
  weight falloff at the lip line from 22 mm to 3 mm. RESULT: FAIL — the
  mouth still filled with a curtain of vertical blue streaks at jaw 50/100.
- **v3b** (`derived/MARS_LOD2_mouth_v3b.blend`, SHA256
  `496143fa3ad1bd2b07d438d34eae3263d70eb1505b4079dfa6259a13f62da216`):
  found the curtain's real cause by measuring deformation per-vertex
  (rest vs jaw-open, evaluated depsgraph): 62 upper-rim verts (world z
  0.240–0.247, the forward-bulging upper lip) had jaw weight 1.0 because
  the weight split used mouth-frame lz, and the frame tilt plus the lip's
  forward bulge pushed their frame-lz below the lip midline. When the jaw
  opened they dropped ~80 mm, stretching their faces into the curtain.
  Fix: split the jaw weights by WORLD Z (lower-lip contour's world z by
  world x), not frame lz. Upper-lip-band verts with jaw>0.9 went 62 -> 0.
  Also seated the eyeballs 5 mm deeper (+Y), per the finished eye-measurement
  job (`derived/eye_measurement/eye_placement_measurement.json`): the v2
  orbs were 28 mm too far forward (front pole 25 mm in front of the lid
  plane); proper_v2's eyeballs were ~2 mm proud of the lid plane; correct
  seat is front pole 3 mm BEHIND the lid plane. Eyeball objects AND their
  eye bones moved +0.005 m in Y. RESULT: FAIL on the closeup — the wide
  curtain was gone, but the closeup showed thick blue BARS (prison bars)
  hanging across the mouth.
- **v3c** (`derived/MARS_LOD2_mouth_v3c.blend`, SHA256
  `a87fc185a88ca842442cd8f35d8d7875a66e7e9bd2bba0c36428bb1b45313bca`,
  24 MB — **the current asset**): found the bars' cause by measuring:
  the mouth at rest is a thin slit — the lip lines are only ~2 mm apart
  at the centre (lip_inner_upper z 0.2397, lip_inner_lower z 0.2377) — so
  a 4.5 mm voxel quad can span the slit. 27 skin faces straddled it, with
  some verts above the lip line (jaw=0) and some below it (jaw=1); at jaw
  100 they stretched into 75 mm vertical bars. No head face bridges the
  hole (bridging-face check: 0). Fix: DELETED those 27 straddling skin
  faces (a second pass caught 3 more the first box test missed; mixed-weight
  skin faces in the mouth box now 0), and set the 55 mixed-weight cavity-wall
  faces to one consistent weight each (the weight of the face's vert nearest
  the lip loop), so each wall quad moves with one lip, not both.

### The flaky jaw driver — found and removed, not worked around
The `jaw_open` custom-property drivers on the jaw bone (rotation + slide)
did NOT fire reliably on reload in headless Blender: evaluated jaw rotation
stayed 0.0 in three separate diagnostic sessions, and renders labelled
jaw=1.0 came out with a closed mouth in some runs and open in others. A
manual pose was also overwritten back to 0 by the driver. There are no
keyframes or actions overriding the pose (checked: action None, drivers 0
after removal). The drivers were REMOVED in v3. The `jaw_open` property is
kept as a documented animator control, but the render scripts now pose the
jaw bone directly (rotation 15 deg + slide -45 mm at jaw=1.0) AND verify
the pose through the evaluated depsgraph before rendering: chin verts must
have actually dropped (jaw 0 -> 0 mm, 0.5 -> ~37 mm, 1.0 -> ~74 mm),
retrying up to 3 times. In the v3c run every shot verified on attempt 0
(see `v3c_pose_log.json`).

### Step 6 — visual gate (looked at with eyes, all 17 v3c shots)
Renders: `derived/oral_proofs/mouth_v3/mars_mouth_v3c_*.png` (17 shots,
Cycles 32 sp, 960x720). Verified chin drop per shot:
jaw 0 -> 0.0 mm, jaw 0.5 -> 39.3 mm, jaw 1.0 -> 73.9 mm
(measured in the evaluated depsgraph, logged in `v3c_pose_log.json`).

What I checked with my eyes, shot by shot:
- **jaw000 front / 3/4**: clean at rest, no cracks, mouth a thin slit,
  eyes white slits, no black lines anywhere on the face. PASS at rest.
- **jaw050 front / 3/4**: mouth open smaller than jaw100, teeth visible,
  chin less dropped — 50% and 100% actually look different now. PASS.
- **jaw100 front**: mouth wide open, chin dropped, upper teeth in a clean
  row, pink tongue in the middle, red gums, lower teeth at the bottom.
  No curtain, no bars, no blue fangs. PASS — first time the mouth reads
  as a real mouth.
- **jaw100 3/4**: same, teeth + tongue readable from the angle. PASS.
- **jaw100 side**: mouth open as a clean gap in profile, teeth visible
  at the front, chin dropped. PASS, with a small note (below).
- **mouth closeup jaw100**: upper teeth clean row, tongue clearly readable
  (pink, centre), lower teeth along the lower lip, dark-red cavity behind.
  Lip edge smooth. No bars, no jagged triangles. PASS.
- **mouth closeup jaw000**: thin dark slit, clean overall. Small white
  teeth bits show through the slit where faces were deleted, and the rim
  has small notches at this magnification (see "still not perfect").
- **eyes closeup open**: eyeballs are there, white, lids over the top
  half. They still read half-closed / sleepy (see "still not perfect").
- **eyes closeup blink**: lids come down over the balls, right eye nearly
  closed, left eye still shows a white band. Blink works, does not fully
  close the left eye.
- **blink / look left / look right / headturn fronts**: blink shows thin
  slits (lids down); look left/right show no visible change because the
  eyes are all-white per spec (iris is underneath) — eye-look cannot be
  judged visually in the white-eye variant.
- **AA / OH fronts (jaw 0.5)**: two distinct mouth shapes, teeth and
  tongue visible in both. PASS as visemes.

## What is still not perfect (honest list, not hidden)
1. **Eyes still read half-closed at rest.** The eyeballs are now seated
   correctly per the measurement (front pole 3 mm behind the lid plane),
   they do not bulge, and the blink works — but the aperture is only
   ~20–25 mm tall and the heavy upper lid covers the top half of the ball,
   so at rest Mars looks sleepy / squinting. Making them read as open
   glowing eyes would need the eye aperture cut TALLER (upper lid line
   raised) — that changes Mars's look, so it is a decision for Marquis,
   not a measurement fix I should make on my own.
2. **Rest closeup: small white teeth bits show through the slit**, and
   the rim has small notches where the 27 straddling faces were deleted.
   Invisible at full-frame distance (jaw000 front is clean), visible at
   extreme closeup. A lip-edge smoothing / bevel pass on the rim would
   tidy this; proper_v2 only did a 2-pass rim relax, no bevel — that step
   from the original plan was not completed.
3. **Mouth corners at jaw 100**: faint vertical streaking in the skin at
   the far left/right corners of the opening (where faces were deleted
   and the wall meets the corners). Minor.
4. **Tongue and lower teeth are a bit blobby / faceted at closeup** —
   the GNM tongue shows flat facets on its top surface, and the lower
   teeth read as white blobs along the lower lip. Acceptable, could be
   smoothed.
5. **Eyeball facets**: the white ball's edge shows flat facets at eye
   closeup (771-vert sphere). Minor.
6. **Eye-look is unverifiable visually** in the white-eye variant (iris
   underneath per the appearance spec) — the eye bones rotate, but nothing
   visible moves. If Marquis wants visible eye-look, the iris needs to
   show, which the spec currently forbids.
7. **No bevel on the lip/eyelid rim** (see item 2) — the rim was relaxed,
   not bevelled. The closeups show the rim is smooth enough at the mouth
   at jaw 100, but the rest slit and the eye rims would benefit.
8. **Hair**: dread bones exist (6) and move with the head; hair was not
   separately tested in this job beyond the renders, where the dreads
   read fine and move with the head turns.

## Verdict
- **Mouth: PASS.** Real wide opening, real teeth/tongue/gums, clean smooth
  lip edge, jaw 0/50/100 clearly different, no cracks, no jagged triangles,
  no curtain, no bars. This is the first version that looks like a mouth.
- **Eyes: PARTIAL PASS.** Seated correctly (measured), no bulge, blink
  works — but they still read half-closed at rest. Needs Marquis's call on
  whether to cut the aperture taller.
- **Scene 001: NOT re-rendered.** Per instructions, Scene 001 is not
  re-rendered until Marquis says the mouth is good enough. This note is
  the evidence for him to judge by.

## Files
- Current asset: `derived/MARS_LOD2_mouth_v3c.blend` (SHA256
  `a87fc185a88ca842442cd8f35d8d7875a66e7e9bd2bba0c36428bb1b45313bca`)
- Superseded: `derived/MARS_LOD2_mouth_v3.blend` (curtain),
  `derived/MARS_LOD2_mouth_v3b.blend` (bars) — kept as records, do not use.
- Renders: `derived/oral_proofs/mouth_v3/mars_mouth_v3c_*.png` (17 shots)
  + `v3c_pose_log.json` (verified chin drop per shot).
- Key proof SHAs: jaw100 front
  `a51e7128c842628eae48042db8ebc3ddc2f1cd05e7d817193defeb0108df0d39`,
  mouth closeup jaw100
  `0b537702d83852c476648609744bfbd522cd7a5eeacb966866b062380c60fd64`,
  mouth closeup jaw000
  `5acedc6cc4a310b27294649cf7a7efe3524b53870efd8b769463ed4a85ff6ea2`,
  eyes closeup open
  `1d4ceef76cd20e94b65d1f9b025b11c515f42c0c91eba8c6bf9c77710c13f08e`.
- Scripts (all in `~/workspace/god-molecule/stream2/`):
  `derived/proper_v2/scripts/build_mouth_v3.py`,
  `build_mouth_v3b.py`, `build_mouth_v3c.py`, `build_mouth_v3c2.py`,
  `measure_deform_v3b.py`, `diag_anim_v3.py`,
  `find_bars_v3b.py`, `find_bars2_v3b.py`, `find_bars3_v3b.py`,
  `count_bars_v3b.py`, `check_v3c.py`, `isolate_bars_v3b.py`,
  `isolate_v3.py`; render scripts `render_mouth_v3.py`,
  `render_mouth_v3b.py`, `render_mouth_v3c.py`.
- Eye measurement (sibling job, finished): 
  `derived/eye_measurement/eye_placement_measurement.json` — v2 orbs
  28 mm too far forward; correct seated centres eye_A
  [-0.152, -0.2125, 0.431], eye_B [0.104, -0.2105, 0.449]; L/R flip is
  naming only, no orb was on the wrong side; GNM eye script used the
  bbox diagonal (0.0515 m) as the eyeball diameter, making its eyeball
  ~42% too small — do not use that script's centres.
- Nothing pushed, merged, or PR'd to GitHub. All work in
  `~/workspace/god-molecule/stream2/`, never only in /tmp.
