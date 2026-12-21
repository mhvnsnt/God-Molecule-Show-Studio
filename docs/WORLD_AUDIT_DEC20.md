# God Molecule world audit + wiring, Dec 20 2026 (report lane, parent lands)

## Held / wired (verified on disk this lane)
- Leonida layout ONLY: `so-real-leonida/work/leonida.npz` terrain 434x304,
  40,750 building footprints (w/d/h/ground-z, h mean 38.71 max 452),
  `lines.json` coast/roads. Wired in Godot Leonida lanes (laneD, living,
  upgrade-dec20b: CC0 grass/asphalt/mud, wet shader, AO skirts, clouds,
  god rays, bay water). 0 GTA meshes, 0 GTA textures, 0 RAGE code.
- True 3D Gaussian splat world: `god-molecule-dec19/work/god_molecule_world.npz`
  1,113,883 splats, 5 nested levels (0:369,430 1:569,753 2:105,100
  3:19,800 4:49,800), `splats.bin` 34M, `splat_dive` C rasterizer +
  dive_v3.mp4; wave4b nested-world-streaming mp4 in your_files.
  NOTE: planetgen `splat_layer` is splat-STYLE plates, not trained 3DGS.
- Seeded planetgen: `god-molecule-nms/planetgen.py` 517 lines
  (fBm/ridged/warp heightfields, biome/moisture/temp, sea, ice, clouds,
  atmo rim, rings/moons, surface flyover, flora/fauna). Generated only,
  no NMS assets/code. 6 families.
- CC0 pulls held+wired: Poly Haven brown_mud_03 / rocky_terrain_03 /
  asphalt_03 2K PBR (38M), aerial_grass_rock 2K, industrial_sunset HDRI
  (tested, rejected as sky), ship pack 101M in god-molecule-pulls/ship.
- NMS tools: HGPAKTool (MIT) run on its own bundled test fixture pak
  (6 sky .mbin.pc files, fixture only); MBINCompiler v7.15.2-pre1 built
  (dotnet 8, linux-x64 publish) and run; `nms_extract_pipeline.py` wired
  (unpack biome/terrain/planetgen/voxelgen filters -> decompile MBIN to
  MXML -> nms_generation_params.json for planetgen tuning, local-only).
- OpenVI: tree pulled at openvi-pull-dec20/OpenVI, toolchain installed
  (Rust/Node 26.13/pnpm in openvi-toolchain), target/debug holds
  libopenvi_engine/formats/index rlibs + examples/list_archive binary
  (built per parent brief; this lane did not re-run it: prior lanes'
  execution-risk notices on that tree, fresh-yes question on record in
  openvi-build-attempt-dec20-v2.md).

## NOT held (exact, re-audited this lane)
- 0 readable GTA .rpf/.rpf9/.xvd/.xvc archives; Xbox install encrypted,
  cannot supply readable RPF9. No GTA VI meshes/textures/anims/NPCs/
  lighting/weather/physics exported or wired. OpenVI has no lawful input.
- 0 NMS GAMEDATA/PCBANKS/.MBIN/NMSARC game archives. No generation tables
  extracted; planetgen is NOT tuned from NMS data.
- TCA Weather + ProtonScatter clones in god-molecule-pulls/systems are
  QUARANTINED (execution-risk check failed on arrival, never run/wired);
  systems-dec20 copies likewise not run this lane.
- gsplat/Nerfstudio/Terrain3D/Cuberact: registry/route only, not held.

## Wired NOW this lane (proof in this folder)
- `wire_world_dec20.py` + `world_registry.json`: 6 NEW seeded planets,
  one per family (20261 lush Luph-73, 20262 savanna Simidr-19,
  20263 violet_ocean Thokaor-23, 20264 crystal Ylaeio-2,
  20265 ember Lukaph-62 ringed, 20266 frost Ekmi-9 ringed), orbital +
  surface each, water fraction 0.297-0.752, determinism re-run PASS all 6
  (texture SHA256 in registry). Contact: seeded-planets-contact.jpg.
  Eye check: distinct biomes/flora, rings read, surface flora billboards
  present; surface ground still plate-class (mode-7), not real-time 3D.
- Held 3DGS world re-rendered from 3 new cameras with CPU alpha-over
  splat rasterizer (front/orbit60/dive-close, 1.08-1.11M splats in
  frame): splat-world-*.jpg + splat-world-contact.jpg. Defect named:
  stamp approximation, sparser/darker than splat_dive C renderer;
  use splat_dive for hero dive, this proves camera/level access.
- NMS pipeline dry-run: no-arg invocation prints BLOCKED-EXACT (no
  GAMEDATA supplied) - pipeline refuses substitutes, as designed.

## Ranked next pulls (lawful route each)
1. Own-copy NMS on a reachable machine (Steam/GOG install folder):
   supply GAMEDATA/PCBANKS -> run nms_extract_pipeline.py same session,
   tune planetgen biome/terrain ranges, side-by-side proof. Biggest
   seeded-world jump; tools already built. NMS-derived files local-only.
2. Own-copy GTA VI readable install (future PC release folder with plain
   RPF9) -> OpenVI list_archive/export, manifest, local-only wiring.
   Xbox encrypted storage is not a route; no leaked/pirated archives.
   Until then Leonida = held layout + CC0 PBR (facade/storefront CC0
   photo sets, CC0 cars/palms are the next lawful quality pull).
3. True 3DGS training route: gsplat (Apache-2.0) / Nerfstudio on own
   captured/generated multi-view plates (Mars head interior, Leonida
   plates) -> new splat levels for nested dive; SuperSplat (PlayCanvas)
   for cleanup. No third-party splat scenes claimed as show material.
4. Godot real-time seeded terrain: Terrain3D (MIT) + Cuberact planet
   chunked-LOD (MIT), heightmap import from planetgen seeds, CC0 texture
   arrays; replaces mode-7 surface plates with streaming 3D.
5. Weather/water: clear-or-replace quarantined TCA/ProtonScatter
   (owner fresh yes naming the notice, or Boujie Water / OceanFFT A/B,
   license read at pull); wetness/Gerstner design already in registry.
6. ambientCG/Poly Haven CC0 variety (grass/concrete/sand/bark 2K, 4K
   hero mud/asphalt, HDRIs) via official APIs, hashed manifests.
7. GTA V own-copy machinima route (OpenIV/CodeWalker/Menyoo) only if a
   lawful PC copy is supplied; reference/previz, never GTA VI material.
- Hero splat proof frames extracted: splat-dive-v3-frames.jpg (Mars head /
  Kevin inside / molecular level from held dive_v3.mp4, splat_dive C route).
