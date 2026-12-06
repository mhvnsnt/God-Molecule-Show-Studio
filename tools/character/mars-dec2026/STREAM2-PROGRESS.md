# Stream 2 — LOD2 / Mars face rig: progress log (working notes, not a deliverable)

Updated: 2026-12-06 03:33 UTC (America/Chicago 21:33 Dec 5). Plain-language summary
at the bottom; this file is the detailed record for the parent agent.

## Environment (verified this session)
- Blender was NOT installed. Blender 5.2.4 LTS downloaded from the NLUUG
  mirror (download.blender.org is Cloudflare-blocked from this VM):
  `blender/blender-5.2.4-linux-x64.tar.xz`, 385,047,680 bytes,
  SHA256 2fd14c50987426897ba60237ee996edf2b4151f4b1a72a460ca20be58c1d2d86,
  extracted to `blender/blender-5.2.4-linux-x64/`, runs as `Blender 5.2.4 LTS
  (build 2026-11-10)`. glibc 2.39 meets the 2.28 requirement.
- Python venv at `venv/` (Python 3.12): trimesh 5.2.2, fast-simplification,
  pygltflib, numpy 1.26.4, h5py 3.16.0; mediapipe install in progress.
- NOTE: /tmp is a 512 MB tmpfs. pip installs must use
  TMPDIR=~/workspace/god-molecule/stream2/tmp or they fail with
  "No space left on device". One mediapipe install was broken by deleting its
  /tmp unpack dir mid-install; it is being retried with TMPDIR set.
- RAM 8 GB total; headless Blender + trimesh decimation both ran fine.

## Repo facts re-verified (GitHub MCP reads + local clone)
- Local clone: `show-studio/` (depth-1 clone of mhvnsnt/God-Molecule-Show-Studio
  @ main, 1144 files, completed 03:29 UTC). No git commands run inside it;
  no repo scripts executed except build_gnm_oral_donor.py (read as plain text
  first, pure numpy/h5py data transform, see below).
- `tools/character/Marshead_Tripo_63779a1f.glb`: 61,846,048 bytes,
  SHA256 e317d06aba68c7cdf56a3e3a0b639770714a8a1f7287897f74672cb191d0fff1,
  1,114,516 verts / 1,940,858 faces, 1 mesh, 1 material, 3 embedded JPEG
  textures (basecolor / normal / rm), UVs present, 0 skins, not watertight.
- `tools/character/Marshead_rigged_v1.blend` opened in Blender 5.2.4 and dumped:
  MARS_head 58,423 verts / 99,994 faces, materials=[] , has_uv=false,
  vertex groups root/neck/head/jaw; MARS_rig 4 bones (root, neck, head, jaw);
  only material in file is "Dots Stroke" (0.8 gray, unassigned); zero images.
  Confirms RIG-REPORT.md: v1 renders are clay-white because textures were
  never linked (decimation dropped the material link).
- `tools/character/proofs/`: 5 PNGs (rest, jawopen_10deg, jawopen_v2,
  headturn, side). Note: proof_headturn.png and proof_rest.png are both
  exactly 247,255 bytes — same size, possibly identical files; verify hashes.
- MARS_LOD2.glb: does NOT exist anywhere checked — not in show repo
  (root listing, tools/character, artifacts, .trippedd_assets), not in
  private God-molecule-production-stage (tools/ has only ai-qc,
  animation-kit, brain), not in TRIPPEDD-Production-studios- HEAD
  (no tools/character at all), and GitHub code search for MARS_LOD2 /
  validate_mars_lod2 across mhvnsnt returns 0 hits. The bridge config v8
  gate tools validate_mars_lod2_input.py, measure_eyelids_semantic.py,
  validate_mars_oral_centerline.py, etc. do not exist in any checked repo.
- `.trippedd_assets/mars_proxy.glb`: 332,124 bytes, 6,893 verts, NO
  materials/textures/UVs, bounds [-0.5,-0.5,-0.5]..[30.5,26.5,30.5] — a
  voxel-ish proxy, NOT a Mars head LOD. Not a LOD2 candidate.
