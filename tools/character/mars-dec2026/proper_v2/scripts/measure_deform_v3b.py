"""v3b: measure ACTUAL deformed vertex positions via evaluated depsgraph.
Direct bone pose (no drivers in v3 file). Report rest vs jaw=1.0 positions
for: upper-lip band, lower lip rim, chin, cheek. Also print evaluated jaw
bone rotation to confirm the pose reached the depsgraph."""
import bpy, math, json
import numpy as np
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
def evaluated_positions():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = head.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n*3); me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    return co.reshape(n,3)
def pose(frac):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    pb = arm.pose.bones["jaw"]; pb.rotation_mode='XYZ'
    pb.rotation_euler=(math.radians(15.0)*frac,0,0); pb.location=(0,0,-0.045*frac)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev_arm = arm.evaluated_get(dg)
    ev_jaw = ev_arm.pose.bones["jaw"]
    print("frac", frac, "evaluated jaw rot", tuple(round(v,4) for v in ev_jaw.rotation_euler), "loc", tuple(round(v,4) for v in ev_jaw.location))
    return evaluated_positions()
# rest positions (mesh coords)
n = len(head.data.vertices)
rest = np.empty(n*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(n,3)
# jaw weights
jw = np.zeros(n)
vg = head.vertex_groups.get("jaw")
if vg:
    for v in head.data.vertices:
        for g in v.groups:
            if g.group == vg.index: jw[v.index] = g.weight
pose(0.0)
p0 = evaluated_positions()
pose(1.0)
p1 = evaluated_positions()
d = p1 - p0
def region(name, mask):
    if not mask.any(): print(name, "no verts"); return
    dz = d[mask][:,2]*1000; dy = d[mask][:,1]*1000
    print(f"{name}: n={mask.sum()} dz mean {dz.mean():.1f}mm min {dz.min():.1f} max {dz.max():.1f} | dy mean {dy.mean():.1f} | jaw_w mean {jw[mask].mean():.2f} min {jw[mask].min():.2f} max {jw[mask].max():.2f}")
x,y,z = rest[:,0], rest[:,1], rest[:,2]
region("upper_lip_band z0.24-0.30 y<-0.35 |x|<0.12", (z>0.24)&(z<0.30)&(y<-0.35)&(np.abs(x)<0.12))
region("mouth_slit z0.22-0.24 y<-0.38 |x|<0.11", (z>0.22)&(z<0.24)&(y<-0.38)&(np.abs(x)<0.11))
region("lower_lip z0.19-0.22 y<-0.38 |x|<0.11", (z>0.19)&(z<0.22)&(y<-0.38)&(np.abs(x)<0.11))
region("chin z0.05-0.19 y<-0.35 |x|<0.12", (z>0.05)&(z<0.19)&(y<-0.35)&(np.abs(x)<0.12))
region("cheek z0.25-0.35 |x|0.15-0.25", (z>0.25)&(z<0.35)&(np.abs(x)>0.15)&(np.abs(x)<0.25))
# worst stretched faces: faces whose verts move very differently
import itertools
print("max |dz| overall:", np.abs(d[:,2]).max()*1000, "mm")
print("verts with |dz|>20mm:", (np.abs(d[:,2])>0.020).sum(), "verts with |dz|>50mm:", (np.abs(d[:,2])>0.050).sum())
json.dump({"note":"v3b deform check"}, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/deform_v3b.json","w"))
print("DEFORM V3B DONE")
