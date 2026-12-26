# God Molecule Ranked Next Steps

Ranked best first. Each step names the system, the world or seed it touches, and why it ranks there. Read QUALITY_LAW.md and seed_registry.json in this folder before starting any step.

## 1. Clean no-card versions of the two Dec 19 renders
Render the clean version of god-molecule-layers-full-nms-dec19.mp4 and god-molecule-procedural-planets-fly-dec19.mp4, same edit, same sound, no discovery cards, no subtitle burn-in on the clean layers cut. Why first: it is the newest owner law, it costs one render pass each, and every future render follows the same two file pattern.

## 2. PBR map set from held fields, seed 4217 lush first
Derive normal, roughness and AO maps from the height, water and moisture fields planetgen.py already generates, for Drthoum-7 seed 4217 lush, then roll the same derivation to seeds 9021, 5150, 7331 and 2718. Why second: the data is already in hand, this is pure CPU work today, and it is the single biggest jump toward AAA surface quality in every later Godot scene.

## 3. Godot hero scene, seed 4217 lush orbital to surface
Build one Godot scene that regenerates Drthoum-7 from seed_registry.json settings, PBR planet, atmosphere scattering sky, volumetric fog, shadows, bloom, ACES, ship flyby with banking. Why third: one finished AAA proof scene beats ten half built systems, and it proves the seed registry regenerates a world in a real engine.

## 4. Water system on seed 7331 violet_ocean
Reflection, refraction, shore foam and depth fade on Phphve-47 seed 7331, the violet_ocean surface shot from render_fly.py. Why fourth: water covers most of every planet frame, and foam plus reflection is the fastest read of AAA quality on a surface shot.

## 5. Leonida City detail pass, seed 613
Lit window variation, street light trails, facade PBR sets and HLOD block merging on the held 40,750 footprint layout. Why fifth: the city is already held and recognisable, detail here reads as GTA VI class faster than any new world.

## 6. Flora and fauna instancing per flora kind
Blender authored sets for tree, mushroom, crystal and coral flora, Godot MultiMesh instancing with wind sway, first fauna bodies for lush and savanna families. Why sixth: living ground detail is what separates a planet plate from a place, and flora kind is already named per seed in the registry.

## 7. True Gaussian splat nested interior
One real 3D Gaussian splat scene inside the molecular layer, seed 4242, crossfading from solid mesh to splat to particles at true molecular scale. Why seventh: Gaussian splat is named law and the nested zoom is the signature of the show, but it lands best after the PBR and Godot base exist.

## 8. Streaming, LOD and culling for the full zoom
Chunk streaming by distance and view, terrain clipmap, city HLOD, flora and fauna distance culling, prefetch along the zoom path from planet to molecule. Why eighth: this makes the infinite nesting feel always there with no pop-in, and it needs the hero scene and city detail in place first.

## 9. Weather states from seed settings
Rain, storm, fog and clear states driven by cloud and temp settings already in the registry, wind bending flora, wet ground roughness change. Why ninth: weather sells a living world and the driving settings are already saved per seed.

## 10. Episode 1 locked scope rough cut
One finished rough cut episode using the layers speech, the seeded worlds, Mars and Kevin on the real rigs, Nosferatu score, card version and clean version. Why tenth in build order and first in importance: finish first is the standing law, and steps 1 to 9 exist to make this cut land at AAA quality instead of draft quality.

## Every turn, without exception
Name every system, world, seed and file touched. Ship card plus clean. Save seed plus settings for anything new. Scan show text for em dash characters and remove every one. End the report with ranked next suggestions.
