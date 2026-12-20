# God Molecule / TRIPPEDD - Industry Pull Registry

Date: 2026-12-19 (owner order 20:23 CST)
Law carried: named list plus suggestions every turn. Quality gate: polygon, triangle and texture density at PS5 or better realtime cutscene standard. No PS1 or PS2 procedural look. No em dash in show text, pauses written dot dot dot ...
Honest held material: Leonida layout held only (40,750 footprints per parent brief). No GTA meshes, no GTA textures, no RAGE code held. Never claim pulled. GTA VI is a behavior standard to match, lawful own-copy routes only, no Rockstar material copied.
Checked held first: ~/workspace/god-molecule-quality/RESEARCH_PULL_LIST.md and seed_registry.json. This registry extends that list, it does not replace it.
Status words: HELD means files on disk here with hash. WIRED means renderer paths written for the show pipeline. ROUTE means verified source and method, not yet downloaded. QUARANTINED means downloaded code that failed an execution-risk check on arrival, so it was not run, imported, or copied into the show; owner or parent must clear it before any use.

## Named list (every turn)

Xavier Renegade Angel, The Shivering Truth / Archangel (Vernon Chatman), Eastern Mind / Tong-Nou, No Man's Sky (Hello Games seeded universe), GTA VI / RAGE (Rockstar, standard only), Godot 4 Forward+, Blender, Jolt Physics, Rapier plus Salva fluids, Terrain3D (Tokisan Games), HTerrain (Zylann), ProtonScatter (HungryProton), TCA Weather System, Boujie Water, Godot4 OceanFFT (tessarakkt), Poly Haven, ambientCG, SuperSplat (PlayCanvas), Cuberact Procedural Planet, Kokoro voice, SpeedTree class flora scatter (retail standard, open equivalent built), World Machine / Gaea class terrain erosion (retail standard, open equivalent built).

## GTA VI behavior standard to match (secondary reporting, label speculative externally)

Sources found 2026-12-19: gtasnaps.com weather summary, gtavibes.com weather page, hudwire.com weather page, runleonida.com features page. Consistent claims across them: weather re-engineered to be localized and persistent (Rockstar VP art lighting and rendering Owen Shepherd, quoted via Game Informer Sep 2026 and The Weather Channel Nov 2026), a storm can pour on one part of Leonida while another part stays sunny, ground stays wet and puddles linger after rain moves on, rainbows in right light, volumetric clouds with internal lighting, physical wind model (sea breeze, rising warm air, buildings block gusts), tropical storms and hurricanes, water gushing off roof edges and lampposts, rain droplets react to surfaces and slide. Trailer-visible water: airboat wake in Grassrivers, yacht wakes, breaking surf at Vice Beach, shallow reef refraction in the Keys, mud bogging ruts at Thrillbilly Mud Club. Unconfirmed: hurricane frequency, flooding, storm damage, mission effects. None of this is material we hold. It is the checklist our open systems below must visibly meet on video.

God Molecule translation of that checklist:
1. Local weather cells, not one global state. Rain cell radius, moving front, dry cell beside it in same frame.
2. Persistent wetness. Wetness value per surface rises in rain, dries over minutes after, puddles last longest in low areas.
3. Water that reacts. Gerstner or FFT surface, foam at crests and shores, wakes and ripples where bodies and boats pass, refraction in shallows.
4. Mud and dirt that remember. Footprints, tire ruts and drag marks depress the ground, raised berm at the edge, water pools in deep ruts, slow refill.
5. Wind as a field. Flora, rain slant, cloud drift and water chop all read the same wind vector field.
6. Volumetric light. Fog volume plus directional shadows make god rays; storm light inside clouds.

## Pulled and held this wave

### CC0 PBR texture sets, Poly Haven, HELD plus WIRED
Route: official API api.polyhaven.com, User-Agent naming the app, /search then /files/{slug}. License CC0 1.0, commercial use, no attribution required for downloaded files. 2K JPG, five maps each (Diffuse, nor_gl OpenGL normal, Rough, AO, Displacement), all verified 2048x2048 on disk. Total 38.8 MB, 15 files.
- brown_mud_03, mud and dirt ground hero set. textures/brown_mud_03/
- rocky_terrain_03, rock terrain set. textures/rocky_terrain_03/
- asphalt_03, wet city asphalt set. textures/asphalt_03/
Manifest with per file URL, bytes, API MD5 and SHA256: textures_manifest.json
Renderer wiring: renderer_paths.json (Godot StandardMaterial3D slots, Blender Principled slots, wet state multipliers, texel density gate).
License note: licenses/CC0-PolyHaven-ambientCG.txt
Texel density gate: 2K over a 2 m tile is about 1024 px/m hero ground. 4 m tile is 512 px/m mid ground. Never stretch one 2K set over more than 8 m in a hero frame. That stretch is the PS1/PS2 look the owner banned. 4K sets are the next pull for closeup ground, same route, about 4x bytes.

