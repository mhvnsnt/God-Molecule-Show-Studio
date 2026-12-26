import os, hashlib, json, subprocess, re, base64
from concurrent.futures import ThreadPoolExecutor
REPO="mhvnsnt/God-Molecule-Show-Studio"
SRC=os.path.expanduser("~/workspace/your_files")
OUT=os.path.expanduser("~/workspace/god-molecule-recovered-dec24-audit")
cutoff=1766534400  # 2026-12-23 00:00 CST approx; verified by find count below
import datetime
cutoff=datetime.datetime(2026,12,23,tzinfo=datetime.timezone.utc).timestamp()
files=[]
for n in sorted(os.listdir(SRC)):
    p=os.path.join(SRC,n)
    if n.startswith("god-molecule") and os.path.isfile(p) and os.path.getmtime(p)>=cutoff:
        files.append(n)
print("scope files",len(files))
def hashes(n):
    p=os.path.join(SRC,n); data=open(p,"rb").read()
    return {"name":n,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
            "blob_sha1":hashlib.sha1(b"blob %d\0"%len(data)+data).hexdigest(),
            "mtime":os.path.getmtime(p)}
with ThreadPoolExecutor(max_workers=8) as ex: items=list(ex.map(hashes,files))
print("total bytes",sum(i["bytes"] for i in items))
def gh(args):
    r=subprocess.run(["gh","api"]+args,capture_output=True,text=True)
    if r.returncode: raise SystemExit(f"gh fail {args}: {r.stderr[:500]}")
    return json.loads(r.stdout)
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
tree_sha=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
full=gh([f"repos/{REPO}/git/trees/{tree_sha}?recursive=1"])
print("origin/main",head,"tree entries",len(full["tree"]),"truncated",full.get("truncated"))
blobs=[e for e in full["tree"] if e["type"]=="blob"]
by_blob={}
for e in blobs: by_blob.setdefault(e["sha"],[]).append(e["path"])
# LFS pointers: small blobs with lfs extensions
lfs_ext=(".blend",".glb",".mp4",".npz",".h5")
pointers=[e for e in blobs if e["path"].lower().endswith(lfs_ext) and e.get("size",999)<=300]
print("lfs pointer candidates",len(pointers))
def fetch_blob(e):
    d=gh([f"repos/{REPO}/git/blobs/{e['sha']}"])
    txt=base64.b64decode(d["content"]).decode(errors="replace")
    m=re.search(r"oid sha256:([0-9a-f]{64})",txt)
    return (m.group(1),e["path"]) if m else (None,e["path"])
lfs_by_oid={}
with ThreadPoolExecutor(max_workers=8) as ex:
    for oid,path in ex.map(fetch_blob,pointers):
        if oid: lfs_by_oid.setdefault(oid,[]).append(path)
print("lfs oids",len(lfs_by_oid))
# manifests
man_paths=[e["path"] for e in blobs if "manifest" in e["path"].lower() and e["path"].lower().endswith((".json",".sha256",".md"))]
print("manifest files",len(man_paths))
def fetch_manifest(path):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref=main","-H","Accept: application/vnd.github.raw"],capture_output=True,text=True)
    return path, r.stdout if r.returncode==0 else ""
man_hashes={}
with ThreadPoolExecutor(max_workers=8) as ex:
    for path,txt in ex.map(fetch_manifest,man_paths):
        for h in set(re.findall(r"\b[0-9a-f]{64}\b",txt)):
            man_hashes.setdefault(h,[]).append(path)
# releases
rels=gh([f"repos/{REPO}/releases?per_page=100"])
rel_by_digest={}
for rel in rels:
    for a in rel.get("assets",[]):
        d=(a.get("digest") or "").replace("sha256:","")
        if d: rel_by_digest.setdefault(d,[]).append({"tag":rel["tag_name"],"asset":a["name"],"size":a["size"],"url":a["browser_download_url"]})
print("releases",[(r["tag_name"],len(r.get("assets",[]))) for r in rels])
masters="production/timeline-preservation-dec23/MASTERS_RELEASE_MANIFEST.json"
for it in items:
    it["repo_paths"]=by_blob.get(it["blob_sha1"],[])
    it["repo_lfs_paths"]=lfs_by_oid.get(it["sha256"],[])
    it["manifest_paths"]=man_hashes.get(it["sha256"],[])
    it["in_masters_manifest"]=masters in it["manifest_paths"]
    it["release_assets"]=rel_by_digest.get(it["sha256"],[])
    if it["repo_paths"] or it["repo_lfs_paths"]: it["status"]="already-in-repo"
    elif it["release_assets"] or it["in_masters_manifest"]: it["status"]="already-in-release"
    else: it["status"]="missing"
from collections import Counter
print(Counter(i["status"] for i in items))
for s in ("already-in-repo","already-in-release","missing"):
    sel=[i for i in items if i["status"]==s]
    print(s,len(sel),sum(i["bytes"] for i in sel))
miss=[i for i in items if i["status"]=="missing"]
print("missing >95MB",[(i["name"],i["bytes"]) for i in miss if i["bytes"]>95_000_000])
print("missing <=95MB count/bytes",len([i for i in miss if i["bytes"]<=95_000_000]),sum(i["bytes"] for i in miss if i["bytes"]<=95_000_000))
print("missing extensions",Counter(os.path.splitext(i["name"])[1].lower() for i in miss))
json.dump({"origin_main":head,"items":items},open(f"{OUT}/audit.json","w"),indent=1)
for i in items:
    print(i["status"],i["bytes"],i["name"],"|repo:",i["repo_paths"]+i["repo_lfs_paths"],"|rel:",[a["asset"] for a in i["release_assets"]],"|man:",len(i["manifest_paths"]))
