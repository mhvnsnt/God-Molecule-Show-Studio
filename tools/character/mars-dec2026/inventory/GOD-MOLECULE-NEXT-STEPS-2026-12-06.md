# God Molecule — What else do we need (canon-first, Dec 6, 2026)

Plain-terms list. Canon decides priority, not just what exists. Full inventory:
`derived/inventory/GOD-MOLECULE-REPO-INVENTORY-2026-12-06.md`

## What is done
- **Mars mouth — looking good, leave it alone.** v3c proper cut, real teeth/tongue/gums, jaw opens wide and clean. Do not change it.
- **Mars head — clean + rigged.** Proper v2: full Tripo source, Blender voxel remesh (no cracks), 12 bones, jaw, shape keys. Nothing pushed yet (separate eye/push job owns that).
- **Mars hair — now moves.** Spring-bone physics built Dec 6: 6 new tip bones (18 total), weights graded down each dread, real spring-damper simulation. Dreads follow head turns, trail, overshoot and settle. Files: `derived/proper_v2/MARS_proper_v2_hair.blend`, clip `MARS_proper_v2_hair_clip.blend`, proof `renders/mars_hair_proof.mp4`, method `HAIR_METHOD.md`. Honest label: spring-bone, NOT cloth — cloth is the wrong tool for dreads fused into one mesh. Still to tune: per-region stiffness (back softer, top stiffer), 3-bone chains for smoother curl.
- **Mars eyes — in progress, separate job.** Sclera measured, eyes being moved up to the right spot, all-white glowing eyes as default, black-pupil eyes as an option only. Plus Marquis's correction: blink is BOTH lids moving — top comes down, bottom lifts up to meet it, eyeball stays still. That job owns it; this job did not touch eyes or mouth.

## What needs Marquis to pick FIRST (nothing below can be built final until he does)
1. **Kevin direction — A, B, or C?** A "The Little Trader" (recommended), B "The Loud Cousin", C "The Small God". Draft: `workspace/god-molecule-stream4/KEVIN-MODEL-SHEET-DRAFT.md`. No Kevin rig, model, parts or concept art exists anywhere in any repo — only bible text. The "partially rigged Kevin" does not exist; that was a wrong assumption, now checked.
2. **Kevin finger count — 4 or 5?** Draft proposes 4 (cartoon standard). Changes the hand rig, so decide before modelling.
3. **Kevin duty line — pick one:** "I trade what bites." / "Everything's for sale, especially the free stuff." / "I came through the door. I did not read the sign."
4. **Mars eye aperture — taller cut or keep heavy-lidded look?** Eyes read sleepy at rest because the opening is only ~20–25mm tall. A look decision, not a measurement fix. (Eye job will ask.)
5. **Worlds — bless the Void first?** GM-WORLD-0001 Void (Scene 001) is a draft, not canon. No real splat/world exists in any repo — this is build work from zero.

## Next, in order (canon-first)
1. **Finish Mars's face** (eye job running): eyes seated + both-lids blink, white-glowing default, pupil option, then push everything to repo main.
2. **Kevin pick → concept art → model → Rigify body rig** (hand-placed bones; Mixamo auto-rig breaks on a 3-head pear body). Then Kevin face pipeline per the house facial-pipeline doc: MediaPipe 478 → eye sockets → face rig → real blink → PNG proof.
3. **Kevin face from Cape Jones face-rig kit** (`cape-jones/3d-assets/face-rig/`): 17-mouth swap-set + parametric face + vendored Rhubarb 1.14.0. Rebuild the mouth set to Kevin's big mouth / Preston Blair chart (+ chew + gape), flip pupil default (Kevin = bead pupils, CJ = white default). Never for Mars.
4. **Kevin movement from Western Heart clean clips only:** `western-heart/anims/show/cape-jones/` CMU clips (idle, talk_gesture, react_laugh, react_anger, drink, sit/stand) + UAL CC0 86 clips + owner-motion-bank 72 clips (non-combat slices only). Retarget via TRIPPEDD `retarget/retarget_core.py`, re-time for short legs, eye-check every clip. Do NOT use the 5,932-clip index — ~5,950 clips are commercial teardown bytes.
5. **Environments from zero:** Void (Scene 001), C60 Cage, cyberpunk alley — all drafts only. Build with TRIPPEDD render chain (`render/blender_scene.py`, `render_shot.py`, `post/finish.py`, `post/proof.py`, strip the PBR ground / orbit camera for the Void), dressing via CC0 Poly Haven manifests through `fetch_assets.py`. No `.ply`/`.usda`/capture exists anywhere yet.
6. **Hair polish + Kevin jiggle:** per-region dread tuning; Wiggle 2 (GPL-3.0, `blend-physics-playground/addons/wiggle_2_ultimate.py`) + Bone Physics collider for Kevin's belly/jacket and the door-squeeze wobble. Pick ONE wiggle addon, patch `bake()` for Blender 4.0.
7. **Voice scratch:** GM's own Kokoro/Piper TTS (`God-Molecule-Show-Studio/tools/voice/`) for placeholder lines; Mars + Kevin are still uncast — no cast voices exist.
8. **Scene 001 re-render** — only after Marquis says the mouth (and eyes) are good enough. Not before.

## What fits and will be pulled in (top 5)
1. TRIPPEDD-Animation-Studio `retarget/retarget_core.py` + `PIPELINE.md` fetch/catalog chain — motion engine + licence-gated CC0 sourcing.
2. Cape Jones `3d-assets/face-rig/` — face-system template for Kevin only (+ vendored Rhubarb).
3. Wiggle 2 (+ Bone Physics), GPL-3.0 — spring-bone jiggle for dreads, Kevin belly/jacket.
4. Western Heart clean motion clips (CMU show clips + owner bank + UAL CC0) — Kevin's starter acting library.
5. TRIPPEDD render/post/proof chain — shot → render → finish → proof for the worlds.

## What looks reusable but does NOT fit
- Western Heart 5,932-clip index, Tekken 7 SK_CH_* GLBs, WWE 2K26 game files (~119 GB) — commercial rips/teardown, not parts.
- XXXSL GTA "special physics" — GTA/Sollumz skeleton, wrong engine/show.
- Dream Girl 2D Grease Pencil puppet rig — finished rig, but 2D cutout; take the viseme/blink grammar only, Kevin is 3D.
- `drive-storage/animations/` FBX library (~100+ files) — licence unverified per file, human scale, combat-heavy.
- Cape Jones living room / Bannon stages — wrong worlds for the Void.

## Follow-ups still unverified
- `Mochiichao-Diamond-Version-2d-fresh-start` rig specs + `finish-gate` (possible house OTIO/EDL format).
- `TRIPPEDD-Production-studios-/tools/characterizer/` profiles (rigify.json/mixamo.json) contents.
- `physics-playground-pwa` Blender5 Rigify/retarget scripts (mixed provenance, not deep-dived).
- GitHub code search is unreliable here (returns 0 for "kevin" in repos where local grep finds it) — absence claims rest on listings + local grep.
