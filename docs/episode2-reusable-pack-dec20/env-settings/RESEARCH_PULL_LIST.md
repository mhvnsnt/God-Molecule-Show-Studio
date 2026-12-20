# God Molecule / TRIPPEDD - Research Pull List

Date: 2026-12-19
Rule: No em dash in this file. Use ... for pauses in show text.
Named list every turn: Xavier Renegade Angel, The Shivering Truth / Archangel (Vernon Chatman), Eastern Mind / Tong-Nou, No Man's Sky, GTA VI, plus software, apps, GitHub repos, public, free, open, closed, retail commercial, and industry standard shows, games, network, and production systems.

How to read this list:
- Pull means fetch, verify license, land in repo with manifest and hash, wire into pipeline, prove on video. Listed is not pulled. Owned is not in hand.
- License column is only what the found source stated. Verify again at pull time from the repo LICENSE file before commercial use.
- Closed and retail systems are standards to match behavior, not material to copy. No RAGE code held, never claim pulled.

## 1. Top pulls first, ranked

1. Cuberact Procedural Planet Chunked LOD for Godot. Seeded planet, quadtree LOD, atmosphere, origin shifting, pure GDScript and GLSL, MIT. This is the fastest planet to surface dive proof.
2. SuperSplat editor, PlayCanvas, MIT. Clean, crop, color, animate, and publish Gaussian splats in browser. This is the splat cleanup station.
3. Awesome 3D Gaussian Splatting index. One index for papers, implementations, viewers, Godot plugin gdgs, Blender addons, licenses side by side.
4. Kokoro voice weights stored once. Apache-2.0 code and weights, Kevin am_michael approved, Mars never TTS.
5. Godot ocean FFT and Boujie Water. FFT waves, CDLOD surface, Gerstner waves, foam, refraction, shore foam. Pick one after A/B on same planet seed.
6. Blender Grease Pencil plus Rhubarb lip sync. 2D overlays, boards, cleanup, and mouth shapes where owner orders 2D route, separate from 3D route.
7. Hello Games seeded universe method plus automated probe screenshots. Seed registry and quality gate bots, no code pull, method pull.
8. Rockstar streaming radii method. Inner high detail ring, outer LOD ring, prefetch by camera velocity, occlusion culling, built in Godot.
9. Adult Swim Development Meeting pitch shape. One sheet and bible structure for TRIPPEDD network package.
10. Rooster Teeth machinima to Unreal real time method. Rig in DCC, perform in engine Sequencer style timeline, real time review, adapted to Godot and Blender.

## 2. Gaussian splat

### Awesome 3D Gaussian Splatting index
- URL: https://github.com/mrnerf/awesome-3D-gaussian-splatting/blob/HEAD/README.md
- Type: Public index, papers, implementations, viewers, game engine support.
- License: Index itself, check each linked project. Examples listed include LichtFeld Studio GPL-3.0, Nerfstudio gsplat Apache-2.0, OpenSplat AGPL-3.0, Taichi 3D GS Apache-2.0, SuperSplat free open source editor, Godot plugin gdgs for Godot 4.3 plus, Blender addons including KIRI and 404-GEN.
- Pull and wire: Use as registry source. Pick one trainer, one editor, one Godot runtime, one Blender bridge. Record license per pick in rights log. Do not pull AGPL or GPL into a closed deliverable without owner and legal decision recorded.
- God Molecule use: Splat layer for head interior, cave, planet surface capture, molecule cloud. Solid mesh stays hero, splat crossfades only at true molecular scale per owner law, unless a shot is designed as splat world and owner approves.

### SuperSplat, PlayCanvas
- URL: https://github.com/playcanvas/supersplat
- Live editor named in source: https://superspl.at/editor
- Docs: https://developer.playcanvas.com/user-manual/supersplat/
- Type: Free open source browser editor, WebGPU.
- License: MIT, per repo and PlayCanvas pages found.
- Pull and wire: Clone, pin version, local run, import PLY and SPZ and SOG, clean floaters, crop, color grade, camera animation, export PLY and viewer HTML. Wire export folder into Godot splat runtime and Blender check scene.
- God Molecule use: Every splat shot passes SuperSplat cleanup before edit. No raw floater soup in finished episode.

