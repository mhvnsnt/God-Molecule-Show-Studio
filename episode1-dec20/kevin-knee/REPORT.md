# Kevin knee anatomical fix (Dec 20, 2026)

Owner defect (Dec 20 19:05 CST): knees bending the wrong anatomical
direction, goat legs, weird triangle curve at the pants. Fix legs
anatomical with auto-correcting computing to industry standard, then
show it. Rig upgrade for next cuts/episode; Episode 1 already posted,
unchanged.

## Root causes (measured, two of them)
1. **Knee flexion sign inverted in every walk cycle.** Bone-axis signs
   measured from kevin_rig.npz FK (rest reproduced exactly, front +x):
   hip flexion forward = UpLeg local-Z negative (z=-0.5, knee x +0.192);
   knee flexion heel-to-butt = Leg local-Z **positive** (z=+0.5, ankle
   x -0.206 behind knee). Old walk code used `Leg z = -0.7*...`, i.e.
   shin kicked forward in front of the knee: **-40.1 deg hyperextension
   every step, both legs**. That is the goat leg. Ankle also wrong:
   old code rotated Foot local-Z, a lateral twist; sagittal ankle is
   local-X (x=+0.4, toe rises z -0.854 to -0.801).
2. **Pants triangle: weight transition 22cm above the knee.** UpLeg->Leg
   weights cliff at z=-0.125, knee joint is z=-0.344. Lower thigh and
   shorts hem were 100% Leg-bone, so bending the knee dragged that
   whole chunk around the knee pivot. Ankle transition likewise
   cliffed at z=-0.55 vs ankle joint -0.774. Midline duplicate seam
   verts split L/R and shorts-hem seam verts split Hips/UpLeg spiked
   when legs split (edge stretch p99.9 = 97x).

## Fix
- `leg_anatomy.py`: anatomical controller. Angles named by anatomy
  (hip flexion, knee flexion, ankle dorsiflexion), converted with the
  measured signs, ROM-clamped: knee hinge only 0..135 deg flexion,
  hyperextension hard-clamped at 0; hip flexion -30..115, abduction
  +-25, rotation +-30; ankle -50..25. `autocorrect_pose()` clamps any
  incoming pose and reports corrections (legacy goat pose: knee
  -40.1 -> 0 hyperextension removed, ankle z-twist removed).
  Gait keyframes clinical ranges: hip +28 strike to -15 toe-off, knee
  5 strike / 20 loading / near straight midstance / 62 swing peak,
  ankle plantarflexion after strike, dorsiflexion midstance, push-off.
- `build_v6_weights.py` -> static_v6 candidate (v5 hip gains kept):
  UpLeg/Leg share redistributed in a smooth band centred on the knee
  joint (patella front lower, back crease higher), Leg/Foot centred on
  the ankle joint, midline crotch verts blended pelvis + both legs,
  seam verts Laplacian-smoothed where neighbour weights disagree.
  Total leg-chain weight preserved, outside bands byte-identical to
  v5, rest unchanged, head weights/shape keys (blink/visemes)/locked
  Kokoro am_michael voice untouched, talk/blink exercised in proof.
  static_v4 remains approved; v5 hip and v6 knee are candidates for
  next cuts until owner verdict.

## Gate (gate.json)
- Knee flexion old: -40.1..0 deg both legs. New: **5..62 deg, zero
  hyperextension frames** in 240 sampled frames.
- Shorts-hem/lower-thigh displacement at 60 deg knee flex:
  141.5mm mean (v5) -> **15.1mm (v6)**; hem stays with thigh.
- Shin displacement at 40 deg plantarflexion: 54.5 -> 5.8mm.
- Leg-band edge stretch hip30/knee60: p99.9 97.5x -> **8.2x**
  (seam spikes gone; p99 2.90 -> 2.83, honest: frac>2 rises
  1.3% -> 2.5% as the crease now actually folds instead of a rigid
  chunk rotating).
- Eye-checked side legs + side full contact: swing heel trails back
  and up, stance leg near straight, shorts hem flush, no triangle
  curve, no goat shin. Honest residual: tiny seam bump on back calf
  in some frames, authored gait not mocap, in-place walk.

## Proof
- god-molecule-kevin-knee-anatomical-dec20.mp4 (8s, native 24fps,
  BEFORE goat knee v5 | AFTER anatomical v6, side legs 0-4s, side
  full 4-8s, locked voice muxed)
- god-molecule-kevin-knee-anatomical-contact-dec20.jpg
- leg_anatomy.py / build_v6_weights.py / render_proof.py / rig.py /
  gate.json in this pack. Local active: kevin_body_weights_v6_knee.npy,
  static_v6/ (binaries not in repo, rebuild via build script).

## Permanent gate for walk rigs
Knee flexion sign measured from bone axes before any walk code ships;
knee angle never negative in any frame; weight transitions centred on
their joints (knee -0.344, ankle -0.774), never above them; side leg
closeup eye-check at swing peak before showing.
