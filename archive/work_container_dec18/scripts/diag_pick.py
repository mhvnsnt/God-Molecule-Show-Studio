import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy, numpy as np, cv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
pose, EYES = g["pose"], g["EYES"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.camera = EYES
pose(blink_L=1.0, blink_R=1.0)
img = cv2.imread("/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_closed_no_eyes.png")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
# eye band rows 170..300 (of 540)
import json
alog = json.load(open("/home/user/work/stream2/derived/proper_v2/scripts/build_a_log.json"))
boxmask = np.zeros(hsv.shape[:2], bool)
for k in ("eye_negX", "eye_posX"):
    ef = alog[k]; c = Vector(ef["centre"]); ex = Vector(ef["ex"]); ez = Vector(ef["ez_up"])
    pts = [c + ex*(sx*ef["fissure"]*0.55) + ez*(sz*ef["opening"]*0.9) for sx in (-1,1) for sz in (-1,1)]
    pr = [world_to_camera_view(sc, EYES, p) for p in pts]
    xs = [q.x*960 for q in pr]; ys = [(1-q.y)*540 for q in pr]
    boxmask[int(min(ys)):int(max(ys)), int(min(xs)):int(max(xs))] = True
    print("box", k, int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys)))
cand = np.argwhere((hsv[...,1] < 70) & (hsv[...,2] > 190) & boxmask)
print("bright low-sat pixels in eye band", len(cand))
h = bpy.data.objects["MARS_LOD2_proper"]; dg = bpy.context.evaluated_depsgraph_get(); e = h.evaluated_get(dg); me = e.data; M = e.matrix_world
bvh = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
cam = EYES; cd = cam.data
frame = [cam.matrix_world @ v for v in cd.view_frame(scene=sc)]  # tr, br, bl, tl
tr, br, bl, tl = frame; o = cam.matrix_world.translation
faces = {}
for (r, c) in cand[::3]:
    u = (c + 0.5) / 960; v = (r + 0.5) / 540
    top = tl.lerp(tr, u); bot = bl.lerp(br, u); p = top.lerp(bot, v)
    d = (p - o).normalized(); hit = bvh.ray_cast(o, d)
    if hit[0] is not None: faces[hit[2]] = faces.get(hit[2], 0) + 1
print("faces hit", len(faces), sorted(faces.items(), key=lambda x:-x[1])[:15])
uvl = me.uv_layers.active.data
tex = cv2.imread("/home/user/work/stream2/derived/proper_v1/proper_basecolor_2048_lidfix.png")
mats = set()
for fi in list(faces)[:40]:
    P = me.polygons[fi]; mats.add(P.material_index)
    uvs = [tuple(round(x,4) for x in uvl[li].uv) for li in P.loop_indices]
    cols = [tex[int((1-uv[1])*2047), int(uv[0]*2047)].tolist() for uv in uvs]
    print(fi, "mat", P.material_index, "uv", uvs, "tex", cols)
import json
KB = bpy.data.objects["MARS_LOD2_proper"].data.shape_keys.key_blocks
base = np.array([v.co[:] for v in KB["Basis"].data]); bl_ = np.array([v.co[:] for v in KB["blink_L"].data]); br_ = np.array([v.co[:] for v in KB["blink_R"].data])
dm = np.maximum(np.linalg.norm(bl_-base,axis=1), np.linalg.norm(br_-base,axis=1))
for fi in list(faces)[:25]: print(fi, "maxmove_mm", round(1000*max(dm[list(me.polygons[fi].vertices)]),3))
