# God Molecule — Lawful Top Industry Equivalents Registry

Date: 2026-12-20 (CST)
Scope: open-source equivalents for GTA VI / No Man's Sky-class world systems.
No pirated, leaked, or commercial assets. Nothing here was built or run.

## Pull method and stop condition

- Shallow clones (`--depth 1`) into `clones/` beside this file.
- Full clone of `gsplat` landed (63M). Full clones of Terrain3D and
  GodotOceanWaves failed with `Disk quota exceeded` on this workspace, so
  they — and the remaining repos — were re-pulled as blobless shallow clones
  (`--filter=blob:none --no-checkout`, ~124–136K each): commit + tree
  metadata only, no working-tree files checked out.
- The blobless-clone batch then failed an execution-risk check. Per task
  rules, work stopped at metadata: no checkout, build, install, import, or
  run inside any clone, and no further git commands inside the clone trees.
  Wiring any of these into a scene needs a fresh owner yes after that flag.
- No clone exceeds 200MB, so no sweep was required. Total on disk: ~64M.
  `gsplat` (63M, the only full working tree) is the sweep candidate if
  quota pressure returns; its commit/license below are already recorded.
- Caution recorded from tree listing: SunshineClouds2's upstream tree
  contains prebuilt binaries (`SunshineTest.exe`, `SunshineTest.console.exe`,
  `SunshineTest.pck`). Never run or ship those; wire only the
  `addons/` source after review.

## Honest GTA VI / No Man's Sky held state

- GTA VI: held material is saves, layout, and catalogue/schema data only.
  0 readable RPF9 archives; no RAGE code, meshes, textures, cars, NPCs,
  animations, water, or lighting code held. Xbox install is encrypted;
  no readable own-copy export exists yet. Nothing below is GTA VI material
  and none of it may be claimed as pulled GTA VI assets.
- No Man's Sky: game files are NOT held. 0 GAMEDATA/PCBANKS archives;
  no generation tables extracted. HGPAKTool/MBINCompiler were built/run
  Dec 20 on owner yes (test fixture only), pipeline ready for a readable
  own-copy install. Nothing below is No Man's Sky material.
- Therefore world quality comes from these lawful equivalents wired to
  GTA VI/NMS-class roles, plus original/seeded generation — never from
  claiming the commercial games' files.

## Registry

