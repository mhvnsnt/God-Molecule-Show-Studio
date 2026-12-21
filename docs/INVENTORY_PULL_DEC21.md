# God Molecule lane A — verified Xbox/Steam inventory + lawful own-game modding pull audit

Date: 2026-12-21 (America/Chicago). Lane A audit only. No live browser used, no new
sign-ins claimed, nothing deleted, nothing landed to GitHub (parent lands).
Law: lawful only — own-account downloads, free/open modding tools, CC0/open
equivalents. No pirated/archive game files pulled. No substitute claimed as
GTA/NMS material. Newly downloaded code in this lane was pulled and documented
only, NOT run (execution-risk rule).

Disk at audit end: 150G total, 93G used, 57G available, 63% (`df -h ~`).
This lane's folder: `~/workspace/god-molecule-inventory-pull-dec21/` = 205M
(almost all of it the four pulls below).

## 1. Verified inventory (parent-verified Dec 20, carried exact)

| Platform / account | Verified state | Readable files in hand? |
|---|---|---|
| Steam (signed-in verified Dec 20) | 88 games. Owned: WWE 2K19, WWE 2K20, WWE 2K22, TEKKEN 7 | No — selective pull still needs owner QR login (see §4) |
| Steam | GTA V NOT Steam-owned. No Man's Sky NOT Steam-owned | No |
| Xbox | Game Pass Ultimate active. No Man's Sky included PC / Xbox / cloud | No — PC install is Windows-only; cloud is stream-only, zero local files |
| Xbox | GTA VI bought on Xbox, encrypted, not Play Anywhere | No — 0 readable archives |
| Xbox / physical | GTA V physical + Xbox digital on inaccessible account | No |
| Physical | No Man's Sky physical also owner-stated | No readable copy on this VM |
| Cfx.re | Account `Mars_FMMG` created; free FiveM server key named 'God Molecule' created in portal | Key value not exposed here, not retrieved, not written anywhere in this lane |

App IDs already verified Dec 20 (Steam store API): TEKKEN 7 = 389730,
WWE 2K19 = 817130, WWE 2K20 = 1015500, WWE 2K22 = 1255630. Full installs
(~220 GB total) do not fit and are not needed; selective depot filelists are
already written (see §2).

## 2. Audited workspace dirs — exact held state (Dec 21)

| Dir | Size (du) | Files (excl. .git) | What is actually in it |
|---|---|---|---|
| `~/workspace/xbox-steam-connect-dec20` | 13M | 476 | Report `XBOX_STEAM_CONNECT_DEC20.md`; Sollumz clone 13M (GPL-3.0, commit 997fe5e, Blender GTA V YDD/YDR/YFT/YBN/YTYP/YCD + partial YMAP). Held, run status per prior lanes in §3 |
| `~/workspace/steam-owned-pull-dec20` | 99M | 562 | Report; DepotDownloader 76M (runs, anonymous test refused owned app exactly as expected); SteamCMD tarball route blocked on this VM (32-bit binary, no 32-bit loader); WrestleMINUS 8.0M (MIT, 905b2ca), repak 1.2M (Apache-2.0/MIT, 355b5f6), FModel 7.7M (GPL-3.0, f0206ee); 4 selective filelists (tekken7-paks, wwe2k19/2k20/2k22 animations-models); pull/manifest scripts; `manifests/389730/` present but empty of downloaded game files |
| `~/workspace/fivem-pull-dec20` | 822M | 12,244 | citizenfx/fivem source 454M (source-available, Rockstar Creator Platform License, not OSI), txAdmin 12M + stack copy 11M (MIT), txAdmin-recipes 184K (MIT), cfx-server-data 1.1M (use-only, no LICENSE); FXServer official Linux artifact build 38435 extracted (`fxserver/alpine` + `run.sh`), boots txAdmin monitor (3 run logs held); `server-data/server.cfg` scaffold (hostname God Molecule, stock ensures, NO license key written); open stack: ox_lib/overextended-ox 8.4M LGPL-3.0, oxmysql 888K LGPL-3.0, ox_target 372K MIT, ox_inventory 6.7M GPL-3.0, qbx_core 1.8M GPL-3.0, qb-core 1.2M GPL-3.0, esx_core 12M GPL-3.0 per-resource, pma-voice 1.7M MIT, bob74_ipl 11M MIT, vMenu 17M GPL-3.0-or-later. Full commit/license table: `MANIFEST_FIVEM_STACK_DEC20.md` |
| `~/workspace/gta5-pull-dec20` | 168M | 2,713 | CodeWalker 36M (commit 485d56b, no top-level LICENSE file in clone — treat license as unverified in-clone, check upstream before redistributing), rpfd 5.6M (Apache-2.0/MIT, f6e5673), HikariHopper 30M (LICENSE present, 7ec55d8), rpfd build tree + build logs |
| `~/workspace/god-molecule-nms-gamepass-dec20` | 16M | 96 | Route/install/token-carrier reports; 4 cloud-Windows carrier run folders (screens + sealed-backup placeholders), all ending PCBANKS=None; workflow + carrier scripts. **Flag for parent:** 2 `.pem` files + `artifact_key.txt` sit in this folder — not read in this lane, values not exposed; parent should confirm they are swept/secured per storage law before any landing |

