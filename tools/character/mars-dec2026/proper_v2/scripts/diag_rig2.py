import bpy, math
from mathutils import Vector
import mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend")
head=[o for o in bpy.data.objects if o.name=='MARS_LOD2_proper'][0]
arm=[o for o in bpy.data.objects if o.name=='MARS_rig_v2'][0]
kd=mathutils.kdtree.KDTree(len(head.data.vertices))
for i,v in enumerate(head.data.vertices): kd.insert(v.co,i)
kd.balance()
probes={
 "chin":(-0.025,-0.462,0.032),
 "lower_lip_surface":(-0.037,-0.445,0.215),
 "lower_lip_rim":(-0.037,-0.438,0.232),
 "upper_lip":(-0.036,-0.440,0.252),
 "mouth_corner_L":(-0.140,-0.395,0.208),
 "cheek":(-0.15,-0.35,0.30),
 "forehead":(-0.033,-0.231,0.609),
 "dread_top":(0.0,0.0,0.75),
}
idx={}
for k,p in probes.items():
    c,i,d=kd.find(Vector(p)); idx[k]=i
    v=head.data.vertices[i]
    print(k,"vert",i,"rest",tuple(round(x,4) for x in v.co),"groups",[(head.vertex_groups[g.group].name, round(g.weight,2)) for g in v.groups])
def eval_all(deg):
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='POSE')
    pb=arm.pose.bones["jaw"]; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(deg),0,0)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mv=head.evaluated_get(dg).data.vertices
    out={k: mv[i].co.copy() for k,i in idx.items()}
    teeth=bpy.data.objects["MARS_TEETH_LOWER"]
    bb=[teeth.matrix_world @ Vector(c) for c in teeth.bound_box]
    out["_teeth_z"]=(min(v.z for v in bb), max(v.z for v in bb))
    bpy.ops.object.mode_set(mode='OBJECT')
    return out
rest=eval_all(0)
for deg in (20,28):
    o=eval_all(deg)
    print(f"--- jaw {deg}deg ---")
    for k in probes:
        print(f"  {k}: dz {(o[k].z-rest[k].z)*1000:+.1f}mm dy {(o[k].y-rest[k].y)*1000:+.1f}mm")
    print("  lower teeth z:", [round(v,4) for v in o["_teeth_z"]], "vs rest", [round(v,4) for v in rest["_teeth_z"]])
eval_all(0)
# blink check: set blink_L=1, measure upper lid vert
kb=head.data.shape_keys.key_blocks["blink_L"]
kb.value=1.0
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
mv=head.evaluated_get(dg).data.vertices
c,i,d=kd.find(Vector((-0.150,-0.258,0.444)))  # upper lid negX
print("blink_L: upper lid vert rest", tuple(round(x,4) for x in head.data.vertices[i].co), "-> blinked", tuple(round(x,4) for x in mv[i].co))
kb.value=0.0
# eye look check
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
eye=bpy.data.objects["MARS_EYE_L"]
def iris_c():
    dg=bpy.context.evaluated_depsgraph_get()
    mv=eye.evaluated_get(dg).data.vertices
    # iris verts: material index 1
    import numpy as np
    pts=[mv[j].co for j,p in enumerate(eye.data.polygons) if p.material_index==1 for j in p.vertices]
    return Vector(sum(pts, Vector())/len(pts))
print("iris L rest:", tuple(round(v,4) for v in iris_c()))
for ax,ang in [('Z',15),('Z',-15),('X',10)]:
    pb=arm.pose.bones["eye.L"]; pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)
    if ax=='Z': pb.rotation_euler=(0,0,math.radians(ang))
    else: pb.rotation_euler=(math.radians(ang),0,0)
    bpy.context.view_layer.update()
    print(f"eye.L rot {ax} {ang}: iris ->", tuple(round(v,4) for v in iris_c()))
    pb.rotation_euler=(0,0,0)
bpy.ops.object.mode_set(mode='OBJECT')
