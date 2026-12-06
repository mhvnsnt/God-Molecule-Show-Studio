# GOD MOLECULE — REPO INVENTORY (reusable assets hunt)

**Date:** 2026-12-06 · **Scope:** READ-ONLY. No builds, no edits, no pushes.
**Owner:** mhvnsnt · **Method:** GitHub connector (MCP) directory listings + single-file reads,
local checkouts `~/workspace/god-molecule/stream2/show-studio` (God-Molecule-Show-Studio @ f37dd78)
and `~/workspace/god-molecule/stream2/trippedd-pinned` (TRIPPEDD-Production-studios- @ ac5f1d8, partial),
plus the Stream 4 drafts in `~/workspace/god-molecule-stream4/`.
Raw listing/search JSON saved under `raw/` next to this file; helper script `gh_inv.py`.

## 0. METHOD CAVEATS — READ FIRST

- **GitHub code search is UNRELIABLE for these repos.** Repo-scoped `kevin` search returns
  `total_count: 0` for `God-molecule-production-stage` and `God-Molecule-Show-Studio`, yet
  a local grep of the show-studio checkout finds "kevin" in 10 files (bible, research docs,
  knowledge graph) — the bible text Stream 4 already read. Scoped `user:mhvnsnt kevin` returns
  only 3 hits, all in `physics-playground-pwa` docs. **Every "not found" below therefore rests
  on directory listings + local grep, not on search.** Absence claims mean "not seen in the
  listings checked", not "proven absent from the repo".
- **176 repos** under mhvnsnt (search_repositories, 2 pages). Roots were listed for the ~30
  plausible ones below; the rest were judged by name/description only (see §7).
- **No file contents were changed, no branches created, no pushes made.**

## 1. HEADLINE ANSWERS

- **(a) Kevin: NO rig, NO model, NO parts, NO concept art exists anywhere checked.**
  The only Kevin material is TEXT: Bible A (`God-molecule-production-stage/src/components/ShowBible.tsx`),
  the unified bible DRAFT (`God-Molecule-Show-Studio/docs/GOD-MOLECULE-UNIFIED-BIBLE.md` §3.4–3.5, §6.2, §10),
  research docs, and the Stream 4 model-sheet DRAFT (local only, not in any repo).
  Direction A/B/C is still unpicked. Do NOT build a final Kevin.
- **(b) Western Heart motion: real, but mostly commercial teardown bytes — only the clean
  subsets are usable** (CMU show clips, owner-motion-bank, UAL CC0). See §3.
- **(c) Hair/cloth/spring-bone: YES — Wiggle 2 (GPL-3.0, vendored, open source) is the find.**
  Plus Bone Physics, Molecular+, and Blender built-ins. See §4.
- **(d) Environments/splats/worlds: NOTHING real exists in any repo.** Only the theme doc,
  a React viewer/simulator, and Poly Haven CC0 fetch manifests. See §5.
- **(e) Mouth/eye/lip-sync: YES — Cape Jones has the most complete transferable face system**
  (swap-set mouth kit + parametric face + vendored Rhubarb 1.14.0). Mars's own mouth is
  looking good and was NOT touched; Mars eyes/blink is a separate running job, not duplicated. See §6.
- **(f) The strongest ready-to-use piece overall is TRIPPEDD-Animation-Studio's retarget +
  render + post + proof chain**, with licence-gated CC0 asset fetching. See §2.

## 2. IN-HOUSE GOD MOLECULE / TRIPPEDD CORE (already owned by the show)

