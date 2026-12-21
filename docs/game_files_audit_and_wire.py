#!/usr/bin/env python3
"""Audit own-copy game inputs and print the exact export/wiring plan.

Lawful route only: this script never downloads game files, never fetches
keys, and never runs pulled third-party tools unless --execute-approved is
passed after the owner approves that specific tool. Game-derived exports
stay local-only (never committed to show repos); only docs/manifests land.

Usage:
  python3 audit_and_wire.py                 # audit workspace, print plan
  GTA6_ROOT=/path/to/own-copy python3 audit_and_wire.py
  NMS_ROOT=/path/to/own-copy  python3 audit_and_wire.py
"""
import json
import os
import sys

HOME = os.path.expanduser("~")
WORKSPACE = os.path.join(HOME, "workspace")

TOOL_PATHS = {
    "OpenVI": "openvi-pull-dec20/OpenVI",
    "SixNG": "gta6-source-pull-dec20/tools/SixNG",
    "vicerpf": "gta6-source-pull-dec20/tools/vicerpf",
    "gta6-explorer": "gta6-source-pull-dec20/tools/gta6-explorer",
    "openRAGE": "gta6-source-pull-dec20/tools/openRAGE",
    "HGPAKTool": "god-molecule-gta-nms-dec20/tools/HGPAKTool",
    "MBINCompiler": "god-molecule-gta-nms-dec20/tools/MBINCompiler",
}

SHOW_SLOTS = {
    "god-molecule": {
        "gta6": ["Leonida city/buildings/cars/NPCs in nested-world scenes",
                 "Western Heart arena textures/lighting reference",
                 "character animation clips retargeted to Kevin/Cape/Pantera"],
        "nms": ["seeded planet generation tables -> planetgen tuning",
                "flora/fauna/ship scene meshes via NMSDK Blender import",
                "planet textures/materials for seeded worlds"],
    },
    "so-real": {
        "gta6": ["Leonida world: buildings at real placements, cars, NPCs",
                 "feminine walk/idle animation clips for cast",
                 "textures/lighting/weather/timecycle data"],
        "nms": ["seeded environment generation reference",
                "flora/ship meshes for off-world scenes if ordered"],
    },
}


def audit_workspace():
    exts = {".rpf": 0, ".rpf9": 0, ".xvd": 0, ".xvc": 0}
    gamedata, nmsarc = [], []
    for dirpath, dirnames, filenames in os.walk(WORKSPACE):
        dirnames[:] = [d for d in dirnames
                       if d not in (".hatch-browser", ".browsers",
                                    "node_modules", ".git")]
        if os.path.basename(dirpath) in ("GAMEDATA", "PCBANKS", "MACOSBANKS"):
            gamedata.append(dirpath)
        for f in filenames:
            lf = f.lower()
            for e in exts:
                if lf.endswith(e):
                    exts[e] += 1
            if lf.startswith("nmsarc.") and lf.endswith(".pak"):
                nmsarc.append(os.path.join(dirpath, f))
    return exts, gamedata, nmsarc


def check_gta6_root(path):
    if not path:
        return {"supplied": False}
    markers = {
        "game_scarlett_master.exe": os.path.isfile(
            os.path.join(path, "game_scarlett_master.exe")),
        "MicrosoftGame.Config": os.path.isfile(
            os.path.join(path, "MicrosoftGame.Config")),
        "rpf_archives": sorted(f for f in os.listdir(path)
                               if f.lower().endswith(".rpf"))[:20]
        if os.path.isdir(path) else [],
    }
    markers["supplied"] = True
    markers["readable_own_copy"] = bool(markers["rpf_archives"])
    return markers


def check_nms_root(path):
    if not path:
        return {"supplied": False}
    banks = [os.path.join(path, "GAMEDATA", "PCBANKS"),
             os.path.join(path, "GAMEDATA", "MACOSBANKS"),
             os.path.join(path, "PCBANKS")]
    found = {}
    for b in banks:
        if os.path.isdir(b):
            found[b] = sorted(f for f in os.listdir(b)
                              if f.lower().endswith(".pak"))[:20]
    return {"supplied": True, "banks": found,
            "readable_own_copy": bool(found)}


def main():
    exts, gamedata, nmsarc = audit_workspace()
    tools = {name: os.path.isdir(os.path.join(WORKSPACE, rel))
             for name, rel in TOOL_PATHS.items()}
    # tools pulled by this lane, if present
    for game in ("gta", "nms"):
        tdir = os.path.join(WORKSPACE, "game-files-pull-dec20", game, "tools")
        if os.path.isdir(tdir):
            for name in sorted(os.listdir(tdir)):
                tools[name] = True
    report = {
        "workspace_archive_counts": exts,
        "gamedata_dirs": gamedata,
        "nmsarc_pak_files": nmsarc,
        "tools_held": tools,
        "gta6_root": check_gta6_root(os.environ.get("GTA6_ROOT", "")),
        "nms_root": check_nms_root(os.environ.get("NMS_ROOT", "")),
        "show_slots": SHOW_SLOTS,
        "export_plan": [
            "GTA6: own-copy RPF9 -> SixNG/OpenVI export GLB (models, rigged "
            "characters, animation clips), PNG/DDS textures, map placements/"
            "collision/navmesh -> local-only exports/gta6/ -> wire slots above",
            "NMS: own-copy GAMEDATA/PCBANKS .pak -> HGPAKTool unpack -> "
            "MBINCompiler MBIN->MXML generation tables + NMSDK Blender scene "
            "import -> local-only exports/nms/ -> wire slots above",
            "Game-derived files never committed to repos; docs/manifests only",
        ],
    }
    print(json.dumps(report, indent=2))
    ready = (report["gta6_root"].get("readable_own_copy")
             or report["nms_root"].get("readable_own_copy"))
    print("\nREADY_TO_EXPORT" if ready else
          "\nNO_READABLE_OWN_COPY_YET: tools held, export plan wired, "
          "waiting on own-copy input folder(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
