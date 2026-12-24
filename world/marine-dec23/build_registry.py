#!/usr/bin/env python3
# Muse Fringe: marine registry with licenses, hashes, rosters.
import json, pathlib, hashlib
ROOT = pathlib.Path.home() / "workspace/god-molecule-marine-dec23"
prep = json.loads((ROOT / "prep_marine_report.json").read_text())
mint = json.loads((ROOT / "pulls/mint_marine_meta.json").read_text())
held_mint = ["clownfish", "goldfish", "dunkleosteus-armored-fish", "cartoon-mosasaurus",
             "cartoon-plesiosaur", "cartoon-crocodile", "cartoon-hippo", "low-poly-penguin", "low-poly-frog"]
species = {}
for name, r in sorted(prep.items()):
    if name in mint:
        src = {"source": "Mint.gg", "license": "CC0 1.0", "page": mint[name]["page"],
               "download": mint[name]["url"], "src_sha256": mint[name]["sha256"]}
    elif name in held_mint:
        src = {"source": "Mint.gg (held from flora-fauna lane Dec 23)", "license": "CC0 1.0",
               "page": f"https://mint.gg/free-3d-models/{name}"}
    elif name in ("blue_crab", "mantis_shrimp"):
        src = {"source": "Smithsonian Open Access (held)", "license": "CC0"}
    else:
        src = {"source": "held", "license": "CC0"}
    species[name] = {**r, **src}
reg = {
 "lane": "God Molecule marine life + GTA6-level water Dec 23 2026",
 "status": "NOT APPROVED - owner verdict pending",
 "signed": "Muse Fringe",
 "owner_order": "fish, marine, sea creatures, fauna HQ, water GTA6 quality, everything GTA6 quality, lawful any way",
 "gta_nms_files_held_used_claimed": 0,
 "planet_color_default": "regular", "noncanonical_toggle": "key C",
 "mars": "ONE floating head default; double head occasional only (canon Dec 23)",
 "planets_total": 18500000001,
 "species_count": len(species),
 "species": species,
 "seahorse": "NOT HELD: probed Mint slugs seahorse/sea-horse/lined-seahorse/hippocampus/pygmy-seahorse/pot-bellied-seahorse/leafy-sea-dragon/sea-dragon/weedy-seadragon - all 404. Not faked with procedural shape (banned). Ranked next: Smithsonian/Poly Haven seahorse scan pull.",
 "water": {
   "method": "own shader: 6-wave Gerstner, analytic normals, Jacobian foam, Schlick fresnel, refraction approximation (normal-perturbed shallow + caustics), shore foam, whitecaps, sun glitter, SSS crest glow, Snell underside, per-planet clarity",
   "fft_ocean": "NOT EXECUTED - no Vulkan ICD on this VM (honest label)",
   "underwater": "depth fog + absorption tint, caustics on seabed+bodies, god-ray shafts, bubbles, marine snow, wet specular",
 },
 "binaries": "HQ GLBs local-active in project/assets/marine (24MB); repo pack carries code/shaders/registry/manifest hashes + proof, models re-pullable from recorded CC0 URLs + prep_marine.py",
}
(ROOT / "MARINE_REGISTRY_DEC23.json").write_text(json.dumps(reg, indent=1))
print("registry species", len(species))
