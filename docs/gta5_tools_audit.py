#!/usr/bin/env python3
"""Audit readable GTA V own-copy input + built tool state. No game files shipped."""
import os, pathlib
roots = [os.environ.get("GTA5_ROOT"), str(pathlib.Path.home()/"workspace/gta5-pull-dec20")]
found=[]
for r in roots:
    if not r: continue
    p=pathlib.Path(r)
    if p.exists():
        for pat in ("*.rpf","GTA5*.exe","*.rpf9"):
            found += [str(x) for x in p.rglob(pat) if "tools" not in x.parts]
print("READABLE_GTA5_ARCHIVES", len(found))
for f in found[:20]: print(f)
print("STATE", "READY_EXPORT" if found else "NO_READABLE_OWN_COPY_YET")
print("SLOTS GodMolecule: Leonida-labelled GTA V reference city/vehicles/peds/anims/textures local-only")
print("SLOTS SoReal: GTA V city/cars/NPCs/clips/textures local-only, never claimed Leonida/GTA VI")
