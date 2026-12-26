# God Molecule — procedural worlds registry (Dec 19, 2026)

Universe model (owner): No Man's Sky-class seeded procedural planets
(terrain/biomes/fauna/flora/water/atmosphere/colours, ship + planet travel)
on GTA-class fully textured world quality + Gaussian-splat nested worlds,
planet-to-molecular zoom. Xavier/Archangel colour = non-canon trippy pass.
Eastern Mind parallels are concepts/systems by show use, NOT Tonyu canon.

## What is wired and proven in this wave's renders

| System | Status | Where |
|---|---|---|
| Seeded planet generator: fBm+ridged+domain-warp heightfields, moisture/temperature biomes, sea level, ice caps, cloud layer, atmosphere fresnel rim, water specular glint, rings, moons, generated names | IMPLEMENTED + RENDERED | `planetgen.py` (`planet_spec`, `planet_texture`, `Disc`) |
| Surface exploration: perspective ground flyover over seeded dirt/grass/rock/wet ground texture, water shimmer, mountain ridges, flora billboards (tree/mushroom/crystal/coral), fauna birds, fog | IMPLEMENTED + RENDERED | `planetgen.Surface`, `flora_sprite` |
| Ship travel billboard + discovery HUD cards (machinima / in-game feel) | IMPLEMENTED + RENDERED | `planetgen.ship_sprite`, `scenes.discovery_card`, `render_fly.py` |
| Micro worlds: atoms/molecules, neuron/synapse network with electric pulses, cells, brain network | IMPLEMENTED + RENDERED | `scenes.Micro` |
| Gaussian-splat-style particle layers (soft depth blobs, nebula/molecular) | IMPLEMENTED + RENDERED (splat-style plates; not trained 3DGS) | `planetgen.splat_layer` |
| Held Leonida layout city: 40,750 building footprints + heights + ground-z + terrain grid extruded, lit windows, street grid, sunset grade | IMPLEMENTED + RENDERED from held data | `scenes.LeonidaCity`, data `~/workspace/so-real-leonida/work/leonida.npz` + `lines.json` (coast/roads) |
| Mars real 3D rig performance, Rhubarb lip-sync, blinks/saccades/dreads spring/facial dials | IMPLEMENTED + RENDERED (wave5 route) | `render_layers.py`, wave5 `raster3` + `mars_rig.npz` |
| Xavier/Archangel non-canon trippy colour (hue rotation + saturation, background only) | IMPLEMENTED + RENDERED, labelled non-canon | `scenes.hue_shift`, layers brain beat + fly crystal shot |
| Nosferatu score bed, sidechain-ducked under voice | IMPLEMENTED + RENDERED | `render_layers.py mux`, `render_fly.py mux` |

## Held material — exact state (never claim unheld pulled)

- GTA VI / Leonida HELD: Xbox save-derived layout/catalogue data only —
  `leonida.npz` (terrain grid 434x304, 40,750 building footprints with
  width/depth/height/ground-z), `lines.json` (867 coast polylines, roads),
  Save Garage saves. **0 GTA meshes, 0 GTA textures, 0 RAGE code held.**
  The city in these renders is extruded from that held layout with
  generated facade/ground shading — GTA-class textured treatment, not GTA
  assets. Procedural texture tiles from the Leonida work
  (`so-real-leonida-v4/work/tex/`: asphalt/concrete/facade/roof/storefront/
  water) are generated tiles, not extracted GTA textures.
- No Man's Sky: **no game files held, none pulled.** No decrypted/decoded
  NMS assets are used in these renders; every planet is generated from seed
  by `planetgen.py`. Lawful modding routes below are documented for the
  owner's own copy; using them requires his installed game.
- Eastern Mind: **no game files held or used.** Parallels below are
  concept-level, from public descriptions.
- Music: Nosferatu synth track already in workspace
  (`god-molecule-promo-v4/nosferatu-t01.mp3`, Cape Jones approved tracks).

## Lawful modding-community routes (documented, ready to wire)

### No Man's Sky (owner's own copy required)
- MBINCompiler (monkeyman192) — decompiles NMS `.MBIN` data files to
  editable MXML and back; pre-built Linux binaries; requires .NET 8.
  https://github.com/monkeyman192/MBINCompiler
