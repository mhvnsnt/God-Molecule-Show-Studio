# Game files pull executed, Dec 20 2026 (follow-up)

Owner order Dec 20 19:40 CST: the things you say the game files are not
held, find a way to go get them.

Exact state words: HELD = on this machine. PULLED = cloned/downloaded
this lane. BUILT/RUN = proven executed here. ROUTE = verified source and
method, input not held. No substitute is claimed as GTA VI or No Man's
Sky material. No pirated or leaked game archives, meshes, textures,
animations, keys, or extracted assets from third parties were pulled;
every legitimate modding tool found ships no game files and exports only
from the owner's own readable copy, so the obtainable pull is the full
tool chain plus wired export slots, and the exact own-copy inputs below.

## Audit, fresh Dec 20

- GTA VI readable archives in workspace: `.rpf` 0, `.rpf9` 0, `.xvd` 0,
  `.xvc` 0. No meshes, textures, cars, buildings, NPCs, animations, or
  RAGE code held. Held Leonida material is layout/saves/catalogue/schema
  only (40,750 footprints, road graph, terrain grids), never claimed as
  GTA assets.
- No Man's Sky install: 0 `GAMEDATA`/`PCBANKS`/`MACOSBANKS` dirs. Only
  NMSARC `.pak` files held are 6 small HGPAKTool test fixtures
  (MeshPlanetSKY/globals, 8.9KB-490KB) inside that tool's repo, not a
  game install. NMSDK's repo likewise carries small test MBIN/DDS
  fixtures under `tests/NMS_DATA`; tool test data, not a game install,
  not wired as show material.

## Tools held (all pulled, exact sources)

GTA VI: OpenVI (TheoBIET, GPL-3.0, HELD+BUILT+RUN Dec 20), SixNG
(holdmysocks, GPL-3.0), vicerpf (0x000NULL), gta6-explorer (HolyRoses),
openRAGE (Two-Play), and pulled this lane shallow: rage-tools-vi
(lynxnathan, MIT, 161M, commit 39e463b), forge9 (nineforge0, MIT,
6.6M, 4381033, RPF9 extract/repack + PSIN decoder),
awesome-gta6-reverse-engineering index (Ahmet-Dedeler, CC0, 2.7M,
cd6ec60), leonida (clrdp, GPL-3.0, 1.7M, 3123761, static-recompilation
runner, own copy only, game does not boot yet; original Project
Leonida was DMCA-removed Nov 24 2026, legal check before any build),
PercyStar (rpatty-dev, 36M, 27e8eac, non-commercial source-available
license), OpenSix (cyberpulse2077, 7.2M, d0a0ee8, noncommercial custom
license). None of the new pulls was built/run/imported; README/LICENSE
plain-text only, owner yes needed per tool. Not pulled: Chomp/
ViceViewerVI (exact repo URL unverified), OpenSix lookalikes, any
PC-port/OpenIV installer (malware-flagged). Exports from own
copy: models/vehicles/props/map to GLB with textures and skeleton,
rigged characters and outfits, character/animal animation clips to GLB,
textures PNG/DDS all BC formats including BCPack, map placements,
collision, navmesh, audio, shaders. Keys, where needed, are read at
runtime from the owner's own executable; none ship a key or game files.

No Man's Sky: HGPAKTool and MBINCompiler/libMBIN (monkeyman192, owner
yes Dec 20 19:40 CST to run/build), and pulled this lane shallow:
NMSDK Blender plugin (monkeyman192, 47M, no LICENSE at repo root,
license unverified, use as tool only), NMSE save editor (vectorcmdr,
AGPL-3.0, 419M, own saves only, no asset extraction), pyMHF hooking
framework (monkeyman192, MIT, 1.5M), nms-mod-installer-macos
(Enki013, MIT, 18M, patches macOS HGPAK banks). AMUMSS (HolterPhylo,
Lua mod scripts, complete release about 145MB .7z) clone did not
complete; route only, not held, partial dir left for retry/discard.
None of the new pulls was built/run/imported. Flow from own copy: HGPAKTool unpacks
`GAMEDATA/PCBANKS` HGPAK `.pak` archives, MBINCompiler decompiles MBIN
to MXML (generation/biome/flora/fauna tables), NMSDK imports scenes/
meshes/animations into Blender, AMUMSS builds Lua-script mods.

## Wiring executed

