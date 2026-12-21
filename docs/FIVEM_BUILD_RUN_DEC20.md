# FiveM build/run Dec 20 2026

Owner plain yes Dec 20 21:06 CST: build/run the FiveM trees despite the execution-risk check.

## Exact state

- Pulled trees held: citizenfx/fivem (454M, source-available, Rockstar Creator Platform License, not OSI), citizenfx/txAdmin (MIT), txAdmin-recipes (MIT), cfx-server-data (use-only, no LICENSE), plus stack resources (ox_lib, ox_target, ox_inventory, oxmysql, qbx_core, qb-core, esx_core, pma-voice, bob74_ipl, vMenu).
- FiveM C++ source compile: not feasible on this VM (premake/Windows-oriented client+server tree, 1.5 shared CPU). Feasible route used: official FXServer Linux artifact.
- FXServer artifact: build 38435 (recommended Dec 2026), official runtime.fivem.net, fx.tar.xz 68M, sha256 1b58507f68086ca3578c187f31e7b4a2259b7192d76b0c80cfc1af682fdf2be9, extracted at workspace/fivem-pull-dec20/fxserver/ (alpine + run.sh).
- FXServer run proof: ./run.sh boots, txAdmin monitor banner prints, c-scripting-core creates monitor script environment. Full server start still needs: free Cfx.re server license key (portal.cfx.re, owner account), server.cfg, and a legitimate GTA V PC copy for every player. FiveM ships no GTA V files.
- server-data scaffold: workspace/fivem-pull-dec20/server-data/server.cfg (30120 tcp/udp, God Molecule hostname, stock ensures) + cfx-server-data resources copied in. No license key written anywhere.
- txAdmin source build: npm ci OOM-killed twice under parallel-lane load (749 packages / 279M landed, .bin linking incomplete, esbuild postinstall skipped by --ignore-scripts). Entrypoint run proof: node entrypoint.js prints the FXServer monitor-mode guard and exits. Bundled txAdmin inside the FXServer artifact is the running txAdmin; source rebuild retries when load drops. Partial node_modules swept as reproducible cache.

## Wiring both shows

- God Molecule: FXServer/txAdmin as living-world systems reference for Leonida nested world (jobs/inventory/voice/targeting from ox/Qbox stack, bob74_ipl interior list for set dressing, vMenu weather/time/vehicle machinima controls, YMAP/YTYP/MLO authoring via CodeWalker/Sollumz once readable own-copy GTA V exists). Leonida stays Leonida; GTA V exports labelled GTA V, local-only, never committed.
- So Real: same pack in docs/leonida-gta6-help-pack/, Leonida at real placements when readable GTA VI/GTA V material lands, cars/NPCs/clips/textures slots unchanged.
- Game-derived files local-only, never committed to repos. No pirated/leaked files pulled. No substitutes claimed as GTA material.

## Ranked next

1. Owner Cfx.re portal server key (free, his account) into server.cfg sv_licenseKey locally, then FXServer full boot + txAdmin setup.
2. Readable own-copy GTA V PC (Steam/Epic/Rockstar) unlocks CodeWalker/rpfd/HikariHopper asset export + FiveM client join.
3. txAdmin source rebuild when VM load drops; bundled txAdmin in artifact already runs monitor.