### Charter Worlds, walkable splat rooms
- URL: https://github.com/charter-worlds/charter-worlds
- Type: Open source world authoring studio, splat rooms, collision, engine export.
- License: MIT, per source found. Commercial safe Apache-2.0 room baking claim in source must be verified at pull.
- Pull and wire: Test only after SuperSplat and gdgs. Export packs for Godot 4, Unity 6, Unreal 5, glTF and Blender, collision GLB beside splat.
- God Molecule use: Walkable head room, Kevin interior set, collision so hands and body do not phase.

### Image Blaster guide, image to splat world
- URL: https://nicnonac.com/guides/image-blaster-3d-from-image/
- Type: Guide to a skillset, paid API endpoints named, World Labs marble splat, GLB props.
- License: Guide only, endpoints closed and paid, ready before credits applies.
- Pull and wire: Do not spend until owner approves shot list and credit math. Use as previz and greybox replacement reference only.
- God Molecule use: Fast background previz for planet and head worlds, final stays real rig and textured mesh quality.

## 3. Procedural planets, terrain, streaming, LOD

### Cuberact Procedural Planet, Chunked LOD, Godot
- Asset page: https://godotengine.org/asset-library/asset/edit/21636
- Project page: https://www.cuberact.org/projects/planet-chunked-lod/
- Type: Procedural planet, quadtree chunked LOD, cube to sphere, GLSL terrain 5 noise octaves, elevation coloring, Rayleigh and Mie atmosphere, frustum and horizon culling, origin shifting, chunk pooling. Pure GDScript and GLSL, no C++, no plugins.
- License: MIT, per project page found.
- Pull and wire: Clone, open Godot 4.6 plus, fly orbit to surface on video, replace noise layers with God Molecule seed registry, add biome thresholds, ocean level, flora scatter, splat and mesh hero zones, streaming radii gate.
- God Molecule use: Episode planet dive master system. Seed per planet, repeatable pickups.

### Hoimar Planet Generator, Godot addon
- URL: https://github.com/hoimar/planet-generator
- Type: Procedural planet generator addon, layered noise, dynamic LOD terrain chunks, GDScript, editor integration, quadtree, seamless patches, PhysicsServer collision, height curve.
- License: MIT, per source found. Tested Godot 3.x in source, port cost must be measured.
- Pull and wire: Reference and parts donor if Cuberact lacks collision or editor tools. Do not run two planet systems in one episode without owner decision.
- God Molecule use: Collision and shape generator ideas for landing and walking shots.

### LiteTerrain, Godot Asset Store
- URL: https://store.godotengine.org/asset/mrkrob/liteterrain/
- Type: Seed terrain, one ChunkTerrain node, LOD by merging chunks, threaded budgeted generation, streaming collision, five biomes, Godot 4.6 or 4.7 in source.
- License: Check store page at pull, not stated in snippet found.
- Pull and wire: Test for surface walking and driving scale terrain where planet chunk system is too coarse. Same seed in editor and game is the key feature.
- God Molecule use: Ground level Mars and Kevin exterior, city and field biomes, no heightmap file.

### CelestialSim, Godot GDExtension planets
- Docs: https://celestialsim.github.io/CelestialSim/api/celestialsim/index.html
- Type: Rust GDExtension, adaptive LOD chunked quadtree terrain, GPU compute geometry and surface atlas, no CPU readback, chunk cache, ocean settings, GPU scatter for grass, trees, rocks.
- License: Verify at pull, not stated in snippet found.
- Pull and wire: Performance candidate if GDScript planet fails frame gate. Measure build cost on this machine before adopting.
- God Molecule use: High quality planet with scatter fauna and flora zones, GTA class textured surface goal.

