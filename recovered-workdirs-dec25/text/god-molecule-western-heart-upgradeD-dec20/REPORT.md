# God Molecule lane D Dec 20, Western Heart upgrade + Cape cape-clipping fix + scale restore

Read first: god-molecule-ep1/CONTEXT_AUDIT_DEC20.md, lane C2 REPORT.md.
Beats/clips/yaws exact from lane C2 (gapC chunk02 beats), Mars leaves ship
beat first 3s kept, Nosferatu t01 bed offset 96s kept, title name only,
no em dash in show text, no Mars body, no creative liberties. Arms-down
default clips kept; campy folded-arms clips not reintroduced as default
(they remain option only per bible, none in this scene beat list).

## Scale restore (owner Dec 20: C2 giant cape, miniature Cape/Pantera)
- World scale exact 1.0 for both fighters, identical render call in lane B,
  C2 and D. No creative scale change to either character or the cape.
- Measured (scale.json, measure_scale.py): Cape height 1.723 m idle,
  body extents 0.876 x 1.723 x 0.392 m. Cape cloth mesh extents
  0.970 wide x 1.272 long x 0.402 deep, hem at y 0.281 m, top y 1.554 m.
  Simulated cloth grid extents max over 288 frames (C2 states):
  1.023 x 1.153 x 0.573 m. Cape is normal size, not huge.
- Pantera height 1.638 m neutral, 1.726 m intro pose. Not extra small.
  Cape/Pantera height ratio 1.05 in neutral.
- The C2 defect was framing: focal 560 at dist 5.35 made fighters about
  180 px tall in a 360 px frame (miniature read, flat black cape slab
  dominating). Before-good Western Heart framing had fighters about
  240 px tall. Lane D focal 690, dist 5.35, camy 1.58 restores fighters
  to about 222 px tall at the same world scale. Cape sheen added so cloth
  folds read instead of a flat black trapezoid. Crowd instance scale
  reduced to 0.54-0.63 so crowd reads behind fighters, not giant.

## Cape cloth industry physics + clipping gate (288 frames, every frame)
- XPBD 11x8 cloth, 6 substeps x 28 iterations, structural/shear/bend
  constraints, self-collision, ground, arena air current (labelled),
  anchor rate limit, no cloth reset on clip change.
- Collision: 14 body capsules (torso, arms, pelvis cross capsules,
  enlarged radii) + 6 leg capsules (thigh 0.135 m, shin 0.105 m,
  foot/toe 0.07 m), skin plus cloth thickness margin 0.030 m particles,
  0.026 m surface.
- Surface collision: 682 bilinear surface samples (3 subdivisions per
  cell) tested against all capsules, correction distributed to cell
  corners, so the cloth surface between particles cannot clip either.
- Gate measured every frame (gate.json): max particle penetration
  0.000 m, max leg particle penetration 0.000 m, max surface penetration
  0.000 m, max surface leg penetration 0.000 m. No body or leg clip.
- Max structural stretch 0.146 (C2 was 0.189, lane B 0.749).

## Rope real math physics
- Static exact catenary sag under self weight plus transverse tension
  wave equation, 33 nodes per level, all 4 sides x 3 levels.
- Params: linear density mu 0.55 kg/m, tension T 850 N, wave speed
  c = sqrt(T/mu) = 39.31 m/s, viscous damping gamma 1.8 /s,
  turnbuckle end springs k 4200 N/m on end nodes (ends compliant,
  not pinned), CFL substeps dt <= 0.45 dx/c.
- Catenary parameter a = T/(mu g) = 157.6 m; sag front/back (7.2 m span)
  0.0411 m, sides (4.6 m span) 0.0168 m, exact cosh shape in render.
- Impulses (velocity, gaussian profile, level weights 0.45/0.75/1.0):
  light strike 4.0s front 0.7 m/s, 6.5s front 0.55 + right 0.5,
  heavy hit 9.2s front 2.4 + back 1.2 + left 1.5 m/s, vertical
  component 0.35 of impulse.
- Measured: max horizontal deflection 0.0732 m, max vertical
  displacement 0.0256 m. Post flex rendered from adjacent rope end
  displacement (turnbuckle load), tape wraps at rope ends.
- Ring mat spring: k 180 /s^2, damping 9 /s per fighter, hit spike on
  Pantera side; measured max depression 0.0790 m, canvas cells depress
  under fighters. Ring clamp 0 events, min spacing 1.475 m.

## Arena create-a-show textures + crowd/lighting (authored, named honestly)
- NOT WWE 2K26 assets. No held Western Heart / 2K26 arena GLB was found
  wired in workspace; nothing pulled is claimed. Arena is authored 3D
  geometry upgraded toward 2K26 create-a-show structure: canvas woven
  cells with scuffs, radial spot pool, centre logo ring/bar, WESTERN
  HEART canvas lettering (5x7 bitmap texture cells), apron gold
  WESTERN HEART lettering with stripe and ground AO, turnbuckle pads in
  rope colours with straps and metal buckles at all posts/levels, post
  caps, steel steps, barricade with alternating top pads and sponsor
  boards, individual seat backs in 4 colours, LED ribbon with scrolling
  WESTERN HEART * GOD MOLECULE lettering, truss diagonals and lights,
  sign backing clear of WESTERN HEART text.
