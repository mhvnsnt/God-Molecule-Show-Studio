import bpy, json, bmesh
import numpy as np
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
head=bpy.data.objects["MARS_LOD2_proper"]
A=json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/mouth_anatomy.json"))
fr=A["frame"]; origin=np.array(fr["origin"]); Mx=np.array(fr["x"]); My=np.array(fr["y"]); Mz=np.array(fr["z"])
loop=np.array(A["contours"]["lip_inner_upper"]+A["contours"]["lip_inner_lower"][::-1], dtype=float)
loop_lx=(loop-origin)@Mx; loop_lz=(loop-origin)@Mz
def in_poly(x,z):
    inside=False
    for i in range(len(loop_lx)):
        x1,z1=loop_lx[i],loop_lz[i]; x2,z2=loop_lx[(i+1)%len(loop_lx)],loop_lz[(i+1)%len(loop_lx)]
        if (z1>z)!=(z2>z):
            xi=x1+(z-z1)*(x2-x1)/(z2-z1)
            if x<xi: inside=not inside
    return inside
bm=bmesh.new(); bm.from_mesh(head.data)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
rows=[]
for f in bm.faces:
    c=f.calc_center_median()
    lx=(np.array(c)-origin)@Mx; ly=(np.array(c)-origin)@My; lz=(np.array(c)-origin)@Mz
    if in_poly(lx,lz):
        rows.append((f.index, round(float(lx),4), round(float(ly),4), round(float(lz),4), f.material_index, len(f.verts)))
print("faces with centre inside lip loop:", len(rows))
import collections
print(collections.Counter((r[4], round(r[2],1)) for r in rows))
for r in rows[:30]: print(r)
bm.free()
print("SHEET DONE")
