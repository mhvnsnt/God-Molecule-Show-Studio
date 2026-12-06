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
_, chin_idx, _ = kd.find(Vector((-0.025,-0.462,0.032)))
def chin_co():
    dg=bpy.context.evaluated_depsgraph_get()
    return head.evaluated_get(dg).data.vertices[chin_idx].co.copy()
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones["jaw"]
print("rest chin:", tuple(round(v,4) for v in chin_co()))
for ch in range(3):
    pb.location=(0,0,0); pb.rotation_euler=(0,0,0)
    loc=[0,0,0]; loc[ch]=0.04
    pb.location=tuple(loc)
    bpy.context.view_layer.update()
    c=chin_co()
    print(f"jaw location channel {ch} +0.04 -> chin moves to", tuple(round(v,4) for v in c), " delta mm:", [round((c[i]-head.data.vertices[chin_idx].co[i])*1000,1) for i in range(3)])
    pb.location=(0,0,0)
# eye look with matrix_world
eye=bpy.data.objects["MARS_EYE_L"]
def iris_world():
    dg=bpy.context.evaluated_depsgraph_get()
    ev=eye.evaluated_get(dg)
    mw=ev.matrix_world
    pts=[mw @ mv.co for j,p in enumerate(eye.data.polygons) if p.material_index==1 for j in p.vertices]
    return sum(pts, Vector())/len(pts)
print("iris L world rest:", tuple(round(v,4) for v in iris_world()))
pb2=arm.pose.bones["eye.L"]
print("eye.L bone local axes: X", tuple(round(v,2) for v in pb2.matrix.col[0][:3]), "Y", tuple(round(v,2) for v in pb2.matrix.col[1][:3]), "Z", tuple(round(v,2) for v in pb2.matrix.col[2][:3]))
for ax,ang in [('Z',15),('Z',-15),('X',10),('X',-10),('Y',10)]:
    pb2.rotation_mode='XYZ'; pb2.rotation_euler=(0,0,0)
    e=[0,0,0]; e['XYZ'.index(ax)]=math.radians(ang); pb2.rotation_euler=tuple(e)
    bpy.context.view_layer.update()
    print(f"eye.L rot {ax} {ang}: iris world ->", tuple(round(v,4) for v in iris_world()))
    pb2.rotation_euler=(0,0,0)
bpy.ops.object.mode_set(mode='OBJECT')
