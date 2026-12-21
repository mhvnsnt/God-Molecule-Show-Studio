# Kevin rig/animation audit — what else he needs, ranked (Dec 20, 2026)

Owner Dec 20 20:16 CST: natural human arm sway/swing walking, bend/fold
fingers, close hands, "he needs more stuff — what else does he need,
what else would improve and upgrade this?" Approved rig only:
static_v6_approved. Episode 1 posted unchanged; next cuts/episode.

## Implemented this wave (arm_anatomy.py, proof video + gate)
1. **Natural walk arm swing** — measured mirrored shoulder/elbow signs
   (Left Z+, Right Z− for flexion; old code same-sign both arms, phase a
   quarter-cycle off the legs, no elbow/girdle). Now: shoulder −15..+30°,
   elbow 9..35° folding on forward swing, opposite phase to same-side leg
   (gate corr hand-forward vs same-side hip flexion ≈ −0.96 both sides),
   hand forward excursion ~0.20 m, shoulder-girdle protraction/roll,
   thorax counter-rotation −7° vs pelvis yaw +6°, head stabilisation,
   wrist lag, fingers relaxed curl with phase-lagged sway.
2. **Finger bend/fold/close** — measured curl signs (Right Z+, Left Z−;
   old talk gesture used extension sign on Right). Per-joint anatomical
   distribution MCP 75 / PIP 105 / DIP 60° at full fist, per-finger
   stagger (pinky most, index least), thumb opposition across palm,
   splay on open. Hand pose library: open / relaxed / half / fist /
   point / grip, blendable. ROM auto-correct clamps (elbow never
   hyperextends, finger PIP/DIP flexion only) like leg_anatomy.
3. **Talk gestures use the hands** — open → fist → point → open palm
   during locked-voice line, forearm raised, self-collision clearance
   kept ≥ +5 mm worst sampled (solver abduction + gesture lift).

## Ranked next rig/animation upgrades (industry order)
1. **Foot roll + toe-off + planted-foot IK** — ToeBase bone exists but
   unused; heel strike → flat → toe-off roll, stance foot locked to
   ground (no skate), pelvis height from leg length. Biggest remaining
   walk-realism gap after arms/legs.
2. **Spine/head look-at + eye saccades** — gaze target solver (Mars,
   camera, objects), eyes lead head by ~80 ms, blink rate tied to
   speech; brow/cheek dials already in the 25 shape keys, drive them.
3. **Shirt cloth reaction** — XPBD shell on torso (cape cloth precedent)
   so shirt folds at shoulder/armpit instead of stretching; armpit
   corrective shapes for arm raise.
4. **Hand contact / grip IK** — palm target solver for holding props,
   touching surfaces, handshake; finger wrap on cylinders (grip pose
   exists, needs contact solve).
5. **Weight shift + idle life layer** — stance sway, breath-coupled
   shoulder rise (have), micro head/eye drift, occasional gesture
   resets; never a frozen idle.
6. **Source mocap retarget** — pull free/open mocap (e.g. CMU/AMASS-style
   lawful sets) retargeted source-exact onto v6 skeleton for walk/talk
   base, authored controllers stay as correction layer. Named source
   only, never hand-tooled labelled as source.
7. **Facial phoneme upgrade** — Rhubarb cues exist; add coarticulation
   smoothing + jaw/lip coupling so visemes blend like speech, not steps.
8. **Corrective shapes at extremes** — elbow crease, knee crease
   (stretch frac noted in knee gate), shoulder cap at full raise.
9. **Finger weight cleanup** — Ring3/Pinky2-3 own almost no verts
   (measured); distal tips ride earlier joints. Reweight fingertip
   bands centred on joints like knee/ankle fix, gate tip travel.
10. **Full-body secondary** — belly/shirt jiggle-lite, hair if/when
    Kevin gets hair, contact shadows already in preset.

## Permanent gates added
Arm swing counter-phase corr < −0.5 vs same-side hip flexion; hand
excursion ≥ 0.15 m at full walk; elbow/finger ROM clamps asserted clean
every frame; finger fist tip-to-palm < open; clearance ≥ 0 mm;
knee 5..62° zero hyperextension (kept); facing == velocity (kept).
