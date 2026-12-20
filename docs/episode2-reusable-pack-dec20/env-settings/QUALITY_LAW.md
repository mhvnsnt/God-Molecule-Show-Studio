# God Molecule Quality Law

Owner order, Dec 19 2026 19:20 CST, recorded word for word from the order given to this lane:

> discovery cards keep + clean no-card version every time; AAA GTA VI/No Man's Sky graphics, seeded worlds saved seed+settings regenerable, Gaussian splat kept, PBR shaders/lighting/everything top 3D animation+AAA, name everything every turn, ranked next suggestions, no blockers/honest-notes stopping, do not make him repeat. No em dash in show text (dot dot dot), human-made.

## What this law means in practice

1. Discovery cards stay. Every render that shows a world also ships a clean version with no card, no HUD text, no subtitle burn-in. Both versions every time, same edit, same sound. Never one without the other.
2. The look target is AAA. GTA VI and No Man's Sky are the floor for world quality, not a stretch goal. PBR shaders, lighting, materials, animation, everything at top 3D animation and AAA game standard.
3. Every seeded world is saved as seed plus full settings in seed_registry.json in this folder, so any world can be regenerated exactly, on any machine, in any engine, forever. A world that only exists as pixels in one render is not saved.
4. Gaussian splat stays in the stack. Solid textured mesh quality holds deep into the zoom, and the splat and particle layer takes over only at true molecular scale.
5. Name everything every turn. Every system, world, seed, file and version gets its real name in every report. No vague words for named things.
6. Every report ends with ranked next suggestions, best first, with the reason for the rank.
7. No blockers and no honest-notes stopping. A limit is a job with a workaround route named and run in the same session. CPU route, Godot route, Blender route, free GPU route. Work keeps moving.
8. Do not make him repeat. This file, seed_registry.json and NEXT_STEPS.md are the standing record. Agents read them before acting and before reporting.
9. No em dash in show text. Pauses are written dot dot dot ... in subtitles, titles, cards and public copy. All show text reads human-made, hand-authored, nothing that reads as machine written or risks an AI content flag.

## Named systems, status and route

Status words used here: HELD means built and in hand in the current CPU render stack in ~/workspace/god-molecule-nms/. ROUTE means the named build route that takes it to AAA, run as work, not as a note. Every system below is named every turn until it reads HELD at AAA quality.

