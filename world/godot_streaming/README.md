# God Molecule — nested world dressing + Godot streaming (wave4B, Dec 19 2026)

One Godot 4.5.1 project (held binary `~/workspace/tools/godot/Godot_v4.5.1-stable_linux.x86_64`,
also 4.7.2 held) that dresses the nested world as six streamed sectors and
flies a 14 s settings tour through them, full-circle:

`SPACE (planet/moon/nebula gas) → ISLAND (water/grass/dirt/mud/trees/god rays/rain)
→ CITY (wet reflective streets, lit windows, cars, physics-breaking crate wall)
→ INSIDE THE HEAD (brain folds, neuron sparks, thought bubbles with mini worlds)
→ MOLECULE (solid atoms/bonds/electron rings/gas) → FULL CIRCLE (a world inside the atom)`

## GTA-class systems implemented (honesty: no RAGE code/meshes held or claimed)
- **Sector streaming ring**: prefetch at 235 units, unload past 305 (hysteresis),
  at most **one sector state change per frame** (load budget = no hitch spike),
  fog + portals mask the seams so the world feels always there.
- **LOD tiers** per sector by its own camera distance: MultiMesh `visible_instance_count` scaling
  (100% / 55% / 28%) for grass, canopy, windows, stars, neuron nodes — solid
  quality retained where the camera is, thinned where it is not.
- **Visibility-range culling** on grass/windows (`visibility_range_end`),
  sector roots hidden + `PROCESS_MODE_DISABLED` when unloaded.
- **Dressing**: vertex-coloured terrain (sand / wet mud / grass / dirt / rock),
  animated fresnel water shader, wind-swayed tree canopies (2,600 grass
  instances, 400 trees), clouds, additive god-ray shafts, rain weather window
  with fog/sky/sun transitions, wet-road metallic reflections, emissive
  windows/lamps, glossy cars, RigidBody crate wall + wrecking ball
  (physics-breaking), air dust / water spray / nebula + thought + molecule gas
  particles (soft round sprites), atmosphere fresnel shells, ACES tonemap.
- **HUD** shows resident sectors, LOD tier, drawn instance count and measured
  ms/frame every frame — streaming state is visible proof, not a claim.

## Run / capture
```sh
# interactive (needs a display or Xvfb)
Godot_v4.5.1-stable_linux.x86_64 --path world/godot_streaming
# deterministic 20 fps capture used for the proof video (854x480 PNG frames + metrics.json)
xvfb-run -a Godot_v4.5.1-stable_linux.x86_64 --path world/godot_streaming \
  --resolution 854x480 --fixed-fps 20 -- --frames=/abs/frames --total=280 --fps=20
# eye-check stills of every sector
... -- --frames=/abs/stills --stills
```
Renderer here is Godot Compatibility on Mesa **llvmpipe (software GL)** — frame
times in `metrics.json`/HUD are the honest measured numbers on this VM, not a
realtime claim. On any real GPU this scene (instanced, one directional shadow,
no glow pass) is a light load. Glow is off deliberately: its blur passes cost
seconds/frame on llvmpipe; emissive + ACES carry the look.

Kevin's locked Kokoro `am_michael` voice is untouched — no voice in this scene.
The 1.1M-splat nested world + dive v3 remain the splat route; this is the
real-time engine route beside it (2D/3D/splat routes stay separate).
