import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor,as_completed
REPO="mhvnsnt/God-Molecule-Show-Studio"; TAG="masters-2026-12-24"
items=json.load(open(os.path.expanduser("~/workspace/god-molecule-masters-dec24/masters_items.json")))["items"]
stage=os.path.expanduser("~/workspace/god-molecule-masters-dec24/stage"); os.makedirs(stage,exist_ok=True)
for it in items:
 link=os.path.join(stage,it["release_asset"]); src=os.path.expanduser(it["local_path"])
 if os.path.lexists(link): os.unlink(link)
 os.symlink(src,link)
def existing():
 r=subprocess.run(["gh","api",f"repos/{REPO}/releases/tags/{TAG}","--jq",".assets[]|{name,size,digest}"],capture_output=True,text=True)
 out={}
 for line in r.stdout.splitlines():
  a=json.loads(line); out[a["name"]]=a
 return out
ex=existing(); print("existing",len(ex),flush=True)
todo=[]
for it in items:
 a=ex.get(it["release_asset"])
 if a and a["size"]==it["bytes"] and a.get("digest")==f"sha256:{it['sha256']}": print("SKIP ok",it["release_asset"],flush=True)
 else: todo.append(it)
print("todo",len(todo),sum(i["bytes"] for i in todo),flush=True)
def up(it):
 p=os.path.join(stage,it["release_asset"])
 r=subprocess.run(["gh","release","upload",TAG,"-R",REPO,"--clobber",p],capture_output=True,text=True)
 return it["release_asset"],r.returncode,(r.stderr or r.stdout)[-300:]
fails=[]
with ThreadPoolExecutor(max_workers=4) as expool:
 futs={expool.submit(up,it):it for it in todo}
 done=0
 for f in as_completed(futs):
  name,rc,msg=f.result(); done+=1
  print(done,"/",len(todo),name,"rc",rc,msg if rc else "",flush=True)
  if rc: fails.append(name)
print("FAILS",fails)
# final verify
ex=existing(); bad=[]
for it in items:
 a=ex.get(it["release_asset"])
 if not a or a["size"]!=it["bytes"] or a.get("digest")!=f"sha256:{it['sha256']}": bad.append((it["release_asset"],a))
print("VERIFY assets",len(ex),"bad",bad)
json.dump({"existing":ex,"bad":[b[0] for b in bad]},open(os.path.expanduser("~/workspace/god-molecule-masters-dec24/upload_verify.json"),"w"),indent=1)
sys.exit(1 if bad else 0)