| System | Status today | Route to AAA |
|---|---|---|
| PBR albedo maps | HELD, procedural albedo in planetgen.py planet_texture, 1024x512 equirect per planet | Godot StandardMaterial3D albedo_texture from the same seeded generator at 4096x2048, Blender bake for hero planets |
| PBR normal maps | ROUTE, height field already generated per planet | Derive normal map from the held height field in numpy on CPU today, Godot normal_texture, Blender bake for hero planets |
| PBR roughness maps | ROUTE, water mask and biome fields already generated | Roughness from water mask plus biome table in numpy on CPU, Godot roughness_texture, water low roughness, rock high |
| PBR metalness maps | ROUTE, no metal surfaces named yet in world gen | Metalness channel for ship hull, city glass and crystal flora, authored in Blender, Godot metallic_texture |
| PBR ambient occlusion | ROUTE, darken-behind-Mars vignette only in render_layers.py | Baked AO in Blender for hero assets, Godot SSAO in the Forward Plus renderer, CPU cavity pass from height for terrain |
| Triplanar terrain shading | ROUTE, surface scenes shade by height and moisture ramps | Godot terrain shader with triplanar sampling so cliffs never stretch, CPU surface renderer gets slope based rock blend first |
| Water reflection | ROUTE, water is albedo colour only today | Godot reflection probes plus planar reflection on hero water, CPU route is mirrored sky tint with fresnel term in the surface shader |
| Water refraction | ROUTE | Godot refraction in the water shader with depth fade, CPU route is shore depth tint from the held height field |
| Water foam | ROUTE | Foam from depth difference at shorelines, Godot shader foam band plus noise breakup, CPU route is foam mask where height sits near sea level |
| Atmosphere scattering | HELD in part, atmosphere rim and sky gradient per planet palette | Godot sky shader with Rayleigh and Mie scattering, CPU route keeps rim glow and adds sun forward scattering term |
| Volumetric clouds | HELD in part, seeded cloud texture layer per planet | Godot volumetric fog plus cloud shell, Blender volume for hero shots, CPU route adds cloud shadow projection onto terrain |
| Volumetric fog | ROUTE, horizon haze only today | Godot volumetric fog with height falloff, CPU route is distance haze matched to sky horizon colour |
| God rays | ROUTE | Godot light shafts post process, CPU route is radial blur from sun position composited in numpy |
| GI style lighting | ROUTE, flat tint and grade today | Godot SDFGI or VoxelGI baked per scene, Blender Cycles for hero frames, CPU route is hemisphere ambient plus bounce tint from ground colour |
| Shadows | ROUTE, no cast shadows in the CPU world renderer yet | Godot directional shadow maps with cascade, Blender Cycles shadows for hero frames, CPU route is blob and projected shadows for ship, flora and fauna |
| Bloom | ROUTE | Godot glow post process, CPU route is threshold blur composite in numpy, kept subtle so faces never wash out |
| ACES tone mapping | ROUTE, grade is hand tint today | ACES filmic curve in Godot and in the CPU composite, one shared exposure value per scene saved in the seed registry settings |
| Depth of field | ROUTE | Godot camera DOF attributes, CPU route is depth based blur with Mars and Kevin kept sharp |
| Motion blur | ROUTE | Godot motion blur in the compositor, CPU route is frame accumulation on fast camera moves only |
| Detailed flora | HELD in part, flora kinds tree, mushroom, crystal, coral named per planet | Instanced flora meshes in Godot MultiMesh from Blender authored sets per flora kind, wind sway in shader, CPU route keeps billboard flora with sway |
| Detailed fauna | ROUTE, fauna colour named per palette, no fauna bodies yet | Blender authored fauna per family, Godot instancing with simple wander animation, CPU route is silhouette fauna with leg cycle sprites |
| Detailed ship | HELD in part, ship sprite with bank in render_fly.py surface shot | Blender hero ship model with PBR hull, Godot flight path with banking and engine glow, CPU route upgrades the sprite to a shaded multi angle set |
| Detailed city | HELD, Leonida City from held layout, 40,750 footprints, window grid facades, sunset grade | Godot instanced buildings from the same held footprints with PBR facade sets, lit windows, street level detail, CPU route adds window light variation and traffic light trails |
| Gaussian splat | HELD in part, splat_layer in planetgen.py and Micro plates | True 3D Gaussian splat scenes for nested interiors, Godot splat renderer or Blender import, CPU route keeps layered splat plates with parallax |
| Streaming | ROUTE, scenes load whole today | GTA style streaming in Godot, chunks load by distance and view direction, prefetch along camera path, CPU route pre-renders plates ahead of the zoom |
| LOD | ROUTE | Godot LOD meshes and HLOD for city blocks, terrain clipmap rings, CPU route swaps plate resolution by zoom depth |
| Culling | ROUTE | Godot frustum and occlusion culling, instanced flora and fauna culled by distance, CPU route skips off screen plates |
| Particles | HELD in part, Micro pulses, sparks and splat points | Godot GPUParticles3D for sparks, spores, dust, rain and molecular motes, CPU route keeps seeded particle fields with the same seeds |
| Weather | ROUTE, cloud amount and temperature named per planet | Weather states driven by seed settings, rain, storm, fog, clear, wind bending flora, Godot particles plus sky changes, CPU route grades sky and adds rain streaks |
| Seed registry | HELD, seed_registry.json in this folder | Every new world, micro layer and city setting lands in the registry the same session it is created, seed plus full settings, regenerable |
| Discovery cards plus clean version | HELD in part, discovery_card in scenes.py, clean version now law | Every render ships two files, card version and clean no-card version, same edit and sound, named in the report every time |

## Standing checks before any proof is shown

- Card version and clean version both rendered, both named, both playable.
- Seed and settings for every world on screen are in seed_registry.json.
- Show text scanned, zero em dash characters, pauses written dot dot dot ...
- Mars and Kevin perform on the real 3D rigs, real blink, real lip sync, real look direction, hair physics, oral attachment checked on head turns.
- Defect list fixed internally before showing. The owner judges finished work, not a list of known defects.
- Report names every system touched, every world and seed shown, and ends with ranked next suggestions.