| # | Item | Repo + path | Made for | Fit |
|---|---|---|---|---|
| 2.1 | **Retarget core** — semantic bone map (Mixamo, CMU/BVH, UE/UAL, KayKit, 100STYLE, Mesh2Motion, Rigify DEF), rest-pose-relative world-rotation transfer, hips-height-scaled root motion, auto-facing yaw, mirrored-rig detection; CLI wrapper `retarget.py` | `TRIPPEDD-Animation-Studio/retarget/retarget_core.py` (14,636 B) + `retarget/retarget.py` | Retargeting mocap banks onto show rigs (Blender 4.2, `bpy`) | **FITS** — the motion engine for Kevin's body once a rigged Kevin exists. Needs a rigged Kevin input; Mars (floating head) can only use head/neck motion. Proportions warning: it scales hips by leg length — Kevin's 3-head body needs a Rigify rig with real joints placed where Kevin's joints are, not a scaled-down human. |
| 2.2 | **Render + shot pipeline** — `render_shot.py` (YAML shot spec, SHA-256 asset receipts), `render/blender_scene.py` (23,745 B: HDRI world, PBR ground, set pieces, characters height-normalised + auto-faced + retargeted, camera path/orbit/follow with baked shake + DOF on a bone, bone-targeted lights + flicker, particle embers/dust/sparks, sprite smoke/flash) | `TRIPPEDD-Animation-Studio/render_shot.py`, `render/blender_scene.py` | TRIPPEDD episode shots | **FITS** — the shot→render path GM's Void/C60 worlds need. Rework: Void needs no floor/PBR ground (no horizon), camera is locked ritual beats not orbit/follow; strip the ground + keep HDRI/lighting/camera/VFX. |
| 2.3 | **Post + proof** — `post/finish.py` (8 grades, grain, vignette, letterbox, titles/lower-thirds, music + timed SFX, loudnorm −14 LUFS / −1 dBTP, optional 9:16); `post/proof.py` (reopen bytes, ffprobe, SHA-256, 6 check frames, contact sheet, EBU R128 → proof JSON) | `TRIPPEDD-Animation-Studio/post/finish.py`, `post/proof.py` | Episode finishing / evidence bar | **FITS** — usable now for promos/clips and later for EP1 finish. No rework except grades per the bible's Void grade. |
| 2.4 | **Licence-gated asset fetch + catalog** — `fetch_assets.py` (budget + licence gate, handlers: Poly Haven, ambientCG, Kenney, Quaternius/KayKit via itch $0 flow, OpenGameArt, GitHub zips), `catalog/build_catalog.py` → `catalog.json` (19.3 MB) + `catalog.sqlite` (31.2 MB, FTS5), `find_asset.py`, `manifests/sources/*.json` (Poly Haven HDRIs/models/textures, CMU mocap, UAL, fonts OFL, Kenney, KayKit, OGA music/SFX/VFX) | `TRIPPEDD-Animation-Studio/fetch_assets.py`, `catalog/`, `manifests/sources/` | Sourcing only commercial-safe (CC0/CC-BY) assets | **FITS** — the house way to pull CC0 HDRIs, textures, models and mocap banks. This is how the Void/C60 worlds should get their dressing, not by hand-tooling. |
| 2.5 | **PIPELINE.md** — full pipeline doc (sources → fetch → index → find → shot → retarget → Blender → post → proof → visual QC) | `TRIPPEDD-Animation-Studio/PIPELINE.md` | Studio architecture | **FITS** — reference doc; GM should follow it, not reinvent it. |
| 2.6 | **Voice (in-house)** — Kokoro-82M (Apache-2.0) + Piper (GPL-3.0, quarantined as separate process) TTS, test WAVs, `tools/video_pipeline/voiceover.py` | `God-Molecule-Show-Studio/tools/voice/` (`kokoro_voice.py`, `piper_voice.py`, `kokoro_test.wav`, `piper_test.wav`, `README.md`, `PROOFS.md`, `RVC_APPLIO_WIRING.md`) | Scratch character line reads, local + keyless | **FITS** — unblocks the voice-first order for scratch/placeholder voices. No cast voices exist (Mars + Kevin uncast — bible open gap). Not final performance voices. |
| 2.7 | **Rhubarb → shape-key lip-sync (in-house)** — `RHUBARB_TO_VISEME` A–H/X map, keys `viseme_*` shape keys from Rhubarb JSON with frame-accurate starts/ends, fails loudly if Rhubarb JSON or shape keys are missing | `God-Molecule-Show-Studio/tools/animation/animate_rig.py` (+ `build_slice.py`, `rig_proxy.py`) | Mars lip-sync | **FITS** — the same script is the Kevin lip-sync path once Kevin has `viseme_*` shape keys. Already owned; no pull needed. |
| 2.8 | **Facial pipeline decision record** — MediaPipe 478-pt (primary) → Rigify (fitted to real topology) → OpenSeeFace (cross-check only) → Rhubarb (timing only); anti-regression rules; required sequence ending in PNG evidence + PASS/FAIL | `God-Molecule-Show-Studio/docs/open_source_facial_pipeline.md` | Mars face rig | **FITS** — the governing doc for Kevin's face pipeline too (Stream 4 draft §12 copies it). |
| 2.9 | **Splat theme doc + React splat-studio** — 5 world families, hybrid rule (splat env + Blender geometry + real Mars), evidence rule; `Viewport3D.tsx` = in-memory THREE.js point-cloud brush + particle sim | `God-Molecule-Show-Studio/docs/GOD_MOLECULE_3D_WORLD_SPLAT_THEME.md`; `God-molecule-production-stage/src/components/Viewport3D.tsx` (+ Blender-style panels, `src/types.ts`) | World design language; viewer/simulator | **NEEDS REWORK / FITS AS DOC ONLY** — the theme doc fits as-is. The React UI is a viewer/simulator only: no `.ply`/`.splat` loading, no USD, no Nerfstudio, no Polycam/Postshot/Luma (verified by file read). Do NOT extend it into a builder. |
| 2.10 | **Bible A + unified bible DRAFT** — ShowBible.tsx is the #1 authority; unified bible is DRAFT awaiting blessing | `God-molecule-production-stage/src/components/ShowBible.tsx`; `God-Molecule-Show-Studio/docs/GOD-MOLECULE-UNIFIED-BIBLE.md` | Canon | **FITS** — canon source, not an asset. Kevin's only existing material lives here (text). |
| 2.11 | **Mouthswap Bridge (TRIPPEDD)** — Rhubarb → timed mouth-swap exposure sheet (`mouthswap_timing.csv`, `mouthswap_plan.json`, generated `mouthswap_blender.py` building one image plane per mouth shape, CONSTANT interpolation) | `TRIPPEDD-Production-studios-/tools/mouthswap-bridge/` (`mouthswap_bridge.py` 15,282 B, `blender_mouthswap.py`, `README.md`) | 2D shows' mouth libraries (image-swap lip-sync) | **NEEDS REWORK** — built for 2D image mouths (Tahoma2D / ffmpeg compositing). Mars/Kevin are 3D shape-key/swap-set faces, so the CSV/plan logic transfers but the Blender output (image planes) does not. Useful only if GM ever does a 2D mouth-swap pass. |
| 2.12 | **Characterizer profiles** — `rigify.json`, `mixamo.json` profile files (existence confirmed via search; contents NOT read) | `TRIPPEDD-Production-studios-/tools/characterizer/profiles/` (+ `README.md`, `characterizer/`, `tests/`) | Character rig profiles | **UNVERIFIED** — could not verify contents in this pass; do not assume they fit Kevin until read. |
| 2.13 | **Wizard Gang rig docs** — `WG-RIG-TEMPLATE.md`, `WG-PRODUCTION-METHOD.md`, `REAL-ANIMATION-V2-STACK.md`, `FIRST-SHOT-SPEC.md`, `WIZARD-RIG-PROOF-PACKS.md`, OpenFaceFX wiring, `INDUSTRY-STACK-STATUS.md`, `BUILD-MAP-FREE-VERSIONS.md` | `TRIPPEDD-Production-studios-/docs/wizard-gang/`, `docs/` | Wizard Gang show rig/production method | **NEEDS REWORK / UNVERIFIED IN DETAIL** — docs only, not read in full this pass. Rig-template grammar may transfer to Kevin; the show content does not fit GM canon. |
| 2.14 | **Wizard-gang voice pipe (Chatterbox TTS)** — GitHub Actions renders Chatterbox TTS (ResembleAI/chatterbox, ~3.5 GB weights from HuggingFace), character refs in `refs/<name>-ref.wav`, characters: static (Enzo Amore gruff), cipher (Lio Rush feral), aaron-ruben (William Carlin deadpan); ~15–30 min/run on free CPU runners | `mhvnsnt/wizard-gang-voice-pipe/` (`README.md`, `scripts/render_voice.py`, `refs/`, `tools/`) | Wizard Gang character voices | **NEEDS REWORK** — the *pattern* fits (voice-clone TTS with a reference WAV per character is exactly what uncast Mars/Kevin need for scratch voices), but the three existing character voices are wrestlers and do NOT fit GM. Rework: add Mars + Kevin refs + entries, render new lines. GM's local Kokoro/Piper is faster for scratch; Chatterbox is the clone-quality step up. |
| 2.15 | **No Kitsu / Resolve / OTIO in either GM repo** (Stream 4 §3, not re-verified in full this pass) | — | — | **NOT FOUND** — location unknown, not disproven. May live in `money-machine-hq` or `TRIPPEDD-Production-studios-/tools/` (not checked). |
| 2.16 | **No `.ply` / `.usda` / capture / trained splat anywhere in either GM repo** | — | — | **DOES NOT EXIST** — confirmed by listings + Stream 4. Worlds work starts from zero (see §5). |

## 3. WESTERN HEART — FIGHTER RIGS / ANIMATION / PARTS

