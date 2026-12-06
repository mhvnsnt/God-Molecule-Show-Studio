"""Mars hair clip v2: spring-bone secondary motion, baked onto the dread chains.

Method (honest label: spring-bone / jiggle-bone secondary motion, NOT
cloth - see HAIR_METHOD.md for why cloth is the wrong tool here):
- Head performance keyframed on the head bone: yaw left/right + nod,
  96 frames @ 24 fps, jaw closed, eyes forward (eye/mouth rig untouched).
- A real 2nd-order spring-damper is integrated per dread bone per axis
  (pitch + yaw):  th'' = -k*th - c*th' - g*alpha_head, where alpha_head
  is the head's actual angular acceleration sampled from the keyframed
  motion. Root segments are stiff (k=200, target peak lag 3 deg), tip
  segments soft (k=90, target peak lag 9 deg), so strands bend: roots
  follow the head, tips trail, overshoot past the stop, then settle.
  Gains are auto-scaled from the measured acceleration peaks.
- The lag is applied as a bone-LOCAL rotation quaternion only
  (orientation: R_final = R_off @ H @ D_rel, decomposed against the
  parent chain). No location keyframes: the bone heads ride on their
  parents exactly, so nothing can translate away from the head.
  v1 bug fixed here: v1 set the full armature-space matrix with the
  lag rotation about the world origin, which moved bone heads up to
  ~70 mm (measured in the diag) - that file is discarded, not used.
  Nothing is hand-keyframed on the dreads; every dread keyframe comes
  out of the spring integration.
"""
import bpy, math, json
from mathutils import Vector, Matrix

SRC = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair.blend"
DST = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair_clip.blend"
NFRAMES = 96
FPS = 24
REGIONS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]
BONES = [b for r in REGIONS for b in (r, r + "_tip")]

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 0
sc.frame_end = NFRAMES - 1
arm = bpy.data.objects["MARS_rig_v2"]
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
head_pb = arm.pose.bones["head"]
head_pb.rotation_mode = 'XYZ'

def kf_head(frame, pitch_deg, yaw_deg):
    sc.frame_set(frame)
    head_pb.rotation_euler = (math.radians(pitch_deg), math.radians(yaw_deg), 0.0)
    head_pb.keyframe_insert(data_path="rotation_euler", frame=frame)

# --- head performance: yaw turn + nod (Bezier interpolation, as keyed) ---
for f, p, y in [(0, 0, 0), (12, 0, 0), (20, 0, 18), (32, 10, 9),
                (44, 5, -18), (56, -6, -9), (68, 0, 0), (72, 0, 0), (95, 0, 0)]:
    kf_head(f, p, y)

# --- sample actual head pitch/yaw per frame (evaluated, so Bezier counts) ---
pitch, yaw = [], []
for f in range(NFRAMES):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    e = head_pb.rotation_euler
    pitch.append(e.x)
    yaw.append(e.y)
dt = 1.0 / FPS
def accel(a):
    out = []
    for i in range(len(a)):
        i0 = max(0, i - 1); i1 = min(len(a) - 1, i + 1)
        out.append((a[i1] - 2 * a[i] + a[i0]) / (dt * dt) if 0 < i < len(a) - 1 else 0.0)
    return out
ap, ay = accel(pitch), accel(yaw)
ap_peak = max(abs(v) for v in ap) or 1.0
ay_peak = max(abs(v) for v in ay) or 1.0
print(f"head yaw range {math.degrees(min(yaw)):.1f}..{math.degrees(max(yaw)):.1f} deg, "
      f"pitch {math.degrees(min(pitch)):.1f}..{math.degrees(max(pitch)):.1f} deg")
print(f"accel peaks: pitch {ap_peak:.2f} rad/s^2, yaw {ay_peak:.2f} rad/s^2")

# --- spring integration (semi-implicit Euler, 8 substeps/frame) ---
PARAMS = {"root": {"k": 200.0, "zeta": 0.30, "target_deg": 3.0},
          "tip":  {"k": 90.0,  "zeta": 0.22, "target_deg": 9.0}}
