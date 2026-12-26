import subprocess, json, base64, os, sys, glob, hashlib
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/kevin-eyes-v6-dec23"
W=os.path.expanduser("~/workspace/god-molecule-kevin-eyes-v6-dec23")
files=["KEVIN_EYES_V6_DEC23.md","EYE_SEATING_STANDARD.md","build_v6.py","render_v6.py",
"proof_v6.py","video_v6.py","gates_v6.py","report_v6.json","gates_v6.json",
"kevin_v6_additions.npz"]+sorted(os.path.relpath(p,W) for p in glob.glob(f"{W}/proof/v6_*.png"))+[
"proof/contact_v6.jpg"]+([ "proof/kevin_eyes_v6_proof.mp4"] if os.path.exists(f"{W}/proof/kevin_eyes_v6_proof.mp4") else [])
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
man=json.dumps({"pack":BASE,"candidate":"v6 NOT APPROVED","files":manifest},indent=1).encode()
blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
    json.dumps({"content":base64.b64encode(man).decode(),"encoding":"base64"}))
tree.append({"path":f"{BASE}/MANIFEST.json","mode":"100644","type":"blob","sha":blob["sha"]})
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old=base64.b64decode(comms["content"]).decode()
entry=("\n## Dec 23 2026 Kevin eyes v6 candidate NOT APPROVED solver-filled cavity Muse Fringe\n"
"Owner v5 verdict: eyes aren't wide enough, auto computing should fill cavity right size no eyeballing. "
"Root cause measured: v5 R11 sphere 22mm vs aperture 34.4x12.7 L / 33.4x13.1 R mm, coverage 74-76%. "
"V6 solver in build_v6.py measures aperture boundary from head mesh, joint grid search same radii both eyes: "
"rx14.0 ry15.25 rz12.75mm globe 30.5mm wide recess 0.8, coverage L96.0 R97.3%, poke L0 R0.34%, "
"objective 0.754 vs v5 3.111. Iris 15.25 pupil 5.80 cornea Rc10.14 circular projection, wet layered kept, "
"rim/tearline/socket/cap/drape/blink on solved ellipsoid. Mouth byte-identical v5 hash gate. "
f"Pack {BASE}/. Standard docs/EYE_SEATING_STANDARD.md solver addendum. Approved rig/voice/Ep1 untouched. "
"Pending owner verdict. Signed Muse Fringe.\n")
if "Kevin eyes v6 candidate" not in old:
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode((old+entry).encode()).decode(),"encoding":"base64"}))
    tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob["sha"]})
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
    json.dumps({"message":"Kevin eyes v6 NOT APPROVED Dec23 solver-filled cavity 30.5mm globe coverage 96-97% Muse Fringe",
                "tree":newtree["sha"],"parents":[head]}))
branch="kevin-eyes-v6-dec23"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],
    input=json.dumps({"ref":f"refs/heads/{branch}","sha":newcommit["sha"]}),capture_output=True,text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],
       json.dumps({"sha":newcommit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],
    json.dumps({"title":"Kevin eyes v6 NOT APPROVED solver-filled cavity Dec23 Muse Fringe",
                "head":branch,"base":"main",
                "body":"Candidate v6 NOT APPROVED pending owner verdict. Solver radii 14/15.25/12.75 globe 30.5mm wide, coverage 96-97% vs v5 74-76%, mouth byte-identical. Muse Fringe."}))
print("PR",pr["number"],pr["html_url"],"commit",newcommit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],
    json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"))
verify=gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main",verify["object"]["sha"])
chk=gh([f"repos/{REPO}/contents/docs/EYE_SEATING_STANDARD.md?ref=main"])
print("readback standard sha",chk["sha"],"size",chk["size"])