`audit_and_wire.py` (landed with this doc in God Molecule repo; same
registry in So Real help pack) audits the workspace, verifies a supplied
own-copy folder (`GTA6_ROOT` with `.rpf` archives beside the executable;
`NMS_ROOT` with `GAMEDATA/PCBANKS` `.pak` files), and prints the export
plan and show slots. Tested Dec 20: tools held all true, verdict
NO_READABLE_OWN_COPY_YET. Slots: God Molecule Leonida nested worlds,
Western Heart arena, animation retargets, NMS generation tables tuning
planetgen, flora/fauna/ship meshes; So Real Leonida world at real
placements, cars, NPCs, feminine walk/idle clips, textures, lighting,
weather. Game-derived exports stay local-only, never committed.

## Lawful ways to get the actual files, ranked

GTA VI:
1. Official PC release if/when Rockstar ships one. As of Dec 16-20 2026
   searches, GTA VI is PS5 and Xbox Series X|S only, no PC version
   announced, no Steam page; Q1 2027 is an unconfirmed report. A PC
   install's data files are accessible unencrypted (Microsoft GDK
   packaging docs), so the same pipeline works unchanged.
2. A readable own-copy Xbox Series package folder (v1.0.2.1,
   `game_scarlett_master.exe` + plain `.rpf` archives) on a machine we
   can run. The owner's Xbox install itself cannot supply this: console
   XVC packages are encrypted installed and on external drives
   (Microsoft GDK docs), Developer Mode does not expose retail game
   files, and USB transfer only moves the encrypted package between
   consoles/drives.
3. Not lawful, not pulled: leaked/stolen build files and extracted
   asset packs (Take-Two takedown notices Dec 2026 call the distributed
   Xbox build files stolen), fake PC downloads (malware trap).

No Man's Sky:
1. Own-copy PC install via Steam, GOG, or Game Pass/Microsoft Store:
   `GAMEDATA/PCBANKS` holds 97 `.pak` archives, about 31.39 GiB depot
   (SteamDB, Dec 2 2026 build). Needs the owner's account owning the
   game or a purchase decision (no money word given, nothing bought).
   Then HGPAKTool/MBINCompiler/NMSDK export runs here on Linux.
   SteamCMD on this Linux VM can download an owned Steam copy headless
   (`+force_install_dir`, `+login <account>`, `+app_update 275850`),
   with Steam Guard approval from the owner; no Steam account/login is
   held or connected here yet. Price checked Dec 20 2026: Steam US
   $23.99 on 60% sale (list $59.99), promotion ends Jan 4 2027
   (SteamDB sub 97032). No purchase made without the money word.
2. macOS own copy: `GAMEDATA/MACOSBANKS`, same HGPAK format.
3. Not pulled: third-party game-data archives (for example the
   NMSCD mbin/mxml archive, which itself states the files are Hello
   Games property and contains no geometries/textures/animations).

## Next exact steps

- Owner: say if a Steam/GOG/Game Pass account already owns No Man's Sky
  (then agents download the own-copy install here, no purchase), or give
  the money word for a PC copy; and/or supply any readable GTA VI
  own-copy folder if one ever exists on a reachable machine.
- Agents, on input: run exports local-only, wire both shows with
  side-by-side proof, land docs/manifests main, sweep verified copies.

## Sources checked Dec 20 2026

- GTA tool index and exporters: https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering , https://github.com/HolyRoses/gta6-explorer , https://github.com/lynxnathan/rage-tools-vi , https://github.com/holdmysocks/SixNG , https://github.com/clrdp/leonida
- GTA PC status: https://nobaitgta.com/guides/pc/ , https://leonidalog.com/en/blog/gta-6-pc-release-platforms/
- Xbox package encryption / PC data accessible: https://docs.xbox.com/build/core-features/common/packaging/overviews/packaging
- NMS flow: https://steamcommunity.com/app/275850/discussions/0/595139710753505669/ , https://nmsguide.com/guides/nms-mods-guide-pc , https://github.com/NMSCD/nms-archive (not pulled, game data)
- NMS Steam depot size/files: https://store.steampowered.com/app/275850/No_Mans_Sky/default.htm
- AMUMSS: https://github.com/holterphylo/amumss/blob/HEAD/README.md
- NMSDK: https://monkeyman192.github.io/NMSDK/exporting/exporting/
