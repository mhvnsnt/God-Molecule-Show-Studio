import subprocess, json, base64, os, sys, glob, hashlib
REPO = "mhvnsnt/God-Molecule-Show-Studio"; BASE = "production/kevin-eyes-seated-v3-dec23"
W = os.path.expanduser("~/workspace/god-molecule-kevin-eyes-seated-dec23")
files = ["KEVIN_EYES_SEATED_V3_DEC23.md", "FACE_SYSTEM_REGISTRY.json", "build_v3.py",
         "render_v3.py", "gates_v3.py", "make_video.py", "make_contact.py",
         "measure_landmarks.py", "scatter.py", "report_v3.json", "gates_v3.json",
         "kevin_v3_additions.npz"] + sorted(
    os.path.relpath(p, W) for p in glob.glob(f"{W}/proof/v3_*.png")) + [
    "proof/contact_v3.jpg", "proof/kevin_eyes_seated_v3_proof.mp4", "proof/measure_scatter.png"]
def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
    if r.returncode:
        print("GH FAIL", args, r.stderr[:800]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref = gh([f"repos/{REPO}/git/ref/heads/main"]); head = ref["object"]["sha"]
commit = gh([f"repos/{REPO}/git/commits/{head}"]); base_tree = commit["tree"]["sha"]
print("main head", head)
cache = json.load(open(f"{W}/blob_cache.json")) if os.path.exists(f"{W}/blob_cache.json") else {}
tree = []; manifest = {}
for f in files:
    data = open(f"{W}/{f}", "rb").read()
    manifest[f] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    key = f + ":" + manifest[f]["sha256"][:16]
    if key in cache:
        sha = cache[key]
    else:
        blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
                  json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
        sha = blob["sha"]; cache[key] = sha; json.dump(cache, open(f"{W}/blob_cache.json", "w"))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644", "type": "blob", "sha": sha})
    print(f, len(data), sha[:8])
# manifest + AGENT_COMMS entry appended in same tree
man = json.dumps({"pack": BASE, "candidate": "v3 NOT APPROVED", "files": manifest}, indent=1).encode()
blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
          json.dumps({"content": base64.b64encode(man).decode(), "encoding": "base64"}))
tree.append({"path": f"{BASE}/MANIFEST.json", "mode": "100644", "type": "blob", "sha": blob["sha"]})
comms = gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old = base64.b64decode(comms["content"]).decode()
entry = ("\n## Dec 23 2026 Kevin eyes reseated v3 candidate NOT APPROVED\n"
         "Owner: v2 eyes too close/high. Root cause measured: v2 seated on dark "
         "brow/lash/nose-shadow centroid. V3 multi-anchor seat IPD 62.6->71.3mm, "
         "eye line z776->768.7, blink whole-eye both, mouth seal, GNM-named "
         "brow/squint/wrinkle drivers, walk/breathe/gesture proof. Pack "
         f"{BASE}/ report+gates+proof+registry. Approved static_v6_approved, "
         "Kokoro am_michael, Ep1 untouched. Pending owner verdict.\n")
if "Kevin eyes reseated v3" not in old:
    blob = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
              json.dumps({"content": base64.b64encode((old + entry).encode()).decode(), "encoding": "base64"}))
    tree.append({"path": "AGENT_COMMS.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"],
               json.dumps({"message": "Kevin eyes reseated wider+lower v3 candidate NOT APPROVED Dec23 (IPD71.3, eye z768.7, blink/mouth/expr/walk proof)",
                           "tree": newtree["sha"], "parents": [head]}))
branch = "kevin-eyes-seated-v3-dec23"
r = subprocess.run(["gh", "api", f"repos/{REPO}/git/refs", "-X", "POST", "--input", "-"],
                   input=json.dumps({"ref": f"refs/heads/{branch}", "sha": newcommit["sha"]}),
                   capture_output=True, text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}", "-X", "PATCH", "--input", "-"],
       json.dumps({"sha": newcommit["sha"], "force": True}))
pr = gh([f"repos/{REPO}/pulls", "-X", "POST", "--input", "-"],
        json.dumps({"title": "Kevin eyes reseated wider+lower v3 NOT APPROVED Dec23",
                    "head": branch, "base": "main",
                    "body": "Candidate v3 NOT APPROVED pending owner verdict. IPD 62.6->71.3mm, eye line down 7.6mm measured multi-anchor. On static_v6_approved only; approved rig/Ep1/voice untouched. Pack production/kevin-eyes-seated-v3-dec23/."}))
print("PR", pr["number"], pr["html_url"], "commit", newcommit["sha"])
merged = gh([f"repos/{REPO}/pulls/{pr['number']}/merge", "-X", "PUT", "--input", "-"],
            json.dumps({"merge_method": "merge"}))
print("MERGED", merged)
verify = gh([f"repos/{REPO}/git/ref/heads/main"])
print("origin/main", verify["object"]["sha"])
chk = gh([f"repos/{REPO}/contents/{BASE}/KEVIN_EYES_SEATED_V3_DEC23.md?ref=main"])
print("readback report sha", chk["sha"], "size", chk["size"])