| # | Item | Repo + path | Made for | Fit |
|---|---|---|---|---|
| 3.1 | **Show-clip GLBs (CMU, free-use)** — 10 clips, ~200 KB each: `idle`, `guard_stance`, `prefight_intro`, `talk_gesture`, `react_laugh`, `react_anger`, `drink`, `run`, `sit_idle`, `sit_stand` (+ `walk`, `wave` in SOURCES.md table, files not seen in this listing) | `western-heart/anims/show/cape-jones/` + `SOURCES.md` | Cape Jones show acting, retargeted from CMU takes (140_06, 13_17, 18_08, 13_14, 18_10, 13_09…) via `tools/anim-retarget/retarget_rot.py` + `bone_maps/cmu_to_wh.json`, 30 fps | **FITS** — the cleanest ready-made acting clips in the whole hunt. CMU free-use incl. commercial, with credit line. `talk_gesture`, `react_laugh`, `react_anger`, `idle`, `drink` are exactly Kevin's acting vocabulary (trader haggling, appetite, confusion). Rework: retarget through `retarget_core.py` onto Kevin's Rigify rig; the source rig was a 160-joint Tekken 7 Alisa port — proportions must be re-solved for a 3-head body (see proportions note below). |
| 3.2 | **Owner motion bank — 72 clips, owner-granted** — Mixamo-convention 52-bone FBX→JSON conversions: wrestling grapples (suplex family, chokeslam, DDT), capoeira ginga/esquiva, drunken style; with a 140-move combat map | `western-heart/moveset-library/animations/owner-motion-bank/` + `OWNER-MOTION-BANK.json` (27,281 B) | Western Heart combat moves | **NEEDS REWORK** — licence is clean (owner-granted) and the format is Mixamo-convention so `retarget_core.py` eats it, but the content is combat. Only the non-combat slices transfer to Kevin (drunken-style waddle/gait, capoeira ginga as a loose trader sway, get-up/fall-over). Everything grapple/suplex is wrong for Kevin's body and for the show. |
| 3.3 | **Quaternius UAL CC0 — 86 clips** (UAL1 43 locomotion/barehand combat/reactions + UAL2 43 melee/weapon), GLBs fetched at build time from AshLane-prototype | `western-heart/moveset-library/animations/UAL-CC0.json` | Locomotion + reactions | **FITS** — CC0, human locomotion + reactions. Rework: retarget + re-time for 3-head proportions; strip weapon/combat clips. |
| 3.4 | **Animation index — 5,932 clips, 13 categories** (stances/walks/entrances/taunts/getups/grapples/strikes/submissions/high-flying/weapons…) | `western-heart/moveset-library/animations/ANIMATION-INDEX.json` (655,748 B) + `WMXIX-CLIP-INDEX.json` | Western Heart move library | **DOES NOT FIT (licence)** — the index is mostly commercial teardown bytes: WWF No Mercy 5,787 clips (`.npy`, 26-joint), WWE WrestleMania XIX 170 clips (70-bone Yukes), Tekken 3 divmot banks (7 characters), Tekken 6 (encrypted; 46 ending cinematics only), Urban Reign PPK pools. Great as an *index of what exists*, unusable as source motion for GM. See §8. |
| 3.5 | **Fighter rigs / customization parts** — `PARTS-REGISTRY.json` (1.1 MB), `CUSTOMIZATION-FILES-INDEX.json`, `HAIR-WIRING-STATUS-2026-11-08.md`, `PARTS-CLOTHING-SYSTEM-SPEC.md`, `eye-library/`, `decal-library/`, `body-morphs/`, `create-fighter/` | `western-heart/customization/` | Western Heart create-a-fighter | **NEEDS REWORK / MOSTLY UNVERIFIED** — per the Dec 6 parts hunt, the catalogue is mostly pending name-only rows with no geometry; the AshLane owner-made set (5 hair, 8 gloves, 8 footwear, 7 masks, 2 hoods, 6 wristbands, 4 rigged chains) is the usable exception. No WH fighter rig file was verified as a transferable Blender armature in this pass. A WH fighter rig is a full-size human fighter — joints, proportions and weight paint do not transfer to a 3-head pear body; only the *rigging method* (bone placement, weight-paint workflow) transfers. |
| 3.6 | **Quaternius character parts (CC0)** — hair GLBs (`Hair_Long`, `Hair_Buns`, `Hair_Buzzed`, `Hair_BuzzedFemale`, `Hair_SimpleParted`, `Hair_Beard`), eyebrows, with `QUATERNIUS_LICENSE_CC0.txt` + manifest | `western-heart/assets/characters/quaternius/` | Universal base-character parts | **NEEDS REWORK** — CC0 and real geometry, the right *kind* of part. But: human-scale hair/eyebrows for a realistic base head. Kevin's draft direction A is bald + one tuft; Mars's dreads are indigo/violet and stylised. These parts are donors/reference for scale and attachment method, not drop-in Kevin/Mars hair. |
| 3.7 | **WH mocap viewer** — stick-figure viewer that plays real source clip data (thrower cyan / victim orange, white grid, shadows) | `mhvnsnt/wh-mocap-viewer/` (`viewer.js`, `clips/` — 8 throw clips: t3/t7 winding-nut + suplex, thrower + victim JSON) | Testing WH throw animations | **DOES NOT FIT** — test tool for wrestling throws; the 8 clips are throw data. Only the *viewer idea* (play a clip on stick figures before retargeting) is reusable as a QC habit. |
| 3.8 | **WH teardown dirs** — `teardown/` (No Mercy / WMXIX / Tekken 3/6 / Urban Reign extraction) | `western-heart/teardown/`, `mhvnsnt/teardown-tekken7/` (TEARDOWN.md, TRANSFER-MAP.md, WIRING-PLAN.md — systems extraction, not assets) | Western Heart chimera build | **DOES NOT FIT** — commercial game extraction; systems notes only. See §8. |

### Proportions note (Kevin vs Western Heart fighters)

WH fighters are full-size adult humans (~7.5 heads). Kevin is 3 heads tall, pear-shaped,
short limbs, big belly, big hands/feet. What transfers: **clip timing and acting intent**
(idle sway, talk gesture, laugh, anger, drink, sit/stand), the **retarget math**
(`retarget_core.py` scales hips by leg length), and the **rigging method**.
What breaks: **limb-length ratios** (a human walk cycle retargeted 1:1 onto short legs reads
as frantic scurrying — re-time + reduce stride), **shoulder/hip width** (Kevin is ~1 head
wide at shoulders, belly wider — arm swings clip the belly), **hand size** (Kevin's big
hands need re-posed grips), **Mixamo auto-rig assumptions** (expects human proportions —
use Rigify with hand-placed bones, per Stream 4 draft §11), and **any throw/grapple clip**
(two-body human wrestling has no meaning for a solo pear-shaped trader). Every WH clip
needs a human eye-check on Kevin's rig before it counts as usable.

