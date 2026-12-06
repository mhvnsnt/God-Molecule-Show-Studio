import bpy, math
from mathutils import Vector
import mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend")
head=[o for o in bpy.data.objects if o.name=='MARS_LOD2_proper'][0]
arm=[o for o in bpy.data.objects if o.name=='MARS_rig_v2'][0]
print("arm custom props:", {k: arm[k] for k in arm.keys() if k not in ('_RNA_UI',)})
for obname in ["MARS_TEETH_LOWER","MARS_TEETH_UPPER","MARS_EYE_L","MARS_EYE_R","MARS_TONGUE"]:
    o=bpy.data.objects[obname]
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    print(obname, "parent", o.parent_bone, "world bbox z", round(min(v.z for v in bb),4), round(max(v.z for v in bb),4),
          "y", round(min(v.y for v in bb),4), round(max(v.y for v in bb),4),
          "matrix_world trans", tuple(round(v,4) for v in o.matrix_world.translation))
    print("   parent_inverse trans", tuple(round(v,4) for v in o.matrix_parent_inverse.translation))
# driver state
jb=arm.pose.bones["jaw"]
print("jaw drivers:", [(d.data_path, d.array_index, d.driver.expression) for d in arm.animation_data.drivers] if arm.animation_data else "no animation_data")
print("jaw pose location:", tuple(round(v,4) for v in jb.location), "rotation:", tuple(round(v,4) for v in jb.rotation_euler))
print("jaw bone matrix (armature space) trans:", tuple(round(v,4) for v in jb.matrix.translation))
# location channel mapping for the NEW straight-down jaw bone
kd=mathutils.kdtree.KDTree(len(head.data.vertices))
for i,v in enumerate(head.data.vertices): kd.insert(v.co,i)
kd.balance()
_, chin_idx, _ = kd.find(Vector((-0.025,-0.462,0.032)))
def chin_co():
    dg=bpy.context.evaluated_depsgraph_get()
    return head.evaluated_get(dg).data.vertices[chin_idx].co.copy()
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
print("rest chin:", tuple(round(v,4) for v in chin_co()))
for ch in range(3):
    jb.location=(0,0,0); jb.rotation_euler=(0,0,0)
    loc=[0,0,0]; loc[ch]=0.04; jb.location=tuple(loc)
    bpy.context.view_layer.update()
    c=chin_co()
    print(f"jaw loc ch{ch} +0.04 -> chin delta mm:", [round((c[i]-head.data.vertices[chin_idx].co[i])*1000,1) for i in range(3)])
    jb.location=(0,0,0)
# does the driver fire when rotation is set?
jb.rotation_mode='XYZ'; jb.rotation_euler=(math.radians(15),0,0)
bpy.context.view_layer.update()
print("after setting jaw rot 15deg: driver location =", tuple(round(v,4) for v in jb.location))
print("chin now:", tuple(round(v,4) for v in chin_co()))
jb.rotation_euler=(0,0,0); jb.location=(0,0,0)
bpy.ops.object.mode_set(mode='OBJECT')
