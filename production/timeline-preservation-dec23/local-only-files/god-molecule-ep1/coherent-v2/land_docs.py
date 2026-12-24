import subprocess, json, base64, os, hashlib
R="repos/mhvnsnt/God-Molecule-Show-Studio"
def api(method,path,data=None):
    cmd=["gh","api","-X",method,path]
    inp=None
    if data is not None: cmd+=["--input","-"]; inp=json.dumps(data)
    r=subprocess.run(cmd,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr+r.stdout)
    return json.loads(r.stdout) if r.stdout.strip() else {}
W=os.path.expanduser("~/workspace")
mp4=f"{W}/your_files/god-molecule-ep1-coherent-v2-dec20.mp4"
manifest=f"""God Molecule Ep1 coherent v2 Dec 20 2026
file your_files/god-molecule-ep1-coherent-v2-dec20.mp4 (local deliverable, not in repo)
duration 254.0s size {os.path.getsize(mp4)} sha256 {hashlib.sha256(open(mp4,'rb').read()).hexdigest()}
854x480 24fps h264 aac faststart moov before mdat
timeline TIMELINE_COHERENT_V2_DEC20.md systems SYSTEMS_PULL_REGISTRY.md
"""
files={
 "episode1-dec20/coherent-v2/TIMELINE_COHERENT_V2_DEC20.md":open(f"{W}/god-molecule-ep1/coherent-v2/TIMELINE_COHERENT_V2_DEC20.md","rb").read(),
 "episode1-dec20/coherent-v2/SYSTEMS_PULL_REGISTRY.md":open(f"{W}/god-molecule-ep1/upgrade-dec20/SYSTEMS_PULL_REGISTRY.md","rb").read(),
 "episode1-dec20/coherent-v2/build_coherent_v2.py":open(f"{W}/god-molecule-ep1/coherent-v2/build_coherent_v2.py","rb").read(),
 "episode1-dec20/coherent-v2/MANIFEST.txt":manifest.encode(),
}
for n in ["b1","b2","b3","b4","b5"]:
    files[f"episode1-dec20/coherent-v2/{n}.ass"]=open(f"{W}/god-molecule-ep1/coherent-v2/{n}.ass","rb").read()
head=api("GET",f"{R}/branches/main")["commit"]["sha"]
base_tree=api("GET",f"{R}/git/commits/{head}")["tree"]["sha"]
tree=[]
for path,content in files.items():
    blob=api("POST",f"{R}/git/blobs",{"content":base64.b64encode(content).decode(),"encoding":"base64"})
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]})
new_tree=api("POST",f"{R}/git/trees",{"base_tree":base_tree,"tree":tree})["sha"]
commit=api("POST",f"{R}/git/commits",{"message":"Land Ep1 coherent v2 timeline, systems registry, Leonida Western Heart Cape next list Dec20","tree":new_tree,"parents":[head]})["sha"]
api("POST",f"{R}/git/refs",{"ref":"refs/heads/muse/god-molecule-ep1-coherent-v2-dec20","sha":commit})
pr=api("POST",f"{R}/pulls",{"title":"Ep1 coherent v2 timeline + systems registry Dec20","head":"muse/god-molecule-ep1-coherent-v2-dec20","base":"main","body":"Coherent 4:14 Ep1 assembly timeline, corrected exact subtitles, title only gate, birds sky rain terrains mountains systems registry, Leonida Western Heart Cape new rig next list. Video deliverable local your_files, manifest with sha256 in repo."})
print("PR",pr["number"],pr["html_url"],"commit",commit)
m=api("PUT",f"{R}/pulls/{pr['number']}/merge",{"merge_method":"merge"})
print("MERGED",m)
