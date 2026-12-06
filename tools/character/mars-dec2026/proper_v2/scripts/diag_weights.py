"""DIAG — where are the bad jaw weights? Print every head vert with jaw
weight > 0.3 that sits ABOVE the mouth (z > 0.30) or far from the lip line,
plus the weight histogram in the nose/eye/forehead zones.
"""
import bpy
import numpy as np

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
head = [o for o in bpy.data.objects if o.name.startswith("MARS_LOD2_proper")][0]
vg = head.vertex_groups["jaw"]
n = len(head.data.vertices)
co = np.empty(n * 3, dtype=float)
head.data.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
w = np.zeros(n)
for i in range(n):
    try:
        w[i] = vg.weight(i)
    except RuntimeError:
        w[i] = 0.0
print(f"jaw weights: max {w.max():.3f} mean {w.mean():.4f} verts>0.5: {(w > 0.5).sum()} verts 0.1-0.5: {((w > 0.1) & (w <= 0.5)).sum()}")
# zones
zones = {
    "nose/bridge z 0.30-0.42, |x|<0.12, y<-0.35": (co[:, 2] > 0.30) & (co[:, 2] < 0.42) & (np.abs(co[:, 0]) < 0.12) & (co[:, 1] < -0.35),
    "eyes z 0.40-0.48": (co[:, 2] > 0.40) & (co[:, 2] < 0.48),
    "forehead z>0.50": co[:, 2] > 0.50,
    "cheeks z 0.25-0.35, |x|>0.15": (co[:, 2] > 0.25) & (co[:, 2] < 0.35) & (np.abs(co[:, 0]) > 0.15),
    "chin z<0.15": co[:, 2] < 0.15,
    "mouth band z 0.18-0.28, |x|<0.16": (co[:, 2] > 0.18) & (co[:, 2] < 0.28) & (np.abs(co[:, 0]) < 0.16),
}
for name, m in zones.items():
    print(f"  {name}: {m.sum()} verts, max w {w[m].max() if m.any() else 0:.3f}, mean w {w[m].mean() if m.any() else 0:.3f}")
# worst offenders above z=0.30
bad = np.where((w > 0.3) & (co[:, 2] > 0.30))[0]
print(f"verts with w>0.3 above z=0.30: {len(bad)}")
for i in bad[:30]:
    print(f"  vert {i}: w {w[i]:.3f} pos {co[i].round(3)}")