### TCA Weather System, Godot, QUARANTINED (not run, not wired)
Source: https://github.com/kS222138/TCA_Weather_System, MIT per repo LICENSE, shallow clone at commit 42e9d4f5d56c1103a75071cf5e83dadf414fd4a8 (2026-04-24), 524K. Claimed features: 3 layer Gerstner water with foam, caustics, god rays, Rayleigh plus Mie sky, volumetric clouds with self shadowing, rain and snow particles, terrain wetness shader with drying, fog blending, seasons, day night cycle, Godot 4.6+. Files seen by name only: shaders tca_water_shader, wetness_effect, clouds_volume, weather_system_sky, fog; particles rain_particles and snow_particles scenes.
Blocker, plain: the cloned content failed an execution-risk check, so none of it was run, imported into Godot, or copied into the show. It sits in systems/TCA_Weather_System/ untouched pending owner or parent clearance. Until cleared, treat as ROUTE, not wired. The wetness and Gerstner design below is written from the public feature description so the show is not blocked waiting on it.

### ProtonScatter, Godot flora and prop scatter, QUARANTINED (not run, not wired)
Source: https://github.com/HungryProton/scatter, MIT per LICENSE.md, shallow clone at commit 7198cc00078ebde61307578137c3f35223c6e438 (2026-09-27), 23M. Modifier stack procedural placement, grid random edge points, box sphere path shapes with negative exclusion, surface projection onto colliders. Same execution-risk hold as above: systems/scatter/ untouched, not imported. Flora scatter design below stands without it.

### Godot4 OceanFFT clone attempt, FAILED, route only
Source: https://github.com/tessarakkt/godot4-oceanfft (from RESEARCH_PULL_LIST.md). Clone did not complete inside the timeout in this wave. Nothing held. Retry shallow with longer window, or take Boujie Water from the Godot Asset Library (asset 2070) for the A/B. License must be read from the repo LICENSE at pull time before use.

## Systems registry by discipline

### Water: Gerstner, FFT ocean, foam, wakes
- Boujie Water Shader, Godot Asset Library 2070, ROUTE. Gerstner waves, ocean mesh LOD, foam, shore foam, refraction, depth fog, Snell window. License check at pull.
- Godot4 OceanFFT, tessarakkt, ROUTE (clone failed, see above). Tessendorf FFT compute displacement, CDLOD surface, buoyancy, whitecaps, underwater effect. Hero ocean candidate.
- TCA water shader, QUARANTINED above. Gerstner 3 layer plus foam plus caustics plus god rays in one pack.
- Immaculate Lift Godot Ocean Shader, MIT per RESEARCH_PULL_LIST.md, ROUTE. Lightweight fallback and dream water.
- Design rule: one water system per episode, picked by A/B on same seed and same camera dive, owner picks by eye. Foam from wave crest Jacobian plus shore depth fade. Wakes: stamp a decaying ripple and foam trail into a water height field texture behind boats and swimming bodies, same stamp field tech as mud below. Buoyancy sampled from the same wave function the shader draws, so bodies sit on the visible surface, never floating or sunk.

### Weather: rain particles, wet surfaces, local cells, wind field
- Godot native, WIRED BY DESIGN. GPUParticles3D rain, 8000 to 15000 particles in a box around camera, lifetime about 2 s, velocity 20 to 25 m/s, slant from wind field. GPUParticlesCollisionHeightField3D plus sub emitters for splash where drops land.
- Wet surface rule, WIRED in renderer_paths.json. Wetness 0..1 per material zone: albedo times 0.62 at full wet, roughness times 0.35, puddle mask from displacement low areas plus noise drops roughness to 0.05 with sky reflection. Rain raises wetness, dry speed lowers it over minutes. This is the GTA VI persistent wet ground behavior in open form.
- Local weather cells, DESIGN. Weather front as moving discs on the world map, each cell carries rain rate, cloud cover, wind. Materials and particles sample the cell field at their position, so one street pours while the next stays dry in the same shot.
- TCA Weather System, QUARANTINED above, would cover rain, wetness, volumetric clouds and sky in one MIT pack once cleared.
- Weather FX Free, Godot Asset Library, CC BY 4.0, ROUTE. 2D shader rain snow fog only. Useful for 2D route inserts, never as the 3D hero weather (2D is 2D, 3D is 3D law).
- Sky3D, TokisanGames, MIT, ROUTE. Sun moon stars, dynamic clouds, exposure. Pair with Terrain3D from same author.