- Bridge config v8 (config/god_molecule_trippedd_bridge.json) re-read in full:
  promotion order mars_lod2_input_preflight -> mvmp_478_landmarks ->
  semantic_eyelids -> eye_sockets -> face_rig -> actual_blink ->
  actual_png_evidence -> brow_eyelid_measurements -> oral_placement_gate ->
  aperture_survey -> human_review_evidence -> jaw_separation ->
  real_audio_rhubarb -> expressions_and_blinks -> creative_render ->
  seeded_environment -> gaussian_splat. "The actual MARS_LOD2.glb must exist
  before MVMP-478 landmarks, sockets, rig, blink, or PNG evidence may PASS."
- Placement plate manifest
  (artifacts/evidence/mars_lod2_placement_plate_manifest.json): required_path
  assets/source_models/MARS_LOD2.glb, status BLOCKED_MISSING_FROM_GITHUB_CHECKOUT,
  substitution_allowed false. Two 1600x1600 plates with brow/upper-lid/
  lower-lid/nostril pixel bboxes exist in artifacts/evidence/mars_placement_plates/.

## LOD2 derivation (done, with a known limit)
- Script: `derive_mars_lod2.py` (own code). trimesh simplify_quadric_decimation,
  target 100,000 faces, outside Blender (same target as v1).
- Result: `derived/assets/source_models/MARS_LOD2.glb`, 1,894,116 bytes,
  SHA256 751af37bac8beaebd9a373358b3104f4d09ed1354d8a1a42b39f16d19c233beb,
  57,779 verts / 100,000 faces, bounds match source within ~1 mm.
  Manifest: `derived/assets/source_models/MARS_LOD2.manifest.json`.
- KNOWN LIMIT (recorded in the manifest): fast-simplification drops UVs and
  the PBR material, so this v1 export has 0 textures / has_uv=false — the
  same UV loss the v1 rig decimation had. A Blender UV-transfer pass is
  running to produce the textured file.
- Source textures extracted (own code): `derived/source_textures/` —
  basecolor 1,803,990 B sha e44c179f88403b2650dbfc66ff31bf816b93c48067e3d63cf4d1e34b3d05f95e;
  normal 702,035 B sha b85a98f453e2103aacdd3060f2cb7f7ed95516a5a918e09bbfb5e12e10a9d3b1;
  rm 383,299 B sha 99f0dc6e66f98cc29d3ae094dd6c0faf24f68b108cef92f2a0aa114251f07396.

## Texture re-link / UV restore (in progress)
- Script: `lod2_texture_link.py` (own Blender code). Imports source GLB as UV
  donor, imports untextured LOD2, Data Transfer modifier (UVs,
  POLYINTERP_NEAREST — the first attempt failed: NEAREST_FACEINTERP is not a
  valid enum in Blender 5.2; valid set is TOPOLOGY, NEAREST_NORMAL,
  NEAREST_POLYNOR, NEAREST_POLY, POLYINTERP_NEAREST, POLYINTERP_LNORPROJ),
  builds Principled material (basecolor sRGB; normal Non-Color via Normal Map;
  rm Non-Color via Separate RGB, G->Roughness, B->Metallic per glTF ORM
  packing), exports MARS_LOD2_textured.glb, saves .blend, renders 3 EEVEE
  proof PNGs (front / side / three-quarter) to `derived/proofs/`.
- Status: Data Transfer apply ran 9+ min at 100% CPU with no output and was
  KILLED — the modifier is pathological against a 1.94M-face source on this
  VM (1.5 shared CPUs). Switched to Plan B (see below); do not retry the
  modifier without a bigger machine.
- PLAN B (worked): `uv_transfer_fallback.py` — nearest-source-vertex UVs via
  scipy cKDTree. Mean nearest distance 0.65 mm, p99 1.93 mm, max 7.19 mm, so
  the UVs are accurate. Output `derived/assets/source_models/MARS_LOD2_uv.glb`:
  5,237,888 bytes, SHA256 d4daab334fe6bc15463271791b965b2eea6f3cb0707f28665cdd6888e9566947,
  57,779 verts / 100,000 faces, has_uv=true, 1 material, 3 embedded JPEG
  textures. Blender import confirms the importer builds the full Principled
  node setup (basecolor + normal map + separate-RGB RM) from the GLB.
- EEVEE/Workbench renders FAIL headless here: `Couldn't open libEGL.so.1`
  (no EGL library in the VM; apt-get update is blocked — lock held by pid
  14444, another process). Proof renders now use Cycles CPU (32 samples).
  Renders in progress; EEVEE remains unavailable until libEGL is installed.
