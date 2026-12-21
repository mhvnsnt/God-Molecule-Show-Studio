# Owner Xbox + Steam library routes for God Molecule / So Real (Dec 20, 2026)

Owner order Dec 20 20:30 CST: send the GTA 6 tools/files route to the So
Real repo so that show can get everything it needs too; pull anything from
his Xbox games and Steam games (lawful own-copy only) that helps God
Molecule or So Real. No pirated/leaked files, no substitutes claimed as
game material, game-derived exports stay local-only and are never
committed to repos. This doc is the inventory + wiring; companion docs in
this pack: OPENVI_GTA_ROUTE_DEC20.md, OPENVI_BUILD_DEC20.md,
GAME_FILES_PULL_DEC20.md (tool chain: OpenVI built/run, SixNG, vicerpf,
gta6-explorer, openRAGE, forge9, rage-tools-vi, PercyStar, OpenSix,
leonida, xvdtool, XvdTool.Streaming, CikExtractor, xodus).

## Xbox account / library (verified known)

- Xbox Series X, Game Pass Ultimate confirmed by owner Dec 20 20:19 CST.
- GTA VI bought on Xbox (owner Dec 20 20:20 CST). Console install is
  encrypted XVC; no lawful tool makes the console copy readable, and GTA
  VI is not Play Anywhere / has no PC version yet, so the bought copy
  includes no readable Windows copy. Held from it: cloud saves (Save
  Garage route, manual slot SARC0014), catalogue/schema, Leonida layout
  (40,750 building footprints, road graph, terrain grids). Not held:
  meshes, textures, car/NPC models, animations, RAGE code.
- Saved Microsoft login in Secure Vault (live.com); Xbox sign-in Dec 20
  reached Microsoft verification (Outlook app number approval), owner
  completed it 20:30 CST. Library enumeration (owned + Game Pass titles)
  runs in the signed-in browser session, parent-agent route.
- No Man's Sky: in Game Pass Ultimate catalog; $0 route is PC install on
  the existing cloud Windows machine (Xbox app, XboxGames folder with
  write access), copy generation .pak subset from
  `Content\GAMEDATA\PCBANKS`, run the built HGPAKTool + MBINCompiler
  pipeline (God Molecule PR #80) to tune seeded planetgen. Console/cloud
  installs give no readable files. This Linux VM cannot run the Xbox PC
  app / MSIXVC license stack.
- Any other Game Pass / Play Anywhere title in his library: PC version
  installs readable (data files unencrypted on PC per Microsoft GDK
  docs), so Play Anywhere and PC Game Pass titles are the extractable
  Xbox route; console-only titles are reference/capture only.

## Steam account / library (verified known)

- Steam login saved in Secure Vault Dec 14, 2026 (account name recorded
  in memory as vil3m; Steam Mobile approval sometimes required for a new
  browser sign-in). Library contents are NOT yet inventoried: public
  search did not identify his profile, and guessing another person's
  library is banned. Inventory route: signed-in browser library page
  (parent agent) or SteamCMD on this VM with owner login + Steam Guard.
- SteamCMD route (lawful own-copy): install SteamCMD on this Linux VM,
  log in as owner, `app_update <appid>` downloads owned games readable
  straight to disk, including Windows-only depots via
  `@sSteamCmdForcePlatformType windows`. That makes every owned Steam
  game extractable here without a PC.
- Highest-value owned-title checks for the shows (confirm in library,
  do not assume): No Man's Sky (GAMEDATA/PCBANKS direct, skips cloud
  Windows), GTA V / RDR2 (RAGE formats, OpenIV-class tools, Leonida
  reference), WWE 2K series + Tekken 7/8 (animations/rigs for Western
  Heart, Bannon, XXXSL), any Unreal/Unity title (readable paks/assets).

## Wiring once files land

1. GTA VI readable install (PC release or reachable own-copy folder):
   OpenVI/openRAGE/SixNG export buildings, cars, textures, NPCs,
   animations local-only; God Molecule Leonida nested worlds + Western
   Heart, So Real Leonida at real placements with cars/NPCs/clips.
2. NMS GAMEDATA (Game Pass PC or Steam): HGPAKTool unpack +
   MBINCompiler decompile generation tables, tune planetgen.py, seeded
   worlds side-by-side proof; So Real gets the same generation params.
3. Steam owned titles: per-title extractor from the modding community,
   exact source named, exports local-only, wired into whichever show
   the material serves.

## Next exact steps

1. Parent browser: finish Xbox library enumeration (owned + Ultimate
   catalog claims) and Steam library enumeration with saved logins.
2. Cloud Windows: install NMS under Ultimate, copy generation paks,
   run pipeline.
3. SteamCMD install here ready for owner login when a title is picked.
4. GTA VI: wait PC release / readable folder; tool chain already held
   and partly built, export starts the day input exists.
