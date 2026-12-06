# Mars — December 2026 face work (proper rebuild)

All Mars head work done Dec 5–6, 2026, pushed to main Dec 6, 2026 per the
owner's explicit go-ahead ("Push everything, with LFS"). Large binaries
(`.blend`, `.glb`, `.mp4`, `.npz`) are stored in Git LFS — see the repo-root
`.gitattributes`. Renders (`.png`/`.jpg`) and text are regular git files.

## What is here

- `proper_v1/` — clean head from the full Tripo source via Blender voxel
  remesh only (boundary 0, volume +0.12% vs source). No trimesh. `METHOD.md`
  inside. Plain Blender Decimate failed (boundary 165,361) — see method note.
- `proper_v2/` — fully rigged head: `MARS_proper_v2.blend` (12 bones, jaw
  property `jaw_open`, clean boolean mouth/eye cuts, real GNM teeth/gums/
  tongue, dreads weighted to 6 dread bones). `METHOD.md` inside.
  - `MARS_proper_v2_eyes_fixed.blend` — eyes moved up to the measured
    correct spot (left +4mm, right +2mm, no sideways/depth). See
    `eye_measurement/eye_placement_proper_v2.json`.
  - `MARS_proper_v2_hair.blend` / `_clip.blend` — dread movement via
    spring-bone simulation. See `HAIR_METHOD.md`. NOTE: this is a
    hand-written spring-damper script, NOT the Wiggle 2 addon — a redo
    with Wiggle 2 Ultimate was ordered Dec 6, 2026 and is a separate job.
- `eye_measurement/` — sclera/almond measurements (MediaPipe 478 + ortho
  raycast + cut-rim). Almond widths 99.5mm / 107.6mm, heights 29.0mm /
  22.5mm. Proof renders in `eye_measurement/proper_v2/`.
- `MARS_LOD2_mouth_v3c.blend` (+ v2, v3, v3b at this level) — mouth work.
  v3c is the proper cut: clean voxel-remesh head, Exact boolean cut, real
  GNM teeth/tongue/gums. Mouth reads good — do not change it.
- `oral_proofs/` — mouth v2/v3/v3b/v3c proof renders.
- `v3_clean/`, `proofs*`, `renders/`, `assets/`, `gnm_oral_donor/`,
  `source_textures/`, `mvmp478/`, `rig_measure/`, `config/`, `artifacts/` —
  working intermediates, proofs, donors and measurements, kept whole so
  nothing is held back.
- `inventory/` — repo-wide inventory of reusable rigs/animation/hair/
  environment assets across the owner's repos, and the prioritised
  canon-first next-steps list.
- `scripts/` — the method scripts from `stream2/` (measure, render, fix,
  derive). `STREAM2-PROGRESS.md` is the running progress log.
- `references/` — canonical face model + MediaPipe face semantics used by
  the measurement scripts.

## Eye looks — read this before opening the file

- **DEFAULT / WANTED: all-white glowing eyes** — collection
  `Eyes_DEFAULT_WhiteGlow`, visible on load. Armature property
  `eyes_look = WHITE_GLOW_DEFAULT`.
- **OPTION ONLY: brown iris + black pupil** — collection
  `Eyes_OPTION_Pupil`, hidden on load. To switch: hide the white pair and
  unhide the pupil pair (or reverse). Both pairs follow the eye bones.

## Honest status — do not present as done

- **Blink is NOT fully closed yet.** Blink is lid-only (both lids move,
  eyeball stays still, 0.0mm measured), but the closed close-up still
  shows white — a large patch on the left eye, a slit on the right —
  even though the raycast reads 3%/0%. The picture wins: blink is a
  visual FAIL until a closed render actually looks closed. A redo job
  (fresh automated white-eye/almond-outline sensing tool) was ordered
  Dec 6, 2026 and runs separately — its output is NOT in this push.
- **Hair proof clip** in `proper_v2/renders/mars_hair_proof.mp4` was built
  on the old `MARS_proper_v2.blend`, NOT `eyes_fixed` — it shows pupil
  eyes and no blink. The redo clip (from `eyes_fixed`, white-glow both
  eyes, blink in the same clip) is part of the same separate redo job.
- Tongue is flat/square in closeup; blink leaves a 2–3mm slit; right eye
  reads sleepier (20.2 vs 25.8mm opening); texture is blotchy from v1;
  no full phoneme set yet. See `proper_v2/METHOD.md`.
- Scene 001 was NOT re-rendered. Do not re-render it until the owner
  says the mouth (and eyes) are good enough.

## Excluded on purpose

`.blend1` backups, `__pycache__`, `venv/`, the Blender binary, `tmp/`,
the raw Google GNM donor files (`gnm_head.npz`, `expression_decoder_model.h5`),
the MediaPipe `.task` model file, and any commercial game rips. The
`scene-001/` work in the workspace was NOT included in this push — it is a
separate decision.
