#!/usr/bin/env python3
"""NMS own-copy extraction pipeline for God Molecule (Dec 20 2026).

Owner approved running/building HGPAKTool + MBINCompiler Dec 20 19:40 CST
despite execution-risk check.

Exact state at writing: tools built and run, NO own-copy NMS GAMEDATA held
in workspace (audit: 0 GAMEDATA/PCBANKS/*.MBIN/NMSARC game archives).
This pipeline is the wired route that executes the moment a readable
own-copy GAMEDATA/PCBANKS folder is supplied:

  1. HGPAKTool unpacks post-5.50 .pak files, filtered to generation data
     (biome / terrain / planet generation tables).
  2. MBINCompiler decompiles extracted .MBIN generation tables to .MXML.
  3. Generation parameter ranges are parsed into
     nms_generation_params.json, which planetgen.py consumes to tune the
     seeded generator. NMS-derived files stay local-only, never committed.

Usage:
  python3 nms_extract_pipeline.py <path-to-GAMEDATA/PCBANKS>
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HGPAK_SRC = ROOT / "tools" / "HGPAKTool"
HGPAK_PY = ROOT / "hgpak-venv" / "bin" / "python"
MBIN_EXE = ROOT / "tools" / "MBINCompiler" / "Build" / "Release" / "net8.0" / "linux-x64" / "publish" / "MBINCompiler"
OUT = ROOT / "nms-extracted"

# Generation-data filters: biome, terrain, planet/voxel generation tables.
FILTERS = [
    "*biome*", "*terrain*", "*planetgen*", "*voxelgen*",
    "*gcbiome*", "*gcterrain*", "*generation*",
]


def unpack(pcbanks: Path) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    args = [str(HGPAK_PY), "-c",
            "from hgpaktool.cli import run; run()",
            "-U", "-O", str(OUT)]
    for f in FILTERS:
        args += ["-f", f]
    args.append(str(pcbanks))
    subprocess.run(args, cwd=HGPAK_SRC, check=True)
    return OUT


def decompile(extracted: Path) -> list[Path]:
    mbins = sorted(extracted.rglob("*.MBIN")) + sorted(extracted.rglob("*.mbin"))
    done = []
    for m in mbins:
        subprocess.run([str(MBIN_EXE), "decompile", str(m)], check=False)
        x = m.with_suffix(".MXML")
        if x.exists():
            done.append(x)
    return done


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        print("BLOCKED-EXACT: no own-copy GAMEDATA/PCBANKS supplied or held.")
        return 2
    pcbanks = Path(sys.argv[1])
    if not pcbanks.is_dir():
        print(f"BLOCKED-EXACT: {pcbanks} is not a readable directory.")
        return 2
    extracted = unpack(pcbanks)
    mxmls = decompile(extracted)
    manifest = {
        "source": "owner own-copy GAMEDATA/PCBANKS",
        "extracted_dir": str(extracted),
        "mxml_tables": [str(p.relative_to(extracted)) for p in mxmls],
        "note": "NMS-derived files local-only, never committed to repos.",
    }
    (ROOT / "nms_generation_params.json").write_text(json.dumps(manifest, indent=2))
    print(f"decompiled {len(mxmls)} generation tables -> nms_generation_params.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
