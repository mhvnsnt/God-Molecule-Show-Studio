# God Molecule Godot playable world v2: planet physics driving it (Dec 21, 2026)

Owner-authorized continuation. Episode 1 posted cut untouched. Mars canon
untouched (no Mars/Kevin in this scene). 0 GTA/NMS files held or used.

## Playable
Godot 4.7.2 project from PR #104 proof, upgraded. Keys 1-6 select planets,
WASD/QE fly, mouse-drag look, Shift fast, HUD physics line per planet.
`--proof-cycle` deterministic preset cycle, `--shots-all` one still each.

Presets generated from the v4 registry (PR #107) by gen_presets.py into
planet_presets.json; gate_check.py verifies every value against the
registry: 76/76 pass.

| Key | Planet | g | Wind | Weather fall | Waves Hs/Tp |
|---|---|---|---|---|---|
| 1 | Luph-73 lush | 0.97g | 6.5 m/s B4 | rain 6.54 m/s | 0.93 m / 4.9 s |
| 2 | Simidr-19 savanna | 0.84g | 8.8 m/s B5 | dust 0.10 m/s | 1.98 m / 7.7 s |
| 3 | Thokaor-23 violet ocean | 1.14g | 11.5 m/s B6 | rain 6.28 m/s | 2.48 m / 7.4 s |
| 4 | Ylaeio-2 crystal | 0.65g | 5.2 m/s B3 | crystal dust 0.34 m/s | 0.89 m / 5.8 s |
| 5 | Lukaph-62 ember | 1.28g | 13.8 m/s B6 | ash 1.75 m/s | 3.17 m / 7.8 s |
| 6 | Ekmi-9 frost | 0.72g | 9.6 m/s B5 | snow 1.65 m/s | 2.73 m / 9.7 s |

## What physics drives what
- Gravity: project physics gravity per planet; bird circle rate sqrt(g).
- Wind: weather drift (0.55 coupling), flora sway amplitude and direction,
  cloud drift direction, bird downwind push.
- Atmosphere: sky/fog colour per biome, fog density = registry extinction
  x0.35 (planet ratios preserved), ambient from Rayleigh relative, sun tint.
- Weather: particles fall at registry terminal velocity, count from
  precip rate, rain streaks vs dust/crystal/ash/snow grains.
- Waves: ocean shader takes the registry 4 Gerstner components per planet
  (amplitude, wavelength, phase speed, direction), foam from whitecap.
- Flora sway frequency, bird flap frequency, cloud drift speed: registry.
- HUD: gravity, wind/Beaufort, weather rate and fall, waves, top two
  atmosphere gases, pressure, temperature. Pauses "...", no em dashes.

## Named defects addressed
- Lollipop trees: tapered trunks, 3 angled branches, 3 offset canopy lobes
  per tree (620 trees, 1860 lobes), per-instance colour variation, sway.
  Still stylized, not real tree meshes. Honest remaining defect.
- Neon-flat grass: darker speckled multi-octave ground texture, square
  grass cards removed, per-planet ground tint. No CC0 texture files are
  held locally (manifests only), so this is generated texture, not PBR.
  Pink macro-variation patches remain on savanna/crystal/frost.
- Clouds are soft alpha puffs, still simple. Water foam still regular.

## Exact renderer state (honest)
VM has no Vulkan ICD: Forward+ fails, Compatibility/OpenGL llvmpipe runs.
FFT ocean compute did NOT execute; ocean proof is registry Gerstner.
No realtime fps claimed (movie wall 228 s for 192 frames under load).
Sky3D/OceanWaves addon clones were blocked this session, so sky is own
ProceduralSkyMaterial environment; Terrain3D v1.1.0 GDExtension as before.

## Proof
Video 8.0 s, 192 frames, 1280x720, 24 fps, h264 faststart, decode verified:
Ylaeio-2 crystal, Luph-73 rain, Lukaph-62 ash, Ekmi-9 snow, 2 s each.
Contact sheet all 6 presets same camera, side-by-side vs PR #104 proof.
No-flatten: colour/atmosphere depth kept or raised per biome vs prior
proof; ground/tree detail raised, nothing flattened to procedural grey.

Ranked next: 1 GPU Forward+ FFT proof + real fps; 2 real CC0 tree meshes
and PBR ground via scatter when files are in hand; 3 Kevin static_v6 and
Mars floating head in world with walk collision; 4 per-planet terrain
seed/biome geometry (ringed Lukaph/Ekmi sky rings); 5 Episode 2 cut.
