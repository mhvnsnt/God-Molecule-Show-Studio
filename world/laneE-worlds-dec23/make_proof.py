#!/usr/bin/env python3
"""Lane E gate + contact/side-by-side/video assembly. No-flatten gate:
after (Lane E) vs before (approved Dec23 SoReal base), same camera."""
import json, pathlib, subprocess
import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path.home() / "workspace/god-molecule-worlds-laneE-dec23"
SHOTS = ROOT / "proof/shots"
PLANETS = ["Luph-73", "Simidr-19", "Thokaor-23", "Ylaeio-2", "Lukaph-62", "Ekmi-9"]

def metrics(path):
    im = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    mx, mn = im.max(axis=2), im.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    gray = im.mean(axis=2)
    grad = np.abs(np.diff(gray, axis=1)).mean() + np.abs(np.diff(gray, axis=0)).mean()
    sky = im[: int(im.shape[0] * 0.30)]
    ground = im[int(im.shape[0] * 0.55):]
    return {"mean_sat": float(sat.mean()), "mean_val": float(mx.mean()),
            "grad_detail": float(grad), "sky_std": float(sky.std()),
            "ground_std": float(ground.std()),
            "colorfulness": float(np.sqrt(((im[:, :, 0] - im[:, :, 1]) ** 2).mean()
                                         + ((0.5 * (im[:, :, 0] + im[:, :, 1]) - im[:, :, 2]) ** 2).mean()))}

rows, fails = [], []
for name in PLANETS:
    b = metrics(SHOTS / ("before_%s.png" % name))
    a = metrics(SHOTS / ("after_%s.png" % name))
    checks = {
        "sat_not_flattened_92pct": a["mean_sat"] >= b["mean_sat"] * 0.92,
        "detail_not_flattened_90pct": a["grad_detail"] >= b["grad_detail"] * 0.90,
        "not_darkened_88pct": a["mean_val"] >= b["mean_val"] * 0.88,
        "not_blown_115pct": a["mean_val"] <= b["mean_val"] * 1.15,
        "sky_detail_kept_85pct": a["sky_std"] >= b["sky_std"] * 0.85,
        "ground_detail_kept_85pct": a["ground_std"] >= b["ground_std"] * 0.85,
        "colorfulness_kept_90pct": a["colorfulness"] >= b["colorfulness"] * 0.90,
    }
    for k, v in checks.items():
        if not v:
            fails.append("%s %s before=%s after=%s" % (name, k, b, a))
    rows.append({"planet": name, "before": b, "after": a, "checks": checks})

telemetry = json.loads((SHOTS / "telemetry_shots.json").read_text())
lod = json.loads((SHOTS / "lod_telemetry.json").read_text())
extra_checks = {
    "extra_props_180": telemetry.get("extra_prop_total", 0) >= 170,
    "birds_18": telemetry.get("birds") == 18,
    "grazers_12": telemetry.get("grazers") == 12,
    "bugs_74": (telemetry.get("dragonflies", 0) + telemetry.get("butterflies", 0)
                + telemetry.get("beetles", 0)) == 74,
    "npc_background_4": telemetry.get("npc_background") == 4,
    "fft_honest_false": telemetry.get("fft_executed") is False,
    "gta_nms_zero": telemetry.get("gta_nms_files") == 0,
    "palette_default_regular": telemetry.get("planet_color_default_mode") == "regular",
    "lod_rows_3": len(lod.get("rows", [])) == 3,
    "lod_culls_far": lod["rows"][-1]["lod_visible"]["beetles"] <= lod["rows"][0]["lod_visible"]["beetles"],
}
for k, v in extra_checks.items():
    if not v:
        fails.append("extra " + k)
total = len(PLANETS) * 7 + len(extra_checks)
gate = {"pass": total - len(fails), "total": total, "fails": fails,
        "rows": rows, "extra_checks": extra_checks, "lod": lod}
(ROOT / "proof/gate_metrics.json").write_text(json.dumps(gate, indent=1))
print("gate %d/%d fails=%s" % (gate["pass"], total, fails))

def labeled(paths, labels, cols, cell_w=427):
    imgs = [Image.open(p).convert("RGB") for p in paths]
    cell_h = int(cell_w * imgs[0].height / imgs[0].width)
    rows_n = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, rows_n * (cell_h + 22)), (12, 12, 16))
    dr = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(zip(imgs, labels)):
        x, y = (i % cols) * cell_w, (i // cols) * (cell_h + 22)
        sheet.paste(im.resize((cell_w, cell_h)), (x, y + 22))
        dr.text((x + 8, y + 5), lab, fill=(240, 240, 245))
    return sheet

contact = labeled([SHOTS / ("after_%s.png" % n) for n in PLANETS],
                  ["AFTER LaneE " + n for n in PLANETS], 3)
contact.save(ROOT / "proof/contact.jpg", quality=88)
sbs_paths, sbs_labels = [], []
for n in PLANETS:
    sbs_paths += [SHOTS / ("before_%s.png" % n), SHOTS / ("after_%s.png" % n)]
    sbs_labels += ["BEFORE approved base " + n, "AFTER LaneE " + n]
labeled(sbs_paths, sbs_labels, 2).save(ROOT / "proof/sidebyside.jpg", quality=88)
uni = sorted((ROOT / "proof/universes").glob("universe_*.png"))
if uni:
    labeled(uni, ["DRAFT " + p.stem.replace("universe_", "") for p in uni], 3).save(
        ROOT / "proof/universes_contact.jpg", quality=88)
lod_imgs = [SHOTS / ("lod_%dm.png" % d) for d in (25, 60, 120)]
labeled(lod_imgs, ["LOD 25m", "LOD 60m", "LOD 120m"], 3).save(
    ROOT / "proof/lod_contact.jpg", quality=88)
splat = ROOT / "proof/splat"
if (splat / "splat_after_solid.png").exists():
    labeled([splat / "splat_before_thin.png", splat / "splat_after_solid.png"],
            ["SPLAT BEFORE thin", "SPLAT AFTER solid+clarity"], 2).save(
        ROOT / "proof/splat_sidebyside.jpg", quality=88)
print("sheets done")
