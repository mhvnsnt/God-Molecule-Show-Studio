import bpy, json, collections
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
head=bpy.data.objects["MARS_LOD2_proper"]
print("materials:", [m.name if m else None for m in head.data.materials])
c=collections.Counter(p.material_index for p in head.data.polygons)
print("faces by material_index:", dict(c))
# wall faces = faces with material 2, where are they?
import numpy as np
co=np.empty(len(head.data.vertices)*3); head.data.vertices.foreach_get("co", co); co=co.reshape(-1,3)
for mi in sorted(c):
    idx=[i for i,p in enumerate(head.data.polygons) if p.material_index==mi]
    cents=np.array([head.data.polygons[i].center for i in idx])
    print(f"mat {mi} n={len(idx)} centre x {cents[:,0].min():.3f}..{cents[:,0].max():.3f} y {cents[:,1].min():.3f}..{cents[:,1].max():.3f} z {cents[:,2].min():.3f}..{cents[:,2].max():.3f}")
    if mi==2:
        print("  sample centres (mouth wall?):", [[round(float(v),3) for v in cents[i]] for i in range(0, min(8,len(idx)))])