### Exact material state (re-scanned Dec 21 across all five dirs)

- **0 readable GTA `.rpf` / `.rpf9` / `.xvd` / `.xvc` archives.** Only `.rpf`
  hit: `fivem-pull-dec20/tools/fivem/data/client/citizen/streaming_surrogate.rpf`,
  0 bytes, empty placeholder in citizenfx source, not a GTA archive.
- **0 NMS `GAMEDATA` / `PCBANKS` dirs, 0 `.mbin` / `.exml`.** Only `.pak` files
  are repak's own synthetic test packs (~9–14 KB each), not game paks.
- **0 GTA/NMS meshes, textures, or animation clips held** in these dirs.
  Owned/entitled is not in hand; listed is not downloaded. Exact states only.

## 3. Held tools (prior lanes, carried exact — not re-run in this lane)

- GTA VI route: OpenVI built/run, forge9 + rage-tools-vi built/run, SixNG,
  vicerpf, gta6-explorer, openRAGE, Xbox package tools (xvdtool,
  XvdTool.Streaming, CikExtractor, xodus). All waiting on a readable own-copy
  install; Xbox package is encrypted.
- GTA V route: CodeWalker Core built, rpfd built/run, Sollumz run in Blender,
  FiveM FXServer artifact boots txAdmin (full server start still needs the
  Cfx key entered locally + a legitimate GTA V PC copy per player; FiveM
  ships no GTA V files).
- NMS route: HGPAKTool + MBINCompiler built/run, NMSDK, NMSE, pyMHF,
  `nms_extract_pipeline.py` ready and exits BLOCKED-EXACT until a readable
  GAMEDATA/PCBANKS path is supplied. Generation schema wired to planetgen.
- Steam route: DepotDownloader runs; selective pulls need owner QR login
  (`-qr`, Steam mobile app scan), then `-remember-password` token cache makes
  later pulls unattended. WrestleMINUS/repak/FModel pulled (2K22 is .cak/new
  engine — do not assume 2K19 HSPC tools open it; CakeTools route to verify
  against own copy once pulled).
- Already-held world equivalents (checked before pulling anything new):
  CC0 Poly Haven texture sets (brown_mud_03, rocky_terrain_03, asphalt_03,
  aerial_grass_rock + HDRI) in `god-molecule-pulls/` (169M) with
  `PULL_REGISTRY.md`; TCA Weather System + ProtonScatter held there
  quarantined/not-run (MIT, execution-risk hold); Terrain3D clone 12M already
  held by parallel lane in `god-molecule-godot-realtime-dec21/clones/`.
  None of these were re-pulled.

## 4. Pulled this lane (genuinely missing, free/open, licenses read in-clone)

All shallow `--depth 1` clones into
`~/workspace/god-molecule-inventory-pull-dec21/pulls/`. **None run, none
imported, none copied into show repos.** Parent/owner clearance before first
run, same as every quarantined pack.

| Pull | Source | Commit | Size | License (read in clone) | God Molecule slot |
|---|---|---|---|---|---|
| Sky3D | github.com/TokisanGames/Sky3D | 6924a09043b021814f96e0e98b63fe4012c7fe59 (2026-12-19) | 25M | MIT (LICENSE.txt, Cory Petkovsek and Contributors); third-party assets under `assets/thirdparty` have their own licenses — check before shipping those files | Lighting/sky: sun/moon/stars, atmosphere, fog, clouds, exposure; pairs with Terrain3D |
| Cuberact Procedural Planet Chunked LOD | github.com/cuberact/godot-cuberact-planet-chunked-lod | ec074118e9a6e49f274b708e8ae3640fb447a9ca (2026-11-29) | 29M | MIT (LICENSE, CUBERACT) | Terrain/planet: seeded planet dive, chunked LOD, noise terrain shader, atmosphere (Godot 4.6 GDScript) |
| Godot4 OceanFFT | github.com/tessarakkt/godot4-oceanfft | 01f32d7151a71c898e286b6f6049e6f32ff665bb (2025-11-19) | 144M | MIT-style permission grant (LICENSE.txt, Tessa Avery / Achal Pandey) | Water: Tessendorf FFT ocean, CDLOD surface, buoyancy, whitecaps. Largest pull — mostly demo assets; prune on wiring if disk pressure returns |
| SuperSplat | github.com/playcanvas/supersplat | ad944eb8aca6eb0eff8c8e9f0e1848b269761b13 (2026-12-04) | 7.8M | MIT (LICENSE, PlayCanvas Ltd.) | Splat: inspect/edit/optimize/publish 3D Gaussian splats (nested-world captures) |

