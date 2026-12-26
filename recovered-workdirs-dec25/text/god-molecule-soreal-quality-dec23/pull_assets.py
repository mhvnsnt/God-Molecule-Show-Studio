#!/usr/bin/env python3
"""Pull Poly Haven CC0 assets (So Real v15-v17 quality route) MD5-verified.
HDRI sky + scanned nature props. No character models, no GTA/NMS."""
import hashlib, json, os, urllib.request

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project", "assets")
HDR = {"User-Agent": "GodMolecule-quality/1.0"}

def get_json(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=60))

def fetch(url, dest, md5):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and hashlib.md5(open(dest, "rb").read()).hexdigest() == md5:
        print("cached", dest); return os.path.getsize(dest)
    data = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=300).read()
    got = hashlib.md5(data).hexdigest()
    assert got == md5, f"md5 mismatch {dest} {got} != {md5}"
    open(dest, "wb").write(data)
    print("pulled", dest, len(data))
    return len(data)

manifest = []
# 1) HDRI sky 2k (same slug So Real v17 wired)
slug = "kloofendal_48d_partly_cloudy_puresky"
d = get_json(f"https://api.polyhaven.com/files/{slug}")
e = d["hdri"]["2k"]["hdr"]
dest = os.path.join(BASE, "sky_hdri_2k.hdr")
n = fetch(e["url"], dest, e["md5"])
manifest.append({"slug": slug, "kind": "hdri_2k", "file": "assets/sky_hdri_2k.hdr", "bytes": n, "md5": e["md5"], "license": "CC0-1.0 Poly Haven"})

# 2) Scanned nature props 1k glTF (+bin+textures via include)
for slug in ["fern_02", "grass_medium_01", "rock_moss_set_01", "dead_tree_trunk_02"]:
    d = get_json(f"https://api.polyhaven.com/files/{slug}")
    g = d["gltf"]["1k"]["gltf"]
    outdir = os.path.join(BASE, slug)
    total = fetch(g["url"], os.path.join(outdir, f"{slug}_1k.gltf"), g["md5"])
    files = [f"{slug}_1k.gltf"]
    for rel, inc in g.get("include", {}).items():
        total += fetch(inc["url"], os.path.join(outdir, rel), inc["md5"])
        files.append(rel)
    manifest.append({"slug": slug, "kind": "model_gltf_1k", "dir": f"assets/{slug}", "files": files,
                     "bytes": total, "license": "CC0-1.0 Poly Haven"})
    print(slug, total, files)

json.dump(manifest, open(os.path.join(os.path.dirname(BASE), "..", "pull_manifest.json"), "w"), indent=1)
print("TOTAL", sum(m["bytes"] for m in manifest))
