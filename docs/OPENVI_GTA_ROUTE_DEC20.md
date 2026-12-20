# OpenVI / actual GTA material — route doc (Dec 20, 2026)

Plain truth first: **no own-copy GTA VI install files (RPF9 archives) are held
on this machine**, so no Leonida buildings/cars/textures/NPCs were exported
today and nothing was wired into God Molecule or So Real as GTA material.
No substitutes are presented as GTA material. This doc is the exact route
the moment readable own-copy files exist.

## 1. Tool pulled

- Repo: https://github.com/TheoBIET/OpenVI — cloned (depth 1) to
  `~/workspace/openvi-pull-dec20/OpenVI/`
- Version in tree: 0.31.0 (package.json); latest GitHub release v0.31.0,
  2026-12-04. Created 2026-11-24, updated 2026-12-19, 104 stars at pull.
- License: **GPL-3.0-only** (LICENSE file + README badge + package.json).
- What it is (README, exact): unofficial open-source explorer/data-mining
  toolkit for RAGE-engine game files, in the spirit of OpenIV. Desktop app,
  Windows/macOS/Linux. **Early development; installers not code-signed.**
  Built entirely by AI agents (maintainer tests on real hardware).
- Support table (README): GTA VI archives (RPF9) "as far as their data is
  not encrypted"; GTA V / GTA IV / RDR 2 not yet.
- Capabilities claimed done (README roadmap): explorer + archive view of
  RPF9 resources grouped by type with recovered names; viewers/exports for
  3D models, textures, text, audio — **glTF, PNG, CSV, JSON**; search over
  resource names + game text (~300,000 English strings); sections for
  vehicles (catalog with make/handling/mass/configurations, CSV/JSON),
  characters/outfit editor (~2,900 characters/ped models, swap pieces,
  export to Blender), clothes (1,349 garments), weapons, animations
  (~61,500 clip dictionaries), cutscenes (1,240 scenes); CodeWalker-style
  3D world viewer (whole map, LODs, roads/lights/collision/navmesh
  layers, 24 weathers through the day, sun shadows, sea, clouds, walking).
- Hard limits (README + docs/LEGAL.md): **decrypts nothing** — the RPF9
  table of contents is encrypted and skipped, so inside an archive you see
  resources grouped by type, named only where the name is recoverable from
  the data itself, not the original folder tree. Encrypted blocks
  (compiled scripts, some strings) are skipped untouched. Ships no game
  files, no keys, no decryption routines, uploads nothing, modifies
  nothing. Exports are written to your machine for your own use.
- Core decoder credited: SixNG (holdmysocks/SixNG), plus bcpack-rs.

### Build/run requirements (not built in this lane)

- Not .NET. Stack: **Tauri 2 desktop app — Rust backend + React/TypeScript UI.**
- Prerequisites per README: Node.js 26.13 (`.nvmrc`), pnpm 12,
  Rust 1.90+, Tauri 2 system prerequisites for the OS.
- This VM today: node v24.22.1, **no cargo/rustc, no pnpm** — below spec.
- **Build/run was deliberately not attempted**: the cloned tree tripped
  the runtime execution-risk check, release installers are unsigned, and
  the task said do not execute untrusted binaries blindly. Next lane needs
  owner go-ahead to build from source (after installing Rust 1.90+ /
  Node 26.13 / pnpm 12) or to run a release installer, with the usual
  source review first. There is **no documented CLI** in the README —
  OpenVI is a GUI app; export is done in the UI (below). Do not invent
  CLI export commands.

## 2. Audit of held game-file routes (Dec 20, 2026, this machine)

Searched all of `~/workspace` (excluding the new OpenVI clone and `.git`/
`node_modules`) for RAGE/install extensions
(.rpf/.rpf9/.xvd/.xvc/.ytd/.ydr/.ydd/.yft/.ymap/.ytyp/.ymt/.ybn/.awc etc.):

