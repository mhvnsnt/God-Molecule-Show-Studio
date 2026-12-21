# No Man's Sky lawful free access routes — Dec 20, 2026

No pirated game download was pulled. No archive.org game copy was used:
archive.org results found were gameplay videos / soundtrack-talk videos,
not a Hello Games-authorized free game release.

## Verified routes, ranked for God Molecule generation data

1. **Xbox / PC Game Pass (already-paid subscription = $0 extra)**
   Official Hello Games press page lists Game Pass among platforms and
   regular price $59.99. Search results Dec 20, 2026 consistently report
   inclusion in Game Pass Essential/Premium/Ultimate and PC Game Pass,
   Play Anywhere. If the owner has any Game Pass tier for his Xbox
   Series X, the PC build is the lawful readable install route:
   install via Xbox app / Microsoft Store on a Windows machine or VM,
   then GAMEDATA/PCBANKS is readable for HGPAKTool + MBINCompiler
   (already built/run, PR #80). Mods supported on Xbox PC
   (Microsoft Store/Game Pass) per NMS Wiki Mods page.
   Caveat: catalogs rotate; confirm in Xbox app before relying on it.
   Sources: https://www.nomanssky.com/press/ ;
   https://www.purexbox.com/news/2026/04/we-got-pokemon-in-no-mans-sky-new-xeno-arena-update-arrives-on-xbox-and-game-pass ;
   https://www.trueachievements.com/news/xbox-game-pass-essential-no-mans-sky-thehunter-call-of-the-wild

2. **iPhone/iPad free opening trial**
   Free beginning, $19.99 full unlock (checked Nov 25, 2026 in review
   source). Play/reference only; no readable GAMEDATA for extraction.
   Source: https://dbotmaker.io/review/no-man-s-sky

3. **Public library physical lending ($0 with library card)**
   Libraries lend PS5/Switch/Xbox copies (examples found Oct-Nov 2026:
   Clifton, Grant County, Morrisson-Reeves, Bridgewater, Urbandale).
   Play/reference and cross-save only; console discs do not give
   readable PC GAMEDATA. Useful for capture/reference, not extraction.
   Sources: https://mrlinfo.org/video-games-are-coming-to-mrl/ ;
   https://www.howtogeek.com/did-you-know-you-can-borrow-video-games-from-the-library-heres-how/

4. **Official giveaways / free weekends (watch, claim when live)**
   No current permanent free PC copy found Dec 20, 2026. Past Epic
   free claim and Steam free weekend are expired. If claimed in a
   past window, it would already be in that account library — check
   Epic/Steam/GOG libraries first, that is a $0 own-copy route.
   Source: https://techlaze.com/gaming/free-tips/is-no-mans-sky-free-to-play-on-pc/

5. **Steam Family Sharing / household library**
   If a household account owns it, Family Sharing on Steam is a lawful
   $0 play route; extraction still needs that install on disk.

6. **Paid own-copy (only with money word)**
   Steam sale $23.99 checked earlier Dec 20; regular $59.99 official.
   Not purchased.

## Sean Murray "free" statement, verified meaning
Widely shared Dec 2026 reporting: Murray refuses paid DLC, all major
updates free to existing owners, "everyone plays the same version."
That is free updates/DLC for owners, not a free base game and not a
license to download pirated copies. No Hello Games statement found
authorizing free distribution of the game files.
Sources: https://sherafy.com/how-no-mans-sky-makes-money/ ;
https://happygamer.com/sean-murray-no-mans-sky-paid-dlc-powerpoint-161950/

## Lawful material pulled/wired this lane
- Public modding documentation facts (file-path schema, not game data):
  Step Mods Spawning Overview + NMS Modding Wiki EXML principles.
  Wired as generation_schema.json mapping God Molecule planetgen
  families/systems to the documented MBIN locations, so when a lawful
  GAMEDATA lands, nms_extract_pipeline.py targets exactly those files.
  Sources: https://stepmodifications.org/wiki/NoMansSky:Reference_Guides/Spawning ;
  https://nmsmodding.fandom.com/wiki/Principles_of_EXML_Modification ;
  https://nomanssky.fandom.com/wiki/Mods
- AMUMSS (HolterPhylo) and script collections identified as lawful
  community tools/recipes; AMUMSS clone previously partial, retry is
  a tool pull, scripts only patch an own-copy install.
  Source: https://github.com/HolterPhylo/AMUMSS
- Official press kit (logo/key art/screenshots, editorial use):
  linked, not copied into show material.
  Source: https://www.nomanssky.com/press/
- NMSCD MBIN/MXML archive deliberately NOT pulled: contains
  Hello Games data.

## Next exact step
Owner: confirm Game Pass tier on Xbox account, or Epic/Steam/GOG
library already owns it. Then install PC build lawfully, point
nms_extract_pipeline.py at GAMEDATA/PCBANKS, extract generation
tables local-only, tune planetgen, side-by-side proof.
