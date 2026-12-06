import bpy
import numpy as np
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3c.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
head = bpy.data.objects["MARS_LOD2_proper"]
n = len(head.data.vertices)
vg = head.vertex_groups["jaw"]
jw = np.zeros(n)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
for p in head.data.polygons:
    if p.material_index != 0: continue
    c = p.center
    if -0.14 < c.x < 0.09 and -0.47 < c.y < -0.37 and 0.18 < c.z < 0.27:
        ws = [jw[i] for i in p.vertices]
        if min(ws) < 0.1 and max(ws) > 0.9:
            print("remaining mixed face", p.index, "centre", tuple(round(float(v),3) for v in c), "jaw_w", [round(float(w),2) for w in ws])
print("CHECK DONE")
