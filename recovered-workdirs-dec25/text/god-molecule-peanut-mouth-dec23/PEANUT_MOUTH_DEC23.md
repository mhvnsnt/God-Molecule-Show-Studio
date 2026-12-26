# Peanut mouth defects finish (Dec 23, 2026)

Base: PR #122 main bd9ee5af (self-collision + jaw bone). Owner standing orders
Dec 22 22:35-22:37 CST. Preserved: 100% whole-eye blink (eye ROI basis delta
0.0mm, blink deltas byte-identical), brows/nostrils/jawline/cheeks, PSD
correctives (re-solved), jaw bone (chin/jawline drop unchanged). Voice
unassigned. Mars/Kevin/Ep2 untouched.

## Fixes (measured, before -> after)
1. Mouth-corner interior gap / red gum wall: root cause measured - gums
   x +/-110mm flush with mouth corners, donor sock side wall ~100mm behind
   lips. Gums narrowed x0.84 (+/-93mm) + seated back 10mm, darkened; teeth
   seated back 5mm; new oral-cavity loft sock (337v/616t) sealed behind lip
   opening, rim clamped behind skin front surface, lower half jaw-weighted.
   Interior now dark cavity at corners, no red wall, no see-through.
2. Mouth corners wrinkly triangles + notch: Taubin smoothing corner ROI
   (move capped 8mm, mean 1.6mm) applied to basis (all key deltas preserved)
   + Laplacian smoothing of talk-key deltas in corner ROI, UV/texture
   untouched. Corner tri aspect p95 rest 7.39 -> 5.51, talk 7.96 -> 5.91;
   sliver (aspect>8) fraction 4.9% -> 3.6%. Small patch fold still visible
   in extreme corner closeup (decimated 211-component topology; clean
   retopo is the real cure, not claimed).
3. Tongue oversized pink: scaled 0.72/0.85/0.72, seated back 40mm, down
   20mm, darkened (0.32,0.06,0.08)->(0.16,0.028,0.038). Width 71 -> 51mm,
   top z -296 -> -321mm. Still visible as mouth floor in AA, anatomical.
4. Rest mouth open/teeth visible: measured center lip gap 37.5mm. Baked
   authored mouth_MM delta lip-masked into basis (MM key residualized to
   0.25x extra press) + lower-lip rim forward 13mm/up 7mm, upper rim
   down 6mm to overlap seam. Rest lips sealed, no teeth line in closeup.
5. OO not round: OO rebuilt as measured purse (corners/rim contract to
   0.26x width, 0.92x height, protrusion, y-clamped in front of teeth/gums
   front surface). Rim width 216 -> 158mm (rest 243mm), front protrusion
   y -0.402. Reads pursed; aperture still wider than tall (honest).
6. Chin arc back 23mm at full open: checked against anatomical TMJ arc -
   chin +23.4 back / -39.4 down (ratio 0.59) with condyle forward
   translation 13mm is inside the Posselt envelope (~20mm back at 40mm
   opening); not measured excessive, kept unchanged. Jaw bone untouched.

## Gate (ray-cast lip vs teeth/gums/tongue front surface)
Named poses rest/jaw1/AA/talk/OH/OO/OO_pure/EE/MM/FV/upperlip/smile/
jawAA/blink: 0 verts >0.5mm penetration every pose (worst clearance
-1.03mm OO, talk -7.84mm). 60 seeded random talk poses: 0 verts >0.5mm.
Blink closure unchanged (deltas identical, eye ROI delta 0.0mm).
Donor poke-through outside mouth ellipse: 0 verts.
Contradictory stack OO+smile corrective push 19.5mm (talk anim does not
produce it); random-stack worst now 0 verts >0.5mm.

## Honest remaining defects
- Corner patch fold still visible in extreme closeup; slivers 3.6% remain.
- OO aperture wider than tall, teeth peek at aperture sides.
- Tongue still a visible pink floor in wide AA (smaller/darker/deeper).
- EE/smile grin mostly sealed (teeth barely show) from sealed rest.
- Voice unassigned. Floating head, no body, yellow younger celestial.
