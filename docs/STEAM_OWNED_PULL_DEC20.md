# Steam owned pull: WWE 2K19 / 2K20 / 2K22 / Tekken 7 (Dec 20 2026)

Owner Steam library (parent browser enumeration): WWE 2K19, WWE 2K20,
WWE 2K22, Tekken 7 owned. Lawful own-copy pull only, game-derived files
local-only, never committed, labelled by source game.

## App IDs verified (Steam store API, Dec 20)
- TEKKEN 7: 389730, storage 60 GB
- WWE 2K19: 817130, storage 50 GB
- WWE 2K20: 1015500, storage 50 GB
- WWE 2K22: 1255630, storage 60 GB

Disk at lane start: 47G free, 70%. Full installs (220 GB total) do not fit
and are not needed: selective depot file download only (animations/models).

## Pull tool: DepotDownloader (SteamCMD route)
- Official SteamCMD linux tarball pulled; binary is 32-bit, VM has no
  32-bit loader (`cannot execute: required file not found`). SteamCMD route
  blocked on this VM, exact.
- DepotDownloader 3.4.0 (SteamRE, linux-x64) pulled and RUNS.
  Anonymous test: Steam3 connect + anonymous login OK, then exact refusal
  "App 389730 (TEKKEN 7) is not available from this account."
  Owned games need owner login: `-qr` (scan with Steam mobile app) or
  `-username <name>` + password/Guard. Secure Vault password cannot be
  read back for CLI use; QR scan is the no-homework route.
- Selective download: `-filelist` with `regex:` lines (see filelists/),
  `-os windows` for Windows depots, `-remember-password` caches token
  after first QR login so later pulls are unattended.

## Extraction tools pulled (not built/run yet)
- pozzum/WrestleMINUS 905b2ca, MIT, 8.0M: Yuke's containers HSPC
  (2K17+ incl. 2K19/2K20), SHDC, YANMPack animations, YOBJ character
  models, texture libraries. Oodle Kraken dll comes from own WWE 2K19
  copy (not redistributed by tool).
- trumank/repak 355b5f6, Apache-2.0, 1.2M: UE4 .pak list/extract
  (Tekken 7 TekkenGame/Content/Paks).
- 4sval/FModel f0206ee, GPL-3.0, 7.7M: UE4 asset/animation export
  (CUE4Parse), Windows build route / cloud Windows if needed.
- WWE 2K22 is a new engine (not Yuke's HSPC): .cak archives; CakeTools
  route to verify against own copy once pulled. Do not assume 2K19 tools
  open 2K22.

## Wiring slots
- God Molecule: Western Heart fight contact animations (Tekken 7 source
  exact, already the named route), Cape/Pantera retargets, WWE grapple/
  strike/entrance animation reference, arena/crowd dressing reference.
- So Real: feminine walk/idle/gesture clips reference, character model/
  outfit reference, Leonida living-world staging.
- Bannon/Top Rope cross-help: 2K19/2K20 animation banks are the same
  family as held 2K26 bank; labelled by game, never claimed 2K26.

## Next exact step
Owner QR scan (parent shows QR, user scans Steam mobile app), then:
1. manifest-only for all 4 apps, record depot/file sizes
2. selective download per filelists (animations/models first, size-capped)
3. WrestleMINUS/repak/FModel extraction proof, side-by-side in shows
4. sweep downloaded game files after extraction proof (local-only)
