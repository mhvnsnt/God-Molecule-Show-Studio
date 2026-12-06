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
for mat, name in ((0, "skin"), (2, "wall")):
    hits = []
    for p in head.data.polygons:
        if p.material_index != mat: continue
        iv = list(p.vertices)
        c = rest[iv].mean(axis=0)
        if -0.14 < c[0] < 0.09 and -0.47 < c[1] < -0.37 and 0.18 < c[2] < 0.27:
            ws = [jw[i] for i in iv]
            if min(ws) < 0.1 and max(ws) > 0.9:
                hits.append((p.index, tuple(round(float(v),3) for v in c)))
    print(name, "mixed-weight faces in mouth box:", len(hits))
    for h in hits: print("   face", h[0], "centre", h[1])
print("COUNT DONE")
