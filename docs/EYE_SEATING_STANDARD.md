# EYE SEATING STANDARD — every model, every time (owner Dec 23, 2026)

Owner verdict that created this: "zoom in on the eyes and measure the eyes
exactly with automated computing industry standard stuff and then get that
in the repo and use it every time because you're still not fitting the eyes
correctly he has four eyes because you're seating the eyes incorrectly."

## The four-eyes failure (measured, Kevin v3)
Kevin's source head has PAINTED eyes (no eye aperture, no eyeballs).
Painted fissure measured from vertex colors: L center y+29.34 z773.78,
R center y-36.29 z773.76, extent 34.4 x 7.8mm, IPD 65.63mm.
V3 averaged seat anchors (canon IPD ratio, GNM ratios, sclera cluster) and
seated globes at IPD 71.3, z768.7 — 5.1mm BELOW and 2.8mm wider per side
than the painted eye — while leaving the painted eye visible above the
aperture cut. Painted pair + globe pair = four eyes.

## The standard (automated, measured, no guessing)
1. **Zoom first.** Render the original head eye-zoomed front before touching
   anything. Look at the painted eye. Eye-check zoomed again after.
2. **Measure the painted fissure by computing**, not by eye: segment
   eye-paint vertex colors (dark fissure/lash + light desaturated sclera)
   inside the fissure band, EXCLUDING the brow arc above it. Record per eye:
   center (y,z), width, height, IPD. Cross-check: eye height should sit
   ~halfway chin-to-crown (Kevin painted: 0.504 — canon confirms the
   painted seat is the correct seat).
3. **Globe center = painted fissure center EXACTLY** (dy,dz < 1mm gate;
   Kevin v4: 0.00 / 0.01mm). Never average the seat away from the painted
   eye with canon ratios or donor ratios. Canon/GNM numbers are sanity
   checks only, never seat targets on a painted-eye head.
4. **Aperture covers the whole painted fissure**: almond cut at least the
   painted width, height enough to remove all painted fissure paint
   (Kevin: 33 x 10.5mm over 34.4 x 7.8 painted, 488 tris cut,
   98% painted-fissure verts covered).
5. **Inpaint every residual painted-eye vertex** outside the aperture
   (below the brow) to neighboring skin color. Brow stays. Kevin v4:
   390 verts inpainted, residual dark painted-eye verts rendered = 0.
   If a seat ever MUST move off the painted eye, the painted eye must be
   100% inpainted first — no exceptions.
6. **Globe**: donor (GNM) eyeball, radius from fissure (Kevin R10mm),
   corneal apex recessed 0.8mm behind measured lid plane (median skin
   annulus), iris diameter/color measured from the model and kept exact
   (Kevin 11mm, dark brown linear L [0.071,0.028,0.016]), pupil 4.2mm,
   warm sclera, limbal ring.
7. **Lids**: lid drape onto globe offset shell, lid-margin rim sealing
   aperture edge to globe, dark socket shell behind aperture (canthi gaps
   read shadow, never see-through/hole into head), blink = upper lid
   rotates about globe center covering whole fissure + lid cap sweep,
   symmetric both sides.
8. **Gates before showing** (automated, in gates script):
   center-vs-painted dy/dz < 1mm; painted fissure covered >= 98%;
   residual dark painted-eye rendered verts = 0 (four-eyes gate);
   blink whole-eye both sides; iris color exact; zoomed eye-check
   rest/blink/talk/side.
9. Approved rig/body/weights/voice byte-unchanged; additions pack only.
   Candidate NOT APPROVED until owner verdict. Land pack + this standard
   in repo same session, labeled findable.

Applies to: Kevin, Mars, Peanut, and every future model with painted or
seated eyes. Peanut/Mars donor-eye seating follows the same measure-first
rule against their measured eye landmarks.

## Addendum Dec 23 v6 — solver fills the cavity (owner: eyes not wide enough)
Never size a globe by a guessed scale percent. Measure the actual aperture
boundary verts from the head mesh (edges shared by cut/uncut tris), then
solve ellipsoid radii + apex recess jointly for both eyes (same radii,
paired symmetry) against: aperture almond coverage (gate >95%), rim points
just outside the surface, zero skin poke-through outside the aperture, and
anatomy priors (fissure/globe width ~1.25, near-sphere). Kevin v5 R11
sphere covered 74-76% of a 34.4mm aperture; v6 solver radii
14.0/15.25/12.75mm cover 96-97%. Iris = 0.50 x solved globe width, kept
circular in front projection. Rim loop/tearline/socket/cap/drape/blink
recomputed on the solved surface, never clamped. Signed: Muse Fringe.
