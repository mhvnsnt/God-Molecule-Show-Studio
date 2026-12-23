# Peanut self-collision + actual jaw bone (Dec 22, 2026)

Owner verdicts: top teeth clip through upper lip when talking; need self
collision lips/teeth like real people, all head/face parts industry
collision. Jaw bone rig: chin/jawline move speaking, actual jaw.
Measured/computed, no guess, no hand tooling, no dark shots.

## Root causes measured
- Penetration localized by ray-cast front-surface measurement (lip verts vs
  teeth/gums/tongue/sock front surface): rest 46 upper-lip verts, max 6.9mm,
  at x +0.051..0.060, z -0.25 (canine region). Skin asymmetric there
  (median lip y -0.331 vs -0.346 other side); teeth symmetric. Talk stack
  jaw+AA max 15.8mm. Sock rim poked lip/cheek 117 verts max 16.9mm.
- Chin barely moved in jaw_open morph (0.5mm) while lower teeth dropped
  40.4mm: mouth opened, chin/jawline did not. Jaw bone driver was zeroed.
- Jawline expression key dragged lips back/down behind teeth (corrective
  would need 34.7mm push): tapered out of lip zone, masseter/chin kept.

## Self-collision system (PSD correctives, industry method)
- Colliders: GNM donor teeth, gums, tongue, mouth sock. Skin lip region
  solved to 1.2mm clearance in front of collider front surface.
- Basis corrective: rest lip rests over canine bulge (34 verts, max 7.6mm
  forward/up roll). Teeth/gums seated back 2mm, sock back 8mm + x0.92.
- 38 corrective shape keys: 15 single-prop (jaw, AA/OH/OO/EE/MM/FV, smile,
  upper_lip_raise, lower_lip_depress, lip_tighten, dimpler, cheek puff/suck,
  frown) + 23 combo correctives driven sqrt(a*b). Push direction anatomical:
  upper lip forward+up roll over teeth, lower lip forward+down. Laplacian
  smoothed on mesh graph, duplicate-position averaged (no UV-seam tearing),
  source texture/UVs untouched.
- Gate 76 poses (16 named + 60 seeded random talk): before worst 16.0mm,
  2842 verts >0.5mm total. After: 80 verts >0.5mm total; worst 5.1mm is a
  contradictory stack (jaw 0.79 + MM pressed lips 0.80 + smile 0.68) that
  talk animation does not produce. Named talk poses clean in proof stills.
- Other pairs checked: tongue vs skin 0 pen; eyelid vs eyeball blink gate
  unchanged (100% closure previous wave, blink still in contact);
  lip-lip MM/FV contact without crossing in stills; upper teeth rigid
  (0.0mm travel all poses, skull-fixed like real anatomy).

## Actual jaw bone
- Jaw bone pivot TMJ (0, 0.03, -0.14), rotation calibrated so lower teeth
  drop matches measured morph (theta 0.111 rad at jaw_open=1), condyle
  translation forward 13mm/down 3mm (bone-local coefficients computed from
  measured bone axes; first attempt in world axes measured wrong and fixed).
- Driver: angle = theta * clamp(jaw_open + 0.85 AA + 0.55 OH + 0.18 OO),
  coefficients from measured lower-teeth drop ratios. Jaw side bone
  translation from jaw_side_L/R.
- Skin jaw weights repainted anatomical measured function + graph smoothing
  (chin w 1.00, lower lip 0.51, jawline 0.60, upper lip 0.00; 7968 verts
  w>0.5). Lower teeth/gums by connected component (934/702 jaw verts),
  tongue full jaw, sock lower jaw. Upper teeth/gums head-rigid.
- Morphs residualized by per-vertex projection decomposition (alpha =
  morph.bone/|bone|^2 clamped): lips keep morph motion, chin/jawline gain
  bone motion, no double deform. Lower-lip alpha 1.0, chin alpha 0.01.
- Blender evaluated gate: jaw_open=1 chin +23.4 back / -39.4 down mm,
  jawline +12.9/-19.2, lower lip +23.8/-48.4, lower teeth +14.3/-35.7,
  upper teeth 0.0. Talk pose chin -57.0 down (bone + jawline expression),
  AA alone chin -33.8 down. Skin keys 73 total (34 + 38 correctives + Basis).

## Proof
- 12 stills eye-checked: rest/talk front, talk mouth close, talk side jaw,
  rest side, OH/EE/MM/OO mouth close, blink, jaw-open side, upper-lip raise.
  Top teeth sit under upper lip, no clip through lip in any talk pose.
  Side profile chin/jaw clearly drop and arc back vs rest.
- Talk cycle video 96f/24fps blink/AA/EE/OO/OH/MM/FV/jaw/upper-lip/smile/wink.

## Honest defects
- Mouth interior side gap: red gum wall / see-through at mouth corners in
  closeup (donor sock shallow, shrunk); tongue still large pink in closeup.
- Mouth corners wrinkly triangles + small notch artifact right corner
  (decimated Tripo topology, measured slivers previous wave; clean retopo
  is the real cure, not claimed).
- Rest mouth slightly open, teeth visible at rest (pre-existing).
- OO reads open, not tightly round. Chin arcs back 23mm at full open
  (anatomical arc + condyle translation, owner judge side stills).
- Contradictory pose stacks (jaw+MM+smile) can still pen up to 5.1mm.
- Voice still unassigned. Floating head, no body, yellow younger celestial.
