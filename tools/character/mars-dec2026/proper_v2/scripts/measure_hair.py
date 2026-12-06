"""Measure dread-tip lag from the evaluated mesh in the hair clip file.

For each region, take the tip verts (t>0.85 along the strand fall
direction, same F/L95 as build_hair.py), track their centroid world
position per frame, and report the tip swing angle (horizontal angle
of the tip centroid around the head axis, minus its rest angle) next
to the head yaw at that frame. Lag = head yaw - tip swing while the
head is turning; overshoot = tip swing still moving after head yaw
is back to 0.
"""
import bpy, math, json
from mathutils import Vector

CLIP = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair_clip.blend"
with open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_hair_log.json") as f:
    info = json.load(f)
bpy.ops.wm.open_mainfile(filepath=CLIP)
sc = bpy.context.scene
arm = bpy.data.objects["MARS_rig_v2"]
obj = bpy.data.objects["MARS_LOD2_proper"]
mesh = obj.data
REGIONS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]
tip_idx = {}
for name in REGIONS:
    F = Vector(info[name]["F"]); anchor = Vector(info[name]["anchor"]); L95 = info[name]["L95"]
    g = obj.vertex_groups[name + "_tip"]
    idxs = []
    for v in mesh.vertices:
        w = 0.0
        for gr in v.groups:
            if gr.group == g.index:
                w = gr.weight
        if w > 0.85:
            idxs.append(v.index)
    tip_idx[name] = idxs
    print(name, "tip verts w>0.85:", len(idxs))

FRAMES = [0, 12, 20, 24, 28, 36, 44, 52, 60, 68, 76, 84, 95]
rest_ang = {}
rows = []
for f in FRAMES:
    sc.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    head_yaw = math.degrees(arm.pose.bones["head"].rotation_euler.y)
    head_pitch = math.degrees(arm.pose.bones["head"].rotation_euler.x)
    row = {"frame": f, "head_yaw": round(head_yaw, 2), "head_pitch": round(head_pitch, 2)}
    for name in REGIONS:
        pts = [me.vertices[i].co for i in tip_idx[name]]
        c = sum(pts, Vector()) / len(pts)
        # world position: mesh object has ~identity transform; use matrix_world
        cw = obj.matrix_world @ c
        ang = math.degrees(math.atan2(cw.y, cw.x))
        if f == 0:
            rest_ang[name] = ang
        row[name + "_swing_deg"] = round(ang - rest_ang[name], 2)
        row[name + "_tip_world"] = [round(v, 3) for v in cw]
    rows.append(row)
    ev.to_mesh_clear()
    print(f"f{f:3d} head yaw {head_yaw:6.1f} pitch {head_pitch:5.1f} | " +
          " ".join(f"{n.split('_')[1]}:{row[n+'_swing_deg']:+.1f}" for n in REGIONS))
with open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/measure_hair_log.json", "w") as fh:
    json.dump(rows, fh, indent=2)
print("SAVED measure_hair_log.json")
