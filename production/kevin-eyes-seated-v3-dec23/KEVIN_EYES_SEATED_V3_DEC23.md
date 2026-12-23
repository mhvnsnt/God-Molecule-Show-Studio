# Kevin eyes reseated wider + lower, blink/mouth/expressions/full-body (Dec 23, 2026)

**Candidate v3 NOT APPROVED — pending owner verdict.** On top of the only
approved Kevin rig `static_v6_approved`; approved body/legs/weights/voice
(Kokoro am_michael) byte-unchanged, Episode 1 posted cut untouched.
Supersedes v2 eye seat (PR #128) per owner: "eyes too close together and
too high."

## Why v2 was too close/high (measured root cause)
V2 seated globes on the very-dark painted cluster centroid. That cluster
includes brow/lash dark arc (z779-787) and medial nose shadow, pulling
centers medial and up: v2 IPD 62.6mm, eye z776.9/775.8, sitting on the
brow line. The painted fissure/sclera itself sits wider and lower
(front-projection scatter in proof/measure_scatter.png).

## Measured seat (multi-anchor, no guess)
Kevin landmarks: mouth centroid y-3.6 z699.0, mouth 55.7x9.9mm, nose tip
y+0.8 z730.8, chin z639.9, crown z905.6, bizygomatic (front cheek) 182.4mm.
Anchors: painted canthi centers IPD 65.6 z773.8; painted sclera centers
IPD 75.2 z771.4; canon IPD 0.40 x bizygomatic = 73.0 (human 0.45, GNM
stylized 0.34, Kevin broad head between); GNM eye-above-nose 34.8mm scaled
by Kevin/GNM nose-mouth = eye z764.9. Mean seat: **IPD 71.3mm
(+8.7 vs v2), eye line z768.7 (-7.6 vs v2)**, symmetrized about measured
mouth midline y-3.6: L center (104.2, +32.1, 768.7), R (100.5, -39.2,
768.7) mm. Eye height 48.5% of chin-crown (canon halfway), IPD/bizygomatic
0.39, eye 37.9mm above nose tip, 69.7mm above mouth.
Globe GNM donor R10.0mm, corneal apex 1.2mm recessed behind measured lid
plane, iris 11mm exact dark brown kept (L linear [0.071,0.028,0.016]),
pupil 4.2mm, warm sclera. Aperture almond 29x7mm centered 1.5mm below
globe center so upper lid covers top iris (narrow-eye read, no googly).
Lid drape onto globe shell, 0.55mm lid-margin rim, dark socket shell
behind aperture (canthi gaps read shadow, never see-through).

## Blink / mouth / expressions
- Blink whole-eye both sides: upper-lid skin rotates about globe center
  (margin z758.3/757.4, below lower fissure z763.7, gates) + lid cap shell
  sweeps down covering fissure; rim follows. Symmetric angle both sides.
- Talk anti-googly: squint driver (upper lid -2.4mm) in talk pose; AA key
  itself moves no eye verts (measured), v2 googly was brow-raise wf + high
  seat. V3 talk eye-check: no widening.
- Mouth line: real aperture loop smoothed (max 2.3mm), mouth-seal driver
  for MM/rest, lip-teeth min distance >0 in rest/AA/OH/EE/MM-seal/FV
  (worst FV 0.06mm near-contact, no penetration), jaw bone pivot/chin/
  jawline from approved rig, GNM teeth/gums/tongue + full sock, BP3D
  soft palate/uvula/pharynx, tongue clearances 1.5-10.5mm. Teeth colors
  neighbor-averaged (de-grit) + enamel lift, seat unchanged (6.4mm behind
  lip from v2 audit).
- GNM-named expression drivers (measured-anchor, labelled not GNM-kNN):
  brow_raise L/R +3.2mm, brow_furrow L/R 3.9mm, squint L/R, nose_wrinkle,
  mouth_seal, plus carried cheek_raise/nostril_flare/jawline_tense and
  approved AA/OH/EE/MM/FV/smile. Registry: FACE_SYSTEM_REGISTRY.json
  (drivers, seat method, gates; reusable games/shows, measure per head).

## Full body
Walk cycle on approved weights: anatomical leg swing, knee flexion only
0-37deg in proof cycle (zero hyperextension; approved gate 5-62 carried),
arm counter-swing + gesture, breathing chest, hip bob, facing = velocity
(dot 1.0), arm-torso clearance sampled min 46.7mm (forearm/hand mask,
sampled). Cloth: not simulated in this proof (shirt is body mesh);
self-collision gate sampled, not full cloth solver — stated plainly.

## Honest defects
Software painter renderer (no Blender on VM): flat facets, no contact
shadows/SSS; aperture edge still slightly jagged in extreme closeup;
lid cap edge can read in blink closeup; sclera slightly grey-blue in
shadow corners; mouth interior organs are BP3D muscles + GNM sock (no
mucosa surface, v2 gap unchanged). Eye-check zoomed front/blink/talk/
close/side before showing; rest/blink/talk in proof stills + contact.

## Files
build_v3.py, render_v3.py, gates_v3.py, make_video.py, make_contact.py,
measure_landmarks.py, scatter.py, report_v3.json, gates_v3.json,
FACE_SYSTEM_REGISTRY.json, kevin_v3_additions.npz, proof/ stills+contact+
video. Organs pack reused from v2 (kevin_v2_organs.npz, seats unchanged).
Rebuild: python3 build_v3.py && python3 gates_v3.py && python3 render_v3.py stills
