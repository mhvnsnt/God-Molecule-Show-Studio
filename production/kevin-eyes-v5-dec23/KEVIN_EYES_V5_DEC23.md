# Kevin eyes v5 — +10% fit, layered wet GNM eye (Dec 23, 2026)

**Candidate v5 NOT APPROVED — pending owner verdict.** Supersedes v4 eye
size/material. Approved `static_v6_approved`, mouth/teeth/sock/tongue,
Kokoro voice, Episode 1 posted cut untouched (mouth arrays byte-identical
to v4, hash-gated).

## Owner verdict on v4
Still not measuring/fitting eyes exactly; looks built from scratch /
hand-tooled instead of Google GNM / high-quality eyes with wetness and
reflection; placed correctly, scale up about 10% to fit the opening
fully. Mouth looks perfect, keep.

## What was actually hand-tooled in v4
GNM donor topology was sphere-normalized to R10mm and flat vertex-colored
(sclera/iris/pupil bands), rendered lambert-only: no cornea, no tearline,
no specular, no reflection, iris albedo ~2x brighter than Kevin's measured
painted dark core. That is the flat disc read.

## V5 fix (measured, industry layered eye)
- Globe R10.0 -> **R11.0mm exactly +10%**; iris 11 -> 12.1mm, pupil
  4.2 -> 4.62mm. Optical axis yz = painted fissure center exact,
  placement unchanged (L y+29.34, R y-36.29, z773.77).
- Scleral apex recessed 0.35mm behind measured lid plane (v4 0.8mm);
  aperture top/bottom edge surface now 1.68mm behind lid plane vs
  2.29mm in v4 = fills opening 0.61mm closer, no bust-out (corneal apex
  +0.33mm vs lid plane, still behind upper-lid rim skin 115.8-116.7mm).
- Layered eye like film/VFX: GNM donor topology subdivided sclera/iris
  base, concave iris recessed 0.45mm (anterior chamber), transparent
  **corneal shell Rc 8.58mm** (human 7.8 x1.1) solved to meet globe at
  limbus, apex +0.68mm ahead of scleral apex; **tearline meniscus** tube
  on lower lid rim.
- Wet material registered: sclera roughness .18, cornea .03, tearline
  .05; smooth-normal specular catchlight + fresnel sky reflection in
  proof renderer (additive, not alpha-diluted).
- Iris albedo = measured painted dark-core median L [0.031,0.015,0.011]
  R [0.034,0.015,0.008] linear (v4 [0.071,0.028,0.016]), radial
  striations, collarette, limbal ring; sclera warm with upper-lid AO,
  canthus pink, faint veins.
- Lid drape/blink/rim/socket/cap recomputed at R11, blink clears cornea.
- Mouth keep gate: 20 mouth/teeth/sock/tongue/head-cut/inpaint arrays
  byte-identical to v4.

## Honest defects
Software proof renderer (no SSS, faceted skin), cornea reflection is
sky-gradient approximation not HDRI, tearline can read bright in extreme
closeup, aperture edge jagged closeup, iris striations vertex-resolution.

## Files
build_v5.py, render_v5.py, proof_v5.py, video_v5.py, gates_v5.py,
report_v5.json, gates_v5.json, kevin_v5_additions.npz, proof/.
Rebuild: python3 build_v5.py && python3 gates_v5.py && python3 proof_v5.py
