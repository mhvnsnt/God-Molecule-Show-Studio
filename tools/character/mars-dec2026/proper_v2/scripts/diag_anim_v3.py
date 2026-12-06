"""Check for actions/keyframes that could override the jaw pose at render,
and find exactly which upper-lip-band verts have jaw_w=1."""
import bpy, math
import numpy as np
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
print("arm animation_data:", arm.animation_data is not None)
if arm.animation_data:
    print("  action:", arm.animation_data.action)
    if arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            print("  fcurve:", fc.data_path, fc.array_index, "keys:", [(kp.co.x, round(kp.co.y,4)) for kp in fc.keyframe_points])
    print("  drivers:", len(arm.animation_data.drivers))
print("scene frame:", bpy.context.scene.frame_current, "frame_start", bpy.context.scene.frame_start)
# upper-lip band verts with jaw_w=1
n = len(head.data.vertices)
rest = np.empty(n*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(n,3)
vg = head.vertex_groups.get("jaw")
jw = np.zeros(n)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
x,y,z = rest[:,0], rest[:,1], rest[:,2]
mask = (z>0.24)&(z<0.30)&(y<-0.35)&(np.abs(x)<0.12)&(jw>0.9)
print("upper-lip band verts with jaw_w>0.9:", int(mask.sum()))
idx = np.where(mask)[0]
for i in idx[:40]:
    print(f"  v{i} rest=({rest[i,0]:.3f},{rest[i,1]:.3f},{rest[i,2]:.3f}) w={jw[i]:.2f}")
# what material are their faces?
mats = set()
for i in idx:
    v = head.data.vertices[i]
    for p in v.link_loops:
        mats.add(p.face.material_index)
print("their face material_indices:", mats)
# are they rim/wall verts? check distance to mouth rim via y
print("their y range:", rest[idx,1].min(), rest[idx,1].max(), "z range:", rest[idx,2].min(), rest[idx,2].max())
