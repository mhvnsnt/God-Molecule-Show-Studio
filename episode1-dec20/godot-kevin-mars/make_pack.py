"""Stage pack for parent landing coordination. Excludes approved-rig GLB
binaries (local-active per registry) and CC0 tree/PBR binaries (re-pull
via world lane fetch manifest); hashes recorded in MANIFEST.sha256."""
import hashlib, os, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(ROOT, "pack")
if os.path.exists(PACK):
    shutil.rmtree(PACK)
os.makedirs(os.path.join(PACK, "project", "assets"))
files = ["REPORT.md", "build_skeletal_glb.py", "gate_check.py", "make_pack.py",
         "skeletal_build_report.json", "gate_metrics.json",
         "project/main.gd", "project/main.tscn", "project/project.godot",
         "project/telemetry.json", "project/assets/kevin_rhubarb.json"]
for f in files:
    src = os.path.join(ROOT, f)
    if os.path.exists(src):
        dst = os.path.join(PACK, f)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
# contact sheet copy
for f in ("god-molecule-godot-kevin-mars-contact-dec21.jpg",):
    src = os.path.join("/home/hatch/workspace/your_files", f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(PACK, f))
# manifest over pack files + excluded local-active binaries (hash only)
lines = []
for base, _, names in os.walk(PACK):
    for n in sorted(names):
        p = os.path.join(base, n)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        lines.append(f"{h}  {os.path.relpath(p, PACK)}")
for f in ("project/assets/kevin_skel.glb", "project/assets/mars_skel.glb",
          "project/assets/kevin_line.wav"):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        lines.append(f"{h}  EXCLUDED-LOCAL-ACTIVE {f} ({os.path.getsize(p)} bytes)")
open(os.path.join(PACK, "MANIFEST.sha256"), "w").write("\n".join(lines) + "\n")
print(f"pack files {len(lines)}")
for l in lines:
    print(l)
