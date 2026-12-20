# God Molecule Leonida living-world upgrade, Dec 20 2026

Owner order: keep pulling GTA VI-class NPCs, environment, culling, LOD,
everything that makes a world living with actual life; upgrade God Molecule
Leonida; side-by-side playable proof; lawful named sources only, no faked
GTA meshes.

Held truth unchanged: Leonida layout/footprints 40,750, crop 1,891
buildings, held road graph. NO GTA meshes/textures/RAGE held; GTA VI is the
quality standard only. No downloads this lane: held CC0 assets from dec20b
pack reused (Poly Haven CC0 aerial_grass_rock/asphalt_03/brown_mud_03,
original facade/storefront/concrete PBR, held Pond rig, held CC0 ship;
manifest pulls/pull_manifest.json). Base pack dec20b untouched; work in
god-molecule-leonida-living-dec20/. Same camera beats/duration 18s/audio/
exact framing as dec20b after_only. No text dumps/HUD in frame (title only
16.4-18s, unchanged).

## Systems added (only living-world, nothing else changed)
1. NPC life: 24 rigged Pond-clone NPCs (was 12): 14 sidewalk walkers both
   sidewalks/both directions/3 lane offsets, varied outfit+hair+skin tint,
   height 1.52-1.88m, width variation, walk speed 0.95-1.85 m/s, periodic
   pause cycles with head look-around (spine.004/005 yaw) + arm gestures;
   6 crosswalk crossers at s=2 zebra (wait, check traffic look-around,
   cross, wait, cross back, staggered); 4 idle/chat pairs at verges facing
   each other with look-around + gestures. Denser near hero road.
   Micro meshes (boots/straps/body-hide) hidden for perf, body/hair/bikini
   kept. Analytic stateless motion (chunk-render safe).
2. Traffic life: 20 cars (was 14), 4 lanes (2 each way, offsets +-1.9/+-4.7),
   12 Miami colors, varied length/width, van variant, speeds 5.3-11 m/s
   with platoon speed waves; wheel spin from distance with visible hub
   spokes; brake lights brighten (emission 2->9) when slowing; dusk
   headlight cones (additive) + brighter lamps. Facing == velocity.
3. Culling/LOD real systems:
   - Buildings split into 21 spatial tiles (256m), each MeshInstance with
     visibility_range_end=780 + 140 fade margin (fade SELF) + frustum
     culling; near tiles (4, 452 buildings) full PBR facade/store/roof,
     far tiles (17, 1,439 buildings) simplified albedo-only LOD materials
     (no normal/emission/roughness maps), far tiles cast no shadows.
   - Roads/sidewalks 28 tiles (512m), visibility_range_end=900 fade.
   - Contact-shadow/AO skirt tiled, visibility_range_end=420.
   - Grass 6,000 blades in 8 MultiMesh chunks along hero road,
     visibility_range_end=215 fade 55 (instance-chunk culling).
   - Bushes one MultiMesh (30), visibility_range_end=260; palms crowns
     300, lamps/puddles/dashes/zebra 340, flags/awnings 280-300, rain 420.
   - NPC spawn/despawn radius 280m vs camera (node + per-mesh
     visibility_range), traffic 300m.
   - Metrics logged only, never on screen: LIVING_METRICS every 36 frames
     (buildings/grass/NPC/car drawn counts + RenderingServer draw calls/
     prims/objects) and LIVING_CULL_PROOF at a virtual far camera.
4. Environment life: 16 birds in 2 flapping V flocks crossing the city,
   20 palm crowns swaying, 16 waving flags on poles, 19 storefront
   awnings, 3 zebra crosswalks. Existing AO/clouds/god rays/wet ground/
   water/rain/buildings-flush untouched.

## Counts / metrics (script counters, chunk logs)
- LIVING_LOD tiles=21 near_tiles=4 far_lod_tiles=17
  near_buildings_full_pbr=452 far_buildings_simplified=1439
  road_tiles=28 tile_vis_end=780
