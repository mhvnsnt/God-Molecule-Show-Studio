# No Man's Sky tools build and run, Dec 20 2026

Owner yes Dec 20 19:40 CST: run/build the pulled HGPAKTool + MBINCompiler
trees despite the execution-risk check.

## Exact state

- HGPAKTool (monkeyman192, MIT): RUN. Python venv with zstandard + lz4,
  CLI proven: `--help` full usage, and unpack proof on the tool's own
  bundled test fixture `NMSARC.MeshPlanetSKY.linux.pak` extracted 6 files
  (sky geometry .mbin.pc) in 0.022s. Test fixture only, no game material
  claimed.
- MBINCompiler (monkeyman192, libMBIN): BUILT AND RUN. dotnet SDK
  8.0.428 installed user-local (TMPDIR on workspace, /tmp tmpfs too small),
  `dotnet publish -c Release -f net8.0 -r linux-x64 -p:TargetFrameworks=net8.0`
  succeeded, binary at tools/MBINCompiler/Build/Release/net8.0/linux-x64/publish/,
  `MBINCompiler version` prints v7.15.2-pre1.
- Own-copy NMS data audit: 0 GAMEDATA, 0 PCBANKS, 0 .MBIN, 0 NMSARC game
  archives in workspace. No generation tables extracted yet because no
  lawful input is held. No substitutes claimed as NMS material.
- Wired pipeline: `nms_extract_pipeline.py` unpacks generation-data paks
  (biome/terrain/planetgen/voxelgen filters) with HGPAKTool, decompiles
  .MBIN tables to .MXML with MBINCompiler, writes
  `nms_generation_params.json` for planetgen.py tuning. NMS-derived files
  local-only, never committed.

## Next exact step

Supply reachable own-copy NMS `GAMEDATA/PCBANKS` (post-5.50 .pak format).
Then: run pipeline, parse biome/terrain generation parameter ranges, tune
seeded planetgen.py, side-by-side proof, land docs, sweep verified copies.
