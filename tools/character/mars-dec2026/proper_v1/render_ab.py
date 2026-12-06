"""A/B proof renders: front + three-quarter from the SAME camera setup for
any head (proper .blend, or the full-res source GLB). Solid-blue mode swaps
in a flat blue material so cracks cannot hide behind texture; textured mode
renders the object's own material. Blend file is NOT saved, so the solid-blue
swap never touches the deliverable.
Camera: lens 85, front at centre + (0, -2.2, +0.03); 3/4 = front position
rotated -35 deg around Z through the head centre. Lights: key sun + fill sun.
Cycles CPU, 32 samples, 960x720, dark background.
Usage: blender -b <blend-or-glb> --factory-startup --python render_ab.py --
  <solidblue|textured> <out_prefix> [object_name]
"""
import bpy, sys, math, mathutils

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0]
OUT_PREFIX = argv[1]
OBJ_NAME = argv[2] if len(argv) > 2 else ""

for o in list(bpy.data.objects):
    if o.name == "Cube":
        bpy.data.objects.remove(o, do_unlink=True)

ob = None
if OBJ_NAME:
    ob = bpy.data.objects.get(OBJ_NAME)
if ob is None:
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    ob = max(meshes, key=lambda o: len(o.data.vertices))
print(f"RENDERING {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} mode={MODE}", flush=True)

if MODE == "solidblue":
    mat = bpy.data.materials.new("DIAG_SOLID_BLUE")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.25, 0.85, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    ob.data.materials.clear()
    ob.data.materials.append(mat)

mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
centre = (mn + mx) / 2
print(f"BOUNDS size={tuple(round(v,4) for v in (mx-mn))} centre={tuple(round(v,4) for v in centre)}", flush=True)

scene = bpy.context.scene
if not scene.world:
    scene.world = bpy.data.worlds.new("ProofWorld")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def light(name, loc, energy, rx, rz):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = energy
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
    lo.location = loc; lo.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    return lo
light("ProofKey", (2.0, -3.0, 3.0), 3.0, 50, 35)
light("ProofFill", (-2.5, -1.0, 1.0), 1.2, 60, -50)

def look_at(o, t):
    d = t - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

cam_data = bpy.data.cameras.new("ProofCam"); cam_data.lens = 85
cam = bpy.data.objects.new("ProofCam", cam_data); scene.collection.objects.link(cam)
cam.location = (centre.x, centre.y - 2.2, centre.z + 0.03)
look_at(cam, centre)
v = mathutils.Vector(cam.location) - centre
rot = mathutils.Matrix.Rotation(math.radians(-35), 4, "Z")
loc2 = centre + rot @ v
cam34_data = bpy.data.cameras.new("Cam_ThreeQuarter"); cam34_data.lens = 85
cam34 = bpy.data.objects.new("Cam_ThreeQuarter", cam34_data); scene.collection.objects.link(cam34)
cam34.location = loc2
look_at(cam34, centre)
print(f"FRONT CAM {tuple(round(v,3) for v in cam.location)}  3/4 CAM {tuple(round(v,3) for v in loc2)}", flush=True)

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

for name, c in [("front", cam), ("threequarter", cam34)]:
    scene.camera = c
    scene.render.filepath = f"{OUT_PREFIX}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {OUT_PREFIX}_{name}.png", flush=True)
print("RENDER_AB: DONE", flush=True)
