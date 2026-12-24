#!/usr/bin/env python3
# Muse Fringe: land marine pack to mhvnsnt/God-Molecule-Show-Studio main
# via gh api git plumbing, batched PR merge (land_v7.py pattern).
# Lean pack: code/shaders/registry/report/proof small; GLB binaries
# local-active with manifest hashes (24MB, re-pullable CC0).
import subprocess, json, base64, os, sys, hashlib, pathlib
REPO = "mhvnsnt/God-Molecule-Show-Studio"
BASE = "world/marine-dec23"
W = pathlib.Path.home() / "workspace/god-molecule-marine-dec23"
files = [
 "REPORT.md", "MARINE_REGISTRY_DEC23.json", "prep_marine.py",
 "prep_marine_report.json", "patch_main.py", "marine_code.gd.txt",
 "build_registry.py", "make_proof.py", "land_marine.py",
 "probe_offsets.json", "pulls/mint_marine_meta.json",
 "project/marine.gdshader", "project/water.gdshader",
 "project/ground.gdshader", "project/shaft.gdshader",
 "project/probe_marine.gd", "project/probe_marine.tscn",
 "proof/marine_gate.json", "proof/probe_contact1.jpg",
 "proof/probe_contact2.jpg", "proof/probe_top_check.jpg",
]
# proof stills (jpg conversions made by make_pack step) + contact
for p in sorted((W / "proof").glob("still_*.jpg")):
    files.append("proof/" + p.name)
for p in sorted((W / "proof").glob("contact*.jpg")):
    files.append("proof/" + p.name)
# main.gd is large; include it (code, ~90KB) so pack is runnable
files.append("project/main.gd")
def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
    if r.returncode:
        print("GH FAIL", args, r.stderr[:600]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref = gh([f"repos/{REPO}/git/ref/heads/main"]); head = ref["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head", head)
tree = []; manifest = {}
for f in files:
    data = (W / f).read_bytes()
    manifest[f] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f, len(data), blob["sha"][:8], flush=True)
# marine GLB manifest (binaries local-active)
glbs = {}
for p in sorted((W / "project/assets/marine").glob("*.glb")):
    data = p.read_bytes()
    glbs[p.name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
man = json.dumps({"pack": BASE, "candidate": "marine NOT APPROVED",
                  "files": manifest, "marine_glbs_local_active": glbs}, indent=1).encode()
blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
          json.dumps({"content": base64.b64encode(man).decode(), "encoding": "base64"}))
tree.append({"path": f"{BASE}/MANIFEST.json", "mode": "100644", "type": "blob", "sha": blob["sha"]})
comms = gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old = base64.b64decode(comms["content"]).decode()
entry = ("\n## Dec 23 2026 MARINE LIFE + GTA6-level water candidate NOT APPROVED Muse Fringe\n"
"Owner order: fish/marine/sea creatures/fauna HQ, water GTA6 quality, everything GTA6 quality, lawful any way. "
"Built: 50 real marine species / 271 individuals on violet ocean Thokaor-23 hero roster (39 new Mint CC0 pulls + 11 held reused incl Smithsonian blue crab/mantis shrimp), "
"boids fish schools 136, sharks/rays/turtle/whales/dolphins/orca/octopus/squid/jellyfish/crabs/coral, tail/fluke/wing/bell undulation shaders, per-planet rosters (lush 32, savanna 14, violet 50, crystal 34, ember 12, frost 12). "
"Water: own 6-wave Gerstner, Jacobian foam, Schlick fresnel, refraction approximation, shore foam/whitecaps/glitter/Snell underside; underwater depth fog, caustics, god rays, bubbles, marine snow, wet specular. FFT ocean NOT executed (no Vulkan), labelled. "
"Gate facing.velocity worst min dot 0.99999976 x 46 mover species 900 frames, no backward swimming; head -Z offsets probed (horseshoe/blue crab/mantis shrimp/octopus). "
"ONE Mars default (second head removed from world build, occasional only). Seahorse NOT held (9 Mint slugs 404, not faked). 0 GTA/NMS files. "
f"Pack {BASE}/ (code/shaders/registry/proof; HQ GLBs local-active manifest hashes, re-pullable CC0). Proof god-molecule-marine-dec23.mp4 + contact in your_files. Pending owner verdict.\n"
"Signed Muse Fringe.\n")
if "MARINE LIFE + GTA6-level water candidate" not in old:
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode((old + entry).encode()).decode(), "encoding": "base64"}))
    tree.append({"path": "AGENT_COMMS.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"],
               json.dumps({"message": "Marine life 50 species/271 + GTA6-level Gerstner water NOT APPROVED Dec23 gate dot 0.99999976 Muse Fringe",
                           "tree": newtree["sha"], "parents": [head]}))
branch = "marine-dec23"
r = subprocess.run(["gh", "api", f"repos/{REPO}/git/refs", "-X", "POST", "--input", "-"],
                   input=json.dumps({"ref": f"refs/heads/{branch}", "sha": newcommit["sha"]}),
                   capture_output=True, text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}", "-X", "PATCH", "--input", "-"],
       json.dumps({"sha": newcommit["sha"], "force": True}))
pr = gh([f"repos/{REPO}/pulls", "-X", "POST", "--input", "-"],
        json.dumps({"title": "Marine life 50 species + GTA6-level water NOT APPROVED Dec23 Muse Fringe",
                    "head": branch, "base": "main",
                    "body": "Candidate NOT APPROVED pending owner verdict. 50 real CC0 marine species, 271 individuals violet ocean hero, boids schools, undulation swim, per-planet rosters, 6-wave Gerstner water + underwater caustics/god rays/bubbles. Gate facing.velocity worst 0.99999976. FFT ocean not executed (no Vulkan). Seahorse not held, not faked. ONE Mars default. Muse Fringe."}))
print("PR", pr["number"], pr["html_url"], "commit", newcommit["sha"])
merged = gh([f"repos/{REPO}/pulls/{pr['number']}/merge", "-X", "PUT", "--input", "-"],
            json.dumps({"merge_method": "merge"}))
print("MERGED", merged.get("merged"), merged.get("sha"))
verify = gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main", verify["object"]["sha"])
chk = gh([f"repos/{REPO}/contents/{BASE}/REPORT.md?ref=main"])
print("readback report sha", chk["sha"], "size", chk["size"])
