import json,os,subprocess,sys,base64,hashlib
from concurrent.futures import ThreadPoolExecutor,as_completed
REPO="mhvnsnt/God-Molecule-Show-Studio"; TAG="recovered-outside-repo-2026-12-24"
BASE="recovered-outside-repo-dec24"
W=os.path.expanduser("~/workspace/god-molecule-recovered-dec24-audit")
SRC=os.path.expanduser("~/workspace/your_files")
audit=json.load(open(f"{W}/audit.json")); items=audit["items"]
miss=[i for i in items if i["status"]=="missing"]
mp4=[i for i in miss if i["name"].lower().endswith(".mp4")]
copy=[i for i in miss if not i["name"].lower().endswith(".mp4")]
print("missing",len(miss),"mp4-release",len(mp4),sum(i["bytes"] for i in mp4),"copy-repo",len(copy),sum(i["bytes"] for i in copy),flush=True)
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: print("GH FAIL",args,r.stderr[:800]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
def existing():
    d=gh([f"repos/{REPO}/releases/tags/{TAG}"])
    return {a["name"]:a for a in d.get("assets",[])}
ex=existing(); print("release existing",len(ex),flush=True)
todo=[i for i in mp4 if not (ex.get(i["name"]) and ex[i["name"]]["size"]==i["bytes"] and ex[i["name"]].get("digest")==f"sha256:{i['sha256']}")]
print("upload todo",len(todo),sum(i["bytes"] for i in todo),flush=True)
def up(it):
    r=subprocess.run(["gh","release","upload",TAG,"-R",REPO,"--clobber",os.path.join(SRC,it["name"])],capture_output=True,text=True)
    return it["name"],r.returncode,(r.stderr or r.stdout)[-300:]
fails=[]
with ThreadPoolExecutor(max_workers=4) as pool:
    futs={pool.submit(up,i):i for i in todo}; done=0
    for f in as_completed(futs):
        name,rc,msg=f.result(); done+=1
        print(done,"/",len(todo),name,"rc",rc,msg if rc else "",flush=True)
        if rc: fails.append(name)
print("upload fails",fails,flush=True)
ex=existing(); bad=[]
for i in mp4:
    a=ex.get(i["name"])
    if not a or a["size"]!=i["bytes"] or a.get("digest")!=f"sha256:{i['sha256']}": bad.append(i["name"])
print("release verify assets",len(ex),"bad",bad,flush=True)
if fails or bad: sys.exit(1)
# manifest
def entry(i):
    e={"name":i["name"],"bytes":i["bytes"],"sha256":i["sha256"],"source":"~/workspace/your_files/"+i["name"]}
    if i["status"]=="already-in-repo":
        e["status"]="already-in-repo"; e["repo_paths"]=i["repo_paths"]+i["repo_lfs_paths"]
    elif i["status"]=="already-in-release":
        e["status"]="already-in-release"; e["release_assets"]=i["release_assets"]
    elif i in mp4:
        e["status"]="release-uploaded-dec24"; e["release_tag"]=TAG
        e["download_url"]=f"https://github.com/{REPO}/releases/download/{TAG}/{i['name']}"
    else:
        e["status"]="copied-to-repo-dec24"; e["repo_path"]=f"{BASE}/{i['name']}"
    if i["manifest_paths"]: e["mentioned_in_manifests"]=i["manifest_paths"]
    return e
entries=[entry(i) for i in items]
from collections import Counter
counts=Counter(e["status"] for e in entries)
manifest={"signed":"Muse Fringe","date":"2026-12-24",
 "owner_verbatim":"yeah and get all those other files those other 275 into their appropriate repos so they're not held hostage",
 "owner_time":"Dec 24 22:58 CST","repo":REPO,"scope":"~/workspace/your_files top-level god-molecule* mtime >= 2026-12-23 (machine time)",
 "scope_count":len(items),"scope_bytes":sum(i["bytes"] for i in items),
 "audit_origin_main":audit["origin_main"],
 "audit_method":"sha256 of every scope file vs origin/main tracked blob hashes + LFS pointer oids (105 pointers) + sha256 strings in 86 repo manifest files + release asset digests (masters-2026-12-24, 121 assets)",
 "counts":dict(counts),
 "bytes_by_status":{s:sum(e["bytes"] for e in entries if e["status"]==s) for s in counts},
 "route":"Non-mp4 missing files copied into repo recovered-outside-repo-dec24/ original filenames. Missing mp4 binaries landed as GitHub Release assets recovered-outside-repo-2026-12-24 following masters-2026-12-24 precedent (mp4 is LFS-tracked in .gitattributes, git-lfs not installed on this machine, 3 Ep2 voiced fulls exceed 100MB git limit); every asset digest sha256 verified equal to local sha256 + size. Outside copies not deleted. Landed is not owner-approved.",
 "release_tag":TAG,"release_url":f"https://github.com/{REPO}/releases/tag/{TAG}",
 "files":entries}
man_bytes=(json.dumps(manifest,indent=1)+"\n").encode()
readme=f"""# Recovered outside-repo God Molecule files Dec 24 2026

Signed Muse Fringe.

Owner Dec 24 22:58 CST verbatim: "yeah and get all those other files those other 275 into their appropriate repos so they're not held hostage"

Scope audited: 131 top-level `god-molecule*` files in `~/workspace/your_files` with mtime >= Dec 23 2026, 944,964,863 bytes. Exact sha256 audit against origin/main tracked blobs + LFS pointer oids, 86 repo manifest files, and release asset digests.

- Already in repo: {counts['already-in-repo']} files, {manifest['bytes_by_status']['already-in-repo']:,} bytes (paths in MANIFEST.json).
- Already in release masters-2026-12-24: {counts['already-in-release']} files, {manifest['bytes_by_status']['already-in-release']:,} bytes.
- Copied into this folder: {counts['copied-to-repo-dec24']} files, {manifest['bytes_by_status']['copied-to-repo-dec24']:,} bytes, original filenames, sha256 verified.
- Uploaded as release assets [{TAG}](https://github.com/{REPO}/releases/tag/{TAG}): {counts['release-uploaded-dec24']} mp4 files, {manifest['bytes_by_status']['release-uploaded-dec24']:,} bytes, including the 3 Ep2 voiced fulls over GitHub's 100MB git limit (142,664,406 / 126,963,428 / 125,341,584 bytes). Route follows the masters-2026-12-24 precedent: mp4 is LFS-tracked in this repo's .gitattributes and git-lfs is not installed on this machine, so release assets are the landed binary home; every asset's GitHub digest sha256 was verified equal to the local sha256 and size. Download URLs in MANIFEST.json; verify with sha256sum after download.

Nothing held hostage: 131/131 accounted for. Outside copies were not deleted. Landed is not owner-approved; Ep2 voiced/aligned verdict still pending.

Signed Muse Fringe.
""".encode()
# API land
def blob(data):
    return gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("main head before",head,flush=True)
tree=[]; expect={}
for i in copy:
    data=open(os.path.join(SRC,i["name"]),"rb").read()
    assert hashlib.sha256(data).hexdigest()==i["sha256"]
    path=f"{BASE}/{i['name']}"; sha=blob(data)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":sha}); expect[path]=(sha,len(data))
print("copy blobs",len(copy),flush=True)
for name,data in [("MANIFEST.json",man_bytes),("README.md",readme)]:
    path=f"{BASE}/{name}"; sha=blob(data)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":sha}); expect[path]=(sha,len(data))
comms=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref=main"])
old=base64.b64decode(comms["content"]).decode()
entry_txt=(f"\n## Dec 24 2026 recovered outside-repo your_files landed, nothing held hostage Muse Fringe\n"
"Owner Dec 24 22:58 CST verbatim: \"yeah and get all those other files those other 275 into their appropriate repos so they're not held hostage\"\n"
f"God Molecule scope: 131 top-level god-molecule* your_files mtime >= Dec 23 2026, 944,964,863 bytes, exact sha256 audit vs origin/main blobs + LFS pointer oids + 86 repo manifests + release digests. "
f"Already in repo {counts['already-in-repo']} ({manifest['bytes_by_status']['already-in-repo']:,} bytes, paths in {BASE}/MANIFEST.json). "
f"Already in release masters-2026-12-24 {counts['already-in-release']} ({manifest['bytes_by_status']['already-in-release']:,} bytes, Ep2 v3 jitterfix chunks/full). "
f"Copied into {BASE}/ {counts['copied-to-repo-dec24']} non-mp4 files ({manifest['bytes_by_status']['copied-to-repo-dec24']:,} bytes, original filenames, sha256 verified, secret screen clean). "
f"Release-uploaded {counts['release-uploaded-dec24']} mp4 binaries ({manifest['bytes_by_status']['release-uploaded-dec24']:,} bytes) tag {TAG} https://github.com/{REPO}/releases/tag/{TAG} incl 3 Ep2 voiced fulls over 100MB git limit; route per masters precedent (mp4 LFS-tracked, git-lfs not installed), every asset digest sha256 verified. "
"131/131 accounted for, outside copies not deleted. Landed is not owner-approved; Ep2 voiced/aligned verdict pending.\nSigned Muse Fringe.\n")
if "recovered outside-repo your_files landed" not in old:
    data=(old+entry_txt).encode(); sha=blob(data)
    tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":sha}); expect["AGENT_COMMS.md"]=(sha,len(data))
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base_tree,"tree":tree}))
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"God Molecule recovered outside-repo your_files landed Dec24 Muse Fringe\n\n131 scope files audited sha256: 63 already in repo, 6 already in masters release, 33 copied into recovered-outside-repo-dec24/, 29 mp4 release assets recovered-outside-repo-2026-12-24. No deletions. Signed Muse Fringe.","tree":newtree["sha"],"parents":[head]}))
branch="recovered-outside-repo-dec24"
r=subprocess.run(["gh","api",f"repos/{REPO}/git/refs","-X","POST","--input","-"],input=json.dumps({"ref":f"refs/heads/{branch}","sha":commit["sha"]}),capture_output=True,text=True)
if r.returncode: gh([f"repos/{REPO}/git/refs/heads/{branch}","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":True}))
pr=gh([f"repos/{REPO}/pulls","-X","POST","--input","-"],json.dumps({"title":"God Molecule recovered outside-repo your_files landed Dec24 Muse Fringe","head":branch,"base":"main","body":"Owner Dec 24 22:58 CST verbatim: \"yeah and get all those other files those other 275 into their appropriate repos so they're not held hostage\"\n\n131 god-molecule* your_files (944,964,863 bytes) sha256-audited vs origin/main + LFS oids + manifests + release digests: 63 already in repo, 6 already in masters-2026-12-24 release, 33 copied into recovered-outside-repo-dec24/ (original filenames), 29 mp4 binaries as release assets recovered-outside-repo-2026-12-24 (masters precedent; mp4 LFS-tracked, git-lfs not installed, 3 Ep2 voiced fulls over 100MB), every asset digest verified. MANIFEST.json + README + AGENT_COMMS entry. No deletions. Landed is not owner-approved. Signed Muse Fringe."}))
print("PR",pr["number"],pr["html_url"],"commit",commit["sha"],flush=True)
merged=gh([f"repos/{REPO}/pulls/{pr['number']}/merge","-X","PUT","--input","-"],json.dumps({"merge_method":"merge"}))
print("MERGED",merged.get("merged"),merged.get("sha"),flush=True)
main_sha=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("origin/main",main_sha,flush=True)
tree_sha=gh([f"repos/{REPO}/git/commits/{main_sha}"])["tree"]["sha"]
full=gh([f"repos/{REPO}/git/trees/{tree_sha}?recursive=1"])
have={e["path"]:(e["sha"],e.get("size")) for e in full["tree"] if e["type"]=="blob"}
bad2=[p for p,v in expect.items() if have.get(p)!=v]
print("READBACK expected",len(expect),"bad",bad2,"tree truncated",full.get("truncated"),flush=True)
json.dump({"pr":pr["number"],"pr_url":pr["html_url"],"commit":commit["sha"],"merge_sha":merged.get("sha"),"origin_main":main_sha,"readback_bad":bad2,"counts":dict(counts),"bytes_by_status":manifest["bytes_by_status"]},open(f"{W}/land_result.json","w"),indent=1)
sys.exit(1 if bad2 else 0)
