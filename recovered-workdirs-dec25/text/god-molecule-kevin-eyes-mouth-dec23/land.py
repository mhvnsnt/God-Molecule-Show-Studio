import subprocess, json, base64, os, sys, glob
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/kevin-eyes-mouth-v2-dec23"
W=os.path.expanduser("~/workspace/god-molecule-kevin-eyes-mouth-dec23")
files=["KEVIN_EYES_MOUTH_V2_DEC23.md","audit_measure.py","build_v2.py","build_organs.py","render_v2.py",
"gates_v2.py","make_contact.py","report_v2.json","gates_v2.json","organ_registry.json",
"kevin_v2_additions.npz","kevin_v2_organs.npz"]+sorted(
 os.path.relpath(p,W) for p in glob.glob(f"{W}/proof/*") if os.path.isfile(p))
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode: print("GH FAIL",args,r.stderr[:600]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh([f"repos/{REPO}/git/ref/heads/main"]); head=ref["object"]["sha"]
commit=gh([f"repos/{REPO}/git/commits/{head}"]); base_tree=commit["tree"]["sha"]
print("main head",head)
import os.path
cache=json.load(open(f"{W}/blob_cache.json")) if os.path.exists(f"{W}/blob_cache.json") else {}
tree=[]
for f in files:
    data=open(f"{W}/{f}","rb").read()
    if f in cache: sha=cache[f]
    else:
        blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
                json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
        sha=blob["sha"]; cache[f]=sha; json.dump(cache,open(f"{W}/blob_cache.json","w"))
    tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":sha})
    print(f,len(data),sha[:8])
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
           json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
  json.dumps({"message":"Kevin eyes measured/seated + mouth aperture audit + GNM mouth + BP3D organs candidate v2 NOT APPROVED Dec23",
              "tree":newtree["sha"],"parents":[head]}))
branch="kevin-eyes-mouth-v2-dec23"
try:
    gh([f"repos/{REPO}/git/refs","-X","POST","--input","-"],json.dumps({"ref":f"refs/heads/{branch}","sha":newcommit["sha"]}))
except SystemExit:
    gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],json.dumps({"sha":newcommit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],json.dumps({"title":"Kevin eyes measured/seated + mouth audit + GNM mouth + BP3D organs v2 NOT APPROVED Dec23","head":branch,"base":"main","body":"Candidate v2 NOT APPROVED pending owner verdict. On static_v6_approved only; approved rig/Ep1/voice untouched. Audit+gates+proof in production/kevin-eyes-mouth-v2-dec23/."}))
print("PR",pr["number"],pr["html_url"],"commit",newcommit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],json.dumps({"merge_method":"merge"}))
print("MERGED",merged)
verify=gh([f"repos/{REPO}/git/ref/heads/main"])
print("origin/main",verify["object"]["sha"])
