import bpy, numpy as np
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm=bpy.data.objects["MARS_rig_v2"]
head=bpy.data.objects["MARS_LOD2_proper"]
for fc in arm.animation_data.drivers:
    print("driver", fc.data_path, "expr", fc.driver.expression, "muted", fc.mute, "valid", fc.driver.is_valid, "vars", [(v.name, v.type, v.targets[0].id.name if v.targets and v.targets[0].id else None, v.targets[0].data_path if v.targets else None) for v in fc.driver.variables])
def eval_chin():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ev=head.evaluated_get(dg)
    n=len(ev.data.vertices); co=np.empty(n*3); ev.data.vertices.foreach_get("co", co); co=co.reshape(n,3)
    import mathutils
    kd=mathutils.kdtree.KDTree(len(head.data.vertices))
    for i,v in enumerate(head.data.vertices): kd.insert(v.co,i)
    kd.balance()
    c,idx,dist=kd.find(Vector((-0.025,-0.462,0.032)))
    return co[idx], idx
print("rest chin", eval_chin())
# manual pose
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones["jaw"]
pb.rotation_mode='XYZ'
pb.rotation_euler=(0.261799,0,0)
pb.location=(0,0,-0.045)
print("manual jaw rot set", tuple(pb.rotation_euler))
bpy.ops.object.mode_set(mode='OBJECT')
print("manual chin", eval_chin())
# now try driver path with a scene frame change / depsgraph tag
arm["jaw_open"]=1.0
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()
print("after jaw_open=1 + frame_set, jaw bone rot", tuple(arm.pose.bones["jaw"].rotation_euler))
print("driver chin", eval_chin())
