import json,os,hashlib
W=os.path.expanduser("~/workspace/god-molecule-masters-dec24")
pack=os.path.expanduser("~/workspace/god-molecule-timeline-preservation-dec23/pack")
out=os.path.join(W,"pack-out"); os.makedirs(out,exist_ok=True)
REL="https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/tag/masters-2026-12-24"
# LOCAL_ONLY updated
d=json.load(open(f"{pack}/LOCAL_ONLY_MANIFEST.json"))
for f in d["files"]:
 rel=f["local_path"].replace("~/workspace/","")
 f["repo_path"]=f"production/timeline-preservation-dec23/local-only-files/{rel}"
 f["status"]="copied-landed-dec24"
d["note"]="Owner plain yes Dec 24 00:23 CST. All 107 files copied into repo under production/timeline-preservation-dec23/local-only-files/ preserving workspace-relative structure, sha256 verified before copy. Secret screen: 0 flagged, 0 excluded. Signed Muse Fringe."
d["copied_count"]=107; d["total_bytes"]=386323; d["secrets_excluded"]=0
json.dump(d,open(f"{out}/LOCAL_ONLY_MANIFEST.json","w"),indent=1)
# BIG_MEDIA + masters
big=json.load(open(f"{pack}/BIG_MEDIA_MANIFEST.json"))
items=json.load(open(f"{W}/masters_items.json"))["items"]
by={i["local_path"]:i for i in items}
for cat in ["files","blends_glbs","audio_stems"]:
 for x in big[cat]:
  i=by[x["local_path"]]; x["release_asset"]=i["release_asset"]; x["status"]="landed-release-asset-dec24"
  x["download_url"]=f"https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/download/masters-2026-12-24/{i['release_asset']}"
big["ep02_v3_jitterfix_dec23"]=[{k:i[k] for k in ("local_path","bytes","sha256","release_asset")} | {"status":"landed-release-asset-dec24","download_url":f"https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/download/masters-2026-12-24/{i['release_asset']}","note":"Ep2 v3 jitterfix candidate PR #144 NOT owner-approved; chunk4 unchanged from v2"} for i in items if i["category"]=="ep02_v3_jitterfix_dec23"]
big["note"]="Masters landed Dec 24 2026 as GitHub Release assets (masters-2026-12-24), digest sha256 verified against local sha256 for every asset. Binaries are release assets, not git blobs in main. Signed Muse Fringe."
big["release_url"]=REL; big["release_tag"]="masters-2026-12-24"
json.dump(big,open(f"{out}/BIG_MEDIA_MANIFEST.json","w"),indent=1)
masters={"signed":"Muse Fringe","release_tag":"masters-2026-12-24","release_url":REL,
 "route":"GitHub Release assets (git-lfs not installed on this machine; Ep2 fulls exceed 100MB git file limit)",
 "count":len(items),"total_bytes":sum(i["bytes"] for i in items),
 "verify":"GitHub asset digest sha256 == local sha256 and size == local bytes for every asset, checked after upload",
 "assets":[{"category":i["category"],"local_path":i["local_path"],"release_asset":i["release_asset"],"bytes":i["bytes"],"sha256":i["sha256"],
   "download_url":f"https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/download/masters-2026-12-24/{i['release_asset']}"} for i in items]}