- **`.rpf` / `.rpf9` / `.xvd` files found: 0.** No `levels.rpf`, no install
  folder, no console package anywhere in the workspace.
- 67 extension hits total, none GTA VI install material: GTA-SA-era `.wad`
  animation files under `m-endorphin/vendor/phoria-sandbox/`, Unity `.meta`
  files under `blender-stack/`, and two tiny fuzz seeds
  (`gta6-extraction-hunt/openRAGE/fuzz/seeds/rsc_file/enhanced.ytd` 256 B,
  `legacy.ytd` 253 B, `pcm.awc` 69 B).
- `~/workspace/gta6-extraction-hunt/` (194 MB): tools/docs only —
  awesome-gta6-reverse-engineering list, gta6-explorer (Python decoders),
  openRAGE, rage-tools-vi. 0 .rpf, 0 .glb. Tooling, not game files.
- `~/workspace/chimera-save-garage/` (2.5 GB) — the Xbox save ecosystem:
  - Saves only from the console: `xbox-save-backup/` 197 MB of sealed
    cloud-save blobs (SARC0000–0015, Player, Settings; manual SARC0014).
    A save contains IDs/slider values/outfit kits — **no meshes, no
    textures, no RAGE engine** (memory topic xbox-chimera-save-garage:
    "Xbox install itself not readable"; pipeline ready when readable
    game files land).
  - Held layout/catalogue data in `save-garage-src/ui/map/` (138 MB src):
    `world.bin.gz` 342 KB (40,750 building footprints + roof heights,
    road graph, terrain grid), `ground.bin.gz` 1.6 MB, `minimap.bin.gz`
    1.9 MB, `gamemap.bin.gz` 203 KB, `land.webp` 509 KB, `places.json`
    487 KB (5,797 places), `places-vehicles.json` 742 KB, `map3d.json`
    122 KB, `leonida.json` 7.4 KB. Real Leonida layout — not meshes.
  - Preview GLBs: 1,118 `.glb` files, `preview-route/cache/` 716 MB.
    These are **Save Garage-hosted SixNG exports** fetched from
    savegarage.dev/assets3d (see `preview-route/preview.py` header:
    "Outfit/mask preview from Save Garage's hosted 3D models (SixNG
    exports)") — Lucia/Jason bases, hair, wardrobe/mask pieces for save
    preview. They are exact garment/mask/hair meshes, but they are
    **not exports from the owner's own copy**, their redistribution
    terms are not established, and held policy is "game GLBs are never
    committed" (chimera docs/PREVIEW_PIPELINE.md). They must not be
    wired into God Molecule/So Real repos or presented as own-copy
    extraction. Buildings/cars/NPCs/world textures are not in this cache.
  - SixNG GUI binary held at
    `preview-route/tools/SixNG-v0.50.3-linux-x64/sixng-gui` (63.5 MB) —
    the decoder OpenVI also builds on; same input requirement: a
    readable install.
- Leonida packs (`so-real-leonida*`, `god-molecule-leonida-*`,
  `so-real-gta6-help-pack-dec20/`): held layout data + CC0/original
  textures + authored stand-ins, all labelled as such. Help pack states
  verbatim: GTA VI meshes/textures/RAGE/animations **NOT HELD**.
- `~/workspace/gta6-save/`: empty.

**Conclusion: known held truth verified — saves/layout/catalogue/
footprints + hosted preview wardrobe GLBs only; 0 RAGE install archives,
0 own-copy meshes.** Task step 3 (export + wire) therefore did not run;
step 4 (this doc) applies.

## 3. What file(s) are needed, per platform

OpenVI needs **a readable install folder you own**: the game's folders
with its `.rpf` (RPF9) archives in plain file form, on the machine
running OpenVI. That is the only input. No keys, no decryption — it
carves unencrypted streams out of the archives.

