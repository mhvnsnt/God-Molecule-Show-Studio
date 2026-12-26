import subprocess, json, base64, os, sys
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/kevin-face-interior-dec23"
W=os.path.expanduser("~/workspace/god-molecule-kevin-face-dec23")
files=["KEVIN_FACE_CANDIDATE_DEC23.md","audit.json","gates.json","build_candidate.py","blender_render.py","gates_only.py","make_contact.py","kevin_face_candidate_additions.npz",
"proof/01_rest.png","proof/02_blink.png","proof/03_talk.png","proof/04_eye_close.png","proof/05_mouth_interior.png","proof/06_cutaway.png","proof/07_walk.png","proof/contact.jpg","proof/kevin_face_candidate_proof.mp4"]
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode: print("GH FAIL",args,r.stderr[:500]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh([f"repos/{REPO}/git/ref/heads/main"]); head=ref["object"]["sha"]
commit=gh([f"repos/{REPO}/git/commits/{head}"]); base_tree=commit["tree"]["sha"]
print("main head",head)
tree=[]
for f in files:
    data=open(f"{W}/{f}","rb").read()
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"], json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob["sha"]})
    print(f,len(data),blob["sha"][:8])
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"], json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"], json.dumps({"message":"Kevin face audit + interior anatomy candidate NOT APPROVED Dec23 (on static_v6_approved, Ep1 untouched)","tree":newtree["sha"],"parents":[head]}))
branch="kevin-face-interior-dec23"
try:
    gh([f"repos/{REPO}/git/refs","-X","POST","--input","-"], json.dumps({"ref":f"refs/heads/{branch}","sha":newcommit["sha"]}))
except SystemExit:
    gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"], json.dumps({"sha":newcommit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"], json.dumps({"title":"Kevin face audit + interior anatomy candidate NOT APPROVED Dec23","head":branch,"base":"main","body":"Candidate on static_v6_approved only; approved rig/Ep1/voice untouched. Audit+gates+proof in production/kevin-face-interior-dec23/. NOT APPROVED pending owner verdict."}))
print("PR",pr["number"],pr["html_url"],"commit",newcommit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"], json.dumps({"merge_method":"merge"}))
print("MERGED",merged)
