# GTA VI / OpenVI + No Man's Sky pull and wiring, Dec 20 2026

Owner order Dec 20 19:20 CST: get all GTA 6 and OpenVI stuff in for the
full GTA 6 files and code pulled in; same for No Man's Sky fully decoded
from the modding community, everything from both games; keep upgrading
rigs and environment for next cuts and next episode. Episode 1 is posted
and unchanged by this lane.

Status words are exact: HELD = files on this machine. BUILT/RUN = proven
executed here. PULLED-NOT-RUN = source cloned, execution-risk check failed
on arrival, not run/imported/copied into the show until owner clears that
specific notice in plain words. ROUTE = verified source and method, input
not held. Never claim a substitute is GTA or NMS material.

## Answer first, exact state

- Full GTA VI game files and code: NOT held, NOT pulled. Fresh audit
  Dec 20: 0 readable `.rpf` / `.rpf9` / `.xvd` / `.xvc` archives in the
  whole workspace. No GTA meshes, textures, car/NPC models, animations,
  RAGE code, or readable own-copy install folder. Xbox install storage is
  encrypted and cannot supply readable RPF9 archives.
- OpenVI: HELD + BUILT + RUN (owner exact yes Dec 20 16:46 CST).
  TheoBIET/OpenVI v0.31.0, GPL-3.0, toolchain Rust/Node 26.13/pnpm 12
  installed, crates built, `list_archive` example ran and printed usage.
  Landed: God Molecule PR #74 main 2ad4ec5 `docs/OPENVI_BUILD_DEC20.md`;
  so-real PR #6 main e6a8a0e. Export is blocked only on input: supply a
  readable own-copy install folder with plain RPF9 archives, then export
  buildings/cars/textures/NPCs/weather local-only and wire both shows.
  OpenVI itself ships no game files and does not decrypt: it browses the
  RPF9 archives of your own install, catalogs vehicles/characters/
  animations/map/interiors/textures, exports glTF/PNG/CSV/JSON. The RPF9
  table of contents is encrypted, so resources group by type with
  recovered names. Source: https://github.com/TheoBIET/OpenVI
- No Man's Sky game files: NOT held, NOT pulled. No `.pak` game archives,
  no MBIN game data, no decoded NMS assets on this machine. The wired
  seeded planet generator (`god-molecule-nms/planetgen.py`) is our own
  code, proven in renders, and is not NMS material.
- NMS modding tools: PULLED-NOT-RUN Dec 20 (see below). They decode the
  owner's own copy only; without that copy on a reachable machine there
  is nothing lawful to decode here.

## Pulled this lane, Dec 20

| Tool | Source | Held | State |
|---|---|---|---|
| HGPAKTool (monkeyman192) | https://github.com/monkeyman192/HGPAKTool | source clone 2.5M, `~/workspace/god-molecule-gta-nms-dec20/tools/HGPAKTool` | PULLED-NOT-RUN, execution-risk hold |
| MBINCompiler / libMBIN (monkeyman192) | https://github.com/monkeyman192/MBINCompiler | source clone 23M, `~/workspace/god-molecule-gta-nms-dec20/tools/MBINCompiler` | PULLED-NOT-RUN, execution-risk hold |

What they do, from their own docs and community guides:
- HGPAKTool reads No Man's Sky `.pak` files on all platforms, post
  Worlds Part II 5.50 HGPAK format only. Precompiled Windows/Linux
  binaries and a PyPI wheel (`hgpaktool`) exist. Unpack
  `GAMEDATA/PCBANKS` (Windows) to extracted files; `--filter` pulls
  single known paths. Repacking support is limited and not needed for
  modern PC mods, which deploy as loose trees under `GAMEDATA/MODS/<mod>/`.
- MBINCompiler decompiles `.MBIN` binary data to editable `.MXML` and
  back (post-5.50; EXML is now the trimmed partial-patch form the game
  merges at runtime). Linux prebuilt binaries exist; .NET 8+ required.
  Each MBINCompiler version is tied to a game version; updates break
  formats. Latest seen in search Dec 20: v7.15.x pre-releases with
  `MBINCompiler-linux` assets.
- Community flow (STEP guide, Steam modding thread): HGPAKTool unpack
  PCBANKS, MBINCompiler decompile MBIN to MXML, edit, trim to EXML patch
  or compile full MBIN replacement, deploy under `GAMEDATA/MODS/<mod>/`
  at the vanilla path. AMUMSS automates this with Lua mod scripts
  (MIT, MetaIdea). NMS Mod Tool (Nexus 4312) is the current GUI successor
  to NMS Modding Station, wrapping libMBIN; Windows/.NET 10.

