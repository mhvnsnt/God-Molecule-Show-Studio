# God Molecule Kevin skeletal walk/talk + Mars keys in Godot (Dec 21, 2026)

Next wave lane A on Godot world PR #109 (main cb5b696d). Episode 1 posted
cut untouched. Kevin ONLY static_v6_approved. Mars floating head only, no
body, silent, never TTS (owner voice only); second large background head
is the canon thought-projection feature, kept. 0 GTA/NMS material.
NOT landed to GitHub: staged pack for parent coordination.

## What was built (real skeletal route, no procedural substitute)
1. `build_skeletal_glb.py` exports skinned GLBs directly from
   static_v6_approved data: approved geometry, approved skin weights
   (top-4 renormalised after cluster decimation), bone hierarchy with
   inverse bind matrices, shape keys as glTF morph targets.
   - Kevin: 389,329 src verts / 775,630 tris -> 25,742 verts / 54,934
     tris (11mm cluster), 53 bones, morphs blink_R/L, AA, OH, EE, MM,
     FV, smile. Morph peak displacement preserved exactly vs source
     (blink_R 7.06mm, blink_L 8.58mm, OH 6.71mm, smile 7.45mm).
   - Mars: 185,099 src verts -> 22,995 verts / 46,817 tris (14mm),
     12 bones (root/neck/head/jaw/eye.L/eye.R/6 dread bones; eye parts
     rigid-weighted to eye bones), morphs blink_L/R, AA, OH, EE, MM,
     smile, tongue_up/out (blink peaks 32.07/28.29mm preserved).
   - Blender to Godot proper rotation applied to verts, normals, bone
     rest locals and IBMs by conjugation, so skinning is exact.
   - This replaces the world proof static posed mesh, whose mid-stride
     pose also had the old knee sign error (LeftLeg -0.55 hyperextension
     in build_assets.py). Fixed here by anatomical controller.
2. Godot project (`project/main.gd`) drives the skeletons live:
   - Kevin walk: leg_anatomy gait (hip +28..-15, knee 5..62, zero
     hyperextension), wave3 foot roll (ankle +13..-24, toe MTP to 48
     at toe-off), planted stance grounding (sole clearance gate),
     arm_anatomy counter-phase arms, elbow follow, finger fold with
     phase lag, pelvis roll/yaw + thorax counter-rotation, facing ==
     velocity, glance back at Mars mid-walk.
   - Kevin talk: locked Kokoro am_michael line (static-hair approved
     wav) + Rhubarb cues driving AA/OH/EE/MM/FV morphs + Jaw bone,
     blink train tied to speech with phrase-end blinks, look-at chain
     Spine2/Neck/Head toward Mars with saccade micro-lead, talk gesture
     with real finger curl and point beat, breathing, idle weight shift.
   - Mars keys: blink morphs, dread bone spring-lag (stateful springs
     driven by head angular velocity + bob, wave3), head/neck look
     tracking of Kevin (root look_at + head micro), real eye.L/eye.R
     bone tracking, jaw breathing micro only, viseme morphs held at
     zero (silent). Background double head: same skeletal GLB, slow
     blink/dread, silent.
   - World: CC0 island_tree_02 LOD MultiMesh ring + Poly Haven CC0
     grass_ground PBR ground from the world proof, sky/fog/filmic,
     blob contact shadow (sun shadows off for llvmpipe proof speed).
3. Proof: 12 s timeline (idle/listen, talk 2.6-7.61 s with exact
   subtitle line, walk 7.96-10.86 s, settle), Godot movie frames
   960x540 at 12 fps fixed (145 frames; subtitle label is authored for 540p) (llvmpipe under parallel-lane load),
   encoded 24 fps mp4 with Kevin line muxed at 2.6 s, Mars silent.
   Contact sheet sampled from the same frames, eye-checked.

