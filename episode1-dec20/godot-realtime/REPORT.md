# God Molecule Godot realtime world, Dec 21 2026 (owner verdict pending)

Owner yes Dec 21 02:59 CST: build/run Godot equivalents clones despite
execution-risk check. Built and run. Episode 1 posted cut untouched.

## Playable world
Godot 4.7.2 project, WASD/QE fly, mouse-drag look, Shift fast, HUD.
Deterministic proof fly `--proof-frames=N`, stills `--shots`.

- Terrain3D v1.1.0-stable GDExtension (release binaries, linux x86_64;
  source clone ea9067b, MIT): seeded island 1024 region, fbm+ridge
  heightmap seed 20261, radial falloff to ocean, auto-shader grass/rock
  texture assets generated in code, 5,680 grass-card instances.
- Sky3D (clone 6924a09, MIT): WorldEnvironment + SunLight/MoonLight/
  SkyDome/TimeOfDay, 09:12 start, 24 min/day, clouds, atmosphere, fog.
- GodotOceanWaves (clone a171446, MIT): FFT ocean wired primary,
  3 cascades (28/90/260 m tiles), 256 map, LOW clipmap.
- Scatter clone 7198cc0 pulled, not wired this wave (Terrain3D instancer
  + own MultiMesh used): 700 terrain-grounded trees, 24 circling birds.

## Exact renderer state (honest)
This VM has no Vulkan ICD: Forward+ fails VK_KHR_surface, Godot falls
back to Compatibility/OpenGL llvmpipe. FFT compute therefore did NOT
execute here; ocean proof ran the wired Gerstner fallback shader
(water_fallback.gdshader). On a Forward+/Vulkan machine the same project
runs the FFT path automatically (mode switch in main.gd).
llvmpipe wall rate under shared load: 22 frames / 319 s shots run.
Realtime fps must be measured on GPU hardware; not claimed here.

## Proof
- Video 2.25 s, 54 frames, 24 fps (movie run interrupted by runtime
  restart at frame ~54 of 72; converted and verified, not padded).
- 3 stills 853x480 + contact sheet, eye-checked.
- Telemetry telemetry.json. Import exit 0, run exit 0 (shots).

## Defects
- Trees lollipop-simple, grass neon-flat close, rock patches blotchy.
- Fallback water foam stripes regular; FFT foam/reflection unproven here.
- Island single biome; no Kevin/Mars in scene yet; no collision walk mode.
- Sky3D thirdparty textures: check ThirdParty.md before shipping.

## Rebuild
`install_addons.sh` clones the three addons at recorded commits and
fetches Terrain3D release; then Godot 4.7.2 `--import`, run project.
No GTA VI / No Man's Sky material used or claimed. CC0/original/MIT only.

Ranked next: 1 GPU Forward+ FFT proof + fps; 2 Kevin approved rig +
Mars floating head in world; 3 CC0 PBR terrain textures + real tree
meshes via scatter; 4 walk collision + streaming regions; 5 seeded
multi-biome planets port from world-v2 registry.
