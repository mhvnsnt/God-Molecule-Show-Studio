# Streaming / LOD / solid-quality + render routes — Dec 19, 2026

## Owner orders (verbatim intent, Dec 19 03:21–03:30 CST)
- Dive video: "very good" + infinite nested worlds, everything within
  something else, full circle; more you zoom in, more infinite it gets.
- Model must stay SOLID with texture/quality retained much longer as camera
  gets close; only at true molecular level does it become particles/
  molecules. Close-up losing solidness into blur of specks too early = fix.
- Pull more top-level industry-standard systems; everything top quality,
  always present in world.
- Engine blocker straight-talk: listing a blocker (Eevee no GPU, Cycles OOM)
  is not acceptable — research/implement the fix.
- GTA-style streaming: stuff renders/appears when you look at it / get
  there, feels always there, never slows/lags/breaks rendering.
- Pull in top-level industry-standard + everything GTA VI streaming/LOD/
  culling/solid-quality, open + closed-accessible, wired into God Molecule.
- Free GPU/CPU signups + Unreal/Lyra, GTA, Godot, GDevelop, in-engine
  rendering held — wire into repo, don't wait on outside CPU/GPU.

## GTA material actually held (honest inventory)
Held: Xbox GTA VI saves + Save Garage tooling (chimera-save-garage),
Leonida layout/catalogue/wardrobe data, GTA VI extraction-hunt research
folders (awesome-gta6-reverse-engineering, gta6-explorer, openRAGE,
rage-tools-vi — community research references). NOT held: RAGE engine
code, GTA VI meshes/textures/water/lighting/streaming code. No pirated or
leaked code is pulled, ever. GTA VI = streaming/LOD *class reference*;
implementation below is GTA-class architecture in the free stack.

## Implemented this wave (proof: dive v3 video)
`world/god_molecule_nested/scripts/splat_dive_v3.c` — true Gaussian-splat
rasterizer on the real 1,113,883-splat nested world, 960x540:
- **Solid retention**: splat footprint x1.35, solid-core falloff (full
  opacity to 35% radius, smoothstep edge), opacity compositing boost
  a' = 1-(1-a)^3, radius cap 16->64px. Surface stays solid/textured deep
  into the zoom; particle read only at L4 molecular level. v2 (x1.9,
  55% core) eye-checked and rejected for scalloped discs; v3 kept.
- **Frustum culling**: off-screen splats rejected before sort/draw.
- **Splat LOD**: subpixel far splats (screen radius <0.22px beyond 60% of
  camera distance) culled — HLOD-class simplification, no visible pop
  because culled splats are subpixel at cull distance.
- **Depth-sorted far-to-near compositing** (painter/occlusion order).
- **Prefetch/streaming**: dive path waypoints are fixed; frames render in
  parallel chunks along the path (prefetch), playback is a finished video
  at constant 24fps — zero pop-in/lag in the delivered cut by construction.
  Real-time route: same culling/LOD in Godot (below).
- **Infinite/full-circle**: dive ends at molecule; loop cut crossfades
  molecule -> Mars-in-space opening (everything within something else).

## Render routes held / wired (honest status)
| Route | Status |
|---|---|
| Blender 5.3.1 (tools/) Cycles CPU | Wired; OOM fix = tiling, fewer samples + OIDN denoise, light-path limits, render border/chunks. Kevin full-res Cycles OOM'd twice under 6GB shared RAM — chunked/low-sample route is the fix, not a blocker note. |
| Blender Eevee headless | No GPU/Vulkan on VM (EGL_BAD_MATCH). Fix routes: llvmpipe software Vulkan (mesa-vulkan-drivers) / Xvfb — named install job; until proven, Eevee is NOT claimed working. |
| Software splat rasterizer (this repo) | Wired + proven: correct renderer class for 3DGS (Spark/three.js-class math), CPU, no GPU needed. |
| Godot 4.5.1 + 4.7.2 (tools/godot) | Held binaries. Forward+/Mobile + Jolt + occlusion/frustum culling + LOD/HLOD + chunk streaming = real-time nested-world route; Godot splat addon wiring is next job, not claimed done. |
| GDevelop | Free/open, available; 2D/event layer only, not the 3D world renderer. |
| Unreal Engine / Lyra | Material referenced in owner repos; no Unreal install proven on this Linux VM — reference-only here, never claimed rendering. |
| Oracle Cloud | Free Trial EXPIRED Dec 18; Always Free only, trial data retrievable to Jan 16 2027. Not a render route until re-proven. |
| Kaggle | Account held; Eirie datasets struck Dec 11 — not used for show renders without owner word. |
| Higgsfield / Flow credits | Held (Flow Pro, Higgsfield 10cr); ready-before-credits law, free routes first. |

## Next wiring jobs (named, not claimed)
Godot real-time dive with chunk streaming + occlusion culling; llvmpipe
Eevee proof; Chatterbox Nano voice A/B; Rhubarb binary + fresh lip-sync
pass; Mars/Kevin defect gates (mouth corners, tongue spike, lid slivers,
shirt pinch, dreads physics) with video per area.