- **Xbox Series X (owner's copy today): cannot supply this.** The
  installed game lives in encrypted console storage (XVD packages);
  the disc, if any, is encrypted install media, not PC-readable RPF
  files; external USB drives hold the same encrypted packages. The
  only thing agents can lawfully pull from the Xbox ecosystem is what
  is already held: cloud saves via the Save Garage route. There is no
  agent-side step that turns the Xbox install into readable RPF9 files,
  and this lane will not use pirated/leaked game files or
  circumvention tools to get them.
- **PS5 copy (if owner ever has one): same limitation** — encrypted
  install packages, not a readable folder.
- **A future PC release install** (or any platform/version the owner
  lawfully owns that installs as a plain folder of archives): that
  install folder is exactly the input. Point OpenVI at it.
- If the owner already lawfully possesses a readable install folder
  somewhere (own copy, plain files), supplying that folder to this VM
  is the one step only he can do. Agents do everything after that.

## 4. Step-by-step export (once files exist + build approved)

GUI only — no CLI is documented. In OpenVI:

1. Open the install folder; let it build its local index (SQLite +
   full-text) over the RPF9 archives. Expect resources grouped by type
   with recovered names, not original paths (encrypted TOC).
2. **Buildings/world**: World section → fly the map, confirm LODs and
   layers (roads/lights/collision/navmesh) → export the needed
   drawables as glTF + their textures as PNG. Cross-check placement
   against held layout data (`world.bin.gz` footprints/heights,
   `godot/data/leonida.json` crop) so real meshes land on real plots.
3. **Cars**: Vehicles section → catalog (make/handling/mass/
   configurations) → export each needed vehicle glTF + PNG textures;
   export the catalog itself CSV/JSON for spawn/handling data.
4. **Textures**: Explorer/textures viewer → PNG export per texture set,
   kept next to the glTF that uses them.
5. **NPCs/characters**: Characters/outfit editor → pick ped models,
   export to Blender/glTF with chosen pieces/tints/hair. Animations
   section for clip dictionaries played on the character/skeleton.
6. **Weather**: World weathers/hours (24 weathers) → record/export the
   data the UI exposes (CSV/JSON where offered); otherwise transcribe
   parameters into our weather system, labelled as measured from own
   copy. Do not claim a weather export format the UI does not offer.
7. Manifest every export: source archive, resource name/hash, export
   file, SHA256, date, OpenVI version. Hashes go in the pack manifest;
   the GTA-derived files themselves stay **local-only, never committed**
   to mhvnsnt repos (own-use exports; repos carry manifest + wiring
   code + stand-ins that the exports replace locally).

## 5. Where exports land / what each replaces

Local-only packs (gitignored), same layout both shows:

- God Molecule: `~/workspace/god-molecule-leonida-*/openvi-exports/`
  (then the repo's Leonida pack manifest references them by hash)
  - building glTF+PNG → replaces extruded-footprint + CC0-facade
    buildings in the Leonida scenes (footprints stay as placement truth)
  - vehicle glTF+PNG → replaces authored stand-in cars
  - ped glTF → replaces placeholder crowd/ped models
  - weather data → replaces approximated sky/light/weather settings
- So Real: `~/workspace/so-real-leonida*/openvi-exports/`
  - same four replacements in the So Real Leonida street/world packs;
    cast characters (Pond/Kiriko/Adri etc.) stay — NPC exports fill
    background pedestrians, never replace his cast
- Proof per export batch: stills/render of the wired scene side-by-side
  against the stand-in version, manifest with hashes, named exactly
  "own-copy OpenVI export" vs "stand-in" — never blurred.

## 6. The only owner-supplied step

Supply a **readable own-copy install folder** (plain `.rpf` archives)
to this machine, or approve building/running OpenVI once such files
exist. Everything else — indexing, exporting buildings/cars/textures/
NPCs/weather, manifests, wiring into both shows, proof renders — is
agent work and needs no further owner taps. Until then, the lawful
material on screen remains: held Leonida layout/catalogue data +
CC0/original textures + his cast, all labelled honestly.
