# Peanut mouth/throat interior + brain/skull (Dec 23, 2026, lane 5)

Candidate, NOT APPROVED, pending owner verdict. Prior rig
(god-molecule-peanut-collision-dec22, PR #122) untouched; this builds on a copy.
Exterior skin, blink, jaw bone and lip/teeth correctives unchanged.

## Built
- Interior_Mouth (1,236 verts, head/jaw/uvula weights, armature): hard+soft
  palate lofted from measured teeth/gum bounds, inner cheek walls closing the
  mouth-corner gap (inset measured against skin surface after eye-check found
  first pass poking through cheeks; fixed and re-shot), floor of mouth,
  palatoglossal arches, tongue root + epiglottis flap, pharynx/throat tube
  (nasopharynx to below jaw, capped), uvula lathe on new bones uvula_1/uvula_2.
- Uvula rig: props uvula_sway (bone axis calibrated by measured tip travel,
  secondary lag on uvula_2) and uvula_lift (swallow/talk raise). Gate travel:
  sway 26.8mm, lift 34.8mm at value 1.
- Tongue: GNM donor tongue measured-shrunk (x0.90/y0.96/z0.85, was large pink
  in closeup) + 6 speech morphs with palate collision clamp (4mm clearance):
  tongue_raise (dorsum +72mm), tongue_curl, tongue_extend (tip to lips),
  tongue_bulge (velar +59mm), tongue_groove, tongue_narrow. All prop-driven
  like the existing dial system. Upper teeth skull-fixed, lower jaw-driven
  (unchanged from PR #122).
- Brain + skull inside head: BodyParts3D 4.0 (c) The Database Center for Life
  Science, CC BY-SA 2.1 Japan, via held interior_skull_brain.obj (GNM frame).
  Brain 43,921 verts pink (pulse morph brain_pulse, +1.6% swell, prop-driven),
  skull 15,563 verts semi-transparent bone so pink brain reads in x-ray.
  Fit searched over scale/centre measured against skin+eyes: scale 2.9,
  centre (0, 0.04, 0.15). GNM donor anatomy Apache-2.0 (Google GNM).
- Peanut_SkinGhost_Xray: decimated rest shell, hidden by default, x-ray proof
  only (excluded from GLB).

## Gates (gates.json, 13 poses)
- Tongue vs palate penetration: none in any pose (worst clearance 36.6mm in
  tongue_raise+jaw pose; clamp guarantees >=4mm at morph level).
- Tongue vs teeth min distance >=36mm; uvula vs tongue >=74mm; uvula vs
  throat/arch >=0.47mm (attachment contact, no crossing); teeth vs lips
  min distance 0.84-3.05mm across poses (no lip penetration, PR #122 system
  intact).
- Containment: skull-to-skin min 11.6mm, brain-to-skin 18.0mm,
  brain-to-eyes 4.3mm, brain-to-skull 1.6mm. Brain bbox x[-204,205]
  y[-221,300] z[-106,391]mm inside skin x[-320,320] y[-406,406] z[-490,490].
- Blink: skin/blink keys untouched; blink still eye-checked 100% closed
  (proof 07). Exterior talk/rest unchanged (proof 01/11).

## Mars fit plan (measured, not applied - Mars hair lane owns Mars rig now)
Same held BodyParts3D brain/skull + same measured fit search: import obj,
join brain_/skull_, search scale 2.4-3.6 x centre grid against Mars skin
KD-tree + eye spheres, require skull-skin >=12mm and brain-eye >=6mm,
largest passing scale wins (Peanut result scale 2.9). Kevin-inside-Mars-head
canon: brain/skull shell must leave Kevin cavity - fit brain as shell around
Kevin's standing volume or offset brain up/back; do not shrink Kevin.
Forehead portal can frame the pink brain in x-ray/portal shots.

## Honest defects
- Inner cheek walls read flat/pale in extreme closeup; throat tube is a
  smooth loft (no tonsil detail, straight-ish in cutaway).
- Tongue raise does not reach palate contact in jaw-open talk pose
  (36mm clearance); contact only near closed-jaw raise.
- Rest teeth still visible, OO not tightly round, mouth-corner notch:
  pre-existing, other lanes / retopo.
- Brain gyri washed pale through skull in x-ray at proof lighting; pink
  reads, detail faint. Skull is cranial bones only (no mandible/maxilla -
  jaw bone + teeth carry that read).
- Voice unassigned (unchanged).

## Files
rig/peanut_interior_rig.blend (GLB export OOM-killed twice under shared memory Dec23, owed; blend is exact local-active binary),
proof/*.png (11 stills), proof video, gates.json, build_report.json, src/.
Attribution: BodyParts3D CC BY-SA 2.1 Japan; Google GNM Apache-2.0.
