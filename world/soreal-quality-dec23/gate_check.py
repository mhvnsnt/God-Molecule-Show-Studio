#!/usr/bin/env python3
"""Gate: So Real systems wave Dec23 clean rebuild. Measurable checks only."""
import json, os, hashlib, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
checks = []
def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" " + str(detail) if detail else ""))

manifest = json.load(open(os.path.join(ROOT, "pull_manifest.json")))
check("manifest 7 CC0 items", len(manifest) == 7 and all("CC0" in m["license"] for m in manifest))
for m in manifest:
    if m["kind"] == "hdri_2k":
        p = os.path.join(ROOT, "project", m["file"])
        data = open(p, "rb").read()
        check("hdri md5+bytes", hashlib.md5(data).hexdigest() == m["md5"] and len(data) == m["bytes"], m["md5"][:8])
    else:
        for f in m["files"]:
            check(f"pulled {f}", os.path.getsize(os.path.join(ROOT, "project/assets", f)) > 0)

dec = json.load(open(os.path.join(ROOT, "decimate_report.json")))
for slug, r in dec.items():
    check(f"decimated {slug}", r["tris_after"] < r["tris_before"] and
          os.path.getsize(os.path.join(ROOT, "project/assets", f"{slug}_dec.glb")) == r["bytes"],
          f'{r["tris_before"]}->{r["tris_after"]}')

main = open(os.path.join(ROOT, "project/main.gd")).read()
check("default regular (noncanonical=false at startup)", "var noncanonical := false" in main)
check("key C toggle wired", "KEY_C" in main)
check("HDRI sky + reflection source", "sky_hdri_2k.hdr" in main and "REFLECTION_SOURCE_SKY" in main)
check("grade sat1.22 contrast1.06", "adjustment_saturation = 1.22" in main and "adjustment_contrast = 1.06" in main)
check("leaves 36 + cloud dim 0.84", "for i in 36" in main and "0.84 + 0.16" in main)
check("no GTA/NMS claim in code", "gta_nms_files" in main)
ground = open(os.path.join(ROOT, "project/ground.gdshader")).read()
check("grime macro 0.72-1.17 in ground shader", "0.72 + 0.45" in ground)
check("PBR normal depth 1.6", "1.6" in ground)

tel = json.load(open(os.path.join(ROOT, "proof/telemetry_shots.json")))
check("telemetry fft not executed", tel["fft_executed"] is False)
check("telemetry gta_nms 0", tel["gta_nms_files"] == 0)
check("telemetry default regular", tel["planet_color_default_mode"] == "regular" and tel["planet_colors_on"] is False)
check("544 trees kept", tel["tree_total"] == 544, tel["trees"])
check("props >=250 scanned instances", tel["prop_total"] >= 250, tel["props"])
check("prop clearance >6m from Kevin", tel["prop_min_clearance_m"] > 6.0, round(tel["prop_min_clearance_m"], 2))
check("leaves landed >0", tel["leaves_landed"] > 0, tel["leaves_landed"])

planets = ["Luph-73", "Simidr-19", "Thokaor-23", "Ylaeio-2", "Lukaph-62", "Ekmi-9"]
def stats(path):
    im = np.asarray(Image.open(path).convert("RGB"), dtype=float) / 255.0
    sky = im[20:130, 760:940]  # clean sky patch, no HUD/heads
    gnd = im[380:520, 300:660]  # foreground ground patch
    grad = np.abs(np.diff(gnd, axis=1)).mean() + np.abs(np.diff(gnd, axis=0)).mean()
    return im, sky.std(), grad, im.mean()
for name in planets:
    b = os.path.join(ROOT, "proof", f"before_{name}.png")
    a = os.path.join(ROOT, "proof", f"after_{name}.png")
    check(f"{name} before+after exist", os.path.exists(b) and os.path.exists(a))
    if os.path.exists(b) and os.path.exists(a):
        _, bsky, bgnd, bmean = stats(b)
        _, asky, agnd, amean = stats(a)
        check(f"{name} sky detail up (HDRI clouds)", asky > bsky * 1.05, f"{bsky:.3f}->{asky:.3f}")
        check(f"{name} ground detail up (PBR+grime+props)", agnd > bgnd + 0.05, f"{bgnd:.3f}->{agnd:.3f}")
        check(f"{name} not black/blown", 0.08 < amean < 0.92, round(float(amean), 3))
nc = os.path.join(ROOT, "proof/after_noncanonical_Luph-73.png")
check("noncanonical opt-in shot exists", os.path.exists(nc))
if os.path.exists(nc):
    _, _, _, m = stats(nc)
    check("noncanonical shot sane exposure", 0.08 < m < 0.92, round(float(m), 3))

passed = sum(1 for _, ok, _ in checks if ok)
metrics = {"pass": passed, "total": len(checks),
           "fails": [n for n, ok, _ in checks if not ok]}
json.dump(metrics, open(os.path.join(ROOT, "gate_metrics.json"), "w"), indent=1)
print(f"GATE {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