SUB = 8
state = {}
for b in BONES:
    kind = "tip" if b.endswith("_tip") else "root"
    p = PARAMS[kind]
    gp = math.radians(p["target_deg"]) * p["k"] / ap_peak
    gy = math.radians(p["target_deg"]) * p["k"] / ay_peak
    state[b] = {"pitch": [0.0, 0.0], "yaw": [0.0, 0.0],
                "k": p["k"], "c": 2 * p["zeta"] * math.sqrt(p["k"]),
                "gp": gp, "gy": gy}
lag = {b: [] for b in BONES}
for f in range(NFRAMES):
    for b in BONES:
        lag[b].append((state[b]["pitch"][0], state[b]["yaw"][0]))
    if f == NFRAMES - 1:
        break
    for b in BONES:
        s = state[b]
        for ax, arr, gk in (("pitch", ap, s["gp"]), ("yaw", ay, s["gy"])):
            th, w = s[ax]
            for sub in range(SUB):
                u = sub / SUB
                a_now = arr[f] * (1 - u) + arr[f + 1] * u
                h = dt / SUB
                w += (-s["k"] * th - s["c"] * w - gk * a_now) * h
                th += w * h
            s[ax] = [th, w]

# --- rest-orientation bookkeeping for the quaternion decomposition ---
H0 = arm.data.bones["head"].matrix_local.copy()
H0_rot = H0.to_3x3()
rest_rot = {b: arm.data.bones[b].matrix_local.to_3x3().copy() for b in BONES}
parent_of = {}
for r in REGIONS:
    parent_of[r] = "head"
    parent_of[r + "_tip"] = r
parent_rest_rot = {}
for b in BONES:
    p = parent_of[b]
    parent_rest_rot[b] = H0_rot if p == "head" else rest_rot[p]
for b in BONES:
    pb = arm.pose.bones[b]
    pb.rotation_mode = 'QUATERNION'
    pb.location = (0, 0, 0)

log = {}
for f in range(NFRAMES):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    H = arm.evaluated_get(dg).pose.bones["head"].matrix.copy()
    H_rot = H.to_3x3()
    final_rot = {}
    for b in BONES:
        th_p, th_y = lag[b][f]
        Roff = Matrix.Rotation(th_y, 4, 'Z') @ Matrix.Rotation(th_p, 4, 'X')
        # wanted world orientation of this bone
        R_final = (Roff @ H @ (H0.inverted() @ arm.data.bones[b].matrix_local)).to_3x3()
        final_rot[b] = R_final
        p = parent_of[b]
        R_parent_final = H_rot if p == "head" else final_rot[p]
        R_rest_local = parent_rest_rot[b].inverted() @ rest_rot[b]
        R_q = (R_parent_final @ R_rest_local).inverted() @ R_final
        pb = arm.pose.bones[b]
        pb.rotation_quaternion = R_q.to_quaternion()
        pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
    if f in (0, 20, 28, 44, 68, 80, 95):
        print(f"frame {f}: head pitch {math.degrees(pitch[f]):.1f} yaw {math.degrees(yaw[f]):.1f} | "
              f"dread_L lag p {math.degrees(lag['dread_L'][f][0]):.2f} y {math.degrees(lag['dread_L'][f][1]):.2f} | "
              f"dread_L_tip lag p {math.degrees(lag['dread_L_tip'][f][0]):.2f} y {math.degrees(lag['dread_L_tip'][f][1]):.2f}")
for b in BONES:
    pk_p = max(abs(v[0]) for v in lag[b])
    pk_y = max(abs(v[1]) for v in lag[b])
    log[b] = {"peak_lag_pitch_deg": round(math.degrees(pk_p), 2),
              "peak_lag_yaw_deg": round(math.degrees(pk_y), 2)}
    print(b, "peak lag pitch %.2f deg, yaw %.2f deg" % (math.degrees(pk_p), math.degrees(pk_y)))
sc.frame_set(0)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=DST)
with open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/bake_hair_log.json", "w") as fh:
    json.dump({"head_pitch_deg": [round(math.degrees(v), 3) for v in pitch],
               "head_yaw_deg": [round(math.degrees(v), 3) for v in yaw],
               "accel_peaks": {"pitch": ap_peak, "yaw": ay_peak},
               "lag_peaks_deg": log}, fh, indent=2)
print("SAVED", DST)
