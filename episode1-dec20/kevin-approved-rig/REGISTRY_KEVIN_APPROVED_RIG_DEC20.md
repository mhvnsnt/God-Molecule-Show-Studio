# Kevin approved rig registry (Dec 20, 2026)

Owner verdict Dec 20 19:20 CST on knee-anatomical proof: "Okay perfect
now save that delete his old rig and save this as the only rig that's
used for him. Make sure it has all the upgraded stuff all the talking
all the blinking all the movements all the breathing all the life.
All the everything I've asked for plus the fixed legs and delete any
of the old broken rigs of him. Only keep this fixed rig."

## APPROVED — the only Kevin rig to use
- **static_v6_approved** (knee-anatomical, includes v5 hip-seat fix and
  v4 trapezius/clavicle/shoulder fix in its weight lineage).
  Local canonical: `~/workspace/god-molecule-kevin-approved-rig-dec20/`
  (`static_v6_approved/`, `kevin_body_weights_v6_knee.npy`,
  `controllers/`, `gates/`). Binaries stay local-active per prior
  precedent; rebuildable via landed build scripts; hashes in
  `MANIFEST.sha256` / `verification.json` in this pack.
- skin.bin sha256 `6cecad780974456b7463c1657ca0da87eb3c665e48f6caa36d8b8f90b58d10f6`
- weights sha256 `b2ab3c2fe9bbb1c1abf6f521d6f6469e96038fbf6a54abd2f7fd6d855b32d10f`
- Proof: `god-molecule-kevin-knee-anatomical-dec20.mp4`
  sha256 `eef367f8fb49adb4ba774f4d852135e3f77f4467e33b5d6c9ac951539f868e10`

## Verified present in approved v6 (Dec 20, before deleting olds)
- Geometry/parts identical to approved v4: cols.bin, lv.bin, tri.bin,
  meta.txt, skin.json byte-identical hashes v4=v5=v6; only skin.bin
  (weights) differs, in pelvis/leg bands only (outside bands
  byte-identical, per knee/hip gates).
- 25 shape keys/dials incl. blink_L, blink_R, AA, OH, EE, MM, FV,
  smile, tongue keys (skin.json keyvals, identical v4=v6).
- 53 Kevin bones (+12 Mars bones in shared static), jaw/eyes included
  in rig; rest pose unchanged.
- Talk: Rhubarb visemes AA/OH/EE/MM/FV + jaw exercised in knee proof
  and fullanim proof. Blink exercised. Locked voice Kokoro
  `am_michael` 0.95 (repo `voice/voices.json`, APPROVED default,
  weights hashes locked there) muxed in proofs, untouched.
- Breathing/idle/movement: `controllers/render_fullanim.py`
  (breathing chest/spine/shoulders/head micro, talk gestures, walk
  facing velocity, turn and walk back; gate clearance min +16.1mm,
  facing dot velocity 1.0).
- Turn chain + self-collision: `controllers/clean_turn.py`
  (whole-body chain Hips .30/Spine .10/Spine1 .10/Spine2 .12/Neck
  .14/Head .24, arm abduction solver, clearance gate; now pointed at
  static_v6_approved + v6 weights — arm/torso weights unchanged from
  v4 outside pelvis/leg bands, so clearance gains carry exactly).
- Fixed legs: `controllers/leg_anatomy.py` anatomical controller,
  auto-correcting ROM clamps (knee hinge 0..135 flexion only,
  hyperextension hard-clamped 0, hip -30..115, ankle -50..25),
  clinical gait; gate knee 5..62 deg, zero hyperextension frames,
  shorts-hem displacement 141.5mm -> 15.1mm at 60 deg flex.
- Hip seat flush: v5 gains in v6 lineage; forward-swing buttock
  displacement -28/-30mm -> -2.9mm, stride preserved.
- Trapezius/clavicle: v4 fix in lineage, owner "yeah it's good now"
  Dec 20 12:18 CST; gate in `gates/trap_gate.json`.

## SUPERSEDED — deleted, never use again
- static_v2 (upgradeB2), static_v4 (trap), static_v5 (walk-hip):
  local static dirs and old weight .npy files deleted Dec 20 after
  the verification above and after this registry landed on main.
  Their build scripts/reports/gates remain in repo history/packs as
  record only — never as build base. Episode 1 already posted is
  unchanged; this rig is for next cuts/episode/ideas.

## Permanent gates (all characters)
Whole-body turn (shoulder yaw >=50% of turn, hip yaw >5 deg at
0.9 rad); arm self-collision clearance >=0mm every sampled angle;
full-body test framing head+feet (scene-hidden legs only when
purposely staged); knee flexion sign measured from bone axes, knee
never negative; weight transitions centred on their joints;
seat above hip joint pelvis-dominant; facing == velocity.
