# Peanut eye cavity fill (Dec 23, 2026)

Owner Dec 23 00:57 CST: eyes must cleanly fill eye cavity, no hole seeing
into head past eye, no clipping/busting out of cavity; mouth/talk/jaw much
better, save/push all that. Base: PR #122 main bd9ee5af collision rig
(local-active ~/workspace/god-molecule-peanut-collision-dec22/rig/).
Episode 1 posted cut untouched.

## Measured root cause
- Donor GNM globes recessed: globe front y=-0.2196 vs lid/skin front plane
  y~-0.245..-0.25 (26-30mm tunnel). Globe L 97x102x97mm, R 105x110x105mm;
  measured aperture ~116x60mm, wider than globe silhouette.
- Aperture-disc ray gate (disc at lid plane y=-0.245, radii 58x30mm,
  camera rays, first-hit classification; disc area 5458mm2/eye):
  BEFORE rest gap (first hit = interior skin backface): front L 207 / R 212,
  3/4 1770/1753, top 3539/3588, bottom 3787/3763, inner 1542/1447 mm2.
  Closeups confirmed: red interior at inner/outer corners front; side view
  see-through socket past globe.

## Fix (measured, donor-based)
- Globe reseat/scale: sx1.12 sy1.06 sz1.10, forward 16mm. Front y
  -0.2196 -> -0.2387/-0.2389 (still behind lid plane -0.245, no bust-out).
  Size L 109x109x107mm, R 117x117x115mm.
- Orbital socket filler (new GNM_SocketFiller_L/R): ellipsoid 1.48x/1.22y/
  1.52z of donor globe, center 18mm behind reseated globe center, radii
  L 72x63x74mm / R 77x67x80mm, front y -0.229/-0.230 (behind globe front).
  Extent exceeds aperture in x/z so filler surface intersects skin shell
  around rim, sealing socket tunnel. Material GNM_SocketFiller_Conjunctiva:
  pale warm conjunctiva, emission 0.45, roughness 0.42; head-bone weighted,
  parented PeanutRig. No skin/morph/driver changes.
- Iteration: v1 filler (1.45/1.18/1.36, back 24mm, emission 0.22) left dark
  side slits; v2 above brightened/enlarged. Front closeup eye-checked both.

## Gates after (same disc gate)
- Rest gap: front L 10 / R 19 mm2 (was 207/212, -95/-91%); 3/4 579/508
  (was 1770/1753); top 1130/705 (was 3539/3588); bottom 1268/706
  (was 3787/3763); inner 336/259 (was 1542/1447); side 289/343.
  Residual angle numbers include rays entering through non-manifold skin
  mesh holes outside the aperture (skin soup, 19k boundary edges) and
  steep top/bottom sightlines the brow/cheek would block; renders are the
  visual check: front/3-4/side closeups show filled cavity, no see-through.
- Blink: front globe+filler visible 0mm2 both eyes, skin covers
  5453/5454 of 5458mm2 disc; blink closeup closed clean, no white poke.
  (Extreme bottom view R filler 47mm2 at lower lid margin.)
- Talk pose front gap L 54 / R 63mm2; squint/smile front 17/18mm2.
- Jaw/talk no regress (skin keys 73 unchanged, teeth/lips untouched):
  jaw_open=1 chin +27.6 back / -32.1 down mm, lower teeth dz -43.3mm,
  upper teeth move 0.0mm; talk chin -39.4 down, upper teeth 0.0.
  Teeth-lip correctives from PR #122 unchanged by construction.

## Proof
- Contact sheet: before/after eye L front+side, after 3/4 both eyes,
  eyes front, blink, talk. Video: camera arc front->side with blink+talk.
- Eye-checked zoomed: front white fills aperture corner to corner, pale
  filler at canthi, no red interior; 3/4 filled; side filled with small
  residual dark slit under upper lid shell; blink fully closed.

## Honest defects
- Small dark slit remains under upper lid shell in strict side view
  (thin floating lid shells in source skin; filler seals behind it).
- Filler visible as pale ring at canthi in closeup (conjunctiva read;
  owner judge). Globe still flat-fronted white oval, no iris (canon glow).
- Skin mesh non-manifold holes elsewhere unchanged (retopo is real cure).
- Mouth defects from PR #122 unchanged (corner gap/notch, tongue, OO).
- Voice unassigned. Binaries local-active (blend/GLB ~89MB+), pack in repo.

## Ranked next
1. Owner verdict on filler ring/side slit; if wanted, lid-margin shell
   thickening measured from blink sweep.
2. Merge with mouth lane result (parallel Dec23) into one canonical rig.
3. Clean retopo of skin to kill mesh holes + mouth corner notch.
