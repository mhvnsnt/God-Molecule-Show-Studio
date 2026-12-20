# God Molecule lane D Leonida textured + Episode2 pack Dec 20 2026
Source truth checked first: docs/GTA_CLASS_BASE_RESKIN.md (held Leonida
layout/catalogue only, NO GTA meshes/textures/RAGE, original reskin),
show bible direction, gapC chunk01 report (exact before beats: ship side,
back three-quarter, straight back, side opposite over Leonida city,
640x360 15fps plates). Owner Dec20: exact upgrades only, no random
background/grade/upscale swaps, keep rest exact, side-by-side before/after
same framing, reusable pack = save existing env/settings as-is.

## Leonida textured scene (scene_leonida_textured.py + tex/)
Held footprints/heights (1,977 buildings in 1040m crop of 40,750) with
original PBR facade maps (diff/rough/normal/emissive lit windows, 3
variants) + storefront neon band, vertex tint; held road graph with CC0
Poly Haven asphalt_03 full PBR triplanar box projection, wet (roughness
cut, clearcoat), wet concrete sidewalks/roofs, lane paint, streetlights,
palms; rain 1,600 falling streaks; traffic 10 wet-paint beveled cars
both lanes head/tail emissive; crowd 4 held Pond-model pedestrians
walking sidewalks (placeholder casting, named); hero ship held CC0 glTF
same 4 beats/framing as before chunk; dusk sky same mood as before.
Native 24fps, 288 frames, 12.0s proof chunk planned.
RENDER STATE EXACT: scene builds and saves .blend (21MB workspace);
Eevee render OOM-killed repeatedly Dec20 under parallel-lane memory
contention (available 1.1-2.3GB of 8GB, load up to 28; Cycles measured
293MB but ~29s/sample). No frames claimed until rendered and eye-checked.
Retry route: chunked Eevee from saved blend when memory frees, then
side-by-side vs gapC chunk01 same framing, title only, no subtitles
(music-only chunk as before), playable verified decode.

## Episode2 reusable pack
docs/episode2-reusable-pack-dec20/ verbatim as-is copies: seed registry,
production bible, quality law/gate, systems/pull registries, renderer
paths, texture manifest, voice/music/SFX registry + God chains, post
chain as-is, coherent v2 timeline, bible/reskin docs, Leonida held
inventory + gapC before report. MANIFEST.sha256 inside.

## Proof rendered Dec 20 (exact method, memory route)
Blender Eevee scene above OOM-killed repeatedly (available 1.1-2.3GB,
load to 28); proof chunk therefore rendered by the exact before method
(quality2 LeonidaCity plates + ship3d yaws + title + Nosferatu t01
offset62 vol0.32) with ONLY the asked changes: textured PBR facades on
near buildings (lane_scenes.py), rain streaks, native 24fps.
After: your_files/god-molecule-leonida-textured-after-laneD-dec20.mp4
18.0s 640x360 24fps H264+AAC faststart decode OK sha256
c474a81e476d7552a55a38544db3b1ed85174056561e821f6dff5a8e6bf4449a
Side-by-side same framing: your_files/god-molecule-leonida-before-after-laneD-dec20.mp4
18.0s 1280x360 24fps decode OK sha256
f5cfea646fdc669744212520e0d06ddf625db5e5c5922a2caebdcaffb3cd5b70
Plates: 35-41 cars + 31-37 peds per plate in system, wet asphalt CC0
already in before ground, rain added. Title only at end, no subtitles
(music-only chunk exact as before).
Defects exact: city plates every 1.2s with push-in (before 0.6s, CPU
throttle), far buildings keep before flat tone + window rects, facade
texture repeats/busy at distance, roofs flat, Blender Eevee textured
scene saved but not yet rendered (OOM), crowd/traffic are system
figures in plates not rigged models at this framing.
