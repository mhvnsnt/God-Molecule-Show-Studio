"""Render the God Molecule splat world in Cycles (proof renders).

Each Gaussian splat becomes a Cycles point primitive (sphere) of its scale,
shaded as emission of its colour (3DGS colours are radiance) and made
transparent by (1 - opacity), so dense surfaces read solid and glows read soft.
This is a preview renderer for proof stills/video; the same splats are in the
standard 3DGS .ply for real splat viewers (web viewer in the repo).
Args: <world.npz> <anchors.json> <outdir> <mode: stills|dive> [first last]
"""
import bpy, sys, json, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
NPZ, AJ, OUTD, MODE = a[:4]; F0 = int(a[4]) if len(a) > 4 else 0; F1 = int(a[5]) if len(a) > 5 else 10 ** 6
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(NPZ); A = json.load(open(AJ))["anchors"]
P = d["pos"]; C = d["col"]; S = d["scale"].max(1); O = d["opa"]
me = bpy.data.meshes.new("SPLATS"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel())
ca = me.attributes.new("scol", 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel().astype(np.float32))
ra = me.attributes.new("srad", 'FLOAT', 'POINT'); ra.data.foreach_set("value", S.astype(np.float32))
oa = me.attributes.new("sopa", 'FLOAT', 'POINT'); oa.data.foreach_set("value", O.astype(np.float32))
ga = me.attributes.new("sglow", 'FLOAT', 'POINT'); ga.data.foreach_set("value", (O < 0.9).astype(np.float32))  # soft edges only on glows
ob = bpy.data.objects.new("SPLATS", me); sc = bpy.context.scene; sc.collection.objects.link(ob)
ng = bpy.data.node_groups.new("ToPoints", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput"); mp = ng.nodes.new("GeometryNodeMeshToPoints")
nr = ng.nodes.new("GeometryNodeInputNamedAttribute"); nr.data_type = 'FLOAT'; nr.inputs["Name"].default_value = "srad"
sm = ng.nodes.new("GeometryNodeSetMaterial")
ng.links.new(gi.outputs[0], mp.inputs["Mesh"]); ng.links.new(nr.outputs["Attribute"], mp.inputs["Radius"])
ng.links.new(mp.outputs[0], sm.inputs["Geometry"]); ng.links.new(sm.outputs[0], go.inputs[0])
mat = bpy.data.materials.new("SPLAT"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "scol"; at.attribute_type = 'GEOMETRY'
ao = nt.nodes.new("ShaderNodeAttribute"); ao.attribute_name = "sopa"; ao.attribute_type = 'GEOMETRY'
em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
ml = nt.nodes.new("ShaderNodeMath"); ml.operation = 'MULTIPLY'
iv = nt.nodes.new("ShaderNodeMath"); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0
fo = nt.nodes.new("ShaderNodeMath"); fo.operation = 'SUBTRACT'; fo.inputs[0].default_value = 1.0   # soft edge: 1 - glow*(1-facing)
ag = nt.nodes.new("ShaderNodeAttribute"); ag.attribute_name = "sglow"; ag.attribute_type = 'GEOMETRY'
gf = nt.nodes.new("ShaderNodeMath"); gf.operation = 'MULTIPLY'; inv_f = nt.nodes.new("ShaderNodeMath"); inv_f.operation = 'SUBTRACT'; inv_f.inputs[0].default_value = 1.0
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(at.outputs["Color"], em.inputs["Color"])
nt.links.new(lw.outputs["Facing"], inv_f.inputs[1]); nt.links.new(inv_f.outputs[0], gf.inputs[0])  # 1-facing
nt.links.new(ag.outputs["Fac"], gf.inputs[1]); nt.links.new(gf.outputs[0], fo.inputs[1])
nt.links.new(ao.outputs["Fac"], ml.inputs[0]); nt.links.new(fo.outputs[0], ml.inputs[1])
nt.links.new(ml.outputs[0], iv.inputs[1])
nt.links.new(iv.outputs[0], mx.inputs["Fac"]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs["Surface"])
sm.inputs["Material"].default_value = mat
mod = ob.modifiers.new("pts", 'NODES'); mod.node_group = ng
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.cycles.transparent_max_bounces = 48; sc.cycles.max_bounces = 0
sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
cd = bpy.data.cameras.new("CAM"); cd.lens = 32; cam = bpy.data.objects.new("CAM", cd); sc.collection.objects.link(cam); sc.camera = cam
V = lambda x: np.array(x, float)
HC, FEET, KH, C2, C3, C4 = V(A["HEAD_C"]), V(A["FEET"]), V(A["KEV_HEAD"]), V(A["C2"]), V(A["C3"]), V(A["C4"]); R2, R3, S4 = A["R2"], A["R3"], A["S4"]
WP = [  # (name, camera pos, look-at, frames to next)
    ("L0_mars_in_space", HC + [0.0, -2.6, 0.25], HC + [0, 0, 0.02], 36),
    ("L0_mars_face", HC + [0.0, -0.95, 0.12], HC + [0, 0, 0.10], 30),
    ("L0_forehead", HC + [0.0, -0.52, 0.16], HC + [0, 0, 0.10], 24),
    ("L1_kevins_district", HC + [0.0, -0.22, 0.02], FEET + [0, 0, 0.01], 36),
    ("L1_kevin_home", FEET + [-0.01, -0.075, 0.03], FEET + [0.015, 0.0, 0.018], 30),
    ("L1_kevin_close", KH + [0.0, -0.012, 0.001], KH, 24),
    ("L1_into_kevin", KH + [0.0, -0.0019, 0.0002], KH, 24),
    ("L2_thought_world", C2 + [0.0, -R2 * 1.25, R2 * 0.3], C2, 30),
    ("L3_concept", C3 + [0.0, -R3 * 1.05, R3 * 0.25], C3, 30),
    ("L4_god_molecule", C4 + [0.0, -S4 * 7, S4 * 1.5], C4, 30),
]
def put(p, t):
    cam.location = Vector(p); dirv = Vector(t) - Vector(p); cam.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    dist = dirv.length; cd.clip_start = max(dist * 0.01, 1e-8); cd.clip_end = max(dist * 400, 60.0)
os.makedirs(OUTD, exist_ok=True)
if MODE == "stills":
    for i, (nm, p, t, _) in enumerate(WP):
        if not (F0 <= i <= F1): continue
        put(p, t); sc.render.filepath = f"{OUTD}/{i:02d}_{nm}.png"; bpy.ops.render.render(write_still=True); print("STILL", nm, flush=True)
else:
    sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.cycles.samples = 12
    f = 0
    for i in range(len(WP) - 1):
        (_, p0, t0, n), (_, p1, t1, _) = WP[i], WP[i + 1]
        for k in range(n):
            u = k / n; u = u * u * (3 - 2 * u)
            # log-space approach: blend the camera-to-target offset geometrically so scale changes feel even
            o0, o1 = p0 - t0, p1 - t1; l0, l1 = np.linalg.norm(o0), np.linalg.norm(o1)
            L = math.exp((1 - u) * math.log(l0) + u * math.log(l1)); dirn = (1 - u) * o0 / l0 + u * o1 / l1; dirn /= np.linalg.norm(dirn)
            tt = t0 + (t1 - t0) * (1 - (L - l1) / (l0 - l1) if abs(l0 - l1) > 1e-12 else u)
            if F0 <= f <= F1:
                put(tt + dirn * L, tt); sc.render.filepath = f"{OUTD}/f{f + 1:04d}.png"; bpy.ops.render.render(write_still=True); print("FRAME", f + 1, flush=True)
            f += 1
    if F0 <= f <= F1:
        put(WP[-1][1], WP[-1][2]); sc.render.filepath = f"{OUTD}/f{f + 1:04d}.png"; bpy.ops.render.render(write_still=True)