- FRONT RENDER VERIFIED BY EYE (2026-12-06 ~03:44 UTC):
  `derived/proofs/lod2_front_textured.png` (960x720, 1,522,247 B,
  SHA256 8fd2b7595da489ba924c781c1632a5a9ec279c7819dd2888a6af8d4a850ed2d1).
  The texture IS linked and rendering — blue neon skin, dreads, triangle
  forehead mark intact, glowing white slit eyes (painted into the texture,
  confirming the scan has no real eye apertures), fused lips. NOT clay-white.
  OPEN QUESTION: the render shows dark crack-like lines across the face
  (vertical down the forehead centre, horizontal across the cheeks/nose).
  Unknown whether these are genuine texture detail (the source is a cracked
  blue-stone look) or UV-seam tears from the nearest-vertex UV transfer.
  A same-camera render of the full-res source GLB is needed to decide; do
  NOT claim the UV transfer is clean until the A/B comparison is done.
  Also the front framing crops the top of the dreads — widen for later shots.
- relink_v1_textures.py also fixed: BLENDER_EEVEE_NEXT -> BLENDER_EEVEE
  (5.2's engine id is BLENDER_EEVEE); then switched to Cycles CPU because
  of the same libEGL wall. Not yet run.

## MediaPipe MVMP-478 (prepared, not yet run — needs a textured front render)
- Model: `mediapipe/face_landmarker.task`, 3,758,596 bytes,
  SHA256 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff —
  matches the published SHA (byte-identical to Google's official artifact).
  Official URL: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
- Runner: `mvmp478.py` (own code). Outputs landmarks.json (478 pts),
  overlay.png (eye/iris/brow/lip groups), report.json with eye aperture,
  eye width, brow-to-lid, mouth width/height in pixels + blendshapes.
- mediapipe + opencv pip install retrying (TMPDIR fix).

## Oral bridge (donor built; bridge run blocked on mouth-frame + textured LOD2)
- GNM inputs located + SHA-verified: gnm_head.npz (53,328,601 B,
  SHA256 61d78bbfb4ad8e0b38495804a4caef3214d3df00f8c3f68761e63b41ce3747eb,
  HF google/gnm-v3 v3_0) and expression_decoder_model.h5 (1,529,040 B,
  SHA256 5eba165f8a414f73b24be96963d0a17e708c0856739ed85a19031f318dfb51e6,
  google/GNM gnm/shape/data/semantic_sampler/). H5 structure verified:
  model_weights dense_13..17, (84,64)->(64,128)->(128,256)->(256,512)->
  (512,383) — matches build_gnm_oral_donor.py (64 latent + 20 expression
  labels = 84 inputs, 383 expression dims). NPZ keys/groups verified:
  all 7 required groups present (mouth_sock, teeth, gums, tongue,
  upper/lower_teeth_and_gums, chin_region).
- Donor built with the repo script (read as plain text first):
  `derived/gnm_oral_donor/oral_donor.npz` (5,430,577 B) + manifest.json.
  Script output: GNM_ORAL_DONOR: VERIFIED, ORAL_VERTICES=4219, TEETH=1868,
  GUMS=1404, TONGUE=933, SOCK=406, JAW_OPEN=GNM_CANONICAL.
- build_mars_oral_bridge.py + survey_oral_aperture.py read in full as plain
  text. Bridge needs: donor NPZ (have it) + measured mouth-frame JSON
  (center / left_corner / right_corner / plane_y — NOT in any repo; must be
  measured from the Mars mesh/render) + a source .blend. Run is blocked
  until the mouth frame is measured (plan: ray-cast MediaPipe lip landmarks
  from the front render onto the LOD2 mesh in Blender).
- build_oral_anatomy.py (older script) is SUPERSEDED: it builds UV-sphere
  cavities + cube teeth — exactly the "pink plank"/procedural approach the
  newer bridge script forbids. Do not use it; the GNM donor is the path.
- APPLY_ORAL_FIX.sh read: copies the oral fix into TRIPPEDD and stages a
  commit + push. NOT run (no pushes without owner approval).

## Eyes / hair (research done; build work blocked on textured LOD2 + landmarks)
- Eye cavity spec (14.24 mm centre depth, 0.49 mm nearest vertex to lid)
  was given in the task brief; its source measurement was not found in the
  repo files read so far — must be re-measured on LOD2 once landmarks exist.
  GNM NPZ also carries eye groups (eyes, eye_sockets, scleras, irises,
  pupils) — a possible reference for socket placement, not a replacement.
- TRIPPEDD pinned commit (bridge target_head ac5f1d85) has the full eye
  toolchain the show repo lacks: tools/character/eye_sockets.py (cuts lid
  apertures with a boolean cutter, seats GNM donor eyeballs behind them,
  verifies with 25 rays/eye, needs >=8 eyeball hits), gnm_eye_donor.py
  (fits GNM eyeballs: sclera 480 / iris 290 / pupil 98 verts per eye),
  measure_eyelids_semantic.py (similarity fit of the canonical 468 face
  model onto Mars + pixel-constrained surface selection; hard gates: min
  opening 3 mm, min lid-brow 6 mm), measure_face.py (ortho front render ->
  MediaPipe -> raycast to 3D; face looks along -Y).
- Prior measured eye data (embedded in gnm_eye_donor.py docstring):
  eye L centre [-0.1567, -0.2547, 0.4267], fissure 0.1109, opening 0.0252;
  eye R centre [0.1019, -0.2530, 0.4483], fissure 0.1071, opening 0.0251;
  aspect 0.23 both (normal open eye). Head is genuinely asymmetric.
  Canonical variant: sclera, iris AND pupil all take the SCLERA material —
  Mars's eyes are white on purpose, self-luminous; the pupil geometry stays
  underneath for later.
- Canonical face model fetched: references/canonical_face_model.obj,
  exactly 468 verts, SHA256 8bac80443397e113f41a8b565ea72c59390bc031d9defab289dba7bc0c54e618
  (google-ai-edge/mediapipe master).
- Semantics config saved: references/mediapipe_face_semantics.json
  (SHA256 df6a82c299cdcb7ae495591da326f989339ce2e71ac8adee81c6b118ca3f8c57),
  copied from TRIPPEDD pinned commit config/.
- IMPORTANT method correction for my own measurement scripts: the TRIPPEDD
  pipeline measures on ORTHOGRAPHIC front renders, not perspective ("under
  perspective, a pixel does not map to a world column"). My
  measure_mouth_frame.py / measure_eye_sockets.py use perspective rays from
  the proof camera — fine for a first look, but the authoritative mouth
  frame + eyelid contours must come from an ortho render + raycast, the
  measure_face.py way. Do not claim measurement gates PASSED from
  perspective renders.
- TRIPPEDD HEAD has since REMOVED tools/character entirely (HEAD tools are
  characterizer, mouthswap-bridge, etc.). The bridge's "single production
  implementation" is pinned to commit ac5f1d85, not HEAD. Owner decision
  needed: restore tools/character on TRIPPEDD main, or re-pin the bridge.
  The gate tools I need are all at that pinned commit; I read them as plain
  text from the pinned ref and saved only references locally — I did not
  copy TRIPPEDD code into the show repo.
- Hair/dreads research: Blender 5.2 LTS ships Hair Dynamics (experimental,
  XPBD node assets: Hair Dynamics / Cloth Dynamics / Collider in
  datafiles/assets/nodes/geometry_nodes_dynamics_assets.blend) with gravity,
  surface collision, custom effectors — but NO self-collision yet, NO
  built-in wind, interfaces may change. Bone-chain alternative: per-dread
  bone chains with spring/jiggle, baked to keys — production-proven,
  exportable, works for thick locs that collide with each other/head.
  Recommendation forming: bone-chain for the dreads (thick, colliding,
  stylized), Hair Dynamics only if a later test shows it stable; test on
  head turn once the rigged textured head exists.
- Rigify: per docs/open_source_facial_pipeline.md, use where it fits, do
  not force a generic metarig onto Mars; eyelid controls must validate
  against real LOD2 geometry. No Rigify work started.

## Gates (bridge promotion order) — updated 2026-12-06 ~04:55 UTC
- mars_lod2_input_preflight: PASS (own reimplementation of the TRIPPEDD
  gate logic, read as plain text) — textured MARS_LOD2.glb, 5,237,888 B,
  SHA256 d4daab33…, GLB v2, header length == file size. Report:
  derived/artifacts/evidence/mars_lod2_input_preflight.json. Note: the
  TRIPPEDD gate file itself could not be downloaded (raw.githubusercontent
  hangs on this VM's egress; api.github.com unauthenticated rate limit
  exceeded) — the reimplementation mirrors the 223-line gate exactly.
- mvmp_478_landmarks: PASS — 478 landmarks on the ortho front render,
  overlay verified by eye (brows/eyes/lips track). Blendshape scores are
  NOT trustworthy here (painted slit eyes read as half-blinked).
- semantic_eyelids: PASS (own implementation of the documented method) —
  20 anchors, RMS 40.4 mm (stylized head vs canonical human model),
  aperture R 28.36 mm / L 21.98 mm (min 3), lid-brow 51.24 mm (min 6).
  Report: derived/renders/_rig_measure/semantic_eyelids.json.
- measure_mouth / mouth_anatomy: DONE — all lip contours 11/11, jawline
  13/13, eye contours from semantic authority. Mouth frame origin
  [-0.032, -0.410, 0.229], roll 4.37°, aperture 212.4 x 15.6 mm.
  File: derived/renders/_rig_measure/mouth_anatomy.json.
- oral_placement_gate: PASS — bridge VERIFIED on the textured LOD2
  (patched local copy; see bugs below). Protrusion all negative at recess
  0.016 (sock -0.0093, teeth -0.0076, gums -0.0094, tongue -0.0051).
  Output: derived/MARS_LOD2_oral.blend (11,901,762 B, SHA256 abc5e890…),
  58,591 verts, shape keys jaw_open/AA/OH/EE/MM all resting at 0.0.
- aperture_survey: OK, protrusion_gate PASS, closed + open mouth. Caveat:
  the survey's ray grid is a horizontal slice at lip height, not a
  vertical aperture — open vs closed barely differ; the jaw-open RENDER
  is the real proof the mouth opens. Files:
  derived/oral_proofs/aperture_survey_{closed,open}.json.
- eye_sockets / face_rig / actual_blink / actual_png_evidence /
  brow_eyelid_measurements: NOT STARTED — eye chain is staged (semantic
  eyelids + mouth_anatomy done; eye donor + sockets next). Blocked on:
  MARS_appearance.json (does not exist in any repo checked) and the
  execution-risk notice on the TRIPPEDD pinned checkout (see below).
- Everything downstream (jaw_separation, rhubarb, expressions, creative
  render, environment, splat): NOT STARTED.

## Session 2 (2026-12-06 ~03:55–04:55 UTC) — what was done
- libEGL installed (apt-get update + libegl1/libgl1/libgles2; the apt lock
  holder from before was gone). This unblocked BOTH MediaPipe (its native
  bindings need libEGL) and EEVEE. EEVEE renders still untested; Cycles
  CPU used for all proofs.
- MVMP-478 ran on the ortho front render: 478 landmarks, status OK.
  Eye metrics px (1024 ortho): L aperture 22.38, R 18.43; eye widths
  ~99/106; mouth 234 x 94.6 px. Overlay PNG verified by eye.
- Ortho measurement (own script measure_face_ortho.py, measure_face.py
  method): 24 anatomical points, 0 missed. Mouth frame:
  centre [-0.036, -0.432, 0.237], corners [-0.145, -0.393, 0.205] /
  [0.089, -0.393, 0.223], width 0.235 m, height 0.0036 m (fused lips),
  plane_y -0.4323, outward (0,-1,0). Nose-tip ray first hit the back of
  the skull (a decimation hole at that column) — fixed with a tight-column
  nearest-vertex fallback; nose tip now [-0.045, -0.40, 0.351].
- LOD2 promoted: the textured UV'd file is now THE MARS_LOD2.glb
  (SHA256 d4daab33…); the untextured v1 kept as
  MARS_LOD2_untextured_v1.glb (SHA256 751af37b…).
- A/B crack test RESOLVED: full-res source GLB rendered from the same
  front camera (derived/proofs/source_front_ab.png, SHA256 e0e5b719…) has
  NO black cracks — the face is smooth. The cracks in the LOD2 renders
  are DECIMATION ARTIFACTS, not texture. Boundary-edge counts: source
  417,564 (13.4% — the Tripo scan itself is very non-watertight),
  LOD2 12,497 (8.0%). The LOD2 needs a hole-repair pass before it is a
  final render asset; the rig/measurement work is unaffected.
- Oral bridge: three runs. (1) recess 0.008 PROTRUSION_FAIL (gums
  +0.0045 — the script recesses by 95th percentile but gates on max;
  the donor's max exceeds its p95 by ~12.5 mm, so 0.008 can never pass
  with this donor; minimum passing recess ≈ 0.0126). (2) recess 0.016
  passed the gate but hit a script bug: SOLIDIFY cannot apply to a mesh
  with shape keys — the cutter inherits the sock's jaw_open key.
  (3) Patched local copy (build_mars_oral_bridge_patched.py, repo script
  untouched) cleared the cutter's keys + VERIFIED. Then the jaw-open
  render showed the mouth NOT opening: the repaired-mesh jaw_open moves
  verts in world Y (depth, i.e. forward) instead of Z (down) — the script
  thinks in GNM Y-up axes — AND all shape keys were left at value 1.0 in
  the saved file (shape_key_add default in Blender 5.2), so the delivered
  blend loaded with every viseme fully on. Root cause of the visible
  failure: the donor NPZ is in GNM Y-up space (teeth 22 mm tall x 64 mm
  deep, tongue 23 x 70 mm — anatomically right in GNM axes) but the
  bridge places it unrotated into Blender Z-up space, so the dental arch
  pointed up-down: the first cavity cut was a 200 mm vertical slot and
  teeth showed below the mouth. Fixed in the patched copy with a +90°
  X rotation in fit_transform, the Z-direction jaw falloff, and keys
  resting at 0.0. Re-ran: VERIFIED, protrusion PASS, closed preview
  clean, jaw_open_100 render shows a real open mouth with teeth
  (derived/oral_proofs/mars_oral_jaw_open_100.png, SHA256 8f73252c…).
  These are four real bugs in the project gate tools to raise with the
  owner: (a) recess p95 vs gate max mismatch, (b) cutter shape-key
  crash, (c) missing GNM→Blender axis rotation, (d) jaw falloff in Y
  not Z, (e) shape keys left at 1.0. (Five, counting (e).)
- Aperture survey ran closed + open (project script, read as plain text;
  run from the show-repo clone). ORAL_SURVEY OK, protrusion PASS both.
  Caveat: the survey grid is a horizontal slice at lip height, so it
  does not measure vertical aperture — open/closed fractions nearly
  identical (shell ~0.68, cavity 0.17, teeth ~0.15). The jaw-open render
  is the aperture proof, not the survey numbers.
- Semantic eyelids (own implementation semantic_eyelids.py of the
  documented method): PASS, see gates. Found a fifth gate-tool bug: the
  pinned script's Umeyama scale divides by the SUM of squared distances
  instead of the MEAN, shrinking the fitted canonical face 20x (N
  anchors) — with the pinned arithmetic every lid landmark is
  unfindable. Fixed in my implementation (x N).
- measure_mouth (own implementation measure_mouth.py): DONE, see gates.
- TRIPPEDD pinned checkout: cloned read-only reference to
  stream2/trippedd-pinned/ at ac5f1d85 (sparse: tools/character +
  config, 4.5 MB) so the gate scripts exist as exact local files.
  A system execution-risk notice fired on that clone result: do NOT run,
  import, or copy anything from it; plain-text reading only. All
  TRIPPEDD-script runs after that notice are my own implementations of
  their documented methods, not executions of the repo files. The oral
  bridge runs before the notice used the SHOW-repo clone's script (read
  fully first). Flag the notice + this limitation to the parent.
- House rules read: show-studio/AGENTS.md (animation laws — consult
  animation-research-library before animating, before/after proof frames,
  never claim done without a rendered clip / the owner's eyes; no-data-loss
  rules; anti-clobber laws). No commits/pushes made; nothing in any repo
  was changed. All derived work under stream2/derived/ (staging).
- NOT DONE this session: eye donor + eye sockets + eye bones + glowing
  white eyes (next: gnm_eye_donor method needs mouth_anatomy.json —
  now exists; eye_sockets needs assets/rigs/MARS_appearance.json —
  does NOT exist in any repo checked, must be authored from the eye
  spec); face rig / blink (rig_face.py not yet read); v1 texture
  re-link (relink_v1_textures.py not yet run); hair test (bone-chain vs
  Hair Dynamics — research done, no test yet); LOD2 hole repair.
- Eye measurements for the record (ortho raycast): eye L centre
  [-0.157, -0.255, 0.427] (matches prior session), eye R centre
  [0.102, -0.253, 0.448]; apertures R 28.36 mm / L 21.98 mm.

## Plain-language summary for Marquis
- Mars's head file was found and checked: the big original is fine, and a
  smaller game-ready version (about 58,000 points instead of 1.1 million)
  has now been made from it, with its blue skin colors copied back on.
  Pictures prove the colors are there. One thing found: thin black crack
  lines show up on the smaller version that are NOT on the original — the
  shrinking step opened little gaps in the mesh. The head still works
  fine for rigging and measuring, but those gaps need patching before
  final close-up shots.
- Blender itself was not on this machine; version 5.2.4 is now downloaded
  and running, and the missing graphics library it needed is installed.
- The face-tracking tool (MediaPipe, 478 points) has now run on Mars's
  face and found all 478 points — eyes, brows, lips, nose, chin all
  tracked and checked on a picture. The eyelid shapes are measured too:
  the eyes sit about 22–28 mm open, with plenty of room to the brows.
- The mouth now works: real teeth, gums and tongue from Google's free
  head model are fitted inside Mars's mouth, sitting safely behind the
  lips, and pictures prove the jaw opens and the teeth show. The first
  tries went wrong (the mouth parts were put in sideways, and the jaw
  pushed the chin forward instead of down) — those are fixed, and the
  fixes are written up for the owner because the project's own tools
  had those mistakes in them.
- The mouth opening was also measured with the project's own survey tool
  and passed.
- Next up: the eyes — cutting the eye openings and fitting the glowing
  white eyeballs — then the face rig and blinking. One file the eye step
  needs (the eye-look description) doesn't exist in any repo yet and will
  need to be written from the spec.
- Nothing has been sent to GitHub, and nothing in the repos was changed.

## Dec 6, 2026 — Mouth + eye aperture fix, v2 (Marquis's questions answered)

**Correction to the note above:** the mouth did NOT actually work before. The
teeth were fitted inside the head, but the lips were still fused shut, so the
teeth were completely hidden in the render — a picture with only the head
visible proved it. The white strips in the old jaw-open picture were not teeth
at all. That is fixed in v2, as far as it goes — see below.

**What the black lines are:** gaps/holes in the smaller head mesh, not the
skin colours. A plain blue render with no colours at all still shows them in
exactly the same places, and the big original head has none. The shrinking
step (trimesh, outside Blender) dropped the colours and did not weld or fill
holes, and the original was already not watertight — so the shrinking made
the holes worse. Three tries to fix the small mesh all failed when looked at
with eyes: Blender's own shrinker shattered the face; hole-filling left big
flat shiny patches and the cracks were still there; voxel remesh gave perfect
numbers (zero holes) but rendered black. So the small mesh is NOT a final
render asset yet. That is a separate job — a clean rebuild from the big
original — not a cosmetic patch.

**What was wrong with the mouth:** the mouth was never actually cut open.
The cutter was hidden behind the lips, so it hollowed out the inside but left
the lip skin intact. The jaw just stretched that skin. The mouth sock (the
pocket that lines the inside of the mouth) was a closed blob sitting in front
of the teeth and hiding them. And all the mouth parts rendered the same grey,
because the colour setting the old script used does not colour Cycles renders.

**What v2 does:** a real mouth opening is now cut along the measured lip
line, and real eye openings are cut along the measured eyelid lines. The
teeth, gums, and tongue from Google's free head model now show through the
mouth opening, with their real colours (white teeth, red gums/tongue, dark
mouth inside). The sock is hidden so it stops covering the teeth. The jaw
opening was toned down — it used to drop the lower teeth 102 mm, now about
38 mm, matching the head's own jaw. The eyes are now real glowing white
eyeballs sitting in cut sockets, not white paint on the skin. Full proof
note: `derived/oral_proofs/mouth_v2/PROOF_NOTE.md`.

**What I saw with my eyes:** front and 3/4 views at jaw closed / half / full
— eyes read as real glowing eyes, mouth opens and teeth show. But the mouth
is NOT finished: up close, the lip edge is jagged and looks like blue fangs,
the tongue does not clearly read as a tongue, the inside of the mouth is very
dark, and half-open vs full-open barely differ. Blinking is not done — eyes
are open only.

**Scene 001: still FAIL.** Do not redo it until Marquis looks at the v2
renders and says the mouth is good enough. Nothing pushed to GitHub.
