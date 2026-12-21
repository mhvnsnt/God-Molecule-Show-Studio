# GTA V + Leonida/GTA VI OpenVI + No Man's Sky wiring, Dec 20 2026

Owner order Dec 20 20:39 CST: pull GTA V stuff, keep Leonida (GTA VI layout
stays Leonida, not Los Santos), pull GTA VI/OpenVI whenever reachable, pull
No Man's Sky and everything accessible. Lawful own-copy routes only. No
pirated/leaked files, no substitutes claimed as game material. Game-derived
exports stay local-only, never committed to repos.

## GTA V tools pulled this lane (shallow clones, not built/run yet)

At `~/workspace/gta5-pull-dec20/tools/` (~54M total):

- dexyfex/CodeWalker @485d56b (23M) — GTA V world viewer/editor + RPF
  Explorer, reads own PC install RPF archives, exports files/XML, ymap/ytyp
  editing. No LICENSE file at root in clone; treat as tool-use only until
  license verified. Windows/.NET app.
- molchalih/rpfd @f6e5673 (5.6M) — Apache-2.0/MIT Rust RPF7 toolchain,
  read/edit/rebuild GTA V archives, keys extracted from own GTA5.exe /
  Launcher.exe / memory image at runtime, no keys bundled. Linux-buildable.
- Hancapo/HikariHopper @7ec55d8 (25M) — MIT .NET/Avalonia toolkit, browse/
  extract GTA V (Legacy+Enhanced) RPFs, fly Los Santos, model/vehicle/
  collision/navmesh viewer, texture DDS extract.

Already held from earlier lanes: OpenSix + openRAGE (GTA V + VI RPF),
OpenVI built/run (GTA VI RPF9), forge9 + rage-tools-vi built, SixNG,
vicerpf, gta6-explorer, xvdtool/XvdTool.Streaming/CikExtractor/xodus
(Xbox package tools).

Building/running the three new clones needs owner plain yes after the
execution-risk notice (processing pulled code can run code).

## GTA V access, exact

- Audit this lane: 0 GTA V archives/executables in workspace (no .rpf,
  no GTA5.exe in pull dirs). No GTA V meshes/textures/cars/NPCs held.
- Game Pass: GTA V left Xbox Game Pass Apr 15 2026 (cloud/console/PC);
  Dec 2026 store listings show purchase only, no Game Pass label. Ultimate
  does not supply a GTA V PC install today.
- Lawful routes to a readable PC install: own copy on Steam / Epic /
  Rockstar Store (Enhanced includes Legacy), GTA+ membership library
  (PC Enhanced, paid, money word required), or an already-owned Xbox copy
  (console package encrypted, same wall as GTA VI; PC copy is the readable
  one). SteamCMD can download an owned Steam copy headless on this VM with
  owner login.
- Once a readable GTA V folder is reachable: CodeWalker/rpfd/OpenSix/
  openRAGE export models, vehicles, peds, animations, textures, map
  placements, collisions, navmesh, audio, weather/timecycle data.
  Slots: God Molecule nested-world city dressing, traffic/ped systems,
  vehicle/NPC reference; So Real Leonida street life, cars, NPCs,
  feminine animation reference. Labelled GTA V material, never claimed
  Leonida/GTA VI. Leonida layout (40,750 footprints, road graph, terrain)
  stays the map; GTA V supplies systems/assets quality bar only.

## Leonida / GTA VI / OpenVI, exact (unchanged, still wired)

- OpenVI v0.31.0 built and run (PR #74 / so-real PR #6). 0 readable
  .rpf9/.xvd/.xvc archives held; Xbox GTA VI copy is encrypted console
  package, not Play Anywhere, no PC version yet. Xbox readable tools
  pulled and wired PR #83 / so-real PR #8.
- Pipeline ready: readable own-copy folder -> OpenVI/openRAGE/forge9
  export buildings/cars/textures/NPCs/animations/weather local-only ->
  wire God Molecule Leonida + So Real, side-by-side proof.

## No Man's Sky, exact

- Game Pass Ultimate confirmed active, NMS included PC/cloud/Xbox, no
  purchase. HGPAKTool + MBINCompiler built/run PR #80, extraction
  pipeline ready. This Linux VM cannot download PC Game Pass titles
  (Windows-only Xbox app stack); cloud Windows install route is the
  reachable path, generation .pak subset transfers back local-only.
- Audit: only .pak files held are 6 HGPAKTool test fixtures, not game
  material, never wired as show assets.

## Audit script

`docs/gta5_leonida_nms_audit.py` reports tools held and routes by input:
GTA5_ROOT readable folder, GTA6_ROOT readable folder, NMS_ROOT
GAMEDATA/PCBANKS. Prints export plan + show slots, claims nothing held
that is not on disk.