### No Man's Sky method, Hello Games
- URLs: https://en.wikipedia.org/wiki/Development_of_No_Man%27s_Sky and https://gamesbeat.com/how-no-mans-sky-creator-is-using-clever-tech-to-build-a-truly-indie-game-universe/
- Type: Closed retail game, method public in talks and reporting. Deterministic seed, parametric nature formulae, human art parts assembled procedurally, rules over raw random, automated probe screenshots.
- License: No code pull. Method and standard only.
- Pull and wire: Build seed registry format, biome rule table, part library for flora and fauna, probe bot that renders seed thumbnails for owner pick.
- God Molecule use: Universe bible backbone. Every world is a seed plus rules plus hero art.

### GTA VI and RAGE streaming method, Rockstar
- URLs: https://rockstar-files.pages.dev/reports/04_technical/0319_World_Streaming_Architecture and https://rockstar-files.pages.dev/reports/04_technical/0318_Asset_Streaming_Pipeline
- Type: Closed retail, proprietary RAGE, secondary reporting, partly speculative for GTA VI. Label speculative in any external use.
- License: No code or asset pull. Behavior standard only. No RAGE code held.
- Pull and wire: Implement cell streaming, inner and outer radii, LOD impostors, mip streaming, occlusion culling, entity streaming, prefetch by velocity, eviction, in Godot. Prove no pop in on dive video.
- God Molecule use: Streaming quality gate for planet to molecule zoom.

## 4. PBR, water, atmosphere, materials

### Godot PBR spatial shader, official docs
- URL: https://docs.godotengine.org/en/3.2/tutorials/shading/your_first_shader/your_second_spatial_shader.html
- Type: Official docs, PBR metallic and roughness, albedo, fresnel, rim, water example.
- License: Docs, engine MIT family, verify version docs at pull.
- Pull and wire: Material standard sheet for God Molecule. Metallic near 0 or 1, roughness maps, normal maps, triplanar terrain, wet surface rules.
- God Molecule use: One PBR language across planet, head, cell, molecule. Molecule umbrella atoms get measured PBR, not flat color balls.

### Boujie Water Shader, Godot Asset Library
- URL: https://godotengine.org/asset-library/asset/2070
- Type: Godot 4.1 plus water, infinite ocean tools, ocean mesh LOD, Gerstner waves, foam, shore foam, refraction, fresnel, depth fog, Snell window, distance fade.
- License: Check asset page at pull.
- Pull and wire: A/B against OceanFFT on same seed, same camera dive, owner picks by eye.
- God Molecule use: Planet oceans, cell fluid, head interior liquid, molecule solvent.

### Godot 4 OceanFFT
- URL: https://github.com/tessarakkt/godot4-oceanfft/blob/devel/README.md
- Type: FFT ocean, Tessendorf method, compute displacement, CDLOD surface, buoyancy, underwater effect, whitecaps, transparency, reflection probe, refraction, subsurface scattering. Godot 4.3 plus, work in progress in source.
- License: Verify repo LICENSE at pull.
- Pull and wire: Hero ocean candidate, measure frame cost, buoyancy for floating props and bodies.
- God Molecule use: Opening planet ocean, storm and calm variants by seed.

### Immaculate Lift Godot Ocean Shader
- URL: https://github.com/immaculate-lift-studio/Godot-Ocean-Shader
- Type: Lightweight Godot 4 water, two layer textures, vertex displacement, foam, opacity, tiling with camera culling.
- License: MIT, per source found.
- Pull and wire: Low cost fallback and stylized water option.
- God Molecule use: Background water, dream water, LSD style texture swap water.

## 5. Godot, Blender, animation, rigging, lip sync

### Blender Grease Pencil
- URL: https://developer.blender.org/docs/release_notes/2.80/grease_pencil/
- Type: Full 2D drawing and animation system inside Blender, layers, materials, sculpt and weight paint strokes, modifiers including armature deform, blur, shadow, rim light.
- License: Blender GPL family, commercial work allowed, verify current Blender license at pull.
- Pull and wire: Boards, overlays, cleanup, 2D route only where owner orders. Dual overlay skeleton and full linework where broadcast rig contract applies. Keep 2D and 3D separate.
- God Molecule use: Storyboard, zoom map, molecule diagram overlays, title art, cleanup passes. Never fake 3D performance with 2D plates.

