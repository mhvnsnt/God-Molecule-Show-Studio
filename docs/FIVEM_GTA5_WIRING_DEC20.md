# FiveM / GTA V wiring — Dec 20, 2026

Owner direction Dec 20 20:48 CST: get GTA V another way, through FiveM and
high-level modding-community routes. This pack pulls the FiveM source stack
shallow, records licenses exactly, and wires the route into God Molecule and
So Real. No GTA V game files are held yet, no substitutes are claimed as GTA
material, and nothing here was built or run in this lane.

## Pulled (shallow clones, local active tools)

Location: `~/workspace/fivem-pull-dec20/tools/`

| Repo | Commit | Size | License (exact) |
| --- | --- | --- | --- |
| citizenfx/fivem | 7ed0acb05ce13a581b6b244ccddee724dfe4a9ea (master) | 454M | Source-available, NOT OSI open source: © 2023 Take-Two Interactive, use subject to the Rockstar Games Creator Platform License Agreement (fivem.net/terms), except specific files under GNU Library GPL. Third-party components in THIRD_PARTY_NOTICES.md; LICENSES/ holds Apache-2.0, BSD-2/3, BSL-1.0, FTL, ISC, LGPL-2.1, MIT, Zlib, curl texts. |
| citizenfx/txAdmin | 139a1649537ef800075e0428e40328e185e82378 (master) | 11M | MIT, © 2019-2025 Take-Two Interactive Software, Inc. |
| citizenfx/txAdmin-recipes | 5d7f7b36afa01a4277216d857938a07c79f96c31 (main) | 184K | MIT, © 2020-2025 Take-Two Interactive Software, Inc. |
| citizenfx/cfx-server-data | bb4991a608977650e59c647961dcf39d7ea98599 (master) | 1.1M | No LICENSE file in repo. README says finalized/immutable, archived in practice, contents usable; parts moving into citizenfx/fivem. Treat as use-only, do not redistribute as our material. |

What each piece is:

