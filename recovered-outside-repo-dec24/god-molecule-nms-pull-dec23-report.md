# God Molecule — No Man's Sky systems pull (Dec 23, 2026)

Plain answer first: **no No Man's Sky game files were pulled, because none
are held** — 0 GAMEDATA, 0 PCBANKS, 0 .MBIN, and that stays the exact
label until your own copy is reachable on a Windows machine. What DID
land this wave: the full NMS-class system set rebuilt from lawful open
code and wired into God Molecule — a seeded universe of exactly
**18,500,000,001 planets** (your count), each one a pure function of its
address, with procedural terrain/biomes, seeded fauna/flora, atmosphere,
voxel terrain, ship warp travel, and the planet-to-space zoom ladder.
Proof reel + contact sheet show all six systems running.

## Held vs route — exact

| Item | State |
|---|---|
| NMS game files (GAMEDATA/PCBANKS/MBIN) | **NOT HELD — 0 files.** Never claimed pulled. |
| Your ownership | NMS physical + Game Pass Ultimate to Jan 12, 2027, Xbox Series X, no PC (owner-stated) |
| HGPAKTool (monkeyman192, MIT — license read in held tree) | HELD + RUN Dec 20 (test fixture only, 6 files) |
| MBINCompiler v7.15.2-pre1 (LGPL-3.0 — license read) | HELD, BUILT + RUN Dec 20 |
| Extraction pipeline `nms_extract_pipeline.py` | HELD, wired, waiting on input |
| Cloud Windows carrier attempts | FAILED — the account in the stored secret lacked Ultimate entitlement, PCBANKS=None. Secret files not read/exposed/committed this wave. |
| Seeded universe system (this wave) | BUILT + RENDERED + gate-passed (determinism, last address valid) |
| Godot pack (`godot/nms_universe.gd`, `atmosphere.gdshader`) | WRITTEN for the Godot world registry; **not executed in-engine this wave** (no Godot binary on this VM) — labelled honestly, parity algorithm identical to the proven Python |

## Open systems researched (licenses read from search/repo records Dec 23)

| System | License | Role in God Molecule |
|---|---|---|
| Zylann godot_voxel | MIT | Voxel terrain: chunked smooth/blocky, Transvoxel LOD, foliage instancing, custom generators — the NMS-style diggable planet route |
| cuberact godot-cuberact-planet-chunked-lod | MIT | Cube-sphere chunked-LOD planet, shader noise terrain + atmosphere, pure GDScript/Godot 4.6 |
| Hoimar Planet-Generator | MIT (per README) | Layered-noise planet addon + terrain LOD (Godot 3 era, reference) |
| athillion ProceduralPlanetGodot | MIT | Sebastian Lague-style procedural planet in Godot 4 |
| remijean godot-3d-planet-generator | MIT | Planet/cloud/atmosphere shader trio |
| Godot FastNoiseLite | MIT (built into Godot) | Seeded noise for terrain/voxel density — used in the Godot pack |
| monkeyman192 NMSDK | Blender addon (repo; license file to confirm before vendoring) | Own-copy model import/export for NMS, needs Blender ≥4.2 + MBINCompiler |
| AMUMSS (MetaIdea) | MIT | Lua mod-script builder over own-copy paks |
| HGPAKTool / MBINCompiler | MIT / LGPL-3.0 | Own-copy pak unpack + MBIN↔MXML (both held, above) |

No pirated/leaked game files, nothing paid, no game-derived file in any
public repo — ever. Extraction output stays local-only.

## What was built

- `universe.py` — address space exactly 18,500,000,001; SplitMix64 stream
  per address gives name, family, atmosphere, gravity, sea level,
  temperature, rings/moons, 3 flora kinds, 3–6 fauna (body/trait/size/
  legs/temperament), voxel chunk/cave/ore parameters, terrain octaves/
  ridged/warp. Ship `travel()` between addresses (hops, warp seconds,
  route hash). Zoom ladder ground→galaxy. Gate: deterministic, address
  18,500,000,000 (the last planet) valid.
- `godot/nms_universe.gd` + `godot/atmosphere.gdshader` — same universe
  for the Godot world, FastNoiseLite voxel density, fresnel+sun-scatter
  atmosphere shell, altitude→system bands.
- `universe_registry.json` — sample planets (addresses 0, 1, 4,217,
  9,876,543,210, 18,500,000,000) + travel + ladder.
- Proof reel (24s): 1 seeded surface + ship · 2 planet-to-space zoom ·
  3 isometric voxel terrain from the seeded heightfield · 4 seeded
  fauna/flora planet · 5 ship warp travel Zeae-57 → Vany-43 · 6 the
  18,500,000,001 count. Rendered on the existing approved planetgen
  material (existing-material-first), labels burned in.

## Own-copy route — plain next steps (the only way real NMS data enters)

1. A Windows machine (or cloud Windows carrier) signed in with the
   account that actually holds Game Pass Ultimate — the stored secret
   account did not, which is why PCBANKS came back None. Updating that
   secret is a secure-vault step for you/parent, never pasted in chat.
2. Install NMS from Game Pass PC there; copy only the needed
   `GAMEDATA/PCBANKS` subset (generation-data paks) to this workspace.
3. Run the held pipeline: HGPAKTool unpack (biome/terrain/planetgen/
   voxelgen filters) → MBINCompiler decompile to MXML → parse parameter
   ranges → tune `universe.py`/`planetgen.py` distributions to your own
   copy's numbers. All extracted material local-only, never committed.
4. Side-by-side proof vs the current seeded worlds, then land docs only.

Until step 1 happens, the seeded universe above is the wired system and
it is proven in the reel — not a placeholder claim about NMS files.

## Ranked next
1. Entitled-account secret update + cloud Windows install (unblocks real
   own-copy generation tables; everything downstream is already wired).
2. Run the Godot pack in-engine on the world project (voxel chunk +
   atmosphere shell + warp between two addresses) with video proof.
3. Fauna body builder from the trait grammar (grazer/strider/flyer
   silhouettes per seed) so seeded fauna are seen, not just listed.
