# MIT GTA tools build/run (Dec 20 2026)

Owner plain yes Dec 20 20:17 CST: build/run newly pulled MIT GTA tools.

## Built and run
- forge9 (nineforge0, MIT, 4381033): cargo build dev profile succeeded
  (release attempt was terminated by runtime; dev binary proven).
  Binary `game-files-pull-dec20/build-forge9/debug/forge9`, 65M,
  sha256 71296f306444ac22c9c91808c1fcb69247bf4d5326dfb85103156ccb8228022e.
  Run proof: `forge9 --version` = forge9 0.2.0; `--help` lists 33 commands;
  `forge9 hash demo_marker` = 0xd839ee43; `forge9 mod make` synthetic XML
  patch produced 1 op. No archive/key input used.
- rage-tools-vi (lynxnathan, MIT, 39e463b): cargo build workspace
  default members succeeded (rage-rpf, rage-formats, rage-scene, rage-cli;
  viewer app excluded by upstream default). Binary
  `game-files-pull-dec20/build-rage/debug/rage`, 27M,
  sha256 ea64e524cde572c72686b9f800717af8b2fd8954147a275d44a89ac5783bb5fe.
  Run proof: `rage --help` prints archive/scan/resource/model/view usage, exit 0.

Toolchain: held openvi-toolchain cargo/rustc 1.100.1. Dependencies fetched
from crates.io / forge9's bcpack-rs git dependency during build.

## Archive audit / export exact state
Fresh workspace audit: 0 `.rpf`, 0 `.rpf9`, 0 `.xvd`, 0 `.xvc` readable
GTA VI archives. No export possible yet, no GTA material wired into either
show, no substitutes claimed as GTA. forge9 also needs user-extracted
`tables.bin`/`keys.bin` from own legally obtained executable; rage-tools-vi
needs own readable archives/containers.

## Wiring both shows (ready slots)
- God Molecule: forge9 model/texture/PSIN export + rage-tools-vi
  models/skeletons/animations/tint -> Leonida nested worlds, Western Heart
  arena, Kevin/Cape/Pantera retargets, local-only exports.
- So Real: same exports -> Leonida world placements, cars, NPCs, feminine
  clips, textures/lighting/weather, local-only.
- Audit script `docs/game_files_audit_and_wire.py` (landed PR #81) reports
  NO_READABLE_OWN_COPY_YET until GTA6_ROOT readable own copy supplied.
- Game-derived files never committed; docs/manifests only.

Next exact step: readable own-copy GTA VI install folder (plain RPF9
archives, plus own-executable tables/keys for forge9), then export
buildings/cars/textures/NPCs/animations/weather, wire both shows,
side-by-side proof.
