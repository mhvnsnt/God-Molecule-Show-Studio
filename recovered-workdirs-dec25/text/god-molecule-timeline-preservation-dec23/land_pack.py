import subprocess,json,base64,os,hashlib,sys
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="production/timeline-preservation-dec23"
W=os.path.expanduser("~/workspace/god-molecule-timeline-preservation-dec23/pack")
files=["README.md","EPISODE_TIMELINE_REGISTRY.md","episode_timeline_registry.json","BIG_MEDIA_MANIFEST.json","LOCAL_ONLY_MANIFEST.json","MANIFEST.sha256"]
def gh(args,inp=None):
 r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
 if r.returncode: print("GH FAIL",args,r.stderr[:800]); sys.exit(1)
 return json.loads(r.stdout) if r.stdout.strip() else {}
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head before",head)
tree=[]
for f in files:
 data=open(f"{W}/{f}","rb").read()
 blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
 tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob["sha"]}); print(f,len(data),blob["sha"])
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"]); old=base64.b64decode(comms["content"]).decode()
entry=("\n## Dec 23 2026 full timeline preservation pack Ep1+Ep2 Muse Fringe\n"
"Owner: full timeline in repo, Ep1+Ep2 video/3D/rendering/engine editable studio, never lose it. "
f"Pack {BASE}/: README plain reopen/edit/re-render guide, EPISODE_TIMELINE_REGISTRY.md + episode_timeline_registry.json "
"(Ep1 coherent v2 254.0s 15 segments lines/subtitle cues, Ep2 72x5+50=410s chunks scenes/subtitle cues, dialogue, voice, rigs, worlds, render settings, repo builders/paths), "
"BIG_MEDIA_MANIFEST.json (finals/chunks/blends/GLBs/audio stems local-only, sha256+exact local paths+ffprobe, NOT claimed in repo), "
"LOCAL_ONLY_MANIFEST.json (107 small local-only text files hashed, NOT copied this pack, execution-risk check requires owner plain yes before copying that content into repo), MANIFEST.sha256. "
"Ep1 posted YouTube untouched. Ep2 Mars M2-01..30 + waiter W2-01..04 recordings still owed. Canon: Mars floating head no body, double Mars occasional only default one, square crops banned.\nSigned Muse Fringe.\n")
if "full timeline preservation pack Ep1+Ep2" not in old:
 blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode((old+entry).encode()).decode(),"encoding":"base64"}))
 tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob["sha"]}); print("AGENT_COMMS appended",blob["sha"])
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base_tree,"tree":tree}))
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"God Molecule full timeline preservation pack Ep1+Ep2 registry manifests README Dec23 Muse Fringe","tree":newtree["sha"],"parents":[head]}))
branch="timeline-preservation-dec23"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],input=json.dumps({"ref":f"refs/heads/{branch}","sha":commit["sha"]}),capture_output=True,text=True)
if r.returncode: gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],json.dumps({"title":"God Molecule full timeline preservation pack Ep1+Ep2 Dec23 Muse Fringe","head":branch,"base":"main","body":"Unified Ep1+Ep2 timeline registry, plain reopen/edit/re-render README, big-media + local-only manifests with sha256 and exact local paths. Big media and 107 local-only text files are NOT claimed in repo; see honest gaps in README. Ep1 posted untouched. Signed Muse Fringe."}))
print("PR",pr["number"],pr["html_url"],"commit",commit["sha"])
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"))
verify=gh([f"repos/{REPO}/git/ref/heads/main"]); print("origin/main",verify["object"]["sha"])
for f in files+["../../AGENT_COMMS.md"]:
 path=f"{BASE}/{f}" if not f.startswith(".") else "AGENT_COMMS.md"
 chk=gh([f"repos/{REPO}/contents/{path}?ref=main"]); print("READBACK",path,chk["sha"],chk["size"])
json.dump({"pr":pr["number"],"pr_url":pr["html_url"],"commit":commit["sha"],"merge_sha":merged.get("sha"),"origin_main":verify["object"]["sha"]},open(os.path.expanduser("~/workspace/god-molecule-timeline-preservation-dec23/land_result.json"),"w"),indent=1)
