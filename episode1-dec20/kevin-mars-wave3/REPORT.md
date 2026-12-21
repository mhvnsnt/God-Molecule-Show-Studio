# God Molecule Kevin+Mars performance wave 3, Dec 21 2026

Watchable proof on the live-terrain preset. New small finished cut
reusing the owner-approved STATIC line, locked Kokoro am_michael voice
and Rhubarb assets (static-hair out/). This is a performance upgrade
proof on the approved line, not a new approval claim. Mars floating
head only, silent, never TTS. Title name only, exact subtitles, no
em dashes. Episode 1 posted untouched. Kevin static_v6_approved ONLY.

## Deliverables (your_files)
- god-molecule-kevin-mars-wave3-clean-dec21.mp4, 12.0s, 854x480, native 24fps
- god-molecule-kevin-mars-wave3-sidebyside-dec21.mp4, 12.0s, BEFORE approved STATIC / AFTER wave3
- god-molecule-kevin-mars-wave3-contact-dec21.jpg, 8-panel contact, eye-checked

## Upgrades implemented (ranked audit 1, 2, 5 + Mars)
1. Foot roll + planted foot (performance_wave3.foot_roll): measured
   ToeBase sign first (local-X positive = toe dorsiflexion, tip rises
   z -0.874 to -0.838 per +0.4 rad, both feet). Heel strike toe +10,
   flat stance +2..4, heel-rise roll to MTP +48 at toe-off, swing
   release. Ankle roll: strike +4, loading dip -7, midstance +13,
   toe-off plantarflexion -24. Stride calibrated from measured stance
   ankle travel: 1.052 m/cycle. Planted-foot locking: stance foot
   world x held at strike target, root correction absorbs gait-curve
   nonlinearity, root never reverses. Root height from stance-weighted
   sole with no-penetration floor. Contact shadow darkest/tightest
   when planted.
2. Walk arms: arm_anatomy.walk_arms counter-phase in scene, replacing
   render_cuts old same-sign swing. Solver abduction kept for clearance.
3. Look-at + saccades + blink: gaze chain distributed Spine2/Neck/Head
   (listen/talk toward Mars side, walk look-ahead with mid-walk glance
   back at Mars, settle to camera). Kevin has no eye bones or eye-look
   dials, so saccades are fast head micro-shifts leading the gaze turn
   (12 seeded saccades, eye-lead proxy, stated honestly). Blink rate
   faster while talking plus blinks at phrase boundaries.
4. Idle life: weight shift pelvis roll + counter spine + lateral sway,
   breathing with shoulder rise, micro head drift via saccade layer.
5. Mars: geometric look tracking of Kevin with spring-lagged head,
   real eye.L/eye.R tracking, stateful dread spring-lag driven by head
   angular velocity and bob (not sine-only), own blink train.

## Gates (wave3-gate.json)
- clearance_min_mm +14.5 (>= 0 PASS)
- knee 5.0..62.0 deg, hyperextension frames 0 (PASS)
- ankle -23.9..+13.0 deg, toe MTP 2..48 deg (toe-off peak 48)
- stance foot skate mean 0.115 L / 0.082 R m/s, max 0.514/0.354
  (baseline before planted locking 0.449/0.437 mean; max spike is the
  root-no-reverse clamp release at walk ramp)
- sole clearance min +1.4 L / +0.2 R mm (no penetration), swing max
  126/91 mm
- arm counter-phase corr hand-forward vs same-side hip flexion
  -0.972 L / -0.960 R (PASS, gate < -0.5)
- facing dot velocity min 1.0 (PASS)
- bg held frames 0, min consecutive diff 1.898 (live terrain PASS)
- root z range 0.732..0.785 m (gait bob from planted sole)

## Defects / honest limits
- Listen/talk look-at head turn reads subtle at this framing (Mars is
  staged behind Kevin's shoulder; gaze authored to Mars side, total
  yaw -0.34 rad distributed). Stronger turn would break the approved
  staging; owner call.
- Talk point gesture is small in frame; finger curl is real but reads
  at close range only.
- Skate max spike 0.51 m/s for a frame at walk ramp from the
  no-reverse clamp; mean skate is the honest headline.
- Kevin eye saccades are head micro-shifts (no eye bones/dials exist);
  Mars eye tracking is real bone motion.
- Shirt cloth (ranked 3) and hand contact IK (ranked 4) not in this
  wave; next ranked items.

## Rebuild
python3 render_wave3.py precompute; 4x segment 0/72/144/216 +72;
python3 render_wave3.py gate; python3 assemble.py
Deps: static-hair terrain_live + scene.bin, charfix raster_omp,
approved-rig controllers, armfinger arm_anatomy, promo-v4 music,
static_kevin.wav + static_rhubarb.json (approved assets).
