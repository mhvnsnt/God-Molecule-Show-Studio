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
