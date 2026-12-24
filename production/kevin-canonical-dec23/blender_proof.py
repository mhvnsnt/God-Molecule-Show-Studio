"""Proof renders from KEVIN_CANONICAL.blend. Muse Fringe."""
import bpy, os, math
W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.device = "CPU"
scene.cycles.use_denoising = False
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "VERTEX"
scene.render.resolution_x = 640; scene.render.resolution_y = 512
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.35,0.38,0.45,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=1.2
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun","SUN"))
sun.data.energy=4; sun.rotation_euler=(0.9,0.2,0.6)
scene.collection.objects.link(sun)
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 55
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam

def look(cam, pos, target):
    from mathutils import Vector
    cam.location = pos
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def set_keys(blink=0.0, aa=0.0):
    for obj in bpy.data.objects:
        if not obj.data or not hasattr(obj.data, "shape_keys"):
            continue
        sk = obj.data.shape_keys
        if not sk: continue
        for kb in sk.key_blocks:
            if kb.name.startswith("blink"):
                kb.value = blink
            elif kb.name == "AA":
                kb.value = aa
            elif kb.name == "cheek_raise":
                kb.value = 0.5 * aa
    arm = bpy.data.objects["KEVIN_rig"]
    jaw = arm.pose.bones["Jaw"]
    jaw.rotation_mode = "XYZ"
    jaw.rotation_euler = (0, 0, -0.22) if aa else (0, 0, 0)

shots = [("rest", 0, 0, (0.62, -0.004, 0.775), (0.02, -0.004, 0.74)),
         ("blink", 1, 0, (0.62, -0.004, 0.775), (0.02, -0.004, 0.74)),
         ("talk", 0, 0.85, (0.62, -0.004, 0.755), (0.02, -0.004, 0.72)),
         ("full", 0, 0, (3.4, -1.8, 1.1), (0, 0, 0.7))]
for name, blink, aa, pos, tgt in shots:
    set_keys(blink, aa)
    look(cam, pos, tgt)
    scene.render.filepath = f"{W}/proof/canonical_{name}.png"
    bpy.ops.render.render(write_still=True)
    print(name, flush=True)
