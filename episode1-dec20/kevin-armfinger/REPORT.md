# Kevin natural arm swing + finger fold (Dec 20, 2026)

Owner Dec 20 20:16 CST: more natural human arm sway/swing walking,
bend/fold fingers, close hands, more rig stuff, what else improves it;
how pull/wire more GTA6/OpenVI/NMS + Gaussian splat + seeded world;
episodes/storyboards/ideas, next episode idea.

## Kevin (static_v6_approved only, Episode 1 untouched)
Root causes measured: shoulder/elbow/finger flexion signs are mirrored
(Left local-Z +, Right local-Z −). Old walk swung both arms same-sign,
quarter-cycle off the legs, no elbow follow, no girdle counter-rotation.
Old talk gesture curled Right fingers with the extension sign.
`arm_anatomy.py`: walk_arms (shoulder −15..+30°, elbow 9..35° folding
forward, girdle protraction/roll, thorax counter-rotation −7° vs pelvis
+6°, head stabilise, wrist lag, relaxed finger curl lagged sway),
finger_pose/hand library (open/relaxed/half/fist/point/grip, MCP75/
PIP105/DIP60 distribution, per-finger stagger, thumb opposition, splay),
ROM auto-correct clamps. Talk gestures open→fist→point→open palm on
locked Kokoro am_michael line; hand inset 0-6s + fist pump, arm inset
during walk; Mars floating head silent, mountains far background,
contact shadows, anatomical legs kept.

Gate (gate.json): clearance min +5.1 mm; knee 5..62° zero
hyperextension; arm swing hand excursion L 0.217 m / R 0.196 m,
corr vs same-side hip flexion −0.961/−0.956 (counter-phase);
finger tip-joint to palm open 0.139 m → fist 0.065 m both hands.
Honest: authored gait not mocap; finger Ring3/Pinky distal weights
near-empty (tips ride earlier joints, reweight ranked in audit);
environment plate parallax not live 3D terrain (separate lane).

Audit + ranked next: KEVIN_RIG_AUDIT_RANKED_DEC20.md (foot roll/toe IK,
look-at/saccades, shirt cloth, grip IK, idle life, lawful mocap
retarget, phoneme coarticulation, correctives, finger reweight).

## World wiring (world/WORLD_AUDIT_DEC20.md)
Held/wired: Leonida layout 40,750 footprints + CC0 PBR (0 GTA assets);
true 3DGS world 1.11M splats 5 nested levels re-rendered 3 cameras;
seeded planetgen 6 NEW planets (20261-20266, all families, determinism
PASS, registry+contact); NMS tools built/run, pipeline refuses
substitutes; OpenVI built/run, no lawful input.
Not held exact: 0 GTA archives, 0 NMS GAMEDATA. Ranked lawful pulls:
own-copy NMS GAMEDATA → pipeline tune planetgen; own-copy GTA readable
RPF9 → OpenVI export; gsplat/Nerfstudio true 3DGS on own plates;
Terrain3D/Cuberact Godot seeded terrain; CC0 facade/car/palm variety.

## Episodes (EPISODES_STORYBOARDS_NEXT.md)
Ep1 posted; no numbered Ep2 script/storyboard exists. Treatments HAIR,
CUSTOMER IS ALWAYS RIGHT, NINTH LIFE; cold opens STATIC/MORNING/DUTY;
bits FINDERS KEEPERS/THE MANUAL/SOUP/THE ECHO — treatment/dialogue
level, no storyboards yet. Ranked: finish STATIC+HAIR cuts, Ep2 =
CUSTOMER, Ep3 = NINTH LIFE (season spine), MORNING/MANUAL/ECHO
interstitials. Owner calls: CUSTOMER vs NINTH order, Bible A vs
Recursive Room, bless Unified Bible, runtime.

Proof: god-molecule-kevin-armfinger-dec20.mp4 16.0s native24,
sha256 e40ea9865ff9a7ca55d314242e149eb75cf9baa6c1ac9dd555d0fcce542cb102,
side-by-side vs nextcut + contact sheet in your_files. Eye check:
walk arms counter-swing vs legs with elbow fold reads side view;
talk hands open/fist/point/open read in HANDS inset (upper-body crop,
fingers small in frame, elbows-out talk posture named defect next fix).
