#!/usr/bin/env python3
# Muse Fringe: stage landing pack (no git; execution-risk check stopped
# repo work, owner yes needed for fresh clone + one batched push).
import hashlib, pathlib, shutil, base64
ROOT = pathlib.Path.home() / "workspace/god-molecule-animal-facing-dec23"
STAGE = ROOT / "pack_stage/world/animal-facing-dec23"
if STAGE.exists():
    shutil.rmtree(STAGE)
(STAGE / "project/assets/creatures_hq").mkdir(parents=True)
(STAGE / "proof").mkdir(parents=True)
for f in ["REPORT.md", "prep_hq.py", "prep_hq_report.json", "patch_main.py",
          "make_proof.py", "gate_check.py", "make_pack.py"]:
    shutil.copy(ROOT / f, STAGE / f)
for f in ["main.gd", "creature.gdshader", "probe.gd", "probe.tscn",
          "ground.gdshader", "mist.gdshader", "shaft.gdshader",
          "sky_hdri.gdshader", "water.gdshader", "main.tscn",
          "project.godot", "planet_colors_registry.json",
          "planet_presets.json", "universes.json"]:
    shutil.copy(ROOT / "project" / f, STAGE / "project" / f)
for glb in sorted((ROOT / "project/assets/creatures_hq").glob("*.glb")):
    shutil.copy(glb, STAGE / "project/assets/creatures_hq" / glb.name)
for f in ["gate/facing_gate_legacy.json", "gate/facing_gate_fixed.json",
          "gate_metrics.json", "movie/telemetry_proof.json",
          "probe_side_contact.jpg", "probe_top_contact.jpg",
          "probe2_side_contact.jpg", "probe2_top_contact.jpg"]:
    src = ROOT / "proof" / f
    if src.exists():
        shutil.copy(src, STAGE / "proof" / pathlib.Path(f).name)
for f in sorted((ROOT / "proof/stills").glob("*.png")):
    shutil.copy(f, STAGE / "proof" / f.name)
# proof video as base64 chunks under GitHub per-file limit
yf = pathlib.Path.home() / "workspace/your_files/god-molecule-animal-facing-dec23.mp4"
if yf.exists():
    data = base64.b64encode(yf.read_bytes()).decode()
    chunk = 8_000_000
    for i in range(0, len(data), chunk):
        (STAGE / "proof" / f"proof.mp4.b64.{i//chunk:02d}").write_text(data[i:i+chunk])
    contact = pathlib.Path.home() / "workspace/your_files/god-molecule-animal-facing-dec23-contact.jpg"
    if contact.exists():
        shutil.copy(contact, STAGE / "proof" / contact.name)
lines = []
for f in sorted(STAGE.rglob("*")):
    if f.is_file():
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        lines.append(f"{h}  {f.relative_to(STAGE.parent.parent.parent)}")
(STAGE / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
print("staged", STAGE, "files", len(lines) + 1)
