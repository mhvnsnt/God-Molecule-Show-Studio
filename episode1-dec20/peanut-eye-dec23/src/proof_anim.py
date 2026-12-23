import bpy, math, os
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-eye-dec23/rig/peanut_eye_rig.blend')
sc = bpy.context.scene
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.01, 0.04, 1)
for nm, l, e in [('key', (2, -3, 3), 800), ('fill', (-3, -2, 1), 300), ('rim', (0, 3, 2.5), 500), ('eye', (0.3, -1.2, 0.3), 80)]:
    ld = bpy.data.lights.new(nm, 'POINT'); ld.energy = e; ld.use_shadow = False
    lo = bpy.data.objects.new(nm, ld); lo.location = l; sc.collection.objects.link(lo)
cam = bpy.data.cameras.new('cam'); cam.lens = 55
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
sc.render.resolution_x = 320; sc.render.resolution_y = 320; sc.render.resolution_percentage = 100
ao = bpy.data.objects['PeanutRig']
props = [k for k in ao.keys() if isinstance(ao[k], float)]
os.makedirs('/home/hatch/workspace/god-molecule-peanut-eye-dec23/proof/frames', exist_ok=True)
N = 24
for f in range(N):
    t = f / (N - 1)
    # camera arc front -> left 3/4 -> side-ish, target eye L / face blend
    ang = math.radians(8 + 62 * t)
    dist = 1.55 - 0.55 * t
    target = Vector((0.02 + 0.09 * t, -0.16, -0.02 + 0.03 * t))
    co.location = target + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 0.12))
    d = target - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    blink = max(0.0, 1 - abs(f - 5) / 2.0) if f < 12 else max(0.0, 1 - abs(f - 19) / 2.0)
    talk = 0.5 + 0.5 * math.sin(f * 0.9)
    pose = {'blink': blink, 'jaw_open': 0.35 * talk, 'mouth_AA': 0.6 * talk,
            'jawline': 0.3, 'brow_lower': 0.25, 'nostril_flare': 0.4}
    for p in props: ao[p] = float(pose.get(p, 0.0))
    ao.update_tag(); bpy.context.view_layer.update()
    sc.render.filepath = f'/home/hatch/workspace/god-molecule-peanut-eye-dec23/proof/frames/f{f:03d}.png'
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, flush=True)
print('ANIM DONE')