### Rhubarb 2D Lip Sync for Blender
- URL: https://tinynick.gumroad.com/l/uvsnj
- Source named in page: https://github.com/NickTiny/blender-rhubarb-2d-lipsync/
- Type: Grease Pencil mouth shapes, time offset modifier, bone property keyframing, PocketSphinx English, phonetic option.
- License: Check repo at pull, Gumroad page is support purchase route.
- Pull and wire: Mouth shape set for 2D overlays and reference timing for 3D lip sync. 3D hero lip sync stays on real rig with jaw, teeth, tongue gate.
- God Molecule use: Timing pass from Mars recorded audio and Kevin Kokoro audio to mouth keys.

### Animation software standard comparison
- URL: https://www.wplegible.com/blog/best-character-animation-software/
- Type: Comparison, Blender free GPL, Toon Boom Harmony retail subscription, Maya retail, Moho perpetual, OpenToonz free.
- License: Article only.
- Pull and wire: Retail standard awareness. Harmony and Maya are industry standard closed routes, Blender and OpenToonz are free open routes. Owner decides spend, ready before credits and money word rule apply.
- God Molecule use: Crew hiring and vendor language, file exchange formats, rig and lip sync expectations.

## 6. Machinima and virtual production

### Rooster Teeth, machinima to Unreal real time
- URL: https://www.unrealengine.com/spotlights/from-machinima-mayhem-to-avant-garde-animation-real-time-rules-at-rooster-teeth
- Type: Industry case, Red vs Blue machinima origin, Maya rigs, FBX animation to Unreal Sequencer, real time lighting and review, shared assets across projects.
- License: Article only, Unreal and Maya closed retail with their own terms.
- Pull and wire: Adapt method to Godot and Blender. Rig once, perform in engine timeline, review lighting live, no render farm wait for approval cuts.
- God Molecule use: Episode assembly stage, camera, lighting, and performance review in one real time scene.

### Real time game engine cinema and virtual production atlas
- URL: https://tothecut.com/atlas/realtime-engine-vp/
- Type: Survey, machinima history, Sequencer, MetaHuman, Lumen global illumination, Nanite virtual geometry, LED volume ICVFX, photogrammetry libraries.
- License: Article only.
- Pull and wire: Vocabulary and standard checklist. Nanite and Lumen behavior goals translated to Godot LOD, culling, and lighting gates, honest about engine differences.
- God Molecule use: Network package production language, no false claim of Unreal or LED volume if not used.

## 7. Voice

### Kokoro 82M, hexgrad
- Code: https://github.com/hexgrad/kokoro
- Weights: https://huggingface.co/hexgrad/Kokoro-82M
- Type: Open weight TTS, 82M parameters, 54 voices, 8 languages, StyleTTS 2 lineage, CPU capable.
- License: Apache-2.0 code and weights, commercial use allowed, per multiple sources found. Verify model card at pull.
- Pull and wire: Weights once, manifest, hash, license file, loader cache, per character registry, shared across shows. Kevin am_michael approved. Mars recorded, never TTS. Lip sync re-run from chosen audio.
- God Molecule use: Kevin voice production, pickups, temp voices for new characters only until owner casts.

### Kokoro TTS CLI, nazdridoy
- URL: https://github.com/nazdridoy/kokoro-tts
- Type: CLI tool, multiple languages, voice blending, EPUB and PDF input.
- License: MIT, per source found.
- Pull and wire: Batch line rendering, script to wav with line IDs matching edit timeline.
- God Molecule use: Episode dialogue batch, subtitle timing draft.

### Voice comparison sources
- URLs: https://www.assemblyai.com/blog/free-open-source-text-to-speech and https://www.cartesia.ai/learn/open-source-tts
- Type: License comparisons, Kokoro Apache-2.0, Chatterbox MIT, Orpheus Apache-2.0, Qwen3-TTS Apache-2.0, Piper offline edge, and others.
- License: Articles only, each model separate.
- Pull and wire: Only if owner rejects a voice by ear. A/B same line, he picks, weights stored once, no robot tier ship.
- God Molecule use: Backup human prosody routes, documented before any spend.

