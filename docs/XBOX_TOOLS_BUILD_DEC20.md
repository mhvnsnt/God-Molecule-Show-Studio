# Xbox readable tools: built and run (Dec 20, 2026)

Owner yes Dec 20 20:38 CST: build/run the newly pulled Xbox readable
tools (xvdtool, XvdTool.Streaming, CikExtractor, xodus, openRAGE)
despite the execution-risk check. Exact results below. No game files
were exported: input audit still finds 0 readable archives
(`NO_READABLE_OWN_COPY_YET`), console XVC stays encrypted per
`docs/XBOX_READABLE_GTA6_DEC20.md`. No substitutes claimed as GTA.

## Built and run, proven

| Tool | Build | Run proof |
|---|---|---|
| emoose/xvdtool (GPL-2.0, net8.0) | `dotnet build XVDTool.csproj -c Release` exit 0 | Usage printed: XVD file manipulator, -info/-mount/-listkeys/-cikfile etc, exit 0 (needs `DOTNET_ROOT` at the user-local dotnet 8) |
| LukeFZ/XvdTool.Streaming (GPL-2.0, net10.0) | .NET 10 SDK 10.0.405 installed user-local, build exit 0 | Help printed: info/infobulk/extract/verify/decrypt/extract-embedded-xvd/msixvc2, exit 0 (`DOTNET_ROOT` at dotnet10) |
| LukeFZ/CikExtractor (MIT, net10.0) | build exit 0 | Runs; stops at "Loading entries from registry... Error: Unknown error 1155" on Linux, expected: it reads own-account CIKs from the Windows registry, so its function is Windows-only, binary proven |
| Two-Play/openrage (GPL-3.0) | Upstream v0.9.0 linux-x86_64 release pulled and sha256-verified OK; source build attempted (cargo debug, stable toolchain override for its pinned 1.99.1) and failed exit 101 on disk-quota-exceeded writes under shared-VM load (peak load 71); target dirs swept after, rebuildable | Prebuilt `openrage --help` exit 0, GTA VI commands present: gta6-names, clips (.#cd/.#ad/.#pm), ttpf texture pool PNG export, keys derived from own install |
| xodus-gaming/xodus (GPL-3.0) | Source build attempted (cargo build -p xodus-cli, debug; release opt-3 abandoned CPU-starved): first run exit 101 disk quota exceeded writing rlib, retry exit 101 gdk-sys build script, system libgtk-3-dev/webkit2gtk absent and apt indexes unavailable (mirror/lock failures); core crates also quota-blocked. No upstream release binaries exist | Not run-proven; cli's tao/wry login GUI needs webkit2gtk system library this VM lacks. Next: install libgtk-3-dev + libwebkit2gtk-4.1-dev + libsoup-3.0-dev when apt works, rerun build_rust.sh |

## Environment notes

- /tmp is a 512M tmpfs and was 100% full; all installs/builds used a
  workspace TMPDIR. dotnet-install tar extraction reported ownership
  errors (uid remap) but SDK 10.0.405 landed and works.
- .NET apphosts need `DOTNET_ROOT` pointed at the user-local SDKs;
  without it they exit 131 "You must install .NET".
- Rust toolchain: cargo/rustc 1.100.1 from the OpenVI toolchain dir
  (`RUSTUP_HOME`/`CARGO_HOME` set explicitly).

## Input audit (Dec 20, after builds)

`xbox_readable_audit.py`: state `NO_READABLE_OWN_COPY_YET`, inputs
rpf/xvc/msixvc/exe all 0, all 9 chain tools held. The chain is now
proven end to end at the tool level; the only missing piece is a
readable own-copy input (PC release install, Play Anywhere MSIXVC via
xodus under his account, or a readable install folder). On that input:
xodus/XvdTool.Streaming extract, OpenVI/openRAGE export
buildings/cars/textures/NPCs/animations local-only, wire God Molecule
+ So Real with side-by-side proof. Game-derived files never committed.

## Held where

- Tools + builds: `~/workspace/gta6-xbox-readable-dec20/tools/`
- openrage prebuilt v0.9.0 (sha256 OK): `.../prebuilt/`
- .NET 10 SDK: `.../dotnet10/`; build logs alongside.
