import subprocess,json,base64,os,sys,hashlib
REPO="mhvnsnt/God-Molecule-Show-Studio"; BASE="docs/studio-pipeline-audit-dec23"
W=os.path.expanduser("~/workspace/god-molecule-studio-audit-dec23")
files=[("STUDIO_PIPELINE_MAP.md",f"{BASE}/STUDIO_PIPELINE_MAP.md"),("studio_registry.json",f"{BASE}/studio_registry.json"),("audit.py",f"{BASE}/audit.py"),("repo_summary.json",f"{BASE}/repo_summary.json"),("README.md","README.md")]
def gh(a,inp=None):
 r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
 if r.returncode: print("GH FAIL",a,r.stderr[:600]);sys.exit(1)
 return json.loads(r.stdout) if r.stdout.strip() else {}
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]; print("main",head)
tree=[];man={}
for src,dst in files:
 data=open(f"{W}/{src}","rb").read(); man[dst]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
 b=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
 tree.append({"path":dst,"mode":"100644","type":"blob","sha":b["sha"]}); print(dst,len(data))
mb=json.dumps({"pack":BASE,"signed":"Muse Fringe","files":man},indent=1).encode()
b=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(mb).decode(),"encoding":"base64"}))
tree.append({"path":f"{BASE}/MANIFEST.json","mode":"100644","type":"blob","sha":b["sha"]})
old=base64.b64decode(gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])["content"]).decode()
entry=("\n## Dec 23 2026 Studio pipeline audit: recipes in repo, masters local-only Muse Fringe\n"
"Owner asked episode timeline access + studio pipeline + ffmpeg/Blender/edit audit. Verdict: edit scripts, timelines, .ass subtitles, scripts, rigs/models (mixed LFS/raw), Godot code in repo main (3692 files 1.54GB); ALL 36 episode MP4 masters/chunks (1.41GB your_files) and source clips (Ep1 v2 22 inputs 91.6MB, Ep2 raw plates 5/5, Kevin K2-06..21) LOCAL ONLY, 0 in repo. Neither episode rebuildable from repo alone today; all inputs verified present on this machine. Tests: ffmpeg/ffprobe 9.1 title render OK, Blender 5.0.1 headless OK, Godot 4.7.2 binary OK but realtime project fails missing Terrain3D addon, timelines parse Ep2 410.0s, masters probed/hashed. Map+registry+root README landed "+BASE+"/. Ranked gap1: land masters+plates via LFS one batch. Ep1 YouTube untouched. Signed Muse Fringe.\n")
if "Studio pipeline audit: recipes in repo" not in old:
 b=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode((old+entry).encode()).decode(),"encoding":"base64"}))
 tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base_tree,"tree":tree}))
nc=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"Studio pipeline audit Dec23: timeline access map+registry+README, masters local-only verdict Muse Fringe","tree":nt["sha"],"parents":[head]}))
br="studio-pipeline-audit-dec23"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],input=json.dumps({"ref":f"refs/heads/{br}","sha":nc["sha"]}),capture_output=True,text=True)
if r.returncode: gh([f"repos/{REPO}/git/refs/heads/{br}","-X","PATCH","--input","-"],json.dumps({"sha":nc["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],json.dumps({"title":"Studio pipeline audit Dec23 Muse Fringe","head":br,"base":"main","body":"Episode timeline access + ffmpeg/Blender/Godot/edit audit. Recipes in repo, masters+source clips local-only, neither episode rebuildable from repo alone. Map, registry, root README. Ep1 YouTube untouched. Muse Fringe."}))
print("PR",pr["number"],pr["html_url"])
m=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],json.dumps({"merge_method":"merge"}))
print("MERGED",m.get("merged"),m.get("sha"))
print("origin/main",gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"])
for p in [f"{BASE}/STUDIO_PIPELINE_MAP.md",f"{BASE}/studio_registry.json","README.md"]:
 c=gh([f"repos/{REPO}/contents/{p}?ref=main"]); print("readback",p,c["size"],c["sha"][:12])
