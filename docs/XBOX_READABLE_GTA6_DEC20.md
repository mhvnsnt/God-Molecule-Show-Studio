# Xbox own-copy -> readable GTA VI: tools pulled, exact state (Dec 20, 2026)

Owner order Dec 20 20:21 CST: get all tools needed to make GTA VI readable
from his Xbox. Everything lawfully obtainable was pulled and wired. Exact
result: the tool chain is complete and held; the console copy itself cannot
be made readable by any lawful tool, for the reasons proven below. No
leaked/stolen game files were pulled, no keys fetched, no substitutes
claimed as GTA material.

## Why the Xbox copy stays encrypted (primary sources)

- Microsoft GDK packaging docs: console XVC content is encrypted on disc,
  on the CDN, installed on console, and installed on an external hard drive
  formatted for games/apps. On PC, installed game data files are accessible
  unencrypted (executables stay protected).
  https://learn.microsoft.com/en-us/gaming/gdk/docs/features/common/packaging/overviews/packaging?view=gdk-2510
- Microsoft `packageutil extract` supports only unencrypted MSIXVC2
  packages; it cannot extract an encrypted package from the Xbox CDN.
  https://learn.microsoft.com/en-us/gaming/gdk/docs/features/common/packaging/deployment/packageutil?view=gdk-2604
- Xbox Developer Mode is a separate sandboxed UWP environment; retail
  games/apps are unavailable in it and it exposes no retail install files.
- Network transfer and Xbox-formatted external drives move the encrypted
  package console-to-console only (Xbox Support network-transfer page).
- GTA VI (released Nov 19, 2026, PS5 + Xbox Series X|S) is not Xbox Play
  Anywhere and has no PC version announced as of Dec 20, 2026, so the
  bought Xbox copy includes no Windows/MSIXVC copy to download.
  https://www.xbox.com/en-us/games/grand-theft-auto-vi

## Tools pulled this lane (shallow clones, not built/run)

Held at `~/workspace/gta6-xbox-readable-dec20/tools/`:

| Tool | License | What it does in the chain |
|---|---|---|
| emoose/xvdtool 6fc2886 | GPL-2.0 | XVD/XVC inspect/decrypt/extract; dev-crypted only, retail ODK unknown, no keys shipped |
| LukeFZ/XvdTool.Streaming 0b261a9 | GPL-2.0 | Fast XVC/MSIXVC/MSIXVC2 info/extract/decrypt, local or streamed; needs package CIK |
| LukeFZ/CikExtractor 6e3738e | MIT | Extracts own-account stored CIKs + device key from Windows registry |
| xodus-gaming/xodus 4ba6936 | GPL-3.0 | Linux: own-account login, download MSIXVC, dump CIKs, extract; GDK/MSIXVC titles only |
| Two-Play/openrage e4515d1 | GPL-3.0 | RPF9 explorer/exporter, keys from own executable at runtime, no game files shipped |
| breadbbbb/rpf9-explorer cab9bb6 | no LICENSE | Reference only until license verified |

Already held before this lane: OpenVI (built and run, PR #74), SixNG,
vicerpf, gta6-explorer, openRAGE (prior), forge9, rage-tools-vi, PercyStar,
OpenSix, leonida, awesome-gta6 index (PR #81).

Not pulled: leaked Xbox/PS5 build files and fake PC downloads (Take-Two
DMCA takedowns Dec 2026); any key material.

## Wired pipeline

`xbox_readable_audit.py` (landed with this doc) audits `GTA6_ROOT` and
routes by input type:

1. Readable install folder (.rpf + exe): OpenVI/openRAGE/SixNG export
   buildings/cars/textures/NPCs/animations, local-only, wire both shows.
2. PC MSIXVC package: XvdTool.Streaming + CikExtractor CIK (Windows) or
   xodus login/download/extract (this Linux VM), then step 1.
3. Console XVC only: encrypted, no lawful extractor; wait for PC release.

Audit run Dec 20: state `NO_READABLE_OWN_COPY_YET`, 0 .rpf/.xvc/.msixvc
inputs, all 9 chain tools held.

## Ranked next steps

1. PC release (reported Q1 2027, unconfirmed): own-copy install lands in
   `XboxGames` readable, or xodus downloads/extracts MSIXVC on this VM
   under his account; OpenVI pipeline exports immediately.
2. Build/run approval for the newly pulled GPL/MIT tools (xvdtool,
   XvdTool.Streaming, CikExtractor, xodus, openRAGE) so they are proven
   before the input arrives, same as OpenVI/HGPAKTool/MBINCompiler.
3. If a readable own-copy install folder becomes reachable on any machine
   he owns, point `GTA6_ROOT` at it; export runs same session.