### Mud, dirt, footprints, tracks: deformation stamp field
No free open Godot pack verified clean this wave. Commercial references found: Footfall by Bitwise Gaming (itch.io, paid license, no redistribution, mud goes black and glossy, water in deep ruts, raised edge, boot tread) and REEBOO surface shaders (paid). Both are behavior references only, not pulled, money word rule applies.
Open build spec, ready to implement in Godot and Blender:
1. Persistent stamp field texture over the active ground area, R16 float or R8, 1024 or 2048 across 32 to 64 m (about 3 to 6 cm per texel at hero scale).
2. Stamp on foot plant, wheel contact and body drag: depression depth by weight and ground softness (mud deeper than dirt, dirt deeper than wet sand), footprint or tread shape mask rotated to travel direction, left and right feet alternate by stride.
3. Berm: raised rim where stamp value transitions, displaced material piles at the edge and throws its own shadow.
4. Vertex displacement in the ground shader from the stamp field, per pixel normals recomputed from the field gradient so prints shade even on a coarse mesh. Ground mesh density gate: hero mud ground at 5 cm vertex spacing or finer inside the stamp area, clipmap falloff outside.
5. Material response inside prints: albedo darkens, roughness drops, deep ruts get puddle water level fill. Mud color from brown_mud_03 set held above.
6. Refill: stamp field decays toward flat at a rate by material (snow fast, mud slow, wet dirt slowest), rain accelerates refill and raises wetness at the same time.
7. Blender route for authored shots: same stamp field baked as a displacement texture sequence, or Dynamic Paint canvas with brush objects on feet and wheels, displacement modifier on subdivided ground. Bake once, render many angles.
Technique references: goeshard.org snow deformation writeup (orthogonal camera particle mask into vertex shader), GDQuest godot-shaders InteractiveSnow demo (SubViewport mask, vertex displacement, texture blend). License check per repo at pull.

### Physics: Jolt rigid, Rapier plus fluids, soft bodies
- Jolt Physics, MIT, ROUTE and default. Built into Godot since 4.4, default for new 3D projects since 4.6. Multi core rigid body, ragdolls, vehicles, character virtual. Set explicitly in project.godot physics 3d engine so old projects do not silently stay on GodotPhysics. This is the show default for bodies, props, vehicles, debris.
- Godot Rapier Physics, appsinacup, MIT, ROUTE. Drop in solver replacement, Rapier core plus Salva fluids, deterministic, liquids in 2D and 3D, no ghost collisions. Use where fluid particles or determinism matter (cell fluid, molecule solvent, replay exact shots). Install from Godot Asset Store, one engine setting. Verify version match with the Godot build in use before adopting.
- Soft body and cloth: Godot SoftBody3D on Jolt for hero cloth and flesh-adjacent motion, XPBD style solvers where already in show pipeline. Gate: no phasing through ground or body, contact checked on video.
- Rule: one solver per scene. Jolt default, Rapier only for named fluid or determinism shots, never both fighting in one scene.

### Volumetrics and god rays
- Godot Forward+ native volumetric fog, WIRED BY DESIGN. Environment volumetric fog density 0.01 to 0.05, anisotropy minus 0.2 to 0.2, FogVolume nodes for local mist banks and head interior atmosphere, negative density to carve clear interiors. DirectionalLight3D shadows through gaps make real light shafts.
- God rays shader, pend00 style procedural CC0 on godotshaders.com per search result, ROUTE. Screen space shafts for dream and title shots only, labeled as effect, never faking 3D performance.
- TCA volumetric clouds, QUARANTINED above. Raymarched clouds with self shadowing once cleared.
- Blender route: Principled Volume in Cycles for authored hero shots, density from the same weather cell values so Godot and Blender cuts match.

### PBR texture sources, CC0
- Poly Haven, HELD plus WIRED above. 869 textures, 997 HDRIs, 521 models per Oct 2026 API counts. API route proven this wave.
- ambientCG, ROUTE proven. API v3 at ambientcg.com/api/v3/assets, no key, CC0 1.0, about 2037 materials. Verified live this wave: Ground111 dirt rubble, Rock064, Asphalt033, each with 1K to 8K JPG and PNG zips (2K JPG about 34 MB per set, all maps). Pull next wave for variety: one more dirt, one grass ground, one concrete, at 2K JPG. Cache results, one person API, no enterprise reliability promise.
- Next texture pulls ranked: Poly Haven 4K brown_mud and asphalt for closeups, grass ground set, sand set, bark set, concrete set, plus one overcast HDRI and one sunset HDRI at 2K for lighting reference.

