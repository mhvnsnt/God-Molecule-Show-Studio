"""Find the blue bars: head faces whose DEFORMED verts span the mouth opening
at jaw=1 (one vert above the aperture, one below), i.e. faces bridging the hole."""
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
# rest coords for reference
nr = len(head.data.vertices)
rest = np.empty(nr*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(nr,3)
hits = []
for p in me.polygons:
    vs = [co[i] for i in p.vertices]
    zs = [v[2] for v in vs]; xs = [v[0] for v in vs]; ys = [v[1] for v in vs]
    if max(zs) > 0.24 and min(zs) < 0.16 and max(abs(v) for v in xs) < 0.11 and min(ys) < -0.35:
        hits.append((p.index, p.material_index, len(p.vertices),
                     [tuple(round(float(c),3) for c in rest[i]) for i in p.vertices]))
print("bridging faces:", len(hits))
for h in hits[:30]:
    print(" face", h[0], "mat", h[1], "verts", h[2], "rest:", h[3])
ev.to_mesh_clear()
print("BARS DONE")
