# God Molecule world upgrade, Dec 20 2026

Watchable proof (1280x720, 24fps): clean 23.625s, discovery-cards 23.708s,
side-by-side vs before 21.292s, contact sheet. Title card name only
(GOD MOLECULE), no subtitle strip, discovery cards use ... not em dashes.
Episode 1 posted cut untouched; this is next cuts / episodes material.
Mars floating head canon and double-head feature unchanged (not in this
world reel; splat dive ends on the held nested head level).

## What was built (own code, lawful equivalents only)
- `src/render.c`: true 3D heightfield terrain renderer replacing mode-7
  surface plates. Chunked terrain (30u chunks) with distance LOD steps
  1/2/4/8, frustum + distance culling (per-seed logs: ~1.11-1.26M
  triangles drawn vs ~1.38-1.49M culled over 72 frames; flora drawn
  94k-156k vs 240k-302k culled), sun shadow map + AO baked per seed,
  GGX-ish specular from CC0 roughness, CC0 normal detail, two-scale
  rotated/warped CC0 diffuse blend (no square tiling seams), water plane
  with fresnel, sun glint, depth-tinted body and shore foam, aerial
  perspective fog, two cloud layers, ring arc in surface sky, instanced
  flora billboards (9,000 instances/planet, wind sway, depth tested,
  LOD culled) + 900 3D rock/crystal cones, birds.
- Orbital: bump-mapped sphere from seeded equirect, cloud layer with
  cloud shadows and self shading, water specular glint, Rayleigh-style
  fresnel atmosphere + halo, banded rings with planet shadow, nebula
  and stars.
- Post: bloom, radial god rays toward sun, ACES tonemap, saturation
  lift, vignette.
- Splat world: true 3DGS covariance projection (quat + scale to 2D
  covariance), front-to-back alpha compositing with transmittance
  early-out, frustum/distance culling, nested-level LOD emphasis by
  dive distance. 72-frame dive 19u to 1.15u: 76,550,157 splat stamps
  drawn, 3,649,419 culled, of 1,113,883 held splats / 5 levels
  (0:369,430 1:569,753 2:105,100 3:19,800 4:49,800). Levels 1-4 are
  tiny nested volumes at centre (measured); dive ends on the blue
  nested head. That is the held material, labelled as such.
- `src/gen_data.py`: seeded generation for the 6 registry planets
  (20261 lush Luph-73, 20262 savanna Simidr-19, 20263 violet_ocean
  Thokaor-23, 20264 crystal Ylaeio-2, 20265 ember Lukaph-62 ringed,
  20266 frost Ekmi-9 ringed; sea/cloud exact from held registry).

## Pulled / wired, exact sources and licences
- Poly Haven CC0 PBR 1K diffuse + nor_gl + rough, pulled Dec 20 via
  official api.polyhaven.com/files endpoint, md5 verified against API
  at download: leafy_grass (lush), cracked_red_ground (savanna),
  coral_ground_02 (violet_ocean), rock_face (crystal),
  red_dirt_mud_01 (ember), snow_02 (frost). URLs/md5 in
  `assets/polyhaven_cc0_manifest.json`. CC0, no attribution required.
  Texture jpgs swept off disk after baking into render data; re-pull
  from manifest URLs.
- Held material reused: seeded planet registry/palettes, held 3DGS
  world `god_molecule_world.npz` (1,113,883 splats), before plates
  for side-by-side. No other external assets.
- NOT held / NOT used: 0 GTA VI meshes/textures/RAGE (OpenVI still has
  no lawful readable archive input; Leonida remains save-derived
  layout 40,750 footprints + CC0, not in this reel), 0 No Man's Sky
  GAMEDATA/MBIN/generation tables (HGPAKTool + MBINCompiler pipeline
  still blocked on own-copy GAMEDATA), no pirated/leaked files, no
  substitutes claimed as GTA/NMS material. Quarantined TCA Weather /
  ProtonScatter clones were not run or wired.

## No-flatten gate (side-by-side, measured)
Colourfulness (Hasler-Susstrunk), saturation, luminance, edge density
before vs after per planet orbital+surface and splat: `gate_metrics.json`.
Pass rule colourfulness >= 90% of before and saturation >= 85%:
9/13 pass. Fails named: 20262 surface (0.216 to 0.191 colourfulness),
20265 orbital (0.224 to 0.166, saturation up 0.425 to 0.533),
20266 orbital (0.109 to 0.075), 20266 surface (saturation 0.242 to
0.200, colourfulness up). Orbital edge density lower than before on
all 6 (smoother sphere, less plate grain) while saturation rose on 5/6.
Splat colourfulness 0.126 to 0.202, saturation 0.459 to 0.589.

## Honest defects
- Flora sprites still read cartoon/flat at close range; density high.
- Cloud layer forms white blobs/streaks on some surfaces (20261, 20262).
- Water shows regular wave stripes; no true reflection render.
- Front ring shows a rectangular edge artifact on 20265/20266 orbital.
- Terrain detail is CC0 detail over biome albedo, not sculpted
  micro-geometry; no voxel caves/overhangs (heightfield only).
- Splat outer level is a diffuse particle cloud, not a solid surface;
  nested levels are tiny at centre. Solid-world splat training
  (gsplat/Nerfstudio on own plates) still owed.
- CPU renderer, not real-time playable in engine yet; streaming/LOD/
  culling are implemented and measured in the renderer, Godot port owed.

## Ranked next
1. Own-copy NMS GAMEDATA (Steam/GOG folder) into the built
   HGPAKTool/MBINCompiler pipeline; tune planetgen ranges from real
   tables, side-by-side proof. Biggest seeded-world jump.
2. Godot real-time port: Terrain3D (MIT) heightmap import from these
   seeds + CC0 texture arrays + this LOD/culling scheme; playable fly.
3. gsplat (Apache-2.0) training on own multi-view plates for solid
   nested splat levels; SuperSplat cleanup.
4. Fix ring box edge, cloud blobs, water stripes; flora sprite
   relight/alpha erosion; re-gate 20262 surface, 20265/20266 orbital.
5. Own-copy GTA VI readable install (future PC RPF9) into OpenVI;
   until then Leonida layout + CC0 facade/palm/car pulls only.
