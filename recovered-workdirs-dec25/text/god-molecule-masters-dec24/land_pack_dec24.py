import subprocess,json,base64,os,sys,hashlib
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/timeline-preservation-dec23"
W=os.path.expanduser("~/workspace/god-molecule-masters-dec24")
def gh(args,inp=None):
 r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
 if r.returncode: print("GH FAIL",args,r.stderr[:1000]); sys.exit(1)
 return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(data):
 return gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head before",head,flush=True)
tree=[]; expect={}
# 107 local-only files
man=json.load(open(os.path.expanduser("~/workspace/god-molecule-timeline-preservation-dec23/pack/LOCAL_ONLY_MANIFEST.json")))
for f in man["files"]:
 data=open(os.path.expanduser(f["local_path"]),"rb").read()
 assert hashlib.sha256(data).hexdigest()==f["sha256"], f["local_path"]
 rel=f["local_path"].replace("~/workspace/","")
 path=f"{BASE}/local-only-files/{rel}"
 sha=blob(data); tree.append({"path":path,"mode":"100644","type":"blob","sha":sha}); expect[path]=(sha,len(data))
print("107 blobs done",flush=True)
for n in ["README.md","BIG_MEDIA_MANIFEST.json","LOCAL_ONLY_MANIFEST.json","MASTERS_RELEASE_MANIFEST.json","MANIFEST.sha256"]:
 data=open(f"{W}/pack-out/{n}","rb").read(); path=f"{BASE}/{n}"; sha=blob(data)
 tree.append({"path":path,"mode":"100644","type":"blob","sha":sha}); expect[path]=(sha,len(data)); print(n,len(data),sha,flush=True)
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"]); old=base64.b64decode(comms["content"]).decode()
entry=("\n## Dec 24 2026 107 timeline files copied + masters batch landed Muse Fringe\n"
"Owner plain yes Dec 24 00:23 CST: copy the 107 timeline files and land the masters batch. "
f"107/107 small timeline/edit/subtitle/script/builder text files (386,323 bytes, sha256 verified, secret screen 0 flagged 0 excluded) copied into {BASE}/local-only-files/ preserving workspace-relative structure. "
"Masters: 121 actual binaries, 1,425,387,935 bytes, landed as GitHub Release assets tag masters-2026-12-24 https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/tag/masters-2026-12-24 "
"(Ep1 coherent v2 + earlier Ep1 cuts, Ep2 full v3 jitterfix PR #144 NOT owner-approved + v2 full + earlier fulls/cuts, Ep2 v3/v2/dec21 chunks, prop blends/GLBs, cameo GLBs, curves npz, all 76 audio stems). "
"Route: release assets because git-lfs is not installed on this machine and Ep2 fulls exceed the 100MB git file limit; binaries are release assets, not git blobs in main. Every asset GitHub digest sha256 verified equal to local sha256 + size. "
f"Manifests updated in {BASE}/: MASTERS_RELEASE_MANIFEST.json (new), BIG_MEDIA_MANIFEST.json + LOCAL_ONLY_MANIFEST.json (landed status, repo paths, download URLs), README, MANIFEST.sha256. "
"Ep1 posted YouTube untouched. Merged/landed is not owner-approved; Ep2 v3 verdict pending. Mars M2 + waiter W2 recordings still owed.\nSigned Muse Fringe.\n")
if "107 timeline files copied + masters batch landed" not in old:
 sha=blob((old+entry).encode()); tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":sha}); expect["AGENT_COMMS.md"]=(sha,len((old+entry).encode()))
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base_tree,"tree":tree}))
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"God Molecule 107 timeline files copied + masters batch manifest Dec24 Muse Fringe","tree":newtree["sha"],"parents":[head]}))
branch="timeline-masters-dec24"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],input=json.dumps({"ref":f"refs/heads/{branch}","sha":commit["sha"]}),capture_output=True,text=True)
if r.returncode: gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],json.dumps({"title":"God Molecule 107 timeline files + masters batch landed Dec24 Muse Fringe","head":branch,"base":"main","body":"Owner plain yes Dec 24 00:23 CST. 107/107 timeline text files copied into production/timeline-preservation-dec23/local-only-files/ (386,323 bytes, sha256 verified, secret screen 0 flagged). 121 master binaries (1,425,387,935 bytes) landed as GitHub Release assets masters-2026-12-24, every asset digest sha256 verified; binaries are release assets, not git blobs. Manifests/README/AGENT_COMMS updated. Ep1 posted untouched. Landed is not owner-approved; Ep2 v3 verdict pending. Signed Muse Fringe."}))
print("PR",pr["number"],pr["html_url"],"commit",commit["sha"],flush=True)
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"),flush=True)
verify=gh([f"repos/{REPO}/git/ref/heads/main"]); main_sha=verify["object"]["sha"]; print("origin/main",main_sha,flush=True)
# readback: full tree recursive, check every expected path blob sha
tree_sha=gh([f"repos/{REPO}/git/commits/{main_sha}"])["tree"]["sha"]
full=gh([f"repos/{REPO}/git/trees/{tree_sha}?recursive=1"])
print("tree truncated",full.get("truncated"),"entries",len(full["tree"]),flush=True)
have={e["path"]:(e["sha"],e.get("size")) for e in full["tree"] if e["type"]=="blob"}
bad=[]
for path,(sha,size) in expect.items():
 if have.get(path)!=(sha,size): bad.append((path,have.get(path),(sha,size)))
print("READBACK expected",len(expect),"bad",bad[:10],"badcount",len(bad),flush=True)
json.dump({"pr":pr["number"],"pr_url":pr["html_url"],"commit":commit["sha"],"merge_sha":merged.get("sha"),"origin_main":main_sha,"readback_bad":bad,"expected_count":len(expect)},open(f"{W}/land_result.json","w"),indent=1)
sys.exit(1 if bad else 0)
