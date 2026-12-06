import bpy, json, math
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend")
out={}
for o in bpy.data.objects:
    info={"type":o.type,"location":[round(c,6) for c in o.location],"scale":[round(c,6) for c in o.scale],"dimensions":[round(c,6) for c in o.dimensions] if o.type=='MESH' else None,"hide_render":o.hide_render}
    if o.type=='MESH' and o.data:
        info["verts"]=len(o.data.vertices)
        # world bounding box
        bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        info["bbox_min"]=[round(min(v[i] for v in bb),6) for i in range(3)]
        info["bbox_max"]=[round(max(v[i] for v in bb),6) for i in range(3)]
        # for eye spheres, compute actual mesh centre in world: mean of verts
        if 'EYE' in o.name:
            import mathutils
            vs=[o.matrix_world @ v.co for v in o.data.vertices]
            c=sum(vs, mathutils.Vector())/len(vs)
            info["mesh_centre_world"]=[round(x,6) for x in c]
            # radius: max distance from centre
            info["radius_max_m"]=round(max((v-c).length for v in vs),6)
            info["radius_min_m"]=round(min((v-c).length for v in vs),6)
            info["front_surface_y_m"]=round(min(v.y for v in vs),6)  # most forward = most negative Y
            info["back_surface_y_m"]=round(max(v.y for v in vs),6)
    out[o.name]=info
    print(o.name, info)
Path("/home/hatch/workspace/god-molecule/stream2/derived/eye_measurement/v2_blend_dump.json").write_text(json.dumps(out,indent=2))
print("DUMP DONE")