- AMUMSS — Lua mod-script system that automates extracting `.pak` files
  from the owner's NMS folder, decompiling MBINs, applying scripted value
  changes, repacking. MIT licence (MetaIdea fork).
  https://github.com/HolterPhylo/AMUMSS
- HGPAKTool — unpacks NMS `.pak` (HGPAK) archives (post-Worlds Part II
  5.50 flow: `GAMEDATA/MODS/<mod>/`, EXML patches merged at runtime,
  full MBIN replacements compiled with MBINCompiler).
- NMS Modding Wiki + Discord — community documentation; Hello Games
  publishes no SDK/mod API, formats break on game updates.
- What these unlock for God Molecule if/when the owner's copy is on a
  machine agents can reach: procedural-generation parameter tables
  (biome/terrain/flora/fauna generation values) read from his own files
  to tune `planetgen.py` to NMS-class distributions, and machinima
  capture inside his modded game. Until then the seeded generator above
  is the wired system and is proven in render.

### GTA-class machinima / retexture route
- Held-layout extrusion (wired now, above) is the current city route.
- Public mod-community tools for GTA V (owner's own copy): OpenIV /
  CodeWalker (map/texture viewing), Menyoo / Scene Director (machinima
  camera + scene staging), ReShade. Documented as route only; no GTA V
  copy is on this machine and no GTA assets are used here.
- GTA VI: save/layout extraction already held (above); deeper extraction
  from held saves = catalogue/world data (already wired: footprints,
  terrain, coast/roads). Textures/meshes are not in saves and are not
  claimed.

### Eastern Mind parallels (concepts/systems, not canon, no assets)
Public sources: Hardcore Gaming 101 and Obscuritory retrospectives,
Osamu Sato wiki (Tong-Nou page), Wikipedia.
- Floating giant head as a world (Tong-Nou island = Sato's head hovering
  in space; worlds entered through ears/cheeks) ↔ Mars floating head as
  the world-container; Kevin living inside Mars's head.
- Symbol on the head (Tong-Nou forehead/back symbol as entrance) ↔
  triangle symbol on Mars's forehead.
- Person/soul living inside a head; nested lands within (Life / Time /
  Desire / Dreaming + Central Mountain) ↔ Kevin inside Mars, nested
  molecular/planet layers, "layers" speech itself.
- Reincarnation into other lives/forms to progress ↔ layer-hopping
  between scales (atom → neuron → cell → brain → world → planet).
Used as structural parallels for God Molecule's own western-heart
version only. No Tonyu names, art, music or text are used.

## Free/open systems registry (next wiring, honest status)

| System | Licence | Use | Status |
|---|---|---|---|
| Godot 4 | MIT | Real-time 3D version of planetgen (terrain chunks, streaming/LOD, ship flight) | Registry; not yet wired |
| Blender Geometry Nodes | GPL | Planet/flora scatter authoring, splat cleanup | Held in other lanes; not used here |
| gsplat | Apache-2.0 | True trained 3D Gaussian Splatting | Registry; splat-style plates used here |
| Nerfstudio | Apache-2.0 | NeRF/3DGS capture pipeline | Registry |
| three.js / WebGPU | MIT | Browser planet explorer | Registry |
| OpenSimplex / FastNoise2 | MIT | Faster seeded noise for real-time terrain | Registry; numpy fBm used here |
| Rhubarb Lip Sync | MIT | Mouth cues (already used, wave5) | Wired |
| ffmpeg | LGPL/GPL | Encode/mix/duck | Wired |
| MBINCompiler / AMUMSS | see above | NMS own-copy modding route | Documented; needs owner's game |
| Kokoro TTS | Apache-2.0 | Kevin voice (approved, stored in repo) | Wired in promo lane |

## Seeds used in this wave (reproducible)

- Layers: atoms 11 · neurons 77 · cells 31 · brain 99 · lush orbital
  planet 4217 · Leonida city (held layout) · frost surface 7331 ·
  crystal ringed title 5150.
- Fly: lush 4217 · savanna 9021 · Leonida city · crystal ringed 5150
  (Xavier colour, non-canon) · violet-ocean 7331 · molecular 4242.