## 4. HAIR / DREADS / CLOTH / SOFT-BODY / SPRING-BONE

| # | Item | Repo + path | Made for | Fit |
|---|---|---|---|---|
| 4.1 | **Wiggle 2 (vendored, GPL-3.0)** — per-bone spring physics ("jiggle bones") for Blender armatures; enable per bone, tune stiffness/damping/gravity per bone. Source: github.com/n30z3n/blender-wiggle-bones-v3 v3.2.0. Known issue: `bake()` has a Blender 4.0 API incompatibility (`channel_types`); physics runs live on frame-change, bake needs a patch before export | `blend-physics-playground/addons/wiggle_2_ultimate.py` (66,180 B) + `addons/SOURCE.md` | Jiggle bones in Blender practice scenes | **FITS** — the top hair/dread find. Mars's indigo dreads are already weighted to 6 dread bones (v2 rig); Wiggle 2 is the spring layer that makes them *move* with the head instead of hanging stiff. Also fits Kevin's belly/jacket jiggle and the door-squeeze wobble. Rework: pick ONE wiggle addon (see 4.2), patch `bake()` for Blender 4.0.2, tune per dread bone. GPL-3.0, licence intact. |
| 4.2 | **Wiggle 2 rewrite (vendored, GPL-3.0)** — Labhatorian fork, from-scratch rewrite: full-bone collision (whole bone length, not just head/tail), per-bone collision objects, quality/iteration solver for ropes | `blend-physics-playground/addons/wiggle2-rewrite/wiggle_2.py` (65,681 B) + `README.md` + `LICENSE` | Long chains / ropes / whips | **FITS (alternative to 4.1)** — pick ONE; do not enable both (overlapping bone properties fight each other). Use the rewrite when dread chains need collision so they don't clip through Mars's head/shoulders; use 4.1 for the stable tested path. |
| 4.3 | **Bone Physics / Gravity Collider (vendored, GPL-3.0)** — gravity + collider workflow for hair/cloth bones; keeps jiggling bones from clipping through the body | `blend-physics-playground/tools/bone-physics/` (`__init__.py`, `operators.py`, `base_manager.py`, `mesh_helpers.py`, `README.md`) — source github.com/MiniEval/Bone-Physics | Hair/cloth bone colliders | **FITS** — pairs with Wiggle 2: Wiggle moves the dreads, Bone Physics stops them sinking into the head. Same GPL-3.0 vendoring. |
| 4.4 | **Molecular+ particle solver (vendored, GPL-3.0)** — self-colliding particles, cloth-like sheets, granular materials, links/springs; compiled C extension `molecular_core` | `blend-physics-playground/addons/molecular-plus/` (`SOURCE.md`, `molecularplus/`) — v1.21.9 release 2026-04-05 | Particle debris / cloth-ish sheets | **NEEDS REWORK** — the prebuilt wheel targets CPython 3.13; Blender 4.0.2 bundles Python 3.11, so it registers UI but fails at `import molecular_core` (verified 2026-10-14). Needs a matching Blender build or a from-source build of the C extension. Possible use: the C60 "splat aura" particle dressing (Stream 4 §5), not hair. |
| 4.5 | **Blender built-ins (documented)** — Cloth sim (capes/loose clothing), Soft Body (flesh jiggle), Rigid Body (props/debris/ragdoll), Armature + IK + Spline IK | `blend-physics-playground/addons/SOURCE.md` ("Blender built-ins used by the practice drills"); practice scenes `scenes/demo_playground.blend`, `scenes/scarlett_playground.blend` | Physics practice drills | **FITS** — no pull needed; these are Blender itself. Kevin's thrift jacket (direction A) is a Cloth-sim candidate; his belly is a Soft Body candidate. The practice scenes are drills, not GM assets. |
| 4.6 | **Bannon hair-growth + hair-physics bricks (JS)** — `bannon-hair-growth.js` (RDR2 decelerating growth curve, 6-stage ladders), `bannon-hair-physics.js` (lag-follow driver + wind + impact, beard-card sway, `skeleton_ref_26` mapping), `bannon-hair-physics-mapping.json` (285 KB, per-joint hashes/parents/rest pose for Elias + Enzo hair) | `Bannon/bannon-hair-growth-bricks/` | Bannon web-engine hair (Three.js-era bricks, headless-tested, workspace-only draft) | **NEEDS REWORK** — the *idea* (lag-follow + wind + impact per hair joint) is sound and the mapping file shows how hair joints hang off a skeleton, but this is JavaScript for Bannon's web engine, not Blender. Port the lag-follow math to a Blender driver or just use Wiggle 2 (4.1) instead. The growth curve itself is game logic with no GM use. |
| 4.7 | **XXXSL "special physics" (GTA/Sollumz)** — bounce physics copied donor-to-model on the GTA female skeleton (`.yft`/`.ydd`), one skeleton for the whole league | `XXXSL/ALL_MODELS_PHYSICS_RIGGING.md` | XXXSL adult sports game models | **DOES NOT FIT** — GTA/Sollumz pipeline, GTA skeleton, adult-game context. Nothing transfers to Blender/GM except the cautionary lesson (donor-physics transfer needs matching skeletons). |
| 4.8 | **WH hair wiring docs** — `HAIR-WIRING-STATUS-2026-11-08.md` + `PARTS-CLOTHING-SYSTEM-SPEC.md` | `western-heart/customization/` | WH hair system | **NEEDS REWORK / UNVERIFIED IN DETAIL** — docs, not geometry; may hold the hair-attachment method. Not read in full this pass. |
| 4.9 | **BlenRig (vendored)** — full Blender auto-rig system (`ops_picker_face.py`, `ops_picker_body.py`, `rig_functions.py`, guides, shape keys) | `blend-physics-playground/addons/blenrig/` | Blender character auto-rig | **NEEDS REWORK** — a real rigging system, but built for realistic human bipeds. Kevin's 3-head pear body breaks its proportion assumptions the same way Mixamo's do. Rigify (already the house pick) is the better fit; BlenRig is a fallback reference, not a pull. |

## 5. ENVIRONMENTS / VOIDS / SPLATS / WORLDS