json.dump(masters,open(f"{out}/MASTERS_RELEASE_MANIFEST.json","w"),indent=1)
# README patch
r=open(f"{pack}/README.md").read()
r=r.replace("""- `BIG_MEDIA_MANIFEST.json` — final videos, chunks, .blend/.glb rigs
  and audio stems that are local-only big media: exact local path,
  bytes, sha256, ffprobe. These are NOT in the repo. Never claim they
  are unless read back on origin/main.
- `LOCAL_ONLY_MANIFEST.json` — 107 small local-only timeline/edit/
  subtitle/script/builder text files by hash and path, not yet copied
  (see Honest gaps). Hashes prove identity, they do not save content.""",
"""- `BIG_MEDIA_MANIFEST.json` — final videos, chunks, .blend/.glb rigs
  and audio stems: exact local path, bytes, sha256, ffprobe, plus
  Dec 24 release-asset name/download URL for every file.
- `MASTERS_RELEASE_MANIFEST.json` — Dec 24 masters batch: 121 actual
  master binaries landed as GitHub Release assets
  (masters-2026-12-24), every asset digest sha256 verified equal to
  local sha256. Binaries are release assets, not git blobs in main.
- `LOCAL_ONLY_MANIFEST.json` — the 107 timeline/edit/subtitle/script/
  builder text files, copied Dec 24 into `local-only-files/` below
  (owner plain yes Dec 24 00:23 CST, sha256 verified, 0 secrets).
- `local-only-files/` — those 107 files, workspace-relative structure
  preserved (god-molecule-ep1/, god-molecule-ep02-*/, proactivity/).""")
r=r.replace("Local final: `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4`\n410.01s, sha256 in BIG_MEDIA_MANIFEST.json, with all six v2 chunks.",
"Local final v2: `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4`\n410.01s, with all six v2 chunks. Newer v3 jitterfix candidate\n(PR #144, NOT owner-approved): `god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4`\n410s + chunk1/2/3/5/6 v3 (chunk4 unchanged v2). Both fulls and all\nchunks landed Dec 24 as release assets, see MASTERS_RELEASE_MANIFEST.json.")
r=r.replace("""Local-only (hashed, not in repo): all final/chunk videos, Ep2 prop
.blend/.glb rigs, Cape/Pantera cameo GLBs, Ep1 Mars line wavs,
Kevin K2-06..21 + chant wavs, SFX wavs, and the 107 small text
files in LOCAL_ONLY_MANIFEST.json.""",
"""Landed Dec 24 (owner plain yes): the 107 small text files are now in
`local-only-files/` in this pack, and 121 master binaries (all
final/chunk videos incl. Ep2 v3, Ep2 prop .blend/.glb rigs,
Cape/Pantera cameo GLBs, curves .npz, all 76 audio stems) are GitHub
Release assets under tag masters-2026-12-24, digest-verified.
Restore = download asset, sha256sum against MASTERS_RELEASE_MANIFEST.json.""")
r=r.replace("""1. The 107 local-only small text files were NOT copied into the repo
   in this pack. An execution-risk check on the inventory output
   prohibited copying/moving that content into a repository without
   the owner's plain yes. They are listed with hashes so nothing is
   unnamed, but content still lives only on local disk. Next step:
   owner plain yes, then copy batched, merge, verify origin/main.
2. Big media above is local-only. The repo alone cannot re-render
   bit-identical episodes until that media is restored or rebuilt
   from the repo builders plus re-pulled assets.""",
"""1. CLOSED Dec 24: owner plain yes Dec 24 00:23 CST, 107/107 files
   copied into local-only-files/, merged, origin/main readback.
2. CLOSED Dec 24 for the listed masters: 121 binaries landed as
   release assets masters-2026-12-24, digest-verified. They are not
   git blobs in main (Ep2 fulls exceed the 100MB git limit); repo +
   release together hold everything listed. Source plates/inputs
   beyond the BIG_MEDIA list were not in this batch.""")
open(f"{out}/README.md","w").write(r)
# MANIFEST.sha256 over pack files (existing registry files unchanged from pack dir)
names=["README.md","EPISODE_TIMELINE_REGISTRY.md","episode_timeline_registry.json","BIG_MEDIA_MANIFEST.json","LOCAL_ONLY_MANIFEST.json","MASTERS_RELEASE_MANIFEST.json"]
lines=[]
for n in names:
 p=f"{out}/{n}" if os.path.exists(f"{out}/{n}") else f"{pack}/{n}"
 lines.append(f"{hashlib.sha256(open(p,'rb').read()).hexdigest()}  {n}")
open(f"{out}/MANIFEST.sha256","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("masters",masters["count"],masters["total_bytes"])
