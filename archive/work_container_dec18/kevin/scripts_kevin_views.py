"""Kevin step 1: isolate the head by skin weights (Head/Neck bones), render
4 orthographic views around it for landmark detection."""
import bpy, json, numpy as np, mathutils, math
SRC = "/home/user/work/kevin/kevin_tripo_A1_dec.glb"; OUT = "/home/user/work/kevin/face/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.data.objects):
    if o.name == "Icosphere": bpy.data.objects.remove(o)
me_o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = me_o.data
gi = {g.name: g.index for g in me_o.vertex_groups}
hidx = gi.get("Head"); M = me_o.matrix_world
W = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if g.group == hidx: W[v.index] = g.weight
ev = me_o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Me = ev.matrix_world
co = np.array([(Me @ v.co)[:] for v in ev.data.vertices])
rest = np.array([(M @ v.co)[:] for v in me.vertices]); print("REST z range", rest[:,2].min().round(3), rest[:,2].max().round(3), "EVAL z range", co[:,2].min().round(3), co[:,2].max().round(3))
hv = co[W > 0.5]; lo, hi = hv.min(0), hv.max(0); c = (lo + hi) / 2; size = float((hi - lo).max())
print("HEAD verts", int((W > 0.5).sum()), "bbox", lo.round(3), hi.round(3))
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
sc.render.resolution_x = sc.render.resolution_y = 1024
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.5, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.4
views = {}
for name, d in [("px", (1, 0, 0)), ("nx", (-1, 0, 0)), ("py", (0, 1, 0)), ("ny", (0, -1, 0))]:
    d = mathutils.Vector(d); cam.location = mathutils.Vector(c) + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    sc.render.filepath = OUT + f"view_{name}.png"; bpy.ops.render.render(write_still=True)
    views[name] = dict(loc=list(cam.location), dir=list(-d), up=[0, 0, 1], ortho=cam.data.ortho_scale, res=1024, matrix=[list(r) for r in cam.matrix_world])
json.dump(dict(center=c.tolist(), size=size, views=views), open(OUT + "views.json", "w"), indent=1)