| # | Item | Repo + path | Made for | Fit |
|---|---|---|---|---|
| 5.1 | **Poly Haven CC0 fetch manifests** — HDRIs, models, textures (57–58 KB JSON each, licence + URL per item) | `TRIPPEDD-Animation-Studio/manifests/sources/polyhaven_hdris.json`, `polyhaven_models.json`, `polyhaven_textures.json` (+ `ambientcg.json`, `kenney_3d.json`, `kaykit.json`, `quaternius.json`) | Commercial-safe environment dressing | **FITS** — the legitimate source for Void/C60/alley dressing (HDRI lighting, PBR textures, background geometry). Pull through `fetch_assets.py`, not by hand. |
| 5.2 | **Cape Jones living room (3D stage)** — `living_room.blend` (92 MB), `living-room.glb` (1.57 MB), `living_room_layout.json` | `cape-jones/3d-assets/living_room.blend`, `stages/cape-house/living-room.glb`, `stages/cape-house/README.md`; also `stages/jungle-outpost/` | Cape Jones show stages | **DOES NOT FIT** — a realistic sitcom living room (+ jungle outpost) for a different show's look. Wrong world entirely for the Void / C60 / alley. The *method* (a `.blend` stage + layout JSON + `.glb` export) is the right shape for a GM world file, but the content is not reusable. |
| 5.3 | **Bannon stages** — `stages/stickup-entrance-arena/` (only subdir listed) | `Bannon/stages/` | Bannon wrestling entrances | **DOES NOT FIT** — wrestling arena; wrong show, wrong scale language. Not inspected in detail. |
| 5.4 | **Scan-pipeline DESIGN (design-only)** — face/body scan design: FLAME vs SMPL licence flags, geometry-vs-texture split, "a scan is not a game model" | `physics-playground-pwa/docs/scan-pipeline/DESIGN.md` (47,519 B) + `FACE-FROM-PHOTO-PLAN-2026-11-08.md` | Physique Lab adult game (face/body scan → game model) | **NEEDS REWORK / RESEARCH ONLY** — design doc, nothing built. Its MediaPipe + photogrammetry notes are relevant background for the photo→splat capture step (Stream 4 §2), and its licence flags (FLAME 2023 Open CC-BY-4.0 vs SMPL non-commercial) are worth heeding. The adult-game purpose does not fit GM; do not pull the pipeline, only the capture reasoning. |
| 5.5 | **Dream-Infinite-World / build-your-own-world** — engine scaffold (`server.ts`, `src/`) + idea-bank notes (`ritual-objects.md`, `birth-chart.md`) | `mhvnsnt/Dream-Infinite-World/`, `mhvnsnt/build-your-own-world/` | Infinite-world engine / idea bank | **DOES NOT FIT** — no world assets, no splats; notes/engine scaffold for other projects. |
| 5.6 | **GM worlds status** — no `environments/` dir, no `.usda`, no `.ply`, no captures in either GM repo; Stream 4 draft Void `.usda` exists only locally (`~/workspace/god-molecule-stream4/environments/GM-WORLD-0001/`) | — | — | **DOES NOT EXIST** — the Void (GM-WORLD-0001), C60 Cage (GM-WORLD-0002) and alley (GM-WORLD-0003) are proposals awaiting Marquis's blessing. Nothing to pull; this is build work, not reuse work. |

## 6. MOUTH / EYE / BLINK / LIP-SYNC / PHONEMES

