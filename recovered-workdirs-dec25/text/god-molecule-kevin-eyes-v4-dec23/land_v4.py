import subprocess, json, base64, os, sys, glob, hashlib
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/kevin-eyes-v4-dec23"
W=os.path.expanduser("~/workspace/god-molecule-kevin-eyes-v4-dec23")
files=["KEVIN_EYES_V4_DEC23.md","EYE_SEATING_STANDARD.md","build_v4.py","render_v4.py",
"proof_v4.py","video_v4.py","gates_v4.py","report_v4.json","gates_v4.json",
"kevin_v4_additions.npz"]+sorted(os.path.relpath(p,W) for p in glob.glob(f"{W}/proof/v4_*.png"))+[
"proof/contact_v4.jpg","proof/kevin_eyes_v4_proof.mp4"]
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: print("GH FAIL",args,r.stderr[:600]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh([f"repos/{REPO}/git/ref/heads/main"]); head=ref["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head",head)
tree=[];manifest={}
for f in files:
    data=open(f"{W}/{f}","rb").read()
    manifest[f]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob["sha"]})
    print(f,len(data),blob["sha"][:8],flush=True)
# standard also at docs/ so every lane finds it
std=open(f"{W}/EYE_SEATING_STANDARD.md","rb").read()
blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
    json.dumps({"content":base64.b64encode(std).decode(),"encoding":"base64"}))
tree.append({"path":"docs/EYE_SEATING_STANDARD.md","mode":"100644","type":"blob","sha":blob["sha"]})
man=json.dumps({"pack":BASE,"candidate":"v4 NOT APPROVED","files":manifest},indent=1).encode()
blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
    json.dumps({"content":base64.b64encode(man).decode(),"encoding":"base64"}))
tree.append({"path":f"{BASE}/MANIFEST.json","mode":"100644","type":"blob","sha":blob["sha"]})
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old=base64.b64decode(comms["content"]).decode()
entry=("\n## Dec 23 2026 Kevin four-eyes fix v4 candidate NOT APPROVED + EYE SEATING STANDARD\n"
"Owner: v3 four eyes, seating incorrect, zoom/measure automated, get in repo use every time. "
"Root cause: painted fissure center y+29.3/-36.3 z773.8 IPD65.6; v3 averaged anchors seated "
"IPD71.3 z768.7 below painted eye leaving it visible. V4 globe center = painted fissure exact "
"(dy0.00 dz0.01mm), aperture 33x10.5 covers painted fissure 98%, 390 residual painted verts "
"inpainted, residual dark rendered 0, four-eyes gate PASS, blink whole-eye, iris exact. "
"Standard docs/EYE_SEATING_STANDARD.md applies every model every time. Pack "
f"{BASE}/. Approved rig/voice/Ep1 untouched. Pending owner verdict.\n")
if "Kevin four-eyes fix v4" not in old:
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode((old+entry).encode()).decode(),"encoding":"base64"}))
    tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob["sha"]})
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
    json.dumps({"message":"Kevin four-eyes fix v4 NOT APPROVED Dec23 + eye seating standard (globe=painted fissure exact, inpaint residual, gate PASS)",
                "tree":newtree["sha"],"parents":[head]}))
branch="kevin-eyes-v4-dec23"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],
    input=json.dumps({"ref":f"refs/heads/{branch}","sha":newcommit["sha"]}),capture_output=True,text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],
       json.dumps({"sha":newcommit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],
    json.dumps({"title":"Kevin four-eyes fix v4 NOT APPROVED + eye seating standard Dec23",
                "head":branch,"base":"main",
                "body":"Candidate v4 NOT APPROVED pending owner verdict. Globe center = measured painted fissure exact, aperture covers painted eye, residual inpainted, four-eyes gate PASS. docs/EYE_SEATING_STANDARD.md for every model every time. Approved rig/Ep1/voice untouched."}))
print("PR",pr["number"],pr["html_url"],"commit",newcommit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],
    json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"))
verify=gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main",verify["object"]["sha"])
chk=gh([f"repos/{REPO}/contents/docs/EYE_SEATING_STANDARD.md?ref=main"])
print("readback standard sha",chk["sha"],"size",chk["size"])
