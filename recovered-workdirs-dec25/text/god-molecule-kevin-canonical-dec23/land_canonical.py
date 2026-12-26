import subprocess, json, base64, os, sys, glob, hashlib
REPO = "mhvnsnt/God-Molecule-Show-Studio"
BASE = "production/kevin-canonical-dec23"
W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
files = ["KEVIN_CANONICAL_DEC23.md", "KEVIN_CANONICAL.npz",
         "KEVIN_CANONICAL_MANIFEST.json", "build_canonical.py",
         "blender_bake.py", "blender_proof.py", "gates_only.py",
         "gates_canonical.json",
         "controllers/rig.py", "controllers/leg_anatomy.py",
         "controllers/clean_turn.py", "controllers/arm_anatomy.py",
         "controllers/render_fullanim.py",
         "proof/contact_canonical.jpg",
         "proof/canonical_rest.png", "proof/canonical_blink.png",
         "proof/canonical_talk.png", "proof/canonical_full.png"]
def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp,
                       capture_output=True, text=True)
    if r.returncode:
        print("GH FAIL", args, r.stderr[:800]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref = gh([f"repos/{REPO}/git/ref/heads/main"]); head = ref["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head", head)
tree = []; manifest = {}
for f in files:
    data = open(f"{W}/{f}", "rb").read()
    manifest[f] = {"bytes": len(data),
                   "sha256": hashlib.sha256(data).hexdigest()}
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(),
                          "encoding": "base64"}))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644",
                 "type": "blob", "sha": blob["sha"]})
    print(f, len(data), blob["sha"][:8], flush=True)
for big in ["KEVIN_CANONICAL.blend", "KEVIN_CANONICAL.glb"]:
    data = open(f"{W}/{big}", "rb").read()
    manifest[big] = {"bytes": len(data),
                     "sha256": hashlib.sha256(data).hexdigest(),
                     "local_active": True,
                     "rebuild": "blender -b --python blender_bake.py"}
man = json.dumps({"pack": BASE, "model": "KEVIN_CANONICAL APPROVED "
                  "blink v7 baked Dec23", "files": manifest},
                 indent=1).encode()
blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
          json.dumps({"content": base64.b64encode(man).decode(),
                      "encoding": "base64"}))
tree.append({"path": f"{BASE}/MANIFEST.json", "mode": "100644",
             "type": "blob", "sha": blob["sha"]})
comms = gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old = base64.b64decode(comms["content"]).decode()
entry = ("\n## Dec 23 2026 Kevin CANONICAL baked APPROVED blink v7 "
"Muse Fringe\nOwner 22:34 CST: blink v7 perfect, bake into his model "
"only, no regress broken models, all models blink+talk+all rigged "
"stuff, pushed merged main. DONE: production/kevin-canonical-dec23/ "
"KEVIN_CANONICAL.npz single baked Kevin 34 parts 710596 verts 53 "
"bones: approved v6 knee weights exact, aperture cut baked, blink "
"v7 lid sheets 3977/lid + skin delta, eyes v6 solver cornea "
"tearline socket rim, talk AA/OH/EE/MM/FV jaw teeth gums tongue "
"GNM sock palate uvula pharynx, expressions, interior brain skull "
"arteries hidden, controllers rig/leg/turn/arm/fullanim. Broken "
"EXCLUDED gate-checked: lid caps, old blink keys, old sock, "
"static_v2/v4/v5, painted eyes. Gates 16/16. Blend/GLB rebuilt by "
"blender_bake.py hashes in MANIFEST local-active size. THIS IS THE "
"ONLY KEVIN MODEL TO USE. Voice Kokoro locked. Ep1 untouched. "
"Double Mars occasional default one.\nSigned Muse Fringe.\n")
if "Kevin CANONICAL baked" not in old:
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode(
                  (old + entry).encode()).decode(),
                  "encoding": "base64"}))
    tree.append({"path": "AGENT_COMMS.md", "mode": "100644",
                 "type": "blob", "sha": blob["sha"]})
newtree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"],
    json.dumps({"message": "Kevin CANONICAL baked APPROVED blink v7 "
                "Dec23 one model blink talk all rigged Muse Fringe",
                "tree": newtree["sha"], "parents": [head]}))
branch = "kevin-canonical-dec23"
r = subprocess.run(["gh", "api", f"repos/{REPO}/git/refs", "-X", "POST",
                    "--input", "-"],
                   input=json.dumps({"ref": f"refs/heads/{branch}",
                                     "sha": newcommit["sha"]}),
                   capture_output=True, text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}", "-X", "PATCH",
        "--input", "-"],
       json.dumps({"sha": newcommit["sha"], "force": True}))
pr = gh([f"repos/{REPO}/pulls", "-X", "POST", "--input", "-"],
        json.dumps({"title": "Kevin CANONICAL baked APPROVED blink v7 "
                    "Dec23 Muse Fringe", "head": branch, "base": "main",
                    "body": "Owner approved blink v7 perfect 22:34 CST. "
                    "One baked Kevin model: blink+talk+expressions+"
                    "interior+controllers, broken predecessors "
                    "excluded gate-checked 16/16. Muse Fringe."}))
print("PR", pr["number"], pr["html_url"], "commit", newcommit["sha"])
merged = gh([f"repos/{REPO}/pulls/{pr['number']}/merge", "-X", "PUT",
             "--input", "-"], json.dumps({"merge_method": "merge"}))
print("MERGED", merged.get("merged"), merged.get("sha"))
verify = gh([f"repos/{REPO}/git/ref/heads/main"])
print("origin/main", verify["object"]["sha"])
chk = gh([f"repos/{REPO}/contents/{BASE}/KEVIN_CANONICAL_DEC23.md?ref=main"])
print("readback report sha", chk["sha"], "size", chk["size"])
chk2 = gh([f"repos/{REPO}/contents/{BASE}/KEVIN_CANONICAL.npz?ref=main"])
print("readback npz sha", chk2["sha"], "size", chk2["size"])