- Crowd: 99 unique rigged 3D instances from 6 distinct held rigs
  (Pantera classic_V6, Adri-served, Pond bikini, Tobi hero, Kiriko
  tattooed, Daree fixed; exact paths in gate.json), 8 pose variants per
  source, held clips where the rig has them, authored arm rotations
  labelled where it does not. Crowd LOD cluster coarsened this lane for
  render speed (same held rigs, upper body). Crowd reaction surge after
  the 9.2s hit (bob amplitude and rate up, decaying), phone lights
  twinkling in tiers, held sign boards bobbing.
- Lighting: key/fill/rim per vertex, cape sheen, moving spot cones,
  contact shadows under both fighters, hit flash at 9.2s contact,
  camera shake decay after hit, vignette. Text dumps off; only
  WESTERN HEART sign and God Molecule title name.

## Fighting contact sources exact
- Pantera held GLB classic_V6_warpfix.glb clips: intro_a, t3_dash_fwd,
  t3_light, t3_block, t3_medium, t3_sidestep_a, t3_heavy, win_a,
  neutral. The t3 contact clips are the held Tekken-source bank clips
  in that GLB, named as in file. Heavy contact beat 9.2s is t3_heavy.
- Cape newest default rig frontfix GLB clips: idle_default_masc,
  stance_jojo_point_r7, walk_default_masc, wave_r7. Arms down default,
  facing Pantera (facing dot min Cape 0.530, Pantera 0.469 in fight
  beats; wave/win face crowd by canon), authored shoulder girdle
  corrective labelled (helper travel max about 0.082 m, clavicle
  0.0024 m, measured on stills gate).
- Held Tekken 7 dnc bank (dncrotsm.arc, cape-tekken-fix-dec19 actions
  dnc_intro/dnc_direct/dnc_kamae_stance) was NOT swapped into this
  scene: that GLB node order and single mesh differ from the approved
  newest default rig, swapping would risk the scale/rig the owner just
  ordered restored. Named here honestly, not claimed in scene.
- No WWE 2K26, UFC or GTA asset or clip is claimed. Lawful named state:
  held workspace GLBs only, authored arena/textures labelled authored.

## Deliverables (your_files)
- Side-by-side BEFORE lane C2 | AFTER lane D, clean AFTER, contact sheet.
  12.0s, 640x360 per side, 12fps unique frames (144, CPU modest),
  H.264+AAC, faststart. Hashes appended after assembly verification.

## Honest defects
- Arena still authored low-poly CPU raster, not 2K26 assets; crowd small
  at 640x360, crowd poses for Pond/Tobi/Daree authored labelled.
- Rope deflection 0.073 m is stiffer than C2 spring look (0.103 m);
  real tension math, less bounce. Owner verdict decides.
- 12fps unique frames this lane for CPU; motion less smooth than 24fps.
- Repo main landing is parent PR route, not claimed landed here.

## Assembly verification Dec 20
- Side-by-side: your_files/god-molecule-western-heart-upgradeD-dec20.mp4
  1280x360, 12.000s, 144 frames, 12fps, H.264+AAC, full decode OK,
  moov before mdat (faststart true), 4714620 bytes,
  sha256 01c84420e8fe5b433df7eaee92a2acc2ac4e5ad26ff83e06b6d4fb192ae1d9e6
- Clean: your_files/god-molecule-western-heart-upgradeD-clean-dec20.mp4
  640x360, 12.000s, 144 frames, 12fps, H.264+AAC, decode OK, faststart,
  2517415 bytes,
  sha256 cb5bf6a3e049dbedc3fc082d68fc4e41c822a582c80c11636ca5bda2d2c2d138
- Sheet: your_files/god-molecule-western-heart-upgradeD-sheet-dec20.jpg
  matched beats 1.0/5.2/9.6/11.5s, 444876 bytes,
  sha256 67f8e27d4ddeec9cef1ea2212ab218205601908d89c5caf8f5a8d73a78e54abd
- Eye-checked sheet: AFTER fighters restored big vs C2 miniature, cape
  purple sheen folds normal proportion, LED lettering scrolling, coloured
  turnbuckle pads, crowd varied behind fighters, same beats, title only.
- Work dir: workspace/god-molecule-western-heart-upgradeD-dec20
  (render_upgradeD.py, assemble.py, measure_scale.py, scale.json,
  gate.json, states.npz, frames, logs, REPORT.md). Landable pack,
  repo main landing parent PR route, not claimed landed.
