import os, shutil, hashlib, json
ROOT=os.path.dirname(os.path.abspath(__file__)); PACK=os.path.join(ROOT,"pack")
if os.path.exists(PACK): shutil.rmtree(PACK)
os.makedirs(PACK)
# include project source + tree LODs/textures; exclude addon binaries,
# character GLBs (parallel lane, hashes recorded), packed PBR (rebuild/
# re-pull), .godot import cache, proof avi intermediates.
inc=[]
for base,dirs,files in os.walk(os.path.join(ROOT,"project")):
    rel=os.path.relpath(base,ROOT)
    dirs[:]=[d for d in dirs if d not in (".godot","addons")]
    for f in files:
        if f in ("kevin_dec.glb","mars_dec.glb") or f.endswith("_packed.png") or f.endswith(".import"):
            continue
        src=os.path.join(base,f); dst=os.path.join(PACK,rel,f)
        os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst); inc.append(os.path.relpath(dst,PACK))
for f in ["REPORT.md","gate_check.py","gate_metrics.json","build_lod2.py","lod2_report.json","make_proof.py","contact.jpg","sidebyside.jpg","proof_frames.jpg","telemetry_shots.json","telemetry_proof.json"]:
    src=os.path.join(ROOT,f)
    if os.path.exists(src): shutil.copy2(src,os.path.join(PACK,f)); inc.append(f)
# hashes incl excluded character GLBs for provenance
lines=[]
for rel in sorted(inc):
    h=hashlib.sha256(open(os.path.join(PACK,rel),'rb').read()).hexdigest()
    lines.append(f"{h}  {rel}")
for name in ["kevin_dec.glb","mars_dec.glb"]:
    p=os.path.join(ROOT,"project/assets",name)
    h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    lines.append(f"{h}  EXCLUDED project/assets/{name} (character lane, not in pack)")
open(os.path.join(PACK,"MANIFEST.sha256"),"w").write("\n".join(lines)+"\n")
total=sum(os.path.getsize(os.path.join(PACK,r)) for r in inc)
print(f"pack files={len(inc)} bytes={total}")
