import subprocess, json, base64, os, sys, glob, hashlib
REPO = "mhvnsnt/God-Molecule-Show-Studio"; BASE = "production/kevin-blink-v7-dec23"
W = os.path.expanduser("~/workspace/god-molecule-kevin-blink-v7-dec23")
files = ["KEVIN_BLINK_V7_DEC23.md", "build_v7.py", "render_v7.py", "proof_v7.py",
         "gates_v7.py", "video_v7.py", "land_v7.py", "report_v7.json", "gates_v7.json", "kevin_v7_additions.npz"] + \
        sorted(os.path.relpath(p, W) for p in glob.glob(f"{W}/proof/v7_*.png")) + \
        ["proof/contact_v7.jpg"]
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
    data = open(f"{W}/{f}", "rb").read()
    manifest[f] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f, len(data), blob["sha"][:8], flush=True)
man = json.dumps({"pack": BASE, "candidate": "v7 NOT APPROVED", "files": manifest}, indent=1).encode()
blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
          json.dumps({"content": base64.b64encode(man).decode(), "encoding": "base64"}))
tree.append({"path": f"{BASE}/MANIFEST.json", "mode": "100644", "type": "blob", "sha": blob["sha"]})
comms = gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old = base64.b64decode(comms["content"]).decode()
entry = ("\n## Dec 23 2026 Kevin blink v7 candidate NOT APPROVED smooth industry lid Muse Fringe\n"
"Owner v6 verdict: blink glitchy deformed mesh topology low quality. Root causes measured: lid cap "
"225 verts flat tone popped in blink>0.02 unsynced curves, skin delta clipped gaussian max travel "
"18.3mm edge strain p95 2.51 neighbor discontinuity p95 7.0mm, tearline pop at 0.6, flat-shaded proof. "
"V7: parametric lid sheet 3977 verts/lid always present margin almond-to-seam on ellipsoid offset fold "
"crease skin-sampled color smooth normals, lower lid rise, C2 anchored skin delta graph-Laplacian "
"smoothed over head topology travel 4.0mm strain p95 0.18 neighbor diff p95 0.58mm, smooth rim, "
"continuous tearline fade, eased timing, smooth-shaded head. Mouth/eyes/cornea byte-identical v6. "
f"Pack {BASE}/. Approved rig/voice/Ep1 untouched. Pending owner verdict.\n"
"## Dec 23 2026 CANON LOCK double Mars occasional only Muse Fringe\n"
"Owner 21:51 CST: double Mars head feature NOT always, NOT every scene/world, occasional only. "
"DEFAULT IS ONE MARS. Second background head stays feature when moment calls (thought projection, "
"circular faded gradient ombre distant), never default in scenes/worlds/proofs. All lanes apply.\n"
"Signed Muse Fringe.\n")
if "Kevin blink v7 candidate" not in old:
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode((old + entry).encode()).decode(), "encoding": "base64"}))
    tree.append({"path": "AGENT_COMMS.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"],
               json.dumps({"message": "Kevin blink v7 NOT APPROVED Dec23 smooth parametric lid strain 2.51->0.18 + double Mars occasional canon lock Muse Fringe",
                           "tree": newtree["sha"], "parents": [head]}))
branch = "kevin-blink-v7-dec23"
r = subprocess.run(["gh", "api", f"repos/{REPO}/git/refs", "-X", "POST", "--input", "-"],
                   input=json.dumps({"ref": f"refs/heads/{branch}", "sha": newcommit["sha"]}),
                   capture_output=True, text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}", "-X", "PATCH", "--input", "-"],
       json.dumps({"sha": newcommit["sha"], "force": True}))
pr = gh([f"repos/{REPO}/pulls", "-X", "POST", "--input", "-"],
        json.dumps({"title": "Kevin blink v7 NOT APPROVED smooth lid Dec23 Muse Fringe",
                    "head": branch, "base": "main",
                    "body": "Candidate v7 NOT APPROVED pending owner verdict. Parametric lid sheet 3977 verts/lid, strain p95 2.51->0.18, neighbor diff 7.0->0.58mm, mouth byte-identical. Canon lock: double Mars occasional only, default one Mars. Muse Fringe."}))
print("PR", pr["number"], pr["html_url"], "commit", newcommit["sha"])
merged = gh([f"repos/{REPO}/pulls/{pr['number']}/merge", "-X", "PUT", "--input", "-"],
            json.dumps({"merge_method": "merge"}))
print("MERGED", merged.get("merged"), merged.get("sha"))
verify = gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main", verify["object"]["sha"])
chk = gh([f"repos/{REPO}/contents/{BASE}/KEVIN_BLINK_V7_DEC23.md?ref=main"])
print("readback report sha", chk["sha"], "size", chk["size"])
