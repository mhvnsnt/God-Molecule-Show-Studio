#!/usr/bin/env python3
"""Audit the Xbox-own-copy -> readable GTA VI route and print the exact plan.

Lawful route only. This script never downloads game files, never fetches
keys, and never runs pulled third-party tools. It checks what input exists
and which already-held tool applies to it:

  readable install folder (.rpf + game_scarlett_master.exe)
      -> OpenVI / openRAGE / SixNG / vicerpf / forge9 export (local-only)
  PC MSIXVC package + own-account license (Play Anywhere / PC release)
      -> XvdTool.Streaming extract with CIK from CikExtractor, or xodus
         login/download/extract on Linux, then the RPF9 exporters above
  console XVC / external-drive install only
      -> encrypted at rest (Microsoft GDK docs); no lawful tool extracts it.
         Developer Mode cannot see retail installs. Network transfer and
         external drives move the encrypted package console-to-console only.

Usage:
  python3 xbox_readable_audit.py                 # audit workspace
  GTA6_ROOT=/path/to/own-copy python3 xbox_readable_audit.py
"""
import json
import os
import sys

HOME = os.path.expanduser("~")
WS = os.path.join(HOME, "workspace")

TOOLS = {
    "OpenVI (built/run)": "openvi-pull-dec20/OpenVI",
    "xvdtool (emoose, GPL-2.0)": "gta6-xbox-readable-dec20/tools/xvdtool",
    "XvdTool.Streaming (LukeFZ, GPL-2.0)": "gta6-xbox-readable-dec20/tools/XvdTool.Streaming",
    "CikExtractor (LukeFZ, MIT)": "gta6-xbox-readable-dec20/tools/CikExtractor",
    "xodus (GPL-3.0)": "gta6-xbox-readable-dec20/tools/xodus",
    "openRAGE Two-Play (GPL-3.0)": "gta6-xbox-readable-dec20/tools/openrage",
    "rpf9-explorer (no LICENSE, reference only)": "gta6-xbox-readable-dec20/tools/rpf9-explorer",
    "forge9": "game-files-pull-dec20/gta/tools/forge9",
    "rage-tools-vi": "game-files-pull-dec20/gta/tools/rage-tools-vi",
}


def scan(root, depth=3):
    found = {"rpf": [], "xvc": [], "msixvc": [], "exe": []}
    if not root or not os.path.isdir(root):
        return found
    for dirpath, dirnames, filenames in os.walk(root):
        if dirpath[len(root):].count(os.sep) > depth:
            dirnames[:] = []
            continue
        for name in filenames:
            low = name.lower()
            for ext in found:
                if low.endswith("." + ext):
                    found[ext].append(os.path.join(dirpath, name))
    return found


def main():
    root = os.environ.get("GTA6_ROOT", "")
    inputs = scan(root) if root else {"rpf": [], "xvc": [], "msixvc": [], "exe": []}
    tools = {name: os.path.isdir(os.path.join(WS, rel)) for name, rel in TOOLS.items()}

    if inputs["rpf"]:
        state = "READABLE_INSTALL_PRESENT"
        plan = ["Point OpenVI/openRAGE/SixNG at GTA6_ROOT",
                "Export buildings/cars/textures/NPCs/animations local-only",
                "Wire God Molecule + So Real, side-by-side proof"]
    elif inputs["msixvc"]:
        state = "PC_PACKAGE_PRESENT"
        plan = ["Extract with XvdTool.Streaming + own-account CIK (CikExtractor on Windows)",
                "or xodus extract on Linux after own-account login/license",
                "Then RPF9 exporters as above"]
    elif inputs["xvc"]:
        state = "CONSOLE_PACKAGE_ONLY_ENCRYPTED"
        plan = ["Console XVC is encrypted at rest; no lawful extractor exists",
                "packageutil extract supports only unencrypted MSIXVC2 (GDK docs)",
                "Wait for PC/Play Anywhere release or supply readable install folder"]
    else:
        state = "NO_READABLE_OWN_COPY_YET"
        plan = ["Xbox console/external-drive/network-transfer copies stay encrypted",
                "Developer Mode cannot access retail installs",
                "GTA VI is not Play Anywhere and has no PC version (Dec 20 2026)",
                "On PC release: buy/install own copy -> XboxGames folder readable",
                "or xodus login/download/extract MSIXVC on this Linux VM",
                "then OpenVI pipeline exports immediately, tools already held"]

    print(json.dumps({"state": state, "gta6_root": root or None,
                      "inputs_found": {k: len(v) for k, v in inputs.items()},
                      "tools_held": tools, "plan": plan}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