- LIVING_METRICS t=3.0: buildings_drawn=1891/1891 far_lod_drawn=1439
  grass_drawn=6000/6000 npc_active=24/24 cars_active=20/20
  draw_calls=930 prims=594766 objects=941
  (in-shot ranges exceed the view, so nothing visible is culled in frame;
  that is correct behavior, proof below shows the system biting)
- LIVING_CULL_PROOF virtual_cam=(950,90,950): buildings_drawn=156/1891
  (92% culled), grass_drawn=0/6000, npc_spawn_r=280 car_spawn_r=300
- Before (dec20b): 5 merged building draws always, 6,000 grass one draw,
  12 peds, 14 cars, no visibility ranges, no LOD materials, no spawn radii.

## Flatness gate vs dec20b (metrics.py, same frames)
- t=3s: lum_sd 0.139->0.132, sat 0.230->0.237, colorfulness 22.9->25.4, edge 0.0334->0.0334 PASS
- t=10s: lum_sd 0.175->0.166, sat 0.375->0.385, colorfulness 27.6->30.8, edge 0.0313->0.0332 PASS
- t=16.7s: lum_sd 0.151->0.151, sat 0.256->0.266, colorfulness 29.8->31.6, edge 0.0308->0.0322 PASS
Gate rule: fail if luminance spread AND saturation both drop >3%. All PASS.
Eye check sheet: right side denser colorful 4-lane traffic with headlight
streaks, flags/awnings color along hero road, palms, crosswalk, same
framing/grade/sky as left; birds seen crossing frame ~t=1.5s still.
Draw calls by beat (frustum culling): t3=930 t6=883 t9=815 t12=619 t15=621 t18=328.

## Files
- Side-by-side (left dec20b after, right living, 1280x360, 18s):
  ~/workspace/your_files/god-molecule-leonida-living-dec20.mp4
- Clean living only (640x360, 18s, exact dec20b audio):
  ~/workspace/your_files/god-molecule-leonida-living-clean-dec20.mp4
- Sheet: ~/workspace/your_files/god-molecule-leonida-living-dec20-sheet.jpg
- Pack: ~/workspace/god-molecule-leonida-living-dec20/
  (godot project main.gd 1467 lines, patch_living.py, patch_living2.py,
  patch_perf.py applied in that order on dec20b main.gd, render_chunks.sh,
  assemble.sh, metrics.py, chunk logs, landing/)
- Re-render: ./render_chunks.sh && ./assemble.sh
- Side-by-side: 1280x360, 12fps, 17.984s container (216 frames), h264+aac,
  decode OK, faststart moov before mdat, 7.7MB
  SHA256 b15c71d90a702cf6b83a1a7b550cc73729fcb7249441d1114c05af5a2ec196b6
- Clean: 640x360, 12fps, 18.000s, h264+aac, decode OK, faststart, 4.5MB
  SHA256 e3e8204a1698cbd4a2ab893ed714538230a0705008fe787c9308ade949b63d40
- Sheet SHA256 62c4382265e9464a5645ece335bc3e67c9009b3a363f16eafe931980fc1d5bfb

## Honest defects / still short
1. NPCs are still Pond placeholder clones (casting owner call); at aerial
   camera distance they read as small colored figures, tint/scale variety
   helps but faces/clothing detail do not read.
2. Cars still boxy held-style bodies; wheel spokes/brake/headlights added,
   no lawful CC0 car models pulled this lane.
3. Awnings/flags are simple colored slabs; awnings sit at sidewalk edge,
   not attached to real storefronts (buildings are footprint extrusions).
4. Birds are simple dark flapping silhouettes, no feather detail.
5. Culling ranges deliberately exceed the shot view (no visible pop/fade
   in frame); draw calls 930 at 640x360 on llvmpipe is heavy, 12fps CPU
   limit remains; re-render 24fps/854 when machine free.
6. Facades still stylised window grids, far LOD albedo-only (fog-matched).
7. Landing: pack ready in workspace, NOT pushed; parent to land main
   batched and verify (landing/ has docs/scripts/manifest, no binaries).