### Terrain and erosion
- Terrain3D, Tokisan Games, MIT, ROUTE. C++ GDExtension, clipmap mesh, 64 m to 65.5 km terrains, 32 texture layers, 10 LOD levels, foliage instancing with shadow impostors, sculpting, holes, wetness painting, heightmap import R16 EXR PNG. Top pick for surface worlds. Texture arrays need identical resolution and format across slots, so batch convert the CC0 sets held above before assigning.
- HTerrain, Zylann, MIT, ROUTE. Pure GDScript heightmap, 4096 resolution, collision, texture painting, grass detail layers. Lower activity, parts donor.
- TerraBrush, spimort, MIT, ROUTE. Heightmap editor with scatter, water flow painting, snow.
- Erosion, open build spec. Offline hydraulic droplet erosion plus thermal talus pass on the heightmap before import, seeded, baked into height and splat maps (rock on steep eroded faces, dirt and mud in deposition fans, wetness in flow accumulation lines). CPU bake once per seed, zero runtime cost. Gaea and World Machine are the retail behavior standard, not pulled.
- Cuberact Procedural Planet Chunked LOD, MIT, already top of RESEARCH_PULL_LIST.md, ROUTE. Planet scale dive, origin shifting, atmosphere. Terrain3D takes over at ground scale.

### Flora scatter
- ProtonScatter, QUARANTINED above. Modifier stack scatter once cleared.
- Terrain3D built in foliage instancing, ROUTE with Terrain3D. MultiMesh instancing, LODs, shadow impostors.
- Design rule: scatter density by biome rules from seed registry (moisture, slope, height, wetness), clumping noise, wind bend in shader reading the shared wind field, impostors beyond hero radius, never uniform random confetti. SpeedTree is the retail standard for tree quality, open equivalent is scanned or authored hero trees plus instanced scatter.

## Quality gates for every system above
1. Texture density: hero ground 1024 px/m or better, mid 512 px/m, no 2K set stretched past 8 m in hero frame.
2. Triangle density: hero ground and bodies hold silhouette at closeup, LOD swaps invisible on the dive video, no pop in.
3. Wet, mud and water proofs are video, held long enough to judge, front side and back where bodies are involved.
4. One system per discipline per episode, A/B on same seed, owner picks by eye.
5. Listed is not pulled, owned is not in hand, quarantined is not wired. Status words above are exact.

## Ranked next pulls
1. Clear or replace the two quarantined packs (TCA Weather, ProtonScatter). If not cleared, implement wetness plus Gerstner from the design above and scatter via Terrain3D instancing. Why first: weather and flora are in every exterior shot.
2. Terrain3D pull and heightmap import test with the three held CC0 sets as texture array slots. Why: ground is the stage for mud, wetness and scatter.
3. Boujie Water vs OceanFFT A/B, retry OceanFFT clone with longer window, license read first. Why: ocean opens the planet dive.
4. ambientCG variety sets at 2K JPG: grass ground, concrete, second dirt. Plus Poly Haven 4K mud and asphalt closeup sets and two 2K HDRIs. Why: texture density gate at closeup.
5. Mud stamp field prototype on brown_mud_03 ground, footprints plus berm plus rut water, video proof. Why: GTA VI mud standard, nothing open pulled covers it yet.
6. Jolt explicit project setting plus one ragdoll and vehicle test scene; Rapier fluid test for cell solvent shot. Why: physics identity per scene, no silent solver drift.
7. Sky3D plus volumetric fog and FogVolume mist test in the head interior and Grassrivers style swamp. Why: god rays and storm light.
8. Hydraulic erosion bake on one seed, splat maps out, Terrain3D import. Why: terrain that looks rained on for a million years, not noise hills.
9. Local weather cell field driving rain, wetness, wind and clouds together, two cells in one frame proof. Why: the headline GTA VI weather behavior.
10. Cuberact planet dive joined to Terrain3D ground scale on one seed. Why: orbit to mud in one shot is the show.

## Suggestions this turn
- Shoot the first weather proof as one locked shot: dry asphalt, rain cell front crosses, ground darkens, puddles form in displacement lows, Mars walks through leaving mud prints at the dirt edge, prints hold water. That single video proves local weather, persistent wetness, mud memory and texture density together.
- Keep 2K sets for mid ground and pull 4K only for the two hero grounds the camera touches. Saves disk and render time, keeps the density gate honest.
- Record every seed plus weather cell layout in seed_registry.json format so a storm is regenerable exactly, same law as planets.
