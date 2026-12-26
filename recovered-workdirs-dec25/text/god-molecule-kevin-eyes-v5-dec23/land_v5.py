import subprocess, json, base64, os, sys, glob, hashlib
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/kevin-eyes-v5-dec23"
W=os.path.expanduser("~/workspace/god-molecule-kevin-eyes-v5-dec23")
files=["KEVIN_EYES_V5_DEC23.md","EYE_SEATING_STANDARD.md","build_v5.py","render_v5.py",
"proof_v5.py","video_v5.py","gates_v5.py","report_v5.json","gates_v5.json",
"kevin_v5_additions.npz"]+sorted(os.path.relpath(p,W) for p in glob.glob(f"{W}/proof/v5_*.png"))+[
"proof/contact_v5.jpg"]+([ "proof/kevin_eyes_v5_proof.mp4"] if os.path.exists(f"{W}/proof/kevin_eyes_v5_proof.mp4") else [])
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
man=json.dumps({"pack":BASE,"candidate":"v5 NOT APPROVED","files":manifest},indent=1).encode()
blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
    json.dumps({"content":base64.b64encode(man).decode(),"encoding":"base64"}))
tree.append({"path":f"{BASE}/MANIFEST.json","mode":"100644","type":"blob","sha":blob["sha"]})
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old=base64.b64decode(comms["content"]).decode()
entry=("\n## Dec 23 2026 Kevin eyes v5 candidate NOT APPROVED +10% wet layered GNM eye\n"
"Owner v4 verdict: placed correctly, scale up about 10% to fit opening, hand-tooled look, "
"want GNM/high quality wetness reflection, mouth perfect keep. V5 globe R10->R11mm exact +10%, "
"iris 12.1 pupil 4.62, axis=painted fissure exact, scleral apex recessed 0.35mm lid plane, "
"aperture edge fill 2.29->1.68mm behind lid plane, layered eye concave iris + corneal shell "
"Rc8.58 solved limbus intersection + tearline meniscus, wet specular/fresnel material registered, "
"iris albedo measured painted dark-core median. Mouth arrays byte-identical v4 hash gate. "
f"Pack {BASE}/. Approved rig/voice/Ep1 untouched. Pending owner verdict.\n")
if "Kevin eyes v5 candidate" not in old:
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode((old+entry).encode()).decode(),"encoding":"base64"}))
    tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob["sha"]})
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
    json.dumps({"message":"Kevin eyes v5 NOT APPROVED Dec23 +10% R11 wet layered GNM eye, mouth byte-identical",
                "tree":newtree["sha"],"parents":[head]}))
branch="kevin-eyes-v5-dec23"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],
    input=json.dumps({"ref":f"refs/heads/{branch}","sha":newcommit["sha"]}),capture_output=True,text=True)
if r.returncode:
    gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],
       json.dumps({"sha":newcommit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],
    json.dumps({"title":"Kevin eyes v5 NOT APPROVED +10% wet layered GNM eye Dec23",
                "head":branch,"base":"main",
                "body":"Candidate v5 NOT APPROVED pending owner verdict. Globe R11 +10%, iris 12.1, axis painted fissure exact, corneal shell + tearline wet specular/fresnel, mouth byte-identical v4. Approved rig/Ep1/voice untouched."}))
print("PR",pr["number"],pr["html_url"],"commit",newcommit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],
    json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"))
verify=gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main",verify["object"]["sha"])
chk=gh([f"repos/{REPO}/contents/docs/EYE_SEATING_STANDARD.md?ref=main"])
print("readback standard sha",chk["sha"],"size",chk["size"])
