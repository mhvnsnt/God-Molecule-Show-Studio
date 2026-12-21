# God Molecule live 3D terrain + STATIC + HAIR small cuts Dec 20

Owner Dec 20 20:14 CST: fix the live 3D terrain environment, build the
STATIC and HAIR small cuts on the native24 preset, show everything.
Episode 1 posted stays unchanged; these are next cuts / next episode.

## Live 3D terrain fix
- Plate parallax replaced: environment is a real heightfield mesh
  (160x160 grid, 50,562 tris, seed 7771, ridged fbm + thermal erosion)
  rasterized live every frame by `terrain_live.c`, camera driven by the
  character camera traversal. No plate, no depth-layer warp, no held frames.
- Ground: Poly Haven CC0 grass_path_3 + forrest_ground_01 4K dual-scale
  anti-tile sampling, rocky_terrain_03 triplanar rock, snow caps, fog,
  violet-blue atmosphere, sun glow, animated water band far background,
  birds far background. Mountains far background, never covering Mars.
- Plants: real fern_02 + grass_medium_01 geometry instanced (1,915
  instances incl. near-field band), alpha-key cutout, distance culled.
- Contact shadows under Kevin feet/body and Mars kept from nextcut preset.

## STATIC cut (12s, native 24fps, 854x480)
- Title card God Molecule only, no subtitle underneath.
- Static bursts (picture grain + noise SFX), Mars head tilt listening,
  Kevin looks up, locked Kokoro am_michael line with Rhubarb lip-sync:
  "Do you hear that? That is not silence. That is the universe clearing
  its throat." Exact subtitles, clean text, no strip.
- Turn, walk facing velocity with anatomical legs, settle. Nosferatu
  synth bed low under voice. Discovery-card and clean versions.

## HAIR cut (12s, native 24fps, 854x480)
- Same preset; Mars dread sway amplified (hair thinking), Kevin gesture
  and look up, locked voice line: "Your hair is thinking again. I can
  hear it deciding things." Exact subtitles, card + clean versions.

## Safeguard / gates
- Kevin static_v6_approved ONLY (owner perfect, only rig). Talk, blink,
  breathing, walk, turn, self-collision clearance, knee flexion range
  measured per cut in gate.json files.
- Mars floating head only, silent, never TTS. No GTA / No Man's Sky
  material claimed; CC0 Poly Haven assets named above are the pulled
  material. Authored gait, not mocap. CPU raster shading.
- STATIC / HAIR are draft treatments built as small finished cuts,
  pending owner verdict, not canon until approved.
