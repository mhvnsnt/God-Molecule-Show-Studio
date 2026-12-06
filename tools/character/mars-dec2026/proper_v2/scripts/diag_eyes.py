"""DIAG — why is the iris not visible? For each eye:
  - count faces per material index (0 sclera / 1 iris / 2 pupil)
  - iris disc centre + radius in world coords (from iris faces)
  - raycast from the closeup camera position toward the iris centre and
    toward 5 points on the iris disc: what is hit first (head skin?
    eyeball? iris?) and at what distance
  - aperture rim verts: their bbox in the gaze frame (is the hole where
    the iris is?)
"""
import bpy, json, math
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()

cam_pos = Vector((-0.1, -1.35, 0.48))
alog = json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"))

for side, eye_name in (("negX", "MARS_EYE_L"), ("MARS_EYE_R" if False else "posX", "MARS_EYE_R")):
    pass
for side, eye_name in (("negX", "MARS_EYE_L"), ("posX", "MARS_EYE_R")):
    eye = bpy.data.objects[eye_name]
    me = eye.data
    mats = [0, 0, 0]
    for p in me.polygons:
        mats[p.material_index] += 1
    print(f"{eye_name}: faces sclera {mats[0]} iris {mats[1]} pupil {mats[2]} (of {len(me.polygons)})")
    # iris verts in world coords
    mw = eye.matrix_world
    iris_vs = [mw @ me.vertices[v].co for p in me.polygons if p.material_index == 1 for v in p.vertices]
    iris_vs = np.array([tuple(v) for v in iris_vs])
    ic = iris_vs.mean(0)
    print(f"  iris disc centre world {ic.round(4)}  spread x {iris_vs[:,0].min():.3f}..{iris_vs[:,0].max():.3f} "
          f"y {iris_vs[:,1].min():.3f}..{iris_vs[:,1].max():.3f} z {iris_vs[:,2].min():.3f}..{iris_vs[:,2].max():.3f}")
    ef = alog["eye_" + side]
    centre = np.array(ef["centre"]); fwd = -np.array(ef["ey_gaze"])
    print(f"  aperture centre {centre.round(4)} fwd {fwd.round(3)} fissure {ef['fissure']} opening {ef['opening']}")
    # raycast toward iris centre and 4 points around the iris rim
    targets = [ic]
    r = 0.014  # ~iris radius in world (approx from spread)
    ex = np.array(ef["ex"]); ez = np.array(ef["ez_up"])
    for a in (0, 90, 180, 270):
        th = math.radians(a)
        targets.append(ic + (ex * math.cos(th) + ez * math.sin(th)) * r)
    for ti, t in enumerate(targets):
        direction = (Vector(t) - cam_pos)
        dist_cam = direction.length
        direction.normalize()
        hit, loc, normal, idx, obj, mat = scene.ray_cast(dg, cam_pos, direction)
        if hit:
            print(f"  ray {ti} -> target {np.array(t).round(3)}: HIT {obj.name} at dist {dist_cam:.3f} "
                  f"hit loc {np.array(loc).round(3)} (target dist {dist_cam:.3f}) "
                  f"{'CLEAR' if obj.name == eye_name else 'BLOCKED by ' + obj.name}")
        else:
            print(f"  ray {ti}: no hit (target {np.array(t).round(3)})")