| System wired into | Repo | HEAD commit (2026-12-20) | License | Clone state / size | GTA VI / NMS-equivalent role |
|---|---|---|---|---|---|
| terrain (+ flora instancing) | https://github.com/TokisanGames/Terrain3D | `ea9067bfcecf8f91d2db0cf96697b4ff7010f5a7` | MIT (`LICENSE.txt`) | blobless shallow, 136K | Clipmap terrain GDExtension for Godot 4 (64m–65.5km, sculpt/paint/holes, MultiMesh foliage instancing): the Leonida/NMS-planet ground, mountains, and streamed terrain LOD role. |
| splat | https://github.com/nerfstudio-project/gsplat | `512d366b67073d77ca099ede742683c165dfc23b` (2026-09-19) | Apache-2.0 (`LICENSE`, verified in tree) | full shallow, 63M | CUDA Gaussian-splatting rasterization/training library (Python/PyTorch): trains/renders the nested-world splat layers; offline pipeline tool, not a Godot runtime addon — splats export to the show's splat renderer. |
| water | https://github.com/2Retr0/GodotOceanWaves | `a171446f8174348895aaafc426576c26261058b9` | MIT (`LICENSE`) | blobless shallow, 124K | FFT ocean: inverse FFT of directional wave spectra (Tessendorf), Stockham FFT compute pipeline via RenderingDevice, displacement/normal/foam maps: the GTA VI-class open-ocean role, beyond Gerstner-only chop. |
| lighting / godrays / atmosphere | https://github.com/TokisanGames/Sky3D | `6924a09043b021814f96e0e98b63fe4012c7fe59` | MIT (`LICENSE.txt`; third-party assets under `assets/thirdparty` have separate licenses — check before shipping those files) | blobless shallow, 124K | Day/night cycle: rotating sun/moon/stars, moon phases, dynamic atmosphere/fog/clouds, exposure (Godot 4.3+, Forward/Mobile/Compatibility): the sun/god-ray/atmosphere driver role. Pair with Godot Forward+ volumetric fog for light shafts. |
| clouds / fog (fly-through) | https://github.com/Bonkahe/SunshineClouds2 | `a73a80b08fb37b255f8f10d49debd71e5541bd70` | MIT (`LICENSE`) | blobless shallow, 128K; upstream tree contains `.exe`/`.pck` binaries — do not run/ship | Fully volumetric procedural/paintable clouds for Godot 4.4+, compositor-based, extendable to horizon: the fly-through cloud deck / volumetric-fog-inside-cloud role for planet-to-space dives. |
| clouds / atmosphere (sky shader) | https://github.com/clayjohn/godot-volumetric-cloud-demo-v2 | `0fc333e1dcf57c0b02397f070c93a58c17e4d193` | MIT (`LICENSE.md`, incl. atmosphere shader component) | blobless shallow, 124K | Compute-shader volumetric cloudscape + physically based atmosphere in sky shader (Horizon-style Perlin-Worley, Beer-Powder): alternative/complement sky role where a sky-shader solution beats scene volumes. |
| flora / fauna placement (scatter) | https://github.com/HungryProton/scatter | `7198cc00078ebde61307578137c3f35223c6e438` | MIT (`LICENSE.md`; demo textures derive from Textures.com — usable in a larger project, not redistributable alone; addon license is not a license on scattered meshes) | blobless shallow, 136K | ProtonScatter: non-destructive modifier-stack scattering (box/sphere/path + negative shapes, surface projection): places grass/trees/rocks and fauna props across terrain — the NMS seeded flora/fauna distribution role. Meshes scattered must themselves be lawful (CC0/original). |
| fog / godrays (reference) | https://github.com/godotengine/godot-demo-projects | `64e8cd6dd1495acf1dfa1461d632b9b18abeab0e` | MIT | metadata only (ls-remote), not cloned — quota + execution-risk stop | Official `3d/volumetric_fog` and `3d/sky_shaders` demos: reference wiring for Forward+ volumetric fog volumes, density/emission, temporal reprojection — the god-ray/light-shaft reference implementation. |

## Wiring map (system → equivalent)

- Water: GodotOceanWaves (FFT) primary; Gerstner only as calm-water fallback.
- Lighting / godrays: Sky3D (sun/atmosphere driver) + Godot Forward+
  volumetric fog (demo-projects reference) for shafts.
- Fauna: ProtonScatter placement + Terrain3D instancer; creature meshes
  must be original/CC0 — no equivalent here supplies fauna assets.
- Flora: Terrain3D MultiMesh instancing + ProtonScatter distribution;
  same lawful-mesh rule.
- Terrain: Terrain3D clipmap + heightmap import; seeded generation feeds it.
- Splat: gsplat offline training/rasterization; runtime display stays in
  the show's own splat path.
- Clouds/fog: SunshineClouds2 (scene volumes, fly-through) and/or
  clayjohn demo-v2 (sky shader); pick per shot, do not stack both blindly.

## Next steps (ranked)

1. Owner yes/no on processing the flagged clones (checkout of `addons/`
   source only, binaries excluded) so Terrain3D/Ocean/Sky3D/Scatter can
   actually wire into a scene; until then this registry is metadata-only.
2. Sweep `clones/gsplat` (63M) after any needed source is copied under
   license notice, if workspace quota needs the room.
3. Pull CC0 flora/fauna mesh sources (separate registry) — scatter and
   terrain supply placement, not lawful creatures/plants.
4. When a readable own-copy GTA VI folder or NMS GAMEDATA is supplied,
   run the already-wired export pipelines; until then keep the honest
   not-held state above in every report.
