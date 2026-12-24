# God Molecule exact upgrade lane C (Dec 20)
Source read: CONTEXT_AUDIT_DEC20.md. Existing gapA3d/B3d/C chunks are the
BEFORE. No flat procedural plate, no grade-as-upgrade: new C 3D traversal
renderer (world.c, z-buffer, perspective-correct textured triangles,
directional+hemisphere lighting, fog, emissive windows, mipmaps) renders
real geometry at native 854x480 24fps (before was 12fps plates).

## Deliverables (your_files, in order)
1. god-molecule-upgradeC-chunk01-leonida-traversal.mp4 (12s)
2. god-molecule-upgradeC-chunk02-terrain-weather-fauna-flora.mp4 (12s)
3. god-molecule-upgradeC-chunk03-ship-angles.mp4 (12s)
4. god-molecule-upgradeC-chunk04-oh-god-my-back-full.mp4 (49.2s, FULL scene)
- god-molecule-upgradeC-chunks-in-order-dec20.mp4 (85.2s reel, chunks 1-4)
- god-molecule-upgradeC-side-by-side-dec20.mp4 (52.4s before/after)
- god-molecule-upgradeC-sheet-dec20.jpg (before/after sheet)

## What is in each chunk (measured by renderer stats)
1. Leonida: 5,092 buildings extruded from HELD layout footprints/heights
   (leonida.npz) with 4 generated facade textures (lit window grids),
   rooftop plant, neon signs, awnings, palms, streetlights; 1,087 HELD
   road segments as wet CC0 asphalt ribbons with lane paint; avg 133
   traffic cars (headlights, taillights, wet reflection streaks) and 158
   walking crowd pedestrians (leg/arm swing, umbrellas) on held roads;
   26 birds flocking; 1,275 rain streaks/frame; puddles; camera traverses
   215m down to 98m through the skyline. Title card name only.
2. Terrain: seeded heightfield (150x150, mountains to 367m, snow, rock,
   meadow, lake basin, stream), held CC0 rocky/mud textures, animated
   water lake, 651 trees + 570 pines + 901 grass/flower tufts + 295 rocks,
   16 fauna (quadrupeds, graze + leg swing), 30 birds, butterflies,
   rain cell clearing into sun (weather + lighting transition), clouds.
   Camera traverses lake shore to meadow to mountain rise.
3. Ship: held CC0 4060.b Spaceship glTF, real mesh vertex-cluster
   decimated 455,562 -> 76,452 tris, glTF material colours + held CC0
   metal plate texture, camera orbits front-quarter/side/top/rear/pullback
   (detailed angles, no preview plate), engine glow, blinking nav lights,
   planet limb + stars.
4. Full oh god my back: ENTIRE owner God Voice 2 mastered recording
   (49.2s incl. groans kept whole and reverb tail; before was a 16.4s
   excerpt cut mid-joke), Mars real 3D rig talking (Rhubarb cues,
   groan jaw/wince from voice energy, lift on "I am God"), exact
   transcript subtitles ("back", not the old "bag"), Leonida traversal
   behind him, rain easing into dawn, Nosferatu bed ducked under voice
   by sidechain, rain ambience. Mars floating head, no body, per canon.

## Honest held-material labels
- Leonida is HELD LAYOUT ONLY: footprints/heights/roads. NO GTA meshes,
  textures or RAGE code held or used, none claimed. Facades generated,
  ground held CC0 asphalt_03. GTA-class systems (traffic, crowd, weather,
  wet streets, traversal, LOD/fog) wired in our renderer.
- Ship is CC0 mesh, not GTA/NMS. Terrain/flora/fauna seeded + CC0 textures.
- Audio: approved Nosferatu t01 bed + synthesized rain/wind/space ambience.

## Remaining defects (named, not hidden)
- Crowd/traffic read small from aerial traversal height; street-level pass
  still owed for GTA-class readability.
- Facade windows shimmer slightly at distance despite mipmaps.
- Lake water texture pattern reads swirly in stills.
- Ship is dark on shadow side; planet only a limb in some angles.
- Mars lip sync is Rhubarb-cue based (existing route), not phoneme-exact.
- 854x480 native (Mars raster limit); HD re-render owed in engine route.

## Rebuild
build_scenes.py (meshes/textures) -> world.c (renderer) ->
render_chunks.py env chunks / render_back.py full back scene ->
make_proof.py (side-by-side, reel, sheet). All in this folder.
