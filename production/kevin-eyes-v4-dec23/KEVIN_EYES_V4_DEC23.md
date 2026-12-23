# Kevin four-eyes fix v4 — seated ON the painted eye (Dec 23, 2026)

**Candidate v4 NOT APPROVED — pending owner verdict.** Supersedes v3 eye
seat. On approved `static_v6_approved` only; body/legs/weights/Kokoro
am_michael voice/Episode 1 posted cut untouched.

## Owner verdict on v3
"zoom in on the eyes and measure the eyes exactly with automated computing
industry standard stuff and then get that in the repo and use it every time
because you're still not fitting the eyes correctly he has four eyes
because you're seating the eyes incorrectly."

## Root cause (measured, zoomed)
Kevin's source head has painted eyes, no aperture/eyeballs. Painted
fissure segmented from vertex colors (brow excluded): L center
y+29.34 z773.78, R y-36.29 z773.76, extent 34.4 x 7.8mm, IPD 65.63mm,
eye height 0.504 of chin-crown (canon halfway — painted seat is correct).
V3 averaged canon/GNM/sclera anchors and seated globes IPD 71.3 z768.7,
5.1mm below the painted eye, leaving painted eyes visible above the
aperture = four eyes. Averaging away from the painted eye was the defect.

## V4 fix (EYE_SEATING_STANDARD.md, repo standard every model every time)
- Globe center = painted fissure center exact: L (104.6, 29.3, 773.8),
  R (102.6, -36.3, 773.8)mm; dy 0.00mm, dz 0.01mm vs painted.
- Aperture almond 33 x 10.5mm covering full painted fissure, 488 tris cut,
  painted fissure covered 97.9% L / 98.3% R.
- Residual painted-eye color inpainted to skin: 390 verts; residual dark
  painted-eye verts rendered = 0 both sides. Four-eyes gate PASS.
- GNM donor globe R10mm, apex 0.8mm recessed behind measured lid plane,
  iris 11mm exact dark brown kept, pupil 4.2mm, lid drape/rim/socket
  shell recomputed at true center, blink whole-eye both sides
  (travel L14.6/R12.5mm), brow/squint drivers recomputed, mouth/teeth/
  sock/tongue carried from v3 unchanged.
- Proof zoomed: original painted vs v4 rest/blink/talk/face/side contact
  + blink/talk video, z-buffer render, eye-checked.

## Honest defects
Iris reads larger/lighter than original narrow dark painted eye (full
11mm iris visible in 10.5mm aperture; original fissure 7.8mm tall) —
narrowing aperture/lid coverage is next polish if owner wants original
narrow read. Software renderer facets, no SSS/contact shadow. Aperture
edge jagged in extreme closeup. Blink lid cap edge can read.

## Files
EYE_SEATING_STANDARD.md, build_v4.py, render_v4.py, proof_v4.py,
video_v4.py, gates_v4.py, report_v4.json, gates_v4.json,
kevin_v4_additions.npz, proof/ stills+contact+video.
Rebuild: python3 build_v4.py && python3 gates_v4.py && python3 proof_v4.py
