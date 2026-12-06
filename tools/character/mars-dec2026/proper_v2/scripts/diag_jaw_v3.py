import bpy, numpy as np
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm=bpy.data.objects["MARS_rig_v2"]
head=bpy.data.objects["MARS_LOD2_proper"]
print("drivers:", [(fc.data_path, fc.driver.expression) for fc in arm.animation_data.drivers] if arm.animation_data else "NO ANIM DATA")
print("jaw_open prop:", arm.get("jaw_open"))
def measure(frac):
    arm["jaw_open"]=frac
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='POSE')
    pb=arm.pose.bones["jaw"]
    print(f"frac {frac}: jaw bone rot {tuple(round(v,4) for v in pb.rotation_euler)} loc {tuple(round(v,4) for v in pb.location)}")
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ev=head.evaluated_get(dg)
    n=len(ev.data.vertices)
    co=np.empty(n*3); ev.data.vertices.foreach_get("co", co)
    return co.reshape(n,3)
r0=measure(0.0)
r1=measure(1.0)
d=np.linalg.norm(r1-r0,axis=1)
print("disp max mm", float(d.max()*1000), "mean", float(d.mean()*1000), "verts>5mm", int((d>0.005).sum()), "verts>70mm", int((d>0.07).sum()))
# chin vert approx
import mathutils
kd=mathutils.kdtree.KDTree(len(head.data.vertices))
for i,v in enumerate(head.data.vertices): kd.insert(v.co,i)
kd.balance()
for label,p in (("chin",Vector((-0.025,-0.462,0.032))),("lip",Vector((-0.037,-0.431,0.236))),("nose",Vector((0,-0.40,0.35)))):
    c,idx,dist=kd.find(p)
    print(label, "rest", [round(float(v),4) for v in r0[idx]], "open", [round(float(v),4) for v in r1[idx]], "disp_mm", round(float(d[idx]*1000),1))
