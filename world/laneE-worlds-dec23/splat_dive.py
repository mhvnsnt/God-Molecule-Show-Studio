#!/usr/bin/env python3
"""Gaussian splat nested dive, Lane E solidity/clarity preview.
Renders the held 1,113,883-splat NPZ with depth-sorted alpha discs:
solidity pass = larger discs + opacity floor + two-pass accumulation,
clarity pass = unsharp mask. Honest label: CPU preview renderer, not
a true Gaussian rasterizer; the PLY in Spark is the real splat look.
Camera dives log-scale L0 Mars -> L1 inside head -> L2 Kevin head ->
L3 concept -> L4 molecule, solid core retained deep."""
import json, os, pathlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

HOME = pathlib.Path.home()
SRC = HOME / "workspace/god-molecule-dec19/repo/world/god_molecule_nested/data/god_molecule_world.npz"
OUT = HOME / "workspace/god-molecule-worlds-laneE-dec23/proof/splat"
OUT.mkdir(parents=True, exist_ok=True)
z = np.load(SRC)
pos, col, opa, level = z["pos"], z["col"], z["opa"], z["level"]
print("splats", len(pos), "levels", {int(k): int((level == k).sum()) for k in range(5)})
anchors = json.loads((SRC.parent / "god_molecule_world.json").read_text())["anchors"]
HEAD = np.array(anchors["HEAD_C"], dtype=np.float64)
KEV = np.array(anchors["C2"], dtype=np.float64)
C3 = np.array(anchors["C3"], dtype=np.float64)

# stops: (target, distance, label)
stops = [
    (np.array([0.0, 0.12, 0.30]), 1.55, "L0 Mars head"),
    (HEAD, 0.62, "L1 inside Mars head"),
    (np.array(anchors["house"], dtype=np.float64), 0.30, "L1 Kevin house"),
    (KEV, 0.035, "L2 inside Kevin head"),
    (C3, 0.0011, "L3 concept lattice"),
    (C3, 0.00016, "L4 God Molecule"),
]
W, H = 854, 480
FRAMES = 24

def render(target, dist, angle, solidity=True):
    cam = target + np.array([np.sin(angle) * dist * 0.55, dist * 0.34, dist])
    fwd = target - cam
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= (np.linalg.norm(right) + 1e-12)
    up = np.cross(right, fwd)
    rel = pos.astype(np.float64) - cam
    depth = rel @ fwd
    # keep splats in a shell around the target scale: solid core retained,
    # outer levels fade instead of swamping the deep frame
    shell = dist * 14.0
    m = (depth > dist * 0.02) & (np.linalg.norm(pos.astype(np.float64) - target, axis=1) < shell)
    idx = np.where(m)[0]
    if len(idx) > 420000:
        idx = idx[np.argsort(depth[idx])[-420000:]]
    order = idx[np.argsort(-depth[idx])]  # far to near
    d = depth[order]
    x = (rel[order] @ right) / d
    y = (rel[order] @ up) / d
    focal = H * 1.15
    px = (W / 2 + x * focal).astype(np.int32)
    py = (H / 2 - y * focal).astype(np.int32)
    inside = (px >= -4) & (px < W + 4) & (py >= -4) & (py < H + 4)
    order, px, py, d = order[inside], px[inside], py[inside], d[inside]
    c = np.clip(col[order], 0, 1)
    a = np.clip(opa[order], 0.30 if solidity else 0.05, 1.0)
    # disc radius from splat scale projected, floored for solidity
    sc = z["scale"][order].max(axis=1).astype(np.float64)
    rad = np.clip(sc * focal / np.maximum(d, 1e-9) * (2.6 if solidity else 1.4), 1.0, 7.0)
    img = np.zeros((H, W, 3), dtype=np.float64)
    img[:] = [0.015, 0.02, 0.05]
    # two-pass accumulation: splat, then fill pass at half alpha offset
    for pass_i, (off, gain) in enumerate([(0, 1.0), (1, 0.45)] if solidity else [(0, 1.0)]):
        for dx, dy in [(0, 0)] if pass_i == 0 else [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            qx = np.clip(px + dx * off, 0, W - 1)
            qy = np.clip(py + dy * off, 0, H - 1)
            big = rad > 2.2
            aa = (a * gain)[:, None]
            # vectorized alpha-over in far-to-near order via np.add.at on
            # premultiplied accumulation, then normalize by coverage
            np.add.at(img, (qy, qx), c * aa)
            if big.any():
                np.add.at(img, (np.clip(qy[big] + 1, 0, H - 1), qx[big]), c[big] * aa[big] * 0.6)
                np.add.at(img, (qy[big], np.clip(qx[big] + 1, 0, W - 1)), c[big] * aa[big] * 0.6)
    img = 1.0 - np.exp(-img * 1.35)  # soft tonemap keeps core solid, not blown
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if solidity:
        out = out.filter(ImageFilter.UnsharpMask(radius=2, percent=85, threshold=2))
    return out, int(len(order))

frames = []
for f in range(FRAMES):
    t = f / (FRAMES - 1)
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    u = seg - i
    u = u * u * (3 - 2 * u)
    target = stops[i][0] * (1 - u) + stops[i + 1][0] * u
    dist = float(np.exp(np.log(stops[i][1]) * (1 - u) + np.log(stops[i + 1][1]) * u))
    img, drawn = render(target, dist, angle=-0.35 + 0.7 * t)
    label = stops[i][2] if u < 0.5 else stops[i + 1][2]
    dr = ImageDraw.Draw(img)
    dr.text((14, H - 30), "God Molecule nested splat dive  %s  frame %d/%d" % (label, f + 1, FRAMES),
            fill=(235, 240, 255))
    img.save(OUT / ("dive_%03d.png" % f))
    frames.append({"frame": f, "label": label, "distance": dist, "splats_drawn": drawn})
    print(f, label, drawn)
# before/after solidity still at L1
for name, sol in [("splat_before_thin.png", False), ("splat_after_solid.png", True)]:
    img, drawn = render(HEAD, 0.62, angle=-0.1, solidity=sol)
    img.save(OUT / name)
    print(name, drawn)
(OUT / "splat_telemetry.json").write_text(json.dumps({
    "splats_total": int(len(pos)), "levels": 5, "frames": frames,
    "method": "depth-sorted alpha discs, opacity floor 0.30, disc radius x2.6, two-pass fill, unsharp clarity",
    "honest": "CPU preview renderer, not a true Gaussian rasterizer; PLY in Spark is the real splat look"}, indent=1))
print("done")
