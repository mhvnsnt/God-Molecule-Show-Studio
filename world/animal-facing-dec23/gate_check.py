#!/usr/bin/env python3
# Muse Fringe: facing + quality gate.
import json, pathlib
ROOT = pathlib.Path.home() / "workspace/god-molecule-animal-facing-dec23"
L = json.loads((ROOT / "proof/gate/facing_gate_legacy.json").read_text())
F = json.loads((ROOT / "proof/gate/facing_gate_fixed.json").read_text())
HQ = json.loads((ROOT / "prep_hq_report.json").read_text())
main = (ROOT / "project/main.gd").read_text()
frames = len(list((ROOT / "proof/movie").glob("frame_*.png")))
cur = [v for v in HQ.values() if v["kind"] == "current_hq"]
added = [k for k, v in HQ.items() if v["kind"] == "added_hq"]
checks = {
 "legacy_worst_dot_is_-1": L["worst_min_dot"] < -0.999,
 "fixed_worst_min_dot>=0.999": F["worst_min_dot"] >= 0.999,
 "species_gated>=36": F["species_count"] >= 36,
 "every_species_fixed_min>=0.999": all(v["min_dot"] >= 0.999 for v in F["species"].values()),
 "no_heading_plus_PI_outside_legacy": "heading\"] + PI" not in main and 'heading"] + _forward_offset' in main,
 "hq_current>=20": len(cur) >= 20,
 "hq_added_8": len(added) == 8,
 "hq_tris_up": sum(v["tris_hq"] for v in cur) > 200000,
 "current_models_kept_on_disk": (ROOT / "project/assets/creatures/cartoon-hippo.glb").exists(),
 "proof_frames>=160": frames >= 160,
}
gate = {"pass": sum(checks.values()), "total": len(checks), "checks": checks,
        "legacy_worst_min_dot": L["worst_min_dot"],
        "fixed_worst_min_dot": F["worst_min_dot"],
        "species": F["species_count"], "frames": frames,
        "hq_current_species": len(cur), "hq_added_species": sorted(added),
        "hq_current_tris_total": sum(v["tris_hq"] for v in cur)}
(ROOT / "proof/gate_metrics.json").write_text(json.dumps(gate, indent=1))
print(json.dumps(gate, indent=1))
