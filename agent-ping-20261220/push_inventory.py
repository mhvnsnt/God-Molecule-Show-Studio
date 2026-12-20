#!/usr/bin/env python3
import base64, json, sys, time, urllib.request, urllib.error, os
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/God-Molecule-Show-Studio"; BRANCH="cape-ep01-actual-material-20261220"
LOCAL=os.path.expanduser("~/workspace/agent-ping-god-molecule-20261220/cape-ep01-actual-material.md")
DEST="agent-ping-20261220/cape-ep01-actual-material.md"
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect")
def call(m,p,payload=None):
    data=json.dumps(payload).encode() if payload else None
    req=urllib.request.Request("https://api.github.com"+p,data=data,method=m)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28"); req.add_header("User-Agent","Muse-GitHub-Api")
    if data: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NR()).open(req,timeout=60) as r:
            b=r.read(); return r.status, json.loads(b.decode()) if b else {}
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")
s,main=call("GET",f"/repos/{REPO}/branches/main"); print("main",main["commit"]["sha"])
s,r=call("GET",f"/repos/{REPO}/contents/{DEST}?ref=main")
if s==200:
    print("already",r["size"],r["sha"]); sys.exit(0)
s,r=call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BRANCH}","sha":main["commit"]["sha"]}); print("branch",s)
content=open(LOCAL,"rb").read()
s,r=call("PUT",f"/repos/{REPO}/contents/{DEST}",{"message":"Cape EP01 actual storyboard material inventory 2026-12-20, additions only","content":base64.b64encode(content).decode(),"branch":BRANCH})
print("put",s,r.get("content",{}).get("size"),r.get("content",{}).get("sha")); assert s in (200,201)
size,blob=r["content"]["size"],r["content"]["sha"]
s,pr=call("POST",f"/repos/{REPO}/pulls",{"title":"Cape EP01 actual storyboard material inventory","head":BRANCH,"base":"main","body":"All local work for this repo into repo, PR-only, additions only 0 deletions, verify main size+SHA."})
print("pr",s,pr.get("number")); num=pr["number"]
s,files=call("GET",f"/repos/{REPO}/pulls/{num}/files"); print([(f["filename"],f["additions"],f["deletions"]) for f in files]); assert all(f["deletions"]==0 for f in files)
for i in range(10):
    s,pr=call("GET",f"/repos/{REPO}/pulls/{num}"); print("mergeable",pr.get("mergeable"),pr.get("mergeable_state"))
    if pr.get("mergeable") is not None: break
    time.sleep(3)
assert pr.get("mergeable")
s,m=call("PUT",f"/repos/{REPO}/pulls/{num}/merge",{"merge_method":"merge"}); print("merge",s,m); assert m.get("merged")
s,f=call("GET",f"/repos/{REPO}/contents/{DEST}?ref=main"); print("verify",s,f.get("size"),f.get("sha"),size,blob); assert f["size"]==size and f["sha"]==blob
print(json.dumps({"pr":num,"merge_sha":m["sha"],"size":size,"blob":blob}))
