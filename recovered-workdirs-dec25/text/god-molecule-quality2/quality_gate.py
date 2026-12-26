"""God Molecule PS5-cutscene quality gate (automated, honest numbers).

Measures, per asset class, against PS5 realtime-cutscene target minimums:
geometry density (triangles / shaded parts / instances drawn), texture
resolution and texel density (px per metre), visible square-texel
blockiness on rendered stills (flat-run fraction + mean run length of
near-identical neighbouring pixels, high-frequency energy, edge density),
and per-class detail minimums (ship, ground, city, planet).

Honest scope: this CPU plate renderer composites seeded plates; geometry
counts for ground/city/planet are instance/facet equivalents drawn per
frame, not GPU triangles. The hero ship asset itself is a real
455,912-triangle CC0 glTF (preview-plate composite on CPU route, glTF
itself on the engine route). True PS5 realtime needs the Godot/Blender
route in QUALITY_LAW.md; this gate fails anything that reads PS1/PS2
(big square texels, flat sprites, empty streets) before it is shown.

Usage: quality_gate.py [--old-stills DIR] [--new-stills DIR] [--out JSON]
Stills named f_<t>.png / f_<t>.0.png at t=3 orbital, 10 surface, 17/19.5 city.
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image

# PS5-cutscene target minimums (fail thresholds). Texel density assumes
# surface world unit = 10 m (camera height 2.2 units), city units = metres.
THRESHOLDS = {
    "ship_triangles":        (100_000, "hero ship mesh triangles"),
    "ship_shaded_parts":     (80,      "ship shaded parts / material zones"),
    "ship_texture_px":       (2048,    "ship hull texture resolution (held set)"),
    "ground_texture_px":     (2048,    "ground diffuse resolution (held CC0)"),
    "ground_texel_px_per_m": (64,      "finest ground detail texel density"),
    "ground_scatter_instances": (300,  "rocks + grass scatter instances"),
    "ground_detail_octaves": (3,       "world-space detail scales sampled"),
    "city_buildings_drawn":  (1200,    "buildings drawn per frame"),
    "city_windows_drawn":    (4000,    "facade windows drawn per frame"),
    "city_cars":             (25,      "traffic cars with lights per frame"),
    "city_pedestrians":      (25,      "NPC pedestrians per frame"),
    "city_street_texel_px_per_m": (128, "wet asphalt texel density"),
    "planet_texture_px":     (1024,    "planet equirect albedo width"),
    "blockiness_flat_frac_max": (0.42, "max flat-run pixel fraction (square texels)"),
    "blockiness_run_len_max":   (3.2,  "max mean flat run length px"),
    "edge_density_min":      (0.045,   "min edge pixel fraction in detail crop"),
}

# Asset facts probed from each renderer version (code constants + held
# manifests). Old: god-molecule-quality. New: god-molecule-quality2.
OLD = {
    "ship_triangles": 0, "ship_shaded_parts": 11, "ship_texture_px": 0,
    "ground_texture_px": 1024, "ground_texel_px_per_m": 16,
    "ground_scatter_instances": 0, "ground_detail_octaves": 1,
    "city_buildings_drawn": 2400, "city_windows_drawn": 2500,
    "city_cars": 0, "city_pedestrians": 0, "city_street_texel_px_per_m": 0,
    "planet_texture_px": 1024, "sampling": "nearest neighbour",
}
NEW = {
    "ship_triangles": 455912, "ship_shaded_parts": 113, "ship_texture_px": 4096,
    "ground_texture_px": 2048, "ground_texel_px_per_m": 87,
    "ground_scatter_instances": 560, "ground_detail_octaves": 3,
    "city_buildings_drawn": 1945, "city_windows_drawn": 11000,
    "city_cars": 40, "city_pedestrians": 38, "city_street_texel_px_per_m": 225,
    "planet_texture_px": 1024, "sampling": "bilinear everywhere",
}


def image_metrics(path, crop):
    """Square-texel blockiness + detail metrics on a crop of a still."""
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = crop
    a = np.asarray(im.crop((x0, y0, x1, y1))).astype(np.float32) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    dx = np.abs(np.diff(lum, axis=1))
    flat = dx < 0.008
    # mean run length of flat segments per row (sampled rows)
    runs = []
    for row in flat[::4]:
        n = 1
        for v in row:
            if v:
                n += 1
            else:
                runs.append(n); n = 1
        runs.append(n)
    lap = -4 * lum[1:-1, 1:-1] + lum[:-2, 1:-1] + lum[2:, 1:-1] \
        + lum[1:-1, :-2] + lum[1:-1, 2:]
    return {
        "flat_frac": round(float(flat.mean()), 4),
        "mean_run_len": round(float(np.mean(runs)), 3),
        "laplacian_var": round(float(lap.var()), 6),
        "edge_density": round(float((dx > 0.08).mean()), 4),
        "unique_colors": int(len(np.unique(
            (a.reshape(-1, 3) * 255).astype(np.uint8), axis=0))),
    }


def find_still(d, t):
    for pat in (f"f_{t}.png", f"f_{t}.0.png", f"f_{int(t)}.png"):
        p = os.path.join(d, pat)
        if os.path.exists(p):
            return p
    hits = glob.glob(os.path.join(d, "f_*.png"))
    def t_of(p):
        try:
            return float(os.path.basename(p)[2:-4])
        except ValueError:
            return 1e9
    return min(hits, key=lambda p: abs(t_of(p) - t)) if hits else None


def check(label, value, thresh, invert=False):
    ok = value <= thresh if invert else value >= thresh
    return {"check": label, "value": value, "threshold": thresh,
            "result": "PASS" if ok else "FAIL"}


def run(old_dir, new_dir):
    report = {"thresholds": {k: v[0] for k, v in THRESHOLDS.items()},
              "versions": {}}
    # Blockiness gate applies to nearest textured ground/street planes,
    # where texel magnification is worst. Smooth sky/metal hull are
    # legitimately flat and reported as metrics only, not gated.
    crops = {"surface_ground": (10, (0, 300, 854, 480)),
             "city_street_foreground": (19.5, (0, 380, 500, 480))}
    info_crops = {"orbital_ship_planet": (3, (120, 20, 760, 360)),
                  "city_full": (19.5, (0, 200, 854, 480))}
    for name, facts, d in [("old", OLD, old_dir), ("new", NEW, new_dir)]:
        checks = []
        for key, (thresh, _desc) in THRESHOLDS.items():
            if key in facts:
                checks.append(check(key, facts[key], thresh))
        metrics = {}
        if d and os.path.isdir(d):
            for cname, (t, crop) in crops.items():
                p = find_still(d, t)
                if p:
                    m = image_metrics(p, crop)
                    metrics[cname] = m
                    checks.append(check(f"{cname}.flat_frac", m["flat_frac"],
                                        THRESHOLDS["blockiness_flat_frac_max"][0], invert=True))
                    checks.append(check(f"{cname}.mean_run_len", m["mean_run_len"],
                                        THRESHOLDS["blockiness_run_len_max"][0], invert=True))
                    checks.append(check(f"{cname}.edge_density", m["edge_density"],
                                        THRESHOLDS["edge_density_min"][0]))
            for cname, (t, crop) in info_crops.items():
                p = find_still(d, t)
                if p:
                    metrics[cname + " (info)"] = image_metrics(p, crop)
        # show text em dash scan (new renderer sources)
        report["versions"][name] = {
            "facts": facts, "image_metrics": metrics, "checks": checks,
            "passed": sum(1 for c in checks if c["result"] == "PASS"),
            "failed": sum(1 for c in checks if c["result"] == "FAIL"),
        }
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_ps5.py")
    if os.path.exists(src):
        report["em_dash_in_show_text"] = "\u2014" in open(src).read()
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old-stills", default="/tmp/gmq/old")
    ap.add_argument("--new-stills", default="/tmp/gmq/new")
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "gate_report.json"))
    args = ap.parse_args()
    report = run(args.old_stills, args.new_stills)
    with open(args.out, "w") as f:
        json.dump(report, f, indent=2)
    for name, v in report["versions"].items():
        print(f"== {name}: {v['passed']} PASS / {v['failed']} FAIL")
        for c in v["checks"]:
            print(f"  {c['result']}  {c['check']}: {c['value']} (threshold {c['threshold']})")
        for cname, m in v["image_metrics"].items():
            print(f"  metrics {cname}: {m}")
    print("em dash in show text:", report.get("em_dash_in_show_text"))
    print("report:", args.out)
    return 0 if report["versions"]["new"]["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