| # | Item | Repo + path | Made for | Fit |
|---|---|---|---|---|
| 6.1 | **CJ Face Rig — Telltale-style mouth kit + parametric face** — Layer 1: 17 discrete swap-set mouth meshes, exactly one visible at a time, driven by int `mouth_index` 0–16 (no blendshape interpolation, pixel-true hard-vector look); `CJ_FaceSocket` (parent to head bone), `CJ_MouthDriver`, legacy `CJ_EyeDriver`. Layer 2: GNM-style grouped expression vector `CJ_FaceParams` (20 floats): EYES blink_L/R, wide, squint_L/R, look_x/look_y (eye-darts); BROW brow_L/R, brow_squeeze; LOWER FACE jaw_open, smile, frown, grimace, smirk_L/R, mouth_shift_x (transforms on swap-set holders); TONGUE tongue_out, tongue_side (shape-keyed tongue card); IRIS pupil_toggle (0 = white eyes canon default, 1 = pupils for emphasis). 21 named presets (`cj_face_presets.py`, incl. 8 expression-matrix entries + 4 eye-darts), N-panel UI add-on (`cj_face_ui.py`). Proof scripts `proof_mouthkit.py`, `proof_parametric.py`. | `cape-jones/3d-assets/face-rig/` (`cj_mouth_kit.blend` 1.31 MB, `cj_face_parametric.blend` 2.27 MB, `build_mouthkit.py`, `cj_parametric_face.py`, `cj_face_presets.py`, `cj_face_ui.py`, `rhubarb_map.json`, `rhubarb_to_blender.py`, `proof/`) | Cape Jones 3D face (Telltale/hard-vector look, white-eyes default) | **FITS — top face-system find for KEVIN (not Mars).** The architecture is exactly what Kevin's draft needs: swap-set mouths + blink/wide/squint + brow + jaw_open + tongue + pupil toggle, driven by Rhubarb. Rework needed: (1) mouth meshes are CJ-shaped — rebuild the 17-mouth set to Kevin's big mouth + Preston Blair chart (draft §4, incl. chew + gape bonuses); (2) parametric layer drives transforms on swap holders, not shape keys on a real head — adapt to Kevin's Rigify face rig per the facial-pipeline doc; (3) pupil default is inverted vs Kevin (Kevin: bead pupils default, heavy lids; CJ: white default, pupils for emphasis) — flip the default; (4) do NOT apply any of this to Mars — Mars's mouth is looking good and is a separate job, and his eyes/blink are a separate running job. |
| 6.2 | **Vendored Rhubarb Lip Sync 1.14.0 binary (MIT)** — Linux binary + `LICENSE-Rhubarb.md` + SHA256, with `rhubarb_map.json` (Rhubarb A–H+X → mouth indices; Papagayo Preston-Blair names → indices) and `rhubarb_to_blender.py` (keys `mouth_index` from Rhubarb TSV/JSON or Papagayo .dat, CONSTANT interpolation, hard cuts) | `cape-jones/3d-assets/face-rig/tools/rhubarb/`, `rhubarb_map.json`, `rhubarb_to_blender.py` | CJ lip-sync | **FITS** — a vendored, licence-clean Rhubarb binary + the exact mapping script Kevin's lip-sync needs. The GM in-house path (6.3) keys shape keys; this one keys a swap-set int — Kevin's rig should pick ONE driver (shape keys per the facial-pipeline doc) and use this map as the translation table. |
| 6.3 | **GM Rhubarb→shape-key lip-sync** (see 2.7) | `God-Molecule-Show-Studio/tools/animation/animate_rig.py` | Mars lip-sync | **FITS** — already in-house; Kevin reuses it once he has `viseme_*` shape keys. |
| 6.4 | **Dream Girl 2D puppet rig** — Blender Grease Pencil cutout template: root stack head/arm_front/torso/legs/arm_back; eye assembly = eye + pupil_parent + pupil + lid + mask; mouth frames 1–10 = Preston Blair 10-viseme order; arms/legs as pose sets; hair as per-view piece sets; back views built not flipped; view codes FR/TQ/SD/BK; Rhubarb LipSync add-on pattern keys Time Offset / CTRL-bone int props; rig-proof PNGs: eyes (OPEN/HALF/BLINK/HAPPY/gaze), mouths (REST/BMP/NSTD/O1/O2/SMILE), poses, turntable | `dream-girl/rig/` (`DG_PUPPET_TEMPLATE.blend` 113 KB, `DG_TEST_PUPPET.blend`, `build_puppet_template.py` 29 KB, `gumball-structure.json`, `render_proof.py`, `CHECKPOINT.md`) + `rig-proof/` (eye/mouth/pose/turntable PNG sheets) | Dream Girl 2D cutout-puppet show | **NEEDS REWORK — grammar only, not geometry.** This is a 2D Grease Pencil puppet; Kevin is a 3D Blender character. What transfers: the viseme order (frames 1–10 = Preston Blair), the eye sandwich (lines/white/pupil/lid/mask layers), the blink-tween idea, the Rhubarb→int-prop driver pattern, and the proof-sheet habit (eyes/mouth/pose/turntable PNGs). What does NOT transfer: any mesh, bone, or weight. Also note the Gumball XFL structure it studied is REFERENCE-ONLY, licence unknown — structure may be studied, donor art may NOT ship. |
| 6.5 | **Cape Jones 2D puppet rig** — 28 sliced transparent PNGs (12 body, 7 hands, 9 face swaps: Mouth_Closed/Smile/Teeth/Open/Shout, Face_Angry, Eyes_AngryStrip, Eye_White_L/R), manifest + contact sheet + assembly preview; layer stack + pivot rules; honest note that arms/legs are single pieces (elbow/knee bend needs a cut) | `cape-jones/cape-jones-rig/` (`CAPE-JONES-RIG.md`, `sliced/`, `MANIFEST.json`) | Cape Jones 2D cutout show | **NEEDS REWORK — method only.** Same verdict as 6.4: the face-swap grammar (mouth/eye/hand swap sets, pivot-per-joint, hide-the-seam) is directly useful for designing Kevin's swap sets; the 2D art itself is CJ's character and does not fit GM. |
| 6.6 | **BlairWitch — 2D puppet rig/sheet creator** | `mhvnsnt/BlairWitch/` (`src/`, `editor/`, `tools/`, `docs/`, `examples/`) | 2D puppet animation production (implements the Mochiichao house rig standard) | **NEEDS REWORK** — 2D tool; feeds the Dream Girl template (6.4). No 3D use for Kevin/Mars. Listed so the chain is visible. |
| 6.7 | **Forge3D GNM head stage** — Google GNM parametric head (Apache-2.0): identity 253 components / expression 383 blendshapes / pose, incl. eyes, teeth, tongue; NumPy-only wrapper, weights from HuggingFace `google/gnm-3` (never committed); facial rig = expression blendshape deltas baked as shape keys | `Forge3D/forge3d/body/gnm_head.py` (+ `attach_head.py`, `morphs.py`, `forge3d/blender/shapekeys.py`, `pipelines/mixamo_map.json`) | Free 3D character generation (Tripo-quality at $0) | **NEEDS REWORK** — GNM is the same donor family as Mars's oral parts (teeth/tongue/gums), so the *expression architecture* (383 blendshapes → shape keys) is proven in-house. But GNM is a realistic human head; Kevin is a cartoon pear. Use as expression-design reference only. NEVER substitute GNM/donor/generated geometry for a source model (facial-pipeline anti-regression rule); Kevin has no source model yet, so GNM must not become one by default — concept art + approved model sheet first. Forge3D itself is PHASE 1: pipeline wired, **no models generated yet**. |
| 6.8 | **Forge3D pipeline** — text→concept→multiview→mesh→texture→GLB over local (TripoSR, TRELLIS, Shap-E, Hunyuan3D, InstantMesh) + free-API providers; cleanup/normalize postprocessor; handoff to retarget/rig | `Forge3D/` (`forge3d/pipelines/*.py`, `README.md`, `docs/`) | Free character generation | **NEEDS REWORK / UNPROVEN** — could generate Kevin *concept* meshes for Marquis to react to, but: no model generated yet, local-model topology still needs cleanup, textures are the weakest link, and Marquis's rule is industry-standard existing parts first, not hand-tooled/generated substitutes. Concept-only until a direction is picked. |

## 7. OTHER REPOS CHECKED / NOT ACCESSED

**Roots listed + judged plausible, covered above or thin:** God-Molecule-Show-Studio (local checkout),
God-molecule-production-stage, TRIPPEDD-Animation-Studio, TRIPPEDD-Production-studios- (local partial
checkout), western-heart, Bannon, XXXSL, cape-jones, dream-girl, Forge3D, BlairWitch,
blend-physics-playground, video-fix-tools (only an `ai-body-replace/` dir — thin, not surveyed),
Grok-Animation-Project (`docs/` + `pipeline/` only, not read in detail), Goodville-Show
(AGENTS/HANDOFF only — no assets seen), wh-mocap-viewer, AshLanev2 (web app + `ANIMATION_SOURCES.md`,
not drilled — animation-source list may hold more; flagged for a follow-up pass, not a fit claim),
wizard-gang-voice-pipe, ragdoll-wrestler (web physics playground, `content/` + `vendor/` not drilled),
Dream-Infinite-World, build-your-own-world, mystery-coast-ghosted (show bible + `source-material/`
not drilled), teardown-spore (TEARDOWN/TRANSFER-MAP/WIRING-PLAN — Spore creature-creator systems
extraction; squash-and-stretch creature-proportion *method* could inspire Kevin's door-squeeze,
but it is study notes, no assets — NEEDS REWORK/research only), teardown-tekken7 (systems notes),
drive-storage (models + animations — see §3/§6 + below), vendor-tools (`cascadeur/` README not read —
**unverified**), animation-research-library (public-domain film reference library — Gertie/Felix/
Fantasmagorie etc.; **FITS as style/timing reference only**, study the squash-and-stretch and
held-pose timing, do not reuse characters), samurai-jack-repo (`craft-for-our-shows/`, `method/`,
`primal/` — wordless-storytelling craft study; method reference only, not assets),
physics-playground-pwa (see warning below), Bannon `tools/mocap/` + `animation_bridge/` (see §7.1).

