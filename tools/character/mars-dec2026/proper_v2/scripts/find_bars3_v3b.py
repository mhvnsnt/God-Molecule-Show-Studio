"""Find stretched faces: head faces in the mouth region (rest) whose verts
have BOTH jaw_w~0 and jaw_w>0.5 - these stretch when the jaw opens.
List rest bbox, material, weights."""
import bpy
import numpy as np
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
head = bpy.data.objects["MARS_LOD2_proper"]
n = len(head.data.vertices)
rest = np.empty(n*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(n,3)
vg = head.vertex_groups.get("jaw")
jw = np.zeros(n)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
hits = []
for p in head.data.polygons:
    iv = list(p.vertices)
    c = rest[iv].mean(axis=0)
    if -0.13 < c[0] < 0.09 and -0.47 < c[1] < -0.37 and 0.18 < c[2] < 0.27:
        ws = [jw[i] for i in iv]
        if min(ws) < 0.1 and max(ws) > 0.5:
            hits.append((p.index, p.material_index, tuple(round(float(v),3) for v in c),
                         [round(float(w),2) for w in ws],
                         [tuple(round(float(v),3) for v in rest[i]) for i in iv]))
print("mixed-weight faces in mouth box:", len(hits))
for h in hits[:30]:
    print(" face", h[0], "mat", h[1], "centre", h[2], "jaw_w", h[3])
    print("   rest verts:", h[4])
print("BARS3 DONE")