Unlock for God Molecule once the owner's NMS copy is reachable and the
tools are cleared to run: procedural-generation parameter tables
(biome/terrain/flora/fauna values) read from his own files to tune
`planetgen.py` to NMS-class distributions, plus machinima capture inside
his modded game. Until then the seeded generator stays the wired system:
deterministic seed to terrain/biomes/weather/flora/fauna, hierarchical
seeding (system to planet to biome sub-seeds), noise thresholds picking
biomes, creatures/plants assembled from interchangeable parts. That
matches the publicly described NMS model (single seed, deterministic
PRNG, parametric formulae, L-system life, voxel terrain with polygon
flora/fauna) without using any Hello Games files.

## GTA VI modding-community tool map (route registry)

Curated index verified Dec 20:
https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering
Everything starts with an RPF9 archive; explorers open it, each payload
type has its own decoder. Tools that decrypt the table of contents read
key material at runtime from your own executable; none ship a key.
Ranked for God Molecule + So Real once a readable own-copy install lands:

1. OpenVI (HELD/BUILT/RUN above). First export route: vehicles,
   characters/clothes, animations, map, interiors, textures to
   glTF/PNG/CSV/JSON, local-only, never committed to repos.
2. SixNG (Rust, GPL-3.0): streams the map in 3D, exports models,
   textures, rigged characters and animal animations to GLB, hair to
   Alembic, outfit wardrobe builder, cloth/soft-body previews. The
   character/animation export complement to OpenVI.
3. gta6-explorer (Python, MIT): read-only CLI, RPF9 index, TTPF textures
   to DDS/PNG with BCPack decoding, Bink/AWC carving, PSIN schemas,
   shader recovery, hash manifests; models via a SixNG binary you supply.
   Source: https://github.com/HolyRoses/gta6-explorer
4. forge9 (Rust, MIT): RPF9 CLI decrypt/list/search/extract/replace/
   repack with verify, PSIN/shader/AWC parsing, textured drawables to
   glTF, format doc `docs/rpf9_format.md`, schema database of structs.
   Cipher tables come from your own executable, none shipped.
5. openrage / Two-Play openRAGE, OpenSix, Chomp, vicerpf, leonida-forge,
   PercyStar: alternate explorers with world streaming, collision/
   navmesh previews, script decompilers, wardrobe editors. Pull only if
   OpenVI + SixNG leave a named gap; each new clone needs its own
   execution-risk clearance before running.
6. 6to5m (Rust, GPL-3.0): GTA VI to GTA V/FiveM converter (map, collision,
   LOD, MLO interiors, navmesh, vehicles, peds). Relevant to So Real
   FiveM material, not to God Molecule renders directly.

Held Leonida material stays exactly what it is: save/layout/catalogue
data, terrain/ground grids, road graph, 40,750 building footprints with
roof heights, places/vehicle catalogues. Wired already in Leonida
living-world scenes. It is not GTA meshes/textures and is never claimed
as such. CC0 Poly Haven PBR sets held and wired are the texture floor
until own-copy export exists.

## Wiring plan, in order, no substitutes claimed

1. Owner supplies readable own-copy GTA VI install folder (plain RPF9
   archives) and, separately, clears HGPAKTool/MBINCompiler execution
   plus supplies reachable own-copy NMS `GAMEDATA/PCBANKS`.
2. OpenVI index + export: buildings, cars, textures, NPCs, weather/
   timecycle data, animations. Manifest hashes, local-only storage,
   wire God Molecule Leonida + So Real, side-by-side proof vs current
   held-layout scenes, no flatten regression.
3. SixNG character/animation export for crowd/NPC casting, replacing
   placeholder clones; gta6-explorer texture/audio batch export with
   manifests where OpenVI is slow.
4. NMS: HGPAKTool unpack, MBINCompiler decompile generation globals,
   extract parameter distributions into a seed-registry tuning pack for
   `planetgen.py`; machinima capture route documented for planet shots.
5. Until inputs land, keep building on held material: Kevin approved
   rig, Mars dials/dreads, Leonida living world, seeded planets,
   Western Heart, environment quality. Listed is not pulled, pulled is
   not run, run is not wired; status words above stay exact.

## Sweep note

Tool clones are active input for the next step and are kept. This doc is
the landing; staged copies sweep only after verified on origin/main.
Disk at lane start: 99G used, 52G available, 66%.
