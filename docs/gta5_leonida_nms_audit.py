#!/usr/bin/env python3
"""Audit GTA V / GTA VI Leonida / NMS inputs and print export plan.

Env: GTA5_ROOT (readable PC install), GTA6_ROOT (readable install),
NMS_ROOT (GAMEDATA/PCBANKS). Claims nothing not on disk.
"""
import os, glob, sys

def count(root, pats):
    if not root or not os.path.isdir(root):
        return None
    n = 0
    for p in pats:
        n += len(glob.glob(os.path.join(root, "**", p), recursive=True))
    return n

def main():
    g5, g6, nms = (os.environ.get(k) for k in ("GTA5_ROOT", "GTA6_ROOT", "NMS_ROOT"))
    r = count(g5, ["*.rpf"])
    print("GTA5:", "NO_READABLE_OWN_COPY_YET" if r is None else f"{r} .rpf archives",
          "-> CodeWalker/rpfd/OpenSix/openRAGE export models/vehicles/peds/anims/textures/map local-only")
    r = count(g6, ["*.rpf9", "*.rpf"])
    print("GTA6_LEONIDA:", "NO_READABLE_OWN_COPY_YET" if r is None else f"{r} archives",
          "-> OpenVI/openRAGE/forge9 export buildings/cars/textures/NPCs/weather local-only; Leonida layout stays map")
    r = count(nms, ["*.pak"])
    print("NMS:", "NO_GAMEDATA_YET" if r is None else f"{r} .pak files",
          "-> HGPAKTool+MBINCompiler generation tables tune planetgen local-only")
    print("Slots: God Molecule nested Leonida/Western Heart/seeded worlds; So Real Leonida cars/NPCs/textures/lighting/weather")
    return 0

if __name__ == "__main__":
    sys.exit(main())