**drive-storage animations library:** ≥100 FBX files in the first listing page alone
(API caps at 100; total unknown, ~979 MB in that page). Names are Mixamo-style
(`Box Idle`, `Crouch Idle 02 Looking Around`, `Drunk Idle Variation`, `Dwarf Walk`,
`Breakdance Footwork…`, `Baseball Hit`, `Capoeira`…): 11 idle, 4 walk, 11 dance, 5 run,
0 talk/gesture/sit/wave/point in the page seen. **NEEDS REWORK — licence/provenance NOT
verified per file.** Do not pull blindly; verify each clip's source/licence, then retarget
via `retarget_core.py`. `Dwarf Walk` is the only short-body gait reference seen, and it is
still a human-proportioned dwarf, not a 3-head pear. The `models/` side is Bannon wrestler
GLBs (~60 MB each, Tripo-style) — **DOES NOT FIT** GM.

**physics-playground-pwa — WARNING, not fully surveyed:** a huge catch-all repo whose
scoped-search hits dominate every query (retarget 1,788 hits, Rigify 532, Mixamo 293 — mostly
this repo). It contains real Blender tooling (`tools/blender5/` Rigify finish scripts,
autorig, face/fluids dirs; `tools/video-mocap/` retarget scripts; `tools/roster/` Mixamo maps)
mixed with adult/NSFW content areas (`docs/build-a-bitch/…`, adult scaling research) that were
**not opened and are not relevant to God Molecule**. Its tooling is usable only with
per-file provenance checks; nothing from it is claimed as a fit in this inventory beyond
what is listed in §§3–6 via other repos. A dedicated, careful pass could surface more
Rigify/retarget scripts — flagged, not done.

**Not individually checked (judged by name/description only — no fit claimed, no absence claimed):**
all `cn-gigaleak-*` archives (study-only production-material leaks), all `brutalfistgrokversion*`
variants, `teardown-*` (Pokémon/Yakuza/Skyrim/Fallout/Persona 5/Shadow of War/BW2/HGSS…),
`chimera-rom*` / `chimera-emulator-hub` / `universal-emulator` (ROMs), `Mochiichao-*` (other game),
`pokemon-arena-*`, `Wrestli6game-3`, `Brutal-Fist`, `Infinity-Fighter`, `ConcreteDragon*`,
`off-the-top-rope`, `the-bastard`, `Goodville-Show` (thin, see above), `money-machine-hq`,
`os-harvest`, `agent-ops`, `muse-backup`, `box-storage` / `clouddog-storage` / `google-drive-repo`
(storage mirrors), `dispossessory-case` / `whitacre-v-law` / `homefront` (legal), `atlas`,
`steam-games-list`, `barebody-sheets`, `doa4`, `wwe-wrestler-models`, `WWE-2k-repo`,
`WWE-2k26-bf100-wave2`, `def-jam-fight-for-ny`, `game-reverse-engineering`, `steal-like-artist-archive`,
`disney-tva-bbb-pulls`, `font-wizard`, `texture-customizer`, `torbox-range-runner`, `M-OS-Daywalker-private`,
`God-Mode-OS*`, `pocket-studio`, `MPersona`, `theyard`, `mguide`, `CODEDUMMY*`, `Core-blueprint*`,
`Combat-RPG-prototype-`, `M-Hero-Simulator-`, `URBAN-MAYHEM-`, `Physics-sandbox-playground-`,
`Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-`, `Breakbones-hall-of-meat`,
`chimera-rom-nomercy`, `wrestling-game`, `wrestlemania-xix-mod`, `ragdoll-wrestler` (see above),
`scarlett-work-archive` / `madelyn-work-archive` / `genex-archive` / `ts-spaces-archive` /
`toon-mash-studio-archive` / `3d-toolkit-archive` / `animation-techniques-archive`,
`wizard-gang-storage`, `box-orphans`, `Core-blueprint-game`, `Mochiichao-Crystal-Version-2d`,
`Mochiichao-Diamond-Version-2d--mirror`, `Mochiichao-Diamond-Version-2d-fresh-start`
(house rig standard lives here per Dream Girl CHECKPOINT — `show/production/rigs/RIG-AND-SHEET-SPEC.md`
+ `CAST-RIG-SPECS.md`; **not listed in this pass — follow-up**: read those two spec files, they may
be the actual house rig grammar Kevin should follow), `Mochiichao-staging-vault`,
`teardown-reference-library`, `pokemon-code-study`, `pokebw2-private-reference`,
`cn-gigaleak-documents-archive`, `cn-gigaleak-cartoon-vault`, `cn-gigaleak-bonus-non-cn`,
`cn-gigaleak-space-ghost` (Cape Jones source-study), `johnny-test-parody`, `code-doctor`,
`GAME-Emulator`, `video-fix-tools` (thin), `Grok-Animation-Project` (thin),
`finish-gate` (Mochiichao EP01 finish-gate — may hold the house EDL/OTIO format Stream 4
could not locate; **follow-up**: check `finish-gate` for the Resolve/OTIO house format).

### 7.1 Bannon mocap + animation bridge (worth a line)

