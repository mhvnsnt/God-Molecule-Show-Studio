"""Inspect oral objects in world space (Blender, read-only).
Print matrix, world bounds, and shape-key jaw_open delta direction.
Usage: blender -b derived/MARS_LOD2_oral.blend --factory-startup --python inspect_oral_world.py
"""
import bpy, json
from mathutils import Vector
out={}
for name in ["MARS_ORAL_TEETH","MARS_ORAL_GUMS","MARS_ORAL_TONGUE","MARS_ORAL_SOCK","MARS_ORAL_REPAIRED_SURFACE"]:
    o=bpy.data.objects.get(name)
    if not o: continue
    pts=[o.matrix_world @ v.co for v in o.data.vertices]
    mn=[min(p[i] for p in pts) for i in range(3)]
    mx=[max(p[i] for p in pts) for i in range(3)]
    print(f"{name} world_min={[round(x,4) for x in mn]} world_max={[round(x,4) for x in mx]} size={[round(mx[i]-mn[i],4) for i in range(3)]}")
    print(f"  matrix_world translation={tuple(round(x,4) for x in o.matrix_world.translation)} scale={tuple(round(x,3) for x in o.matrix_world.to_scale())} rot_euler={[round(x,2) for x in o.matrix_world.to_euler()]}")
    out[name]={"world_min":mn,"world_max":mx,"size":[mx[i]-mn[i] for i in range(3)]}
    if o.data.shape_keys:
        kb=o.data.shape_keys.key_blocks.get("jaw_open")
        if kb:
            # mean delta in world space (approx: local delta rotated by matrix)
            deltas=[]
            for i,v in enumerate(o.data.vertices):
                d=kb.data[i].co - v.co
                deltas.append(o.matrix_world.to_3x3() @ d)
            import math
            mean=[sum(d[i] for d in deltas)/len(deltas) for i in range(3)]
            mxd=[max(abs(d[i]) for d in deltas) for i in range(3)]
            print(f"  jaw_open mean_delta_world={[round(x,5) for x in mean]} max_abs={[round(x,5) for x in mxd]}")
            out[name]["jaw_mean_delta_world"]=mean
            out[name]["jaw_max_delta_world"]=mxd
print(json.dumps(out, indent=2))
