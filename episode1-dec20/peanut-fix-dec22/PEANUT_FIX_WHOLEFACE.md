# Peanut fix + whole-face talk anatomy (Dec 22, 2026)

Owner verdicts: triangles / skin weights / topology issues at mouth and eyes,
blink not across whole eye, done bad and lazily. Then: talk whole face,
anatomy brows nostrils jawline cheeks, GNM mapping computing measuring.

## Root causes found by measuring
- Production mesh carries 9,511 duplicate-position groups (19,508 verts,
  UV seams) and 19,470 boundary edges. Laplacian smoothing gave duplicate
  verts different deltas, so seams tore open during blink and the white
  donor globe showed through as shards. Blink measured 84% before.
- Aperture cuts were smaller than the painted white eye / dark mouth seam,
  leaving painted rings that stretched across the blink.
- Loose verts inside apertures were never deleted (1,285, later 3,801 with
  expanded apertures) and could poke through.
- GNM donor lid patch, nonuniform-scaled, sheared into shards. Removed.
- Proof pose script set custom properties without update_tag, so poses
  lagged. Fixed.

## Fixes
- Blink: Peanut's own lid skin, GNM-weighted measured lid-over-globe slide,
  full width incl. corners, theta measured margin to below lower line
  (x1.38), lower-lid raise, margin forward overlap, Laplacian smoothed,
  duplicate-position deltas averaged identical on every key.
  Gate: eye-ROI white pixels rest 2409 -> blink 0 = 100% closure.
- Apertures expanded past painted white/seam (eye hw x1.12, hh x1.30;
  mouth 0.112 x 0.019), boundary verts projected onto measured ellipses,
  loose verts deleted with orig-id remap so shape-key deltas stay indexed.
- Skin weights: head + jaw computed smooth below mouth seam, normalized
  (12,840 jaw-weighted verts). Jaw deformation stays GNM morph (bone driver
  zero, no double deform). Lid patch eye-bone weighting gone with patch.
- Mouth donor: teeth seated 10mm behind lip plane (was 21mm), tongue
  scaled 0.60 and moved back/down, eyeballs recessed further.
- Weighted normals on skin + donors, smooth shading everywhere.
- Triangle audit: 192,447 tris, quality median 0.258, p1 0.035,
  slivers q<0.1: 11,670 (decimated Tripo topology, measured, not hidden).

## Whole-face talk anatomy (GNM mapping, computing/measuring)
- Global measured-anchor affine correspondence GNM<->Peanut (eyes, mouth,
  nose tip, chin, brows, zygomatic, jaw angles computed from mesh),
  kNN transfer of named GNM OpenXR basis, front/face-band taper,
  Laplacian smoothed, duplicate-averaged.
- New keys: brow_inner_raise, brow_outer_raise, brow_lower, cheek_puff,
  cheek_suck, cheek_raise, nose_wrinkle, upper_lip_raise,
  lower_lip_depress, chin_raise, jawline, jaw_thrust, jaw_side_L/R,
  dimpler, lip_tighten, upper_lid_raise.
- Nostril flare L/R + master: GNM/OpenXR has no nostril-flare basis
  (Mars precedent), authored from measured alar wing centers
  (L x 0.0919, R x -0.0919), magnitude from measured wing width.
- Total 34 skin shape keys, all driver controllers on PeanutRig.
  Talk proof combines visemes + brows + nostril + cheeks + jawline.

## Honest defects
- Decimated topology still sliver-heavy (audit above); a clean retopo is
  the real cure, not claimed here.
- Tongue donor still reads large in extreme mouth closeup; mouth corners
  stretch at full jaw+AA stack, talk range clean.
- Brow/cheek travel is subtle at full-head framing (measured 19-38mm max
  travel in rig units, visible in closeup poses 13-17).
- Voice still unassigned (owner call). Floating head, no body, yellow
  younger celestial canon unchanged.
