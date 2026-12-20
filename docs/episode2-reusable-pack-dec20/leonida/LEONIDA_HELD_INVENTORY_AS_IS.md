# GTA VI / Save Garage / Leonida — held inventory (2026-12-17)

Owner direction: bring GTA 6 / Save Garage / Leonida code, world,
animations and physics into the So Real show repo as engine/renderer
base, models in that environment, not on Xbox. Like GTA TV shows /
machinima using the game as engine and renderer.

## Plain limits first
- Save Garage is a save editor, not the game. Held here: its full
  source (GPL-3.0, NotHGM/save-garage), GTA6 Save Forge, save
  inventories/backups (sealed, untouched), and map data derived
  from the game files by Save Garage's own generators.
- NOT held: GTA VI's RAGE engine, Leonida building/terrain meshes
  or textures, character models, animation clips, Euphoria/physics
  binaries. Those live only in the console game files; nothing in
  Save Garage contains them, and they cannot be pulled from a save.
- So the show base is: real Leonida world DATA (below) driving our
  own renderer (Blender Eevee now, Godot runtime next), our models
  (Pond etc.) placed in that world, our cloth/animation/physics
  stack on top. That is the machinima method with the real map
  layout, not the console engine.

## Held and decoded this lane (ui/map, Save Garage source)
- Terrain: 304x434 height grid, 39.06 m step, 57,910 land
  vertices, real ground heights, water mask (world.bin.gz).
- Buildings: 40,750 boxes from the game's real building footprints
  (8 m grid), true roof heights (max 452 m), ground heights.
- Roads: real road graph with heights — motorways 2,043 lines,
  main 5,950, streets 1,295, service 7,020, rail 34, tracks 3,064.
- Coastline 867 lines / 11,348 points; county borders.
- Places: 5,797 points in 76 categories (gun stores, clothes,
  hair, tattoos, garages, gas stations, bars, gyms, collectibles,
  stunts, activities...) with real x/y/z (places.json, GTAVIMap data).
- Areas/regions: Vice City, Vice Beach, Port Gellhorn, Leonida
  Keys, North/West/Central Leonida + counties with real centres.
- Ground/navmesh grid 8 m (ground.bin.gz): street level, upper/
  lower walkable surfaces — usable for character ground collision
  and spawn heights anywhere in Leonida.
- Land picture 8 m/px (land.webp), minimap, gamemap shapes.
- Engine catalogues (178 modules): vehicles, garages, wardrobe
  items, hairstyles, tattoos, body sliders (bodysliders.json:
  butt/chest/hip/muscle...), weapons, gangs, encounters,
  activities, collectibles, checklist, character looks/NPCs.
- User save inventory: 23 vehicles, 13 garages, weapons, money,
  completion 74.48% (SAVE_INVENTORY_2026-12-16.md) — show props/
  locations can match his actual save.

## Wired in this lane
- work/decode.py: decodes world.bin.gz (terrain/coast/roads/
  borders/buildings) — verified byte-exact consumption.
- work/scene.py: builds Leonida in Blender from that data —
  aerial whole-map (terrain + all 40,750 buildings + road graph)
  and street-level Vice City crop (real footprints/heights/roads)
  with Pond (bob default) in the world. Native 24 fps frames,
  no interpolation.
- Next wiring (ranked): Godot runtime Leonida (streaming crops,
  ground-grid collision), land.webp ground texture, place markers
  as set locations, vehicle/wardrobe catalogues as show props,
  day/night + weather, traffic/pedestrian loops on road graph.
