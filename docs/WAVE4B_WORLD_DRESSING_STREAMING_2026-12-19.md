# Wave4B — world dressing + Godot streaming (Dec 19 2026)

Owner direction applied: infinite nested worlds full-circle, solid quality
retained deeper before molecular specks, GTA-style streaming/LOD/culling that
feels always there with no lag/pop-in, world quality across
lighting/reflections/water/weather/vegetation/ground (dirt-grass-mud)/
particles (air-space-water)/gases/god rays/physics-breaking, top free systems
wired, VIDEO proof, defects fixed before showing. GTA honesty: **no RAGE
code/meshes held, none claimed pulled** — GTA-class systems implemented in
Godot 4.5.1 (held binary, verified `--version` 4.5.1.stable; 4.7.2 also held).

## Landed in this pack
- `world/godot_streaming/` — complete runnable Godot project (see its README):
  6 streamed sectors, settings tour, HUD streaming/LOD/instance/ms proof.
- Proof video `god-molecule-wave4b-nested-world-streaming-dec19.mp4`
  (960x540, 24 fps, 14 s) + contact sheet + `metrics.json` frame times.

## Board movement (honest)
- Splat world ~70 → ~70 (unchanged; this wave is the engine route beside it).
- World dressing/lighting/water/weather/vegetation/physics ~15 → **~45**:
  all named systems now exist in-engine and are shown moving; remaining to
  100: real textures/PBR detail, reflection probes/SSR, volumetric god rays,
  cloth/soft-body breaking, per-setting hero dressing at promo quality,
  realtime frame times on a real GPU (this VM is llvmpipe software GL).
- Streaming/LOD/culling: new board line **~55** — sector ring + prefetch +
  hysteresis + per-frame load budget + LOD instance tiers + visibility-range
  culling all running and HUD-proven; remaining: async threaded loading of
  external sector scenes, HLOD impostors, occlusion culling, memory budget UI.

## Eye-check rounds (defects found by looking, fixed before showing)
1. Overexposed washed island, white grass (instance colours need
   `vertex_color_use_as_albedo`), flat disc clouds, striped god rays,
   camera inside canopy → exposure/colour/camera fixes.
2. Square particle quads → generated soft round sprite; city blocks looming
   white through island fog → fog/horizon/building-height fixes; rock patch
   blown white → darkened.
3. Warmup camera teleports broke the streaming ring (empty sectors in stills)
   → warmup/stills force-resident for shader compile; captured tour runs the
   real ring. Molecule/full-circle too small in frame → camera/planet rescale;
   water sparkle grid → threshold raised; rain invisible → size/alpha up.

## Next ranked
1. Merge this pack, then sector scenes as external `.tscn` with threaded
   `ResourceLoader` streaming (true async load, same ring/budget).
2. Reflection probes + screen-space reflections on water/wet road; volumetric
   fog/god rays on Forward+ when a real GPU route is used.
3. Hero dressing pass per setting (textures, props, Mars/Kevin placement in
   the head sector) toward promo/episode.
4. HLOD impostors for distant sectors + occlusion culling; memory/frame
   budget overlay in HUD.

## Measured frame times (final capture)
854x480, 20 fps fixed-step capture, 280 frames / 14 s, Godot 4.5.1
Compatibility on Mesa llvmpipe (software GL) on this shared VM under parallel
lane load: **mean 2531 ms/frame, p95 5537 ms, max 22219 ms** (contention
spike). These are honest software-renderer numbers, NOT a realtime claim;
the same scene is instanced with one shadow light and no glow pass, a light
load for any real GPU. HUD in the video shows rolling ms/frame, resident
sectors, LOD tier and instance count throughout.
