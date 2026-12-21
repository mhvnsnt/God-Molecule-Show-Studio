# GTA V tools build Dec 20 (owner yes 20:48 CST)

- CodeWalker (dexyfex, no root LICENSE, tool-use only): CodeWalker.Core netstandard2.0
  BUILD SUCCEEDED with held .NET 8.0.428, 0 warnings/errors, CodeWalker.Core.dll produced.
  WinForms app is net48/Windows, not run on Linux VM.
- rpfd (molchalih, Apache-2.0/MIT): cargo build with pinned Rust 1.98 (rust-toolchain.toml),
  keys from own GTA5.exe at runtime, none bundled. See build log for final state.
- HikariHopper (Hancapo, MIT, net10.0-windows): CommonFury submodule pulled
  (a357457). Full build BLOCKED exact: sibling checkouts FiveFury.NET / RedFury.NET /
  DogsFury required beside parent folder are not public (github clone: Repository not
  found, Dec 20). No substitute claimed. Route: author release binaries on Windows,
  or sibling repos supplied, then build with held .NET 10.0.405 EnableWindowsTargeting.
- Audit: READABLE_GTA5_ARCHIVES 0, STATE NO_READABLE_OWN_COPY_YET (gta5_tools_audit.py).
  GTA V left Game Pass Apr 15 2026. Readable route: own Steam/Epic/Rockstar PC copy
  (SteamCMD if owned), exports local-only labelled GTA V, never Leonida/GTA VI.
- Steam/Xbox libraries: saved logins exist (Steam vil3m Dec 14; Microsoft live.com,
  Game Pass Ultimate confirmed, NMS included). Library enumeration is signed-in
  browser route (parent), generic lane cannot drive live browser. No pirated/archive
  game files pulled; lawful pre-decoded modding tools only.
- Slots: God Molecule + So Real city/vehicles/peds/anims/textures local-only.
- rpfd BUILD SUCCEEDED dev profile 43m14s under parallel load, EXIT 0.
  Run proof: build-rpfd/debug/rpf --help lists info/ls/cat/put/rm/mv/mkdir/extract/pack/serve/verify/keys.
  rpf sha256 30cb280268fed2c9..., CodeWalker.Core.dll sha256 9b4dc72d827e32e0...
