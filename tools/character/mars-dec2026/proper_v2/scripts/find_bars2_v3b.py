"""Find the bars properly: in the EVALUATED (jaw=1) mesh, list head faces with
>=2 verts inside the mouth gap box (deformed), with their rest coords,
material, and jaw weights of their verts."""
import bpy, math
import numpy as np
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones:
    pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
pb = arm.pose.bones["jaw"]; pb.rotation_mode='XYZ'
pb.rotation_euler=(math.radians(15.0),0,0); pb.location=(0,0,-0.045)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = head.evaluated_get(dg)
me = ev.to_mesh()
n = len(me.vertices)
co = np.empty(n*3); me.vertices.foreach_get("co", co); co = co.reshape(n,3)
nr = len(head.data.vertices)
rest = np.empty(nr*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(nr,3)
vg = head.vertex_groups.get("jaw")
jw = np.zeros(nr)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
gap = (co[:,2]>0.15)&(co[:,2]<0.26)&(co[:,1]>-0.46)&(co[:,1]<-0.36)&(np.abs(co[:,0])<0.12)
print("verts in gap box (deformed):", int(gap.sum()))
hits = []
for p in me.polygons:
    iv = list(p.vertices)
    if sum(1 for i in iv if gap[i]) >= 2:
        hits.append((p.index, p.material_index, [tuple(round(float(c),3) for c in rest[i]) for i in iv],
                     [round(float(jw[i]),2) for i in iv]))
print("faces with >=2 verts in gap:", len(hits))
for h in hits[:25]:
    print(" face", h[0], "mat", h[1], "rest:", h[2], "jaw_w:", h[3])
ev.to_mesh_clear()
print("BARS2 DONE")
