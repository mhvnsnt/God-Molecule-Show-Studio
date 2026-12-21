# God Molecule world upgrade v2, Dec 20 2026 (owner verdict pending)

Proof 1280x720 24fps: clean 13.125s, cards 13.208s, side-by-side v1 vs v2
10.792s, contact sheet. Title name only, discovery cards, no subtitle strip.
Episode 1 posted cut untouched. Mars floating head / double-head unchanged.

## Upgrades over v1 (own code, lawful equivalents only)
- Textures: Poly Haven CC0 2K diffuse/nor_gl/rough/displacement for all 6
  biomes, pulled via official API, all 24 maps MD5-verified
  (assets/polyhaven_cc0_2k_manifest.json). Detail sampled 1024, two-scale
  rotated/warped blend, displacement parallax offset in detail UV.
- Orbital equirect 2048x1024 (was 1024x512), softer cloud alpha curve,
  richer palettes for v1 no-flatten fails (savanna/ember/frost/lush).
- Water: Gerstner-sum 4 directional waves with dispersion for normals +
  vertex displacement on denser mesh, hash-noise breakup, planar-reflection
  approximation (reflected sky gradient + mirrored terrain tint + sun disc),
  fresnel, depth body, noise foam, shore caustics on wet terrain.
- Lighting/god rays: radial god-ray accumulation strengthened (surface
  0.55 to 0.95, gain 1.4 to 1.9), bloom + ACES + saturation kept, cloud
  silver lining, flora sun relight gradient + backlit translucency +
  alpha-eroded sprite edges with alpha blending.
- Flora/fauna: shaded sprites (vertical gradient + alpha erosion),
  140 animated quadruped fauna per planet (body/head/4 gait legs, own
  geometry, terrain-grounded, LOD culled) plus birds.
- Rings: smooth radial/ny alpha and smooth planet-shadow transition
  (v1 rectangular front-ring edge reduced; see defects).
- Splat: same held 1,113,883 splats / 5 levels, true 3DGS dive.
- Equivalents registry: EQUIVALENTS_REGISTRY.md (Terrain3D MIT,
  GodotOceanWaves MIT FFT ocean, Sky3D MIT, SunshineClouds2 MIT,
  volumetric cloud demo MIT, scatter MIT, gsplat Apache-2.0; commits and
  licences recorded; blobless metadata clones only after disk quota,
  nothing built/run inside clones, wiring needs owner yes).

## Exact material state
NOT held / NOT used: 0 GTA VI meshes/textures/RAGE (OpenVI no lawful
readable archive), 0 No Man's Sky GAMEDATA/MBIN/tables, no pirated/leaked
or commercial assets, nothing claimed as GTA/NMS material. CC0 + own code
+ held registry/splat only.

## Gate (v2 vs v1 frames, colourfulness/saturation)
12/13 pass (v1 was 9/13 vs original plates). Only fail: 20263 surface
colourfulness 0.1674 to 0.1461 (saturation 0.302 to 0.2923).
20266 orbital colourfulness 0.0755 to 0.0836, saturation 0.2504 to 0.2681;
20265 surface saturation 0.6392 to 0.669. Full table gate_metrics.json.

## Honest defects (eye-checked contact)
- Water still shows regular wave striping at distance; reflection is an
  approximation, not a true planar render. FFT ocean (GodotOceanWaves
  equivalent) is the next step.
- Flora sprites still read cartoon/flat close up; fauna small and rarely
  visible in stills.
- Surface sky ring banding stripes on ember/frost; cloud streaks remain.
- CPU renderer, not real-time playable; Godot/Terrain3D port owed.
- Splat outer level diffuse cloud, not solid; gsplat training owed.

## Ranked next
1. Owner verdict; fix 20263 surface colour, water FFT, sky banding.
2. Godot real-time port with Terrain3D + OceanWaves + Sky3D (owner yes
   to build/run clones), playable fly, streaming/LOD measured in engine.
3. Own-copy NMS GAMEDATA into HGPAKTool/MBINCompiler pipeline.
4. gsplat solid nested splat training on own plates.
5. Own-copy GTA readable archive into OpenVI when available.
