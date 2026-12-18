"""Dec 18 proof renders of MARS_proper_v2_auto.blend (auto-placed mouth + auto-solved blink).
Canon look: black void, white glowing eyes, 640x480. Usage: render_dec18.py stills|clip"""
import bpy, math, sys, os
from mathutils import Vector
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "stills"
B = "/home/user/work/stream2/derived/proper_v2/MARS_proper_v2_auto.blend"
OUT = "/home/user/work/stream2/derived/proper_v2/renders_dec18/"
bpy.ops.wm.open_mainfile(filepath=B)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.6
sc.render.resolution_x, sc.render.resolution_y = 640, 480
w = bpy.data.worlds.new("void"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); sc.world = w
for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
def L(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, -0.25, 0.35)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
L("key", (-1.2, -2.2, 1.4), 300, 1.5); L("fill", (1.4, -1.8, 0.6), 130, 2.0, (0.8, 0.85, 1)); L("rim", (0, 1.8, 1.5), 200, 1.5, (0.6, 0.75, 1))
L("mouth", (0, -1.3, 0.22), 25, 0.6)
def cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
FRONT = cam("front", (-0.02, -2.9, 0.38), (-0.02, -0.2, 0.36), 50)
TQ = cam("tq", (-1.6, -2.4, 0.5), (-0.02, -0.2, 0.36), 50)
EYES = cam("eyes", (-0.02, -1.4, 0.45), (-0.02, -0.25, 0.44), 70)
MOUTH = cam("mouth", (-0.03, -1.3, 0.24), (-0.03, -0.42, 0.21), 85)
em = bpy.data.materials["MARS_EYE_WHITE_CANON"].node_tree.nodes["Emission"]; em.inputs["Strength"].default_value = 5.0  # luminous under AgX
arm = bpy.data.objects["MARS_rig_v2"]; head = bpy.data.objects["MARS_LOD2_proper"]
KB = head.data.shape_keys.key_blocks; TKB = bpy.data.objects["MARS_TONGUE"].data.shape_keys.key_blocks
def pose(jaw=0.0, **k):
    arm["jaw_open"] = jaw
    for kb in KB: kb.value = 0.0
    for n, v in k.items(): KB[n].value = v
    arm.update_tag(); bpy.context.view_layer.update()
def shot(c, name):
    sc.camera = c; sc.render.filepath = OUT + name; bpy.ops.render.render(write_still=True); print("RENDERED", name)
if MODE == "stills":
    pose(); shot(FRONT, "01_front_rest.png"); shot(TQ, "02_threequarter_rest.png")
    for v, nm in [(0, "03_eyes_open.png"), (0.5, "04_eyes_half.png"), (1.0, "05_eyes_closed.png")]:
        pose(blink_L=v, blink_R=v); shot(EYES, nm)
    pose(); shot(MOUTH, "06_mouth_rest.png")
    pose(0.55, AA=0.8); shot(MOUTH, "07_mouth_AA_open.png")
    pose(0.25, OH=1.0); shot(MOUTH, "08_mouth_OH.png")
    pose(0.15, EE=1.0); shot(MOUTH, "09_mouth_EE.png")
    pose(0.55, AA=0.8); shot(FRONT, "10_front_talking.png")
elif MODE == "clip":
    import numpy as np
    sc.frame_start, sc.frame_end = 1, 48; sc.render.fps = 24
    sc.render.image_settings.file_format = 'PNG'
    for f in range(1, 49):
        t = (f - 1) / 24.0
        b = max(0.0, 1 - abs(f - 10) / 3.0) + max(0.0, 1 - abs(f - 38) / 3.0)   # two blinks, 7 frames each
        jaw = max(0.0, math.sin(t * 2 * math.pi * 2.2)) * 0.5                     # talking jaw ~4.4 syllables/s
        vis = ["AA", "OH", "EE", "MM"][int(t * 4.4) % 4]
        pose(jaw, blink_L=min(b, 1), blink_R=min(b, 1), **{vis: 0.8 if vis != "MM" else 0.6})
        sc.camera = FRONT if f <= 24 else MOUTH if f > 40 else EYES
        sc.camera = FRONT
        sc.render.filepath = OUT + f"clip/f{f:03d}.png"; bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(b, 2), round(jaw, 2), vis, flush=True)
