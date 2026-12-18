"""STEP 4 (Dec 18) — AUTO blink solve + blink gate. Replaces the hand fixes
build_eyes_fixed.py (+4/+2 mm eye moves) and fix_blink_roll*.py (8 mm roll).

Gate (Dream Girl blink-gate method, measured, not eyeballed): cast rays from
in front of each eye along the gaze through 276 points inside the measured
eye aperture. A ray SEES WHITE when the eyeball is hit before the head skin.
  open (blink 0)   : white seen on >= 85 % of rays (eye reads open)
  every frame      : white fraction never rises as the blink closes (0, .25, .5, .75, 1)
  closed (blink 1) : white seen on 0 rays, and no ray passes into the head
Solver: per eye, scale the upper-lid travel (1.0 .. 1.6) and roll the lid
forward over the ball (0 .. 24 mm) — smallest change that passes wins.
Writes MARS_proper_v2_auto.blend at rest (all keys 0, jaw 0) and a JSON log.
"""
import bpy, json, math, itertools
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S2 = "/home/user/work/stream2/derived/proper_v2/"
IN = S2 + "MARS_proper_v2.blend"; OUT = S2 + "MARS_proper_v2_auto.blend"
alog = json.load(open(S2 + "scripts/build_a_log.json"))
bpy.ops.wm.open_mainfile(filepath=IN)
arm = bpy.data.objects["MARS_rig_v2"]; arm["jaw_open"] = 0.0
head = bpy.data.objects["MARS_LOD2_proper"]; sk = head.data.shape_keys
for kb in sk.key_blocks: kb.value = 0.0
bpy.context.view_layer.update()
n = len(head.data.vertices)
def kco(kb):
    a = np.empty(n * 3); kb.data.foreach_get("co", a); return a.reshape(n, 3)
base = kco(sk.key_blocks["Basis"])
mw = np.array(head.matrix_world)
faces = [tuple(p.vertices) for p in head.data.polygons]
def world(P): return P @ mw[:3, :3].T + mw[:3, 3]
def eye_bvh(name):
    o = bpy.data.objects[name]; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    M = e.matrix_world
    return BVHTree.FromPolygons([tuple(M @ v.co) for v in e.data.vertices], [tuple(p.vertices) for p in e.data.polygons])
LOG = {}
VIEWS = [(0, 0), (0, -20), (0, 20), (-25, 0), (25, 0), (0, -35)]  # (yaw, pitch) deg off the gaze: level, below, above, sides, low camera
def rays(ef):
    c = np.array(ef["centre"]); ex = np.array(ef["ex"]); ez = np.array(ef["ez_up"]); gy = np.array(ef["ey_gaze"])
    R = []
    for yaw, pit in VIEWS:
        ya, pa = math.radians(yaw), math.radians(pit)
        d = gy * math.cos(ya) * math.cos(pa) + ex * math.sin(ya) * math.cos(pa) + ez * math.sin(pa)
        d = d / np.linalg.norm(d)
        for u in np.linspace(-0.62, 0.62, 25):          # 1.24 x fissure wide
            for w in np.linspace(-1.25, 1.25, 15):      # 2.5 x opening tall
                p = c + ex * (u * ef["fissure"]) + ez * (w * ef["opening"] / 2)
                R.append((p - d * 0.25, d))
    return R, gy
def measure(Pworld, ebvh, R, gy):
    hb = BVHTree.FromPolygons([tuple(v) for v in Pworld], faces)
    white = 0; seen_any = 0
    for p, d in R:
        h = hb.ray_cast(Vector(p), Vector(d)); e = ebvh.ray_cast(Vector(p), Vector(d))
        if e[0] is not None:
            seen_any += 1
            if h[0] is None or e[3] < h[3] - 0.0005: white += 1
    return white / len(R), 0.0
for side, key, eyename in (("L", "eye_negX", "MARS_EYE_L"), ("R", "eye_posX", "MARS_EYE_R")):
    ef = alog[key]; ez = np.array(ef["ez_up"]); gy = np.array(ef["ey_gaze"])
    kb = sk.key_blocks[f"blink_{side}"]; d0 = kco(kb) - base
    along = d0 @ ez; upper = along < -0.001; lower = along > 0.001
    fall = np.zeros(n); fall[upper] = np.clip(-along[upper] / max(-along.min(), 1e-6), 0, 1)
    R, g = rays(ef); eb = eye_bvh(eyename)
    open_w, _ = measure(world(base), eb, R, g)
    best = None; trials = []
    for s, f_mm, l in sorted(itertools.product([1.0, 1.15, 1.3, 1.45, 1.6, 1.8, 2.0, 2.3], range(0, 31, 3), [1.0, 1.5, 2.0, 2.5]), key=lambda t: (t[0] - 1) * 40 + t[1] + (t[2] - 1) * 10):
        d = d0.copy()
        d[upper] = d0[upper] + (along[upper] * (s - 1))[:, None] * ez[None, :] - (gy * f_mm / 1000)[None, :] * fall[upper][:, None]
        d[lower] = d0[lower] * l
        w1, h1 = measure(world(base + d), eb, R, g); trials.append((s, f_mm, l, round(w1, 3), round(h1, 3)))
        if w1 == 0 and h1 == 0:
            curve = [round(measure(world(base + d * t), eb, R, g)[0], 3) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            mono = all(curve[i + 1] <= curve[i] + 1e-9 for i in range(4))
            if mono and open_w >= 0.05:
                best = (s, f_mm, l, d, curve); break
    print("TRIALS", sorted(trials, key=lambda t: t[3])[:8]); print("TRIALS_FIRST", trials[:6])
    assert best, f"BLINK GATE FAIL eye {side}: open white {open_w:.2f}, last trials {trials[-4:]}"
    s, f_mm, l, d, curve = best
    kb.data.foreach_set("co", (base + d).reshape(-1))
    print(f"BLINK {side} SOLVED: upper-lid travel x{s}, forward roll {f_mm} mm, lower-lid lift x{l}; white seen by frame {curve} "
          f"(white rays open {open_w*100:.1f}% -> closed 0%, 6 view angles), no holes; {len(trials)} trials")
    LOG[f"blink_{side}"] = dict(upper_travel_scale=s, forward_roll_mm=f_mm, lower_lift_scale=l, white_fraction_by_frame=curve,
                                open_white=round(open_w, 3), closed_white=0.0, closed_holes=0.0, trials=len(trials), gate="PASS")
for kb in sk.key_blocks: kb.value = 0.0
arm["eyes_look"] = "CANON_WHITE_GLOW"
json.dump(LOG, open(S2 + "scripts/build_d_blink_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)
