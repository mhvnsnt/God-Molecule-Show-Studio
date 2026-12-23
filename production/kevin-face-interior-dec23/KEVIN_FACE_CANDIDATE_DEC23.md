# Kevin face audit + Peanut/GNM-method candidate (Dec 23, 2026)

**Candidate NOT APPROVED — pending owner verdict.** Built ON TOP of the only
approved Kevin rig `static_v6_approved` (PR #78); approved files untouched
(skin.bin sha256 `6cecad78…d10f6` verified unchanged), Ep1 untouched, locked
voice Kokoro `am_michael` 0.95 untouched. Body/legs/weights byte-unchanged,
so approved gates carry exactly: knee 5–62°, zero hyperextension frames,
fullanim clearance min +16.1mm, facing·velocity 1.0, breathing/talk/blink/
walk/turn/arm-clearance as approved.

## Audit (measured, kevin_rig.npz = approved geometry lineage)
Present: body 323,966v; head 61,212v with 8 keys (blink_R/L, AA, OH, EE, MM,
FV, smile); TEETH_UPPER/LOWER 738v each (Head/Jaw); GUMS_UPPER/LOWER 702v
each; TONGUE 933v (GNM donor tongue count, Jaw-rigid, NO speech keys);
MOUTH_SOCK 338v cavity; Jaw bone (pivot 0.052,0.009,0.744), 5,927 head verts
jaw-weight >0.5, chin/lower-lip jaw-w 1.0, jaw 0.16 rad drops lower lip
11.6mm. Blink keys weak: max travel 7.1/8.6mm, mean dz −0.5mm — not
whole-eye. Lip/teeth: upper-lip front x 145.0mm vs upper-teeth front
123.7mm, clearance +21.3mm at rest (no rest penetration).
Missing: **eyeballs** (no eye part; eyes painted on head skin, no eye
aperture boundary), palate, throat, uvula, skull, brain, tongue speech
keys, whole-face keys (brow/nostril/cheek/jawline).
Eye color measured from painted iris cluster: L linear RGB
[0.071,0.028,0.016] centroid (0.118,0.028,0.778), R [0.067,0.027,0.015]
centroid (0.115,−0.034,0.777) — dark brown, kept exactly on candidate iris.

## Candidate additions (`kevin_face_candidate_additions.npz`)
- GNM donor eyeballs (771v/1,512f each, donor_eye_L/R from Peanut GNM pack)
  fitted R=8.5mm, seated recessed at measured iris centroids, iris = Kevin
  measured color exact, pupil near-black, sclera toned from measured
  lightest eye vert. Eye aperture cut list (726 head tris, candidate head
  copy only) + whole-eye blink corrective (lid verts rotate about globe
  center, radius preserved, gaussian edge falloff).
- Palate arch sheet, throat tube, uvula teardrop with pendulum sway keys
  (fwd/side), all placed from measured mouth-sock/gums extents.
- Tongue speech keys on existing donor tongue: tongue_up/out/groove/
  retract. Gates: min distance to palate 5.3–9.3mm, to upper teeth
  1.0–3.8mm, uvula-to-tongue 3.0mm at full sway — zero penetration.
- Skull (ellipsoid fitted inside measured head cross-sections, min
  distance to head skin >5mm) + pink gyri-displaced brain inside it
  (min distance to skin 18.6mm in earlier larger fit; see gates.json for
  final). Cutaway proof shows brain inside skull shell inside head.
- Whole-face measured-anchor keys: brow_raise/lower, nostril_flare,
  cheek_raise, jawline_tense, nose_wrinkle (gaussian falloff, anatomical
  directions; NOT a GNM kNN transfer — labelled honestly).

## Honest defects (eye-checked stills)
- Eyeballs still read round/googly at rest: painted-eye area is large and
  lid topology does not wrap the globe like Peanut's cut aperture; blink
  corrective closes partially with brow spikes, not a clean whole-eye lid
  slide. This is the main fix owed before any approval.
- Mouth interior: throat tube reads as a red slab from the side, uvula
  small/hard to see, tongue/palate dark in closeup.
- Skull/brain are fitted ellipsoids (brain gyri displacement), not
  anatomical skull/brain meshes; brain reads round in cutaway.
- Talk still shows gritty teeth at AA+jaw; whole-face travel subtle.
- Walk proof uses weight-based leg swing approximation for framing only;
  approved leg gates are carried by byte-unchanged weights, not re-proven
  by this render.

## Files
build_candidate.py, blender_render.py, gates_only.py, audit.json,
gates.json, kevin_face_candidate_additions.npz, proof/ (7 stills, contact,
video). Rebuild: `python3 build_candidate.py && blender -b --python
blender_render.py`.

## Restart verification + eye-fit v2 (Dec 23, restarted lane)
Partial Dec 23 work found on disk and reused/verified, not redone: audit,
candidate additions, gates, 7 stills, contact, 8s video, frames f000-f039
(interrupted mid-render). Approved skin.bin sha256 re-verified unchanged
6cecad78…d10f6. Eye-check of v1 stills confirmed googly grey eyeballs as
main defect. Fixes applied and rebuilt (build+gates rerun PASS numbers in
gates.json): globe R 8.5->7.2mm almond fit, aperture cut ellipse
12.5x4.8mm -> 8.2x3.3mm half-extents (444->fewer cut tris), sclera set to
measured lightest eye vert [0.266,0.25,0.227] exact (no toning), iris disc
ang>0.92 with Kevin measured iris color exact unchanged, pupil ang>0.975.
Blink whole-eye travel 7.85/7.61mm L/R. Remaining defects as listed above
unless superseded by v2 stills eye-check in final report.
Eye-fit v3/v4 (same restart): root cause of googly was seating globe from
painted-iris bbox_max x=0.130; measured lid skin plane (annulus median)
x~0.117, globe cap now 1.5mm proud of lid plane, R=7.2mm, aperture ellipse
half-extents 6.5x1.9mm so lid skin overlaps globe top/bottom, smoothstep
sclera->iris->pupil color bands (hard thresholds checkered on donor verts),
sclera un-baked [0.55,0.52,0.48] (painted vert was shade-baked grey; Kevin
iris color exact unchanged). Final eye verdict is owner's; remaining known
defects: mouth interior throat slab/uvula small, skull/brain fitted
ellipsoids not anatomical meshes, talk teeth gritty, walk panel clothing
speckle + weight-swing approximation (approved leg gates carried by
byte-unchanged weights), whole-face keys measured-anchor not GNM kNN.
