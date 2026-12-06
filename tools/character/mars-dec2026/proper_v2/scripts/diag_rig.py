import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend")
head=[o for o in bpy.data.objects if o.name=='MARS_LOD2_proper'][0]
arm=[o for o in bpy.data.objects if o.name=='MARS_rig_v2'][0]
print("head parent:", head.parent.name if head.parent else None, "modifiers:", [(m.name,m.type,getattr(m,'object',None).name if getattr(m,'object',None) else None) for m in head.modifiers])
print("groups:", [(g.name, g.index) for g in head.vertex_groups])
import mathutils
kd=mathutils.kdtree.KDTree(len(head.data.vertices))
for i,v in enumerate(head.data.vertices): kd.insert(v.co,i)
kd.balance()
for label,p in [("chin",Vector((-0.025,-0.462,0.032))),("lip",Vector((-0.037,-0.431,0.236))),("forehead",Vector((-0.033,-0.231,0.609))),("dreadtop",Vector((0,0.02,0.65)))]:
    c,idx,d=kd.find(p)
    v=head.data.vertices[idx]
    print(label,"vert",idx,"co",tuple(round(x,3) for x in v.co),"groups",[(head.vertex_groups[g.group].name, round(g.weight,2)) for g in v.groups])
def eval_co(obj, idx):
    dg=bpy.context.evaluated_depsgraph_get()
    return obj.evaluated_get(dg).data.vertices[idx].co.copy()
# pose jaw 20 deg about local X, and also try local Y/Z to see which axis moves the chin
_, chin_idx, _ = kd.find(Vector((-0.025,-0.462,0.032)))
_, lip_idx, _ = kd.find(Vector((-0.037,-0.431,0.236)))
rest_chin = head.data.vertices[chin_idx].co.copy()
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones["jaw"]
print("jaw bone matrix (pose space): head", tuple(round(v,3) for v in pb.head), "tail", tuple(round(v,3) for v in pb.tail), "matrix col X", tuple(round(v,2) for v in pb.matrix.col[0][:3]))
for axis, ang in [('X',20),('X',-20),('Y',20),('Z',20)]:
    pb.rotation_mode='XYZ'
    pb.rotation_euler=(0,0,0)
    if axis=='X': pb.rotation_euler=(math.radians(ang),0,0)
    elif axis=='Y': pb.rotation_euler=(0,math.radians(ang),0)
    else: pb.rotation_euler=(0,0,math.radians(ang))
    bpy.context.view_layer.update()
    c=eval_co(head, chin_idx); l=eval_co(head, lip_idx)
    print(f"jaw rot {axis} {ang}deg: chin z {c.z:.4f} (drop {(rest_chin.z-c.z)*1000:.1f}mm) y {c.y:.4f} lip z {l.z:.4f}")
pb.rotation_euler=(0,0,0)
bpy.ops.object.mode_set(mode='OBJECT')
# lower teeth parenting check: rotate jaw 20 X, read teeth bbox
teeth=bpy.data.objects["MARS_TEETH_LOWER"]
print("teeth parent:", teeth.parent.name if teeth.parent else None, teeth.parent_type, teeth.parent_bone)
