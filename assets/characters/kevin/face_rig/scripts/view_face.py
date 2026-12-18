import bpy, sys, json, numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BLEND, OUT = argv[0], argv[1]; KEYS = json.loads(argv[2]) if len(argv) > 2 else {}
ZOOM = float(argv[3]) if len(argv) > 3 else 0.12; TGT = argv[4] if len(argv) > 4 else "eyes"
bpy.ops.wm.open_mainfile(filepath=BLEND)
h = bpy.data.objects["KEVIN_head"]
import os
for _h in filter(None, os.environ.get("HIDE", "").split(",")): bpy.data.objects[_h].hide_render = True
for k, v in KEYS.items():
    if k.startswith("prop:"):
        bpy.data.objects["KEVIN_rig"][k[5:]] = v
    elif k.startswith("pose:"):
        bpy.data.objects["KEVIN_rig"].pose.bones[k[5:]].rotation_quaternion = v
    elif h.data.shape_keys and k in h.data.shape_keys.key_blocks: h.data.shape_keys.key_blocks[k].value = v
L = json.load(open("/home/user/work/kevin/face/landmarks_3d.json")); P = np.array(L["rest_coords"]) + np.array(L["offset"])
c = (P[33] + P[263]) / 2 if TGT == "eyes" else (P[13] + P[14]) / 2
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.render.resolution_x = 900; sc.render.resolution_y = 500
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.6, 0.6, 1)
cams = []
for nm, d in [("front", (1, 0, 0)), ("left34", (1, 0.6, 0.15)), ("right34", (1, -0.6, 0.15))]:
    cam = bpy.data.objects.new(nm, bpy.data.cameras.new(nm)); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = ZOOM
    d = Vector(d).normalized(); cam.location = Vector(c) + d * 0.5
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cams.append(cam)
for o in bpy.data.objects:
    if o.type == 'LIGHT': bpy.data.objects.remove(o)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.5
sun.rotation_euler = (Vector((1, 0.3, 0.6))).to_track_quat('Z', 'Y').to_euler()
for i, cam in enumerate(cams):
    sc.camera = cam; sc.render.filepath = OUT + f"_{cam.name}.png"; bpy.ops.render.render(write_still=True)