## 8. Shows, games, network, production standards

### Xavier Renegade Angel
- URL: https://en.wikipedia.org/wiki/Xavier:_Renegade_Angel
- Type: Adult Swim, PFFR, Cinematico, Williams Street, CGI game look, nested recursive surreal parable.
- Pull: Form, structure, voice first pipeline. No asset pull.

### The Shivering Truth
- URL: https://en.wikipedia.org/wiki/The_Shivering_Truth
- Type: Adult Swim, Vernon Chatman, Cat Solen, PFFR, ShadowMachine then HouseSpecial, Williams Street, stop motion puppets, warped parables.
- Pull: Parable segments, tactile material, pilot to format learning, production schedule honesty. No asset pull.

### Eastern Mind and LSD Dream Emulator
- URLs: https://en.wikipedia.org/wiki/Eastern_Mind:_The_Lost_Souls_of_Tong_Nou and https://en.wikipedia.org/wiki/LSD_(video_game)
- Type: Osamu Sato, head world, transmigration, dream linking, small team auteur, music system.
- Pull: Head as world, contact equals transition, death and rebirth structure, subtitle and music grammar. No asset pull.

### Adult Swim submissions and Development Meeting
- URLs: https://www.adultswim.com/footer/submissions/ and http://i.cdn.turner.com/adultswim/big/img/2018/04/12/DevMtg-pitch-guidelines.pdf
- Type: Network pitch shape, title, format, logline, world, characters, synopsis, visuals, sample episode.
- Pull: Package structure for TRIPPEDD network bible. Owner statement handling rule in PRODUCTION_BIBLE.md Section 1 applies to any external use.

### Pitch bible industry shape
- URL: https://screenwritersdaily.com/2013/03/05/archives6/
- Type: Pilot script, thirteen episode bible, character bios and art, network target, marketability.
- Pull: Season bible depth, episode beginning middle end, longevity proof.

## 9. Suggested additions to pull next, ranked

1. Outer Wilds scale and loop design study, planet honesty, curiosity engine.
2. Everything by David OReilly scale zoom study, atom to galaxy grammar.
3. The Midnight Gospel voice first improv pipeline study.
4. Off the Air transition and music image study for layers scene.
5. ShadowMachine and HouseSpecial stop motion production study, puppet and armature discipline for tactile inserts.
6. OpenToonz free xsheet animation route, compare with Grease Pencil for 2D inserts.
7. Godot gdgs splat runtime direct repo pull and version pin, from Awesome index.
8. Blender splat addon A/B, KIRI and 404-GEN named in Awesome index, license check first.
9. SpeedTree style flora scatter study, No Man's Sky used SpeedTree tech per source, retail closed, build open scatter equivalent.
10. Photogrammetry to splat to mesh cleanup study, SuperSplat plus mesh hero replacement, solid quality deep gate.

## 10. Pull order and proof required

Wave 1, planet and splat proof: Cuberact planet, SuperSplat, Awesome index registry, Kokoro registry check. Proof is orbit to surface to head interior dive video, no pop in, voice front, gates named.
Wave 2, water and materials: Boujie vs OceanFFT A/B, PBR material sheet, atmosphere variants. Proof is same seed, same camera, owner picks.
Wave 3, performance: Real rig blink, lip sync, oral attachment head turns, dreads physics, Rhubarb timing reference. Proof is closeup video, defect list empty before owner show, failed proof shown with defects named if gate fails.
Wave 4, package: TRIPPEDD network bible PDF and one sheet from PRODUCTION_BIBLE.md, sample episode, rights log. External version only on owner order with approved wording.

Every pull lands in repo main same session with manifest and hash, license file, version pin, and wiring note. Nothing sits in downloads or temp. Nothing counts as pulled until verified in repo.