- **citizenfx/fivem** — source for the Cfx modification frameworks: FiveM
  (GTA V Legacy PC), RedM (RDR2 PC), and FXServer (the server component).
  This is the modding-framework layer: resource system, scripting runtimes
  (Lua/JS/C#), OneSync entity sync, streaming of custom assets/maps.
- **citizenfx/txAdmin** — official server management platform bundled with
  FXServer: deployer recipes, live console, player/resource management.
- **citizenfx/txAdmin-recipes** — official index of recommended server
  recipes for the txAdmin deployer (Cfx Default FiveM/RedM basics).
- **citizenfx/cfx-server-data** — base server resources (chat,
  sessionmanager, spawnmanager, etc.) for a plain FXServer setup.

## How this gets GTA V material lawfully

FiveM does not ship GTA V files and does not remove the need for a legitimate
GTA V PC copy: the FiveM client requires an owned GTA V Legacy install, and
FXServer needs a free Cfx.re server license key. What the stack unlocks once
a readable own-copy GTA V PC install is reachable:

1. FXServer + txAdmin run a local server against that install; custom
   resources stream our own maps/vehicles/peds into the GTA V world.
2. The resource/streaming model (ymap/ytyp/ydr/ytd/ycd asset types, meta
   files) is the same modding surface CodeWalker/rpfd/HikariHopper already
   pulled in `~/workspace/gta5-pull-dec20/tools/` read and export.
3. Modding-community resources that are genuinely open-licensed (MIT/GPL/
   Apache per their own repos) can be pulled per-resource with license
   recorded; leaked/paid/escrowed resources are not pulled.

Readable-install routes, ranked (unchanged from GTA5_LEONIDA_NMS_WIRING):
own Steam/Epic/Rockstar PC copy (SteamCMD headless if owned on Steam);
GTA+ library (paid, needs money word); Xbox-owned copy is encrypted XVC
like GTA VI. GTA V left Game Pass Apr 15, 2026, so Ultimate does not supply
it today.

## Wiring slots

- **God Molecule:** Leonida stays Leonida (GTA VI layout held); GTA V/FiveM
  material, once exported from a readable own copy, is labelled GTA V and
  feeds nested-world city dressing, traffic/ped systems reference, and
  resource-streaming patterns for seeded worlds. Never claimed as Leonida
  or GTA VI assets.
- **So Real:** same export slots in `docs/leonida-gta6-help-pack/` — Los
  Santos vehicles/peds/anims/textures/map labelled GTA V until readable
  GTA VI material exists; FiveM resource model as the machinima staging
  route (custom resources, camera/scene scripting) once an install lands.
- Game-derived exports stay local-only, never committed to either repo.
  Only docs, manifests, and our own code land on main.

## Chimera probe verification (same lane)

`mhvnsnt/chimera-windows-probe` origin/main `40f767830ac89343c68335ca4d2823570e8f25dc`:
`.github/workflows/probe.yml` (5,234 bytes, blob
`c4dc67ca27bab1db57619ba6f4bd30bdb9683ef6`) is the original
`windows-xbox-probe` workflow (Xbox app install, sign-in drive, save upload
via broker, screens artifact) — not swapped for the NMS install draft.
Latest runs on that head: success 2026-12-20T21:38:48Z (50683410260),
20:45:27Z, 19:54:59Z. No restore needed. Local clone at
`~/workspace/chimera-windows-probe` is stale (Dec 17 head) with untracked
shots; left untouched.

## Next exact steps

1. Owner: confirm GTA V owned on Steam/Epic/Rockstar (then SteamCMD pull),
   or money word for GTA+.
2. Build/run FiveM stack only after owner plain yes naming the
   execution-risk check on the pulled trees.
3. On readable install: FXServer/txAdmin local server, CodeWalker/rpfd
   export, wire both shows with side-by-side proof, labelled GTA V.

## Systems stack pulled (Dec 20, second lane — ox / Qbox / QBCore / ESX / voice / IPL / vMenu)

Shallow `--depth 1` single-branch clones in
`~/workspace/fivem-pull-dec20/stack/`, manifest
`~/workspace/fivem-pull-dec20/MANIFEST_FIVEM_STACK_DEC20.md`.
Nothing built or run; no third-party code committed into show repos —
manifest + this wiring doc only. All 11 requested systems pulled, none
failed. Verified via GitHub API + LICENSE text in each clone.

| System | Repo (exact) | HEAD | License |
| --- | --- | --- | --- |
| ox_lib (renamed) | overextended/ox (`overextended/ox_lib` redirects here) | 7c496276d67143b61a575618d5ab52863ee24768 main | LGPL-3.0 |
| oxmysql | overextended/oxmysql | 29dd142d817181e759cf66d495d1e7cd8d2f3d9f main | LGPL-3.0 |
| ox_target | overextended/ox_target | 986d4d67e35216e633b7f97cd4c6cf65b4968d0b main | MIT |
| ox_inventory | overextended/ox_inventory | 770e5b177a4a44d12cee872c00e79b25e81f3ac1 main | GPL-3.0 |
| Qbox core | Qbox-project/qbx_core | 5e43f63e9cf484549074ced8fee470520d4973d7 main | GPL-3.0 |
| QBCore | qbcore-fivem/qb-core (`qbcore-framework` redirects here) | 9b3cddcce93e5e12cbcf6b47b866b687d32ac7bf main | GPL-3.0 |
| ESX Legacy | esx-framework/esx_core (`esx-legacy` redirects here) | 03c3fc7cf41c91663d24b55b7989bc12e39ebc98 main | GPL-3.0 per-resource (18 LICENSE files under `[core]/`, no top-level LICENSE; GitHub NOASSERTION) |
| pma-voice | AvarianKnight/pma-voice | 6c9d96ed7a02e30912f1a0ce92629bf9afbbca8c main | MIT |
| txAdmin | citizenfx/txAdmin | 139a1649537ef800075e0428e40328e185e82378 master | MIT |
| bob74_ipl | Bob74/bob74_ipl | 037dd6c71f6894be771e9343008223d7a3305d79 master | MIT |
| vMenu | TomGrobbe/vMenu | e9e1acbe49a1b6e6b97a82b1c08cd23c244689d1 main | GPL-3.0-or-later (LICENSE.md SPDX; GitHub NOASSERTION) |

Stack on disk ~58MB files / 70MB with `.git`. Note: overextended/ox and
oxmysql source repos carry no root `fxmanifest.lua` (release builds are
the deployable resources); esx_core carries 18, vMenu 2, the rest 1 each.
GPL/LGPL systems stay as separate server resources with licenses intact;
they are not merged into show-repo code.

### What each system wires to

- **overextended/ox (ox_lib)** — shared Lua/TS library: callbacks, zones,
  UI (menus, dialogs, progress, notifications), locale. Base layer under
  ox_target/ox_inventory/Qbox scenes.
- **oxmysql** — MySQL wrapper for FXServer; persistence for characters,
  inventory, scene state. Only needed for a live server, not machinima
  capture.
- **ox_target** — third-eye interaction targeting (ped/vehicle/object/
  zone options). Staging interaction prompts in scenes.
- **ox_inventory** — slot inventory + shops/stashes; prop/wardrobe
  hand-off reference for So Real dressing scenes.
- **Qbox qbx_core / QBCore qb-core / ESX Legacy esx_core** — three
  alternative RP frameworks (pick ONE per server; Qbox is the modern
  QBCore successor built on ox stack). Character spawn, jobs, money,
  vehicles, multicharacter/identity/skin (ESX: es_extended, esx_identity,
  esx_skin, skinchanger). For shows: ready-made civilian life systems —
  spawn/appearance/job/vehicle ownership — as living-city reference and,
  on a readable install, machinima cast management.
- **pma-voice** — proximity voice (Mumble) with radio/phone channels;
  cast voice staging reference. Show dialogue stays owner-recorded /
  locked voices; pma-voice is staging, not the show voice route.
- **txAdmin** — FXServer deployer/console/recipes; server bring-up once
  a readable GTA V install + free Cfx.re license key exist.
- **bob74_ipl** — loads GTA V/Online interior IPLs (interior placement
  lists) on demand: gtav, gta_online, and per-DLC folders (casino,
  cayo perico, bikers, doomsday, etc. in clone). Interiors reference:
  which IPL names enable which interiors, so exported/staged interiors
  match the real game layout. IPL names are data references; interior
  meshes still come only from a readable own copy.
- **vMenu** — server-sided trainer/menu with permissions: ped/vehicle
  spawning, appearance, teleport, time/weather, entity options.
  Machinima controls slot: director menu for staging shots (spawn cast/
  vehicles, set time/weather, teleport to marks) on a local FXServer.

### Streaming / YMAP / YTYP / MLO pipeline (how custom material enters)

FiveM resources stream GTA-format assets; this is the same surface
CodeWalker reads/writes. Pipeline once a readable own-copy GTA V exists:

1. Export (local-only, never committed): CodeWalker / rpfd / HikariHopper
   open `.rpf` archives -> ydr (drawable/mesh), ytd (textures), ydd,
   yft (vehicles/props fragments), ycd (animation clips), ybn (collision),
   ymap (map placement), ytyp (archetype definitions), meta XML.
2. Author/convert our own material to the same types (Blender + Sollumz /
   CodeWalker RPF explorer route): mesh -> ydr/ydd, textures -> ytd,
   placement -> ymap, archetype -> ytyp, interior -> MLO (ymap + ytyp
   MLO archetype + portals/rooms), collision -> ybn.
3. Package as a FiveM resource: `fxmanifest.lua` with `files {}` /
   `data_file 'DLC_ITYP_REQUEST' ...` / `data_file 'HANDLING_FILE' ...`
   entries as applicable, assets under `stream/`, `ensure <resource>` in
   server.cfg; FXServer streams to clients. Map resources need
   `this_is_a_map 'yes'`.
4. Stage with bob74_ipl (interiors on), vMenu (director controls),
   ox_target (interactions), framework of choice (Qbox recommended on
   ox stack) for cast/vehicles; capture machinima, or export the staged
   layout back to Blender/Godot for God Molecule / So Real scenes.
5. Label everything by source: GTA V material is GTA V, never Leonida /
   GTA VI; our authored material is ours. Game-derived exports stay
   local-only.

### Wiring slots, both shows (systems layer)

- **God Molecule:** Qbox/ox civilian systems + pma-voice proximity model
  as reference for nested-world living-city behaviour (seeded worlds get
  jobs/spawn/vehicle/voice-radius patterns, reimplemented in our stack,
  GPL code not copied in); bob74_ipl interior catalogue as layout
  reference for interior scenes; vMenu director-menu pattern for staging
  Kevin/Mars city shots once a readable install exists. Mars floating
  head canon and bible rules unchanged; GTA V labelled GTA V.
- **So Real:** framework character/skin/wardrobe systems (ESX skin /
  Qbox appearance / ox_inventory) as cast-dressing reference; bob74_ipl
  interiors (casino, apartments, clubs) as set-layout reference for
  Leonida-labelled sets only where layout is ours/held — GTA V interiors
  labelled GTA V; vMenu + ox_target as machinima staging controls;
  pma-voice channels as cast-communication staging.

### Readable GTA asset export — audit + exact unlock (Dec 20)

Workspace audit: 344,305 files scanned under `~/workspace` (skipping
`.hatch-browser`, `.git`, `node_modules`, `.tools`) for `*.rpf`,
`*.rpf9`, `GTA5.exe`, `GTA5_Enhanced.exe`, `PlayGTAV.exe`, `x64*.rpf`.
Result: **1 hit, 0 readable GTA archives.** Only hit is
`fivem-pull-dec20/tools/fivem/data/client/citizen/streaming_surrogate.rpf`
at 0 bytes — empty placeholder in citizenfx/fivem source, not a GTA
archive. 0 `.rpf9`, 0 `GTA5.exe`, 0 `x64*.rpf`. No export run, because
there is nothing readable to export; no substitutes claimed as GTA
material, no pirated/leaked files.

Exact unlock, in order:
1. Owner confirms GTA V owned on Steam/Epic/Rockstar PC -> SteamCMD
   headless pull if Steam (own copy), or Epic/Rockstar launcher install
   route; then CodeWalker/rpfd/HikariHopper export local-only + FXServer
   staging above.
2. Or owner money word for GTA+ library access (paid) supplying a PC
   install route.
3. GTA VI stays: Xbox copy encrypted XVC, not Play Anywhere, no PC
   version, 0 readable `.rpf9` — OpenVI/forge9/rage-tools-vi ready for
   the day a readable own-copy archive exists. GTA V left Game Pass
   Apr 2026, so Ultimate does not supply it today.