## Gate (gate_check.py, measured)
See gate_metrics.json + project/telemetry.json. Headlines: GLB skin/
morph structure, morph peaks preserved, knee 5..62 zero hyperextension,
FK sole clearance min +7.5mm, FK arm clearance min +25.6mm, ankle
-24..+13, toe-off 48, facing dot velocity, blink/viseme/dread exercised
in-engine, Mars viseme max 0.0, FFT not executed (no Vulkan ICD),
GTA/NMS files 0.

## Honest defects / limits
- Decimation softens Kevin face/hands and Mars dreads at close zoom
  (same density as world proof); morph peaks preserved but morph
  falloff is cluster-quantised.
- Proof rendered 12 fps fixed and encoded 24 fps: motion steps at
  12 fps. No realtime fps claimed (Compatibility/OpenGL llvmpipe,
  no Vulkan, FFT ocean not in this clearing scene).
- Flat clearing ground (no Terrain3D in this lane project); trees
  sparser than world proof for render speed; sun shadows off, blob
  contact shadow only.
- Kevin has no eye bones/dials in approved rig: saccades are head
  micro-shifts leading the gaze turn (wave3 honest proxy). Mars eye
  tracking is real bone motion.
- Planted-foot locking is stride-calibrated grounding, not full IK
  foot locking; stance skate not re-measured in Godot (wave3 CPU
  gate mean 0.115/0.082 m/s stands for the controller).
- Talk gesture reads small at this framing; finger curl real but
  close-range detail. Mars face is blue vertex-colour material as in
  approved static, no PBR skin shader yet.
- Kevin scene scale x1.5, Mars x3.6, background head x18 upper-right background (labelled
  staging scales, ratio preserved from world proof).

## Rebuild
python3 build_skeletal_glb.py
xvfb-run godot --path project --resolution 960x540 --audio-driver Dummy
  --write-movie $PWD/work/frames/frame.png (absolute path required, relative fails write_begin) --fixed-fps 12 -- --proof
ffmpeg encode + mux kevin_line.wav at 2.6 s; python3 gate_check.py
Pack excludes Kevin/Mars GLBs (approved-rig binaries stay local-active
per registry; hashes in MANIFEST.sha256) and CC0 tree/PBR binaries
(re-pull via world lane fetch manifest); includes project source,
builders, gate, report, telemetry, contact.

## Finish pass (Dec 21, after restart drain interrupted prior lane at frame 34/145)
Verified real: GLBs, rhubarb, wav, shot_talk.png, 35 stale frames.
Missing then: telemetry, gate_metrics, mp4, contact, pack. Fixes made
before final render, eye-checked on shots: Mars GLB face is +Z, prior
look_at showed Mars facing away from Kevin and the background double
head was exactly occluded behind the main head; main Mars now
rotate_y(PI*0.7) 3/4 profile facing Kevin (PI alone showed back of
dreads), background head moved upper-right x18 so the feature reads in
every frame, Mars lowered + camera aim raised so neither head crops.
Sole penetration measured -16.5mm world in telemetry: +11mm model
ground offset, final sole_min +0.02mm. Rhubarb line has no A cue, MM
was 0: rest cue X now MM 0.4 (lips closed), FV remains 0 (no F/V
phoneme cue mapping exercised beyond OH for F; honest).
Final gate 55/55 (gate_check.py): telemetry 146 frames, knee
5.25..61.97 zero hyperextension, facing dot velocity 1.0, ankle
-23.9..+13.0, toe-off 47.9, blink max Kevin/Mars 0.98, visemes AA 0.8
OH 1.0 EE 0.45 MM 0.4 FV 0.0, Mars viseme max 0.0 silent, dread spring
max 0.618 rad, arm counter-phase corr -0.928, FK sole min +7.5mm, FK
arm clearance min +25.6mm, FFT not executed, GTA/NMS 0.
Proof: your_files/god-molecule-godot-kevin-mars-dec21.mp4 (960x540,
24fps encode of 12fps frames, 12.1s, Kevin line muxed at 2.6s, Mars
silent) + god-molecule-godot-kevin-mars-contact-dec21.jpg (6 frames
idle/talk/walk/settle, eye-checked, both heads visible all frames).
Pack staged in pack/ with MANIFEST.sha256, NOT landed to GitHub.
