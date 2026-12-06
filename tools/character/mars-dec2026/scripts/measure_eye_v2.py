"""Raycast v2 MediaPipe landmarks onto the v2 repaired surface (ortho method).
Adapted from measure_face_ortho.py, mesh=MARS_ORAL_REPAIRED_SURFACE, blend=MARS_LOD2_mouth_v2.blend.
Also computes iris centres (468/473) via pixel->world + raycast/fallback, and eye centres as mean of 4 corner landmarks.
"""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
OUT=Path("/home/hatch/workspace/god-molecule/stream2/derived/eye_measurement")
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend")
# hide orbs/oral so raycast only sees head surface
for n in ["MARS_EYE_L","MARS_EYE_R","MARS_ORAL_TEETH","MARS_ORAL_GUMS","MARS_ORAL_TONGUE","MARS_ORAL_SOCK","MARS_LOD2"]:
    o=bpy.data.objects.get(n)
    if o: o.hide_viewport=True
mesh=bpy.data.objects.get("MARS_ORAL_REPAIRED_SURFACE")
lm=json.loads((OUT/"mvmp478_v2/landmarks.json").read_text())
cam=json.loads(Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs/ortho_camera.json").read_text())
osc=float(cam["orthoScale"]); bounds=cam["bounds"]; centre=Vector(bounds["centre"]); mn=Vector(bounds["min"])
W=H=1024
deps=bpy.context.evaluated_depsgraph_get()
verts=[mesh.matrix_world @ v.co for v in mesh.data.vertices]
kd=KDTree(len(verts))
for i,p in enumerate(verts): kd.insert(tuple(p),i)
kd.balance()
def pixel_to_world(px,py):
    u=(px/W)-0.5; v=0.5-(py/H)
    x=centre.x+u*osc; z=centre.z+v*osc
    origin=Vector((x, mn.y-1.0, z))
    hit, loc, nor, *_ = bpy.context.scene.ray_cast(deps, origin, Vector((0,1,0)))
    if hit and loc.y <= centre.y:
        return (True, loc.copy(), "raycast")
    best=None
    for tol in (0.008,0.015,0.03,0.06):
        col=[q for q in verts if abs(q.x-x)<tol and abs(q.z-z)<tol]
        if col:
            best=min(col, key=lambda q: q.y); break
    if best is not None:
        return (True, best.copy(), "fallback_nearest_vertex_in_column")
    return (hit, loc.copy() if hit else None, "miss")
by={i:(p[0]*W,p[1]*H) for i,p in enumerate(lm["landmarks"])}
GROUPS={
 "eye_A_outer":[33],"eye_A_inner":[133],"eye_A_top":[159],"eye_A_bottom":[145],
 "eye_B_outer":[263],"eye_B_inner":[362],"eye_B_top":[386],"eye_B_bottom":[374],
 "iris_A":[468],"iris_B":[473],
 "brow_A":[105],"brow_B":[334],"nose_tip":[1],
}
res={}
for name,idxs in GROUPS.items():
    hits=[]
    for i in idxs:
        ok,loc,how=pixel_to_world(*by[i])
        hits.append((loc,how,by[i]))
    avg=sum((h[0] for h in hits), Vector())/len(hits)
    res[name]={"point":[round(c,5) for c in avg],"method":hits[0][1],"pixel":[round(hits[0][2][0],1),round(hits[0][2][1],1)]}
    print(name, res[name])
# eye centres as mean of 4 corners
for side,keys in [("A",["eye_A_outer","eye_A_inner","eye_A_top","eye_A_bottom"]),("B",["eye_B_outer","eye_B_inner","eye_B_top","eye_B_bottom"])]:
    pts=[Vector(res[k]["point"]) for k in keys]
    c=sum(pts,Vector())/len(pts)
    fissure=(Vector(res[keys[0]]["point"])-Vector(res[keys[1]]["point"])).length
    opening=(Vector(res[keys[2]]["point"])-Vector(res[keys[3]]["point"])).length
    res[f"eye_{side}_centre_4corner"]={"point":[round(x,5) for x in c],"fissure_m":round(fissure,5),"opening_m":round(opening,5)}
    print(f"eye_{side}_centre", res[f"eye_{side}_centre_4corner"])
(OUT/"v2_raycast.json").write_text(json.dumps(res,indent=2))
print("RAYCAST DONE")