`Bannon/tools/mocap/` — video→clip via MediaPipe pose (`video_to_clip.py`), text→clip via
MoMask/MDM/MotionGPT (`text_to_clip.py`), dataset ingest with licence as a first-class field
(`ingest_dataset.cjs`; open sets: 100STYLE, CMU BVH, LaFAN1, ACCAD manual), clip clean
(denoise/despike/foot-lock), inbetweening, motion matching, harvest/segment tools.
`Bannon/animation_bridge/` — Three.js `SkeletonUtils.retargetClip` runtime bridge with
canonical Bannon/Mixamo bone map + source registry + licence gating (open-source engine code
reusable per licence; unclear/proprietary animation bytes reference-only).
**FITS as method/pipeline** — the licence-first ingest + MediaPipe-video-capture path is the
right way to grow Kevin's acting library (e.g. film Marquis acting the trader haggle, capture
via MediaPipe, clean, retarget). The content is wrestling/combat and the runtime is Three.js,
so neither transfers directly to Blender GM. **NEEDS REWORK**: Blender-side port of the ingest/
clean/match steps (TRIPPEDD's `retarget_core.py` already covers the retarget half).

## 8. COMMERCIAL RIPS — NOT USABLE (flagged, do not list as reusable parts)

- **WWE 2K26 game files** — `mhvnsnt/WWE-2k-repo`, `Bannon/2k26-raw/`, `mhvnsnt/WWE-2k26-bf100-wave2`
  (FitGirl repack bins, extracted `.cak` archives, `WWE2K26_x64.exe`, CAK toolchain, ~119 GB).
  Commercial game, NOT usable as parts. Only the indexes/catalogs around it and one retarget
  (`Bannon/assets/retargeted-2k26rig/cain_elias_2k26rig.glb` — own mesh on the commercial rig,
  mixed provenance) are Marquis-made.
- **Tekken 7 SK_CH_* GLBs** — commercial Bandai Namco rips (in `western-heart` teardown /
  parts catalogue). NOT usable.
- **Western Heart teardown animation bytes** — No Mercy (5,787 clips), WMXIX (170), Tekken 3
  divmot banks, Tekken 6, Urban Reign PPK pools (§3.4). Commercial game data, NOT usable;
  only the index/metadata is reference.
- **Def Jam: Fight for NY ISO** (`mhvnsnt/def-jam-fight-for-ny`) — commercial game ISO.
- **DOA4 teardown** (`mhvnsnt/doa4`) — manifest says no part files extracted yet; commercial source.
- **WWF No Mercy / WrestleMania XIX ROMs + reverse-engineered wrestler models**
  (`chimera-rom-nomercy`, `chimera-roms`, `wwe-wrestler-models`) — ROMs / reverse-engineered
  commercial models; NOT usable without per-file licence verification (none done).
- **CN gigaleak archives** (`cn-gigaleak-*`, `cn-gigaleak-documents-archive`, `steal-like-artist-archive`)
  — leaked production materials, study-only by their own descriptions; NOT usable as parts.
- **Teardown repos generally** (`teardown-*`) — systems extraction notes are study material;
  any extracted game bytes inside are commercial and NOT usable.

## 9. RANKED LISTS

### Top 5 fits worth pulling in first

1. **TRIPPEDD-Animation-Studio `retarget/retarget_core.py` + `PIPELINE.md` fetch/catalog chain (§2.1–2.5)** —
   the motion engine + the licence-gated CC0 sourcing method. Everything else hangs off this.
   First action: vendor it into the GM repos (neither has `vendor/` yet) and prove it on one
   CMU clip → a test Rigify rig.
2. **Cape Jones `3d-assets/face-rig/` — mouth kit + parametric face + vendored Rhubarb 1.14.0 (§6.1–6.2)** —
   the face-system template for Kevin. First action: study `cj_face_parametric.blend` + presets,
   then rebuild the 17-mouth set to Kevin's mouth chart once a direction is picked. Never for Mars.
3. **Wiggle 2 (+ Bone Physics), GPL-3.0 vendored (§4.1–4.3)** — spring-bone jiggle for Mars's
   dreads (6 dread bones already weighted) and Kevin's belly/jacket. First action: enable ONE
   wiggle addon on the Mars v3c rig in a test scene, patch `bake()`, eye-check the dread motion.
4. **Clean motion clips: WH `anims/show/cape-jones/` CMU GLBs + owner-motion-bank (72) + UAL CC0 (86) (§3.1–3.3)** —
   Kevin's starter acting library (idle, talk_gesture, react_laugh/anger, drink, sit/stand, waddle-adjacent
   drunken gait). First action: retarget `talk_gesture` + `idle` onto a Kevin test rig when it exists.
5. **TRIPPEDD `render/blender_scene.py` + `render_shot.py` + `post/finish.py` + `post/proof.py` (§2.2–2.3)** —
   the shot→render→finish→proof chain the Void/C60 worlds will ride on. First action: strip the
   PBR-ground/orbit-camera assumptions for the locked-ritual-beat Void, keep HDRI/lighting/VFX/proof.

### Top 5 things that look reusable but do NOT fit (and why)

1. **Western Heart's 5,932-clip animation index (§3.4)** — looks like a goldmine; ~5,950 of the
   clips are commercial teardown bytes (No Mercy / WMXIX / Tekken / Urban Reign). Licence kills it.
   Only the 72-clip owner bank + 86-clip UAL CC0 subset survive.
2. **Tekken 7 SK_CH_* GLBs + WWE 2K26 game files (§8)** — real character geometry sitting in
   Marquis's repos; commercial rips, not usable as parts, full stop.
3. **XXXSL GTA "special physics" + GTA female skeleton (§4.7)** — a working jiggle-physics
   transfer system, but built on Rockstar's skeleton in Sollumz for an adult sports game.
   Wrong engine, wrong skeleton, wrong show.
4. **Dream Girl 2D Grease Pencil puppet rig as a Kevin rig (§6.4)** — a finished, proof-sheeted
   rig with visemes + blink; but it is 2D cutout, and Kevin is a 3D Blender character.
   Take the grammar (viseme order, eye sandwich, Rhubarb driver pattern), leave the geometry.
5. **drive-storage's ~100+ FBX animation library (§7)** — Mixamo-style idle/walk/dance clips
   at human scale, licence unverified per file, combat-heavy, no talk/gesture clips in the page
   seen. Looks plug-and-play; it is not — every file needs provenance verification + retarget +
   re-timing for a 3-head body first. (Same verdict, secondarily: Bannon's ~60 MB wrestler GLBs
   in the same repo — wrong characters, wrong show.)

### Honourable mentions (fit, but later / smaller)

- GM's own Kokoro/Piper voice tools + `animate_rig.py` (§2.6–2.7) — already in-house; scratch-voice path.
- Poly Haven CC0 manifests (§5.1) — environment dressing, pull via `fetch_assets.py` when the Void build starts.
- Bannon `tools/mocap/` MediaPipe video-capture + licence-first ingest (§7.1) — grow Kevin's acting library by filming, later.
- `Mochiichao-Diamond-Version-2d-fresh-start` rig specs + `finish-gate` OTIO hunt — follow-up reads, not verified this pass.
- Cape Jones living-room `.blend` stage method (§5.2) — the file shape a GM world should copy, not the content.

## 10. WHAT COULD NOT BE VERIFIED

- GitHub code search returns 0 for terms provably present (Kevin in the GM bible) — all absence
  claims rest on listings/local grep, not search. A repo could hold a relevant file in a directory
  not listed here.
- `TRIPPEDD-Production-studios-/tools/characterizer/` profile contents (rigify.json/mixamo.json) — not read.
- Wizard Gang rig docs — listed, not read in full.
- `vendor-tools/cascadeur/` — README not read.
- `AshLanev2/ANIMATION_SOURCES.md` — not read; may hold more animation sources.
- `physics-playground-pwa` — deliberately not deep-dived (adult-content areas + mixed provenance);
  its Blender5 Rigify/retarget scripts are a known-unknown.
- `drive-storage/animations/` total count (API caps listings at 100; ≥100 files, ~979 MB in page 1).
- `Mochiichao-Diamond-Version-2d-fresh-start` rig specs, `finish-gate` (house OTIO/EDL format?) — not checked.
- `Grok-Animation-Project`, `Goodville-Show`, `video-fix-tools`, `mystery-coast-ghosted/source-material`,
  `ragdoll-wrestler/content|vendor` — roots only.
- Production-stage HEAD (`f4788867` per Stream 4 brief) not re-verified; local trippedd-pinned checkout
  is a partial (blob:none) checkout at ac5f1d8.
- No rate-limit hit this session (unlike Stream 4); ~60 MCP calls made without a 429.