Not pulled, with reason: Terrain3D (already held, parallel lane), TCA Weather
+ ProtonScatter (already held quarantined), Boujie Water (OceanFFT now covers
the hero-ocean A/B slot; Boujie stays a named route, pull only if OceanFFT
loses the A/B), ambientCG/Poly Haven variety sets (CC0 route proven, pull at
wiring time sized to the shot), HTerrain/TerraBrush (Terrain3D is the named
top pick; parts-donor only if Terrain3D blocks), flora/fauna model packs (no
small CC0 pack verified clean this lane — scatter system + authored/scanned
hero flora is the standing design; do not fill with statue/low-quality packs).

## 5. Wiring slots for God Molecule worlds

- **Leonida nested worlds:** layout held only. On readable unlock: OpenVI /
  CodeWalker / rpfd / Sollumz export local-only, labelled by source game,
  never committed. Until then: Terrain3D ground + Sky3D light + OceanFFT bay
  water + CC0 texture sets + FiveM systems reference (jobs/inventory/voice/
  targeting, bob74_ipl interior list, vMenu weather/time machinima controls).
  Open equivalents are labelled open equivalents, never claimed as GTA.
- **Seeded planets (NMS standard):** Cuberact planet dive orbit-to-ground,
  planetgen tuned by NMS generation tables the day PCBANKS lands
  (HGPAKTool + MBINCompiler + pipeline already ready). ProtonScatter /
  Terrain3D instancing for flora once cleared; biome rules from seed registry.
- **Western Heart:** Tekken 7 contact animations + WWE grapple/strike/entrance
  reference from own Steam copies once QR pull lands; bob74_ipl + Sollumz/
  CodeWalker MLO authoring for interiors; crowd/lighting/ring standard stays
  2K26 create-arena class, open-built until readable material exists.
- **Splat nested world:** SuperSplat cleanup/optimize/publish for Gaussian
  splat captures inside Mars's head; Mars floating head is canon, double head
  is a feature, neither is touched by any tool here.
- **Weather/wetness:** TCA pack if cleared, else the written design (local
  rain cells, persistent wetness, wind field) on Godot native + Sky3D.

## 6. Ranked next unlocks

1. **Owner Steam QR scan** (parent shows QR, owner scans Steam mobile app) →
   DepotDownloader manifest-only for TEKKEN 7 / WWE 2K19 / 2K20 / 2K22, then
   selective animation/model download per existing filelists, size-capped.
   Why first: only route that puts real owned-game material in hand today,
   $0, no purchase, token cache makes repeats unattended.
2. **NMS Game Pass PC install on cloud Windows with the Ultimate-entitled
   account** (prior carrier runs signed into an account with no entitlement
   recognized — exact blocker in `TOKEN_CARRIER_ATTEMPT_DEC20.md`; secrets
   fix via secure route, never chat) → copy generation PCBANKS subset only,
   local-only → `nms_extract_pipeline.py` → planetgen tuned from real tables.
3. **Cfx key entry locally** (owner/parent, value never in chat or repo) into
   `fivem-pull-dec20/server-data/server.cfg` `sv_licenseKey` → FXServer full
   boot + txAdmin setup proof. Systems reference only until a readable GTA V
   PC copy exists for players.
4. **Clear-or-replace quarantined packs** (TCA Weather, ProtonScatter, plus
   this lane's four pulls) with owner plain yes naming the execution-risk
   notice, then A/B proofs: OceanFFT vs written Gerstner design, Sky3D +
   Terrain3D ground shot, Cuberact dive joined to Terrain3D scale, SuperSplat
   on one real capture. One system per discipline, owner picks by eye.
5. **Readable GTA V PC own copy** (Steam/Epic/Rockstar, owner money word if a
   purchase) → CodeWalker/rpfd/HikariHopper/Sollumz export + FiveM client
   join. GTA VI readable route waits on PC release / readable own-copy folder;
   OpenVI exports immediately when that exists.
6. **Sweep/secure the `.pem` + artifact key files** flagged in §2 and sweep
   verified local copies off disk per storage law (63% now, 57G free).

## Suggestions

- Shoot the first unlocked proof as one locked shot per system (sky+terrain
  dawn, ocean dive, planet orbit-to-mud) instead of wiring all four pulls at
  once; finish-first, owner verdict per piece, snowball on approved pieces.
- Prune OceanFFT demo assets at wiring time; keep the 144M from becoming
  permanent disk weight.
- Keep every game-derived export local-only and source-labelled; open
  equivalents carry their license file into any repo landing (MIT notices,
  Sky3D third-party asset check, GPL/LGPL stack separation).
