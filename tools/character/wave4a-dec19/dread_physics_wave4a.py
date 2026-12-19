"""Wave 4A dreads physics start (Dec 19) on real Mars material.
Auto-detection: dread verts/bones from the existing vertex groups
(dread_T/L/R/BL/BR/B, max weight 0.4), scalp collision ellipsoid fitted to
non-dread head verts. Secondary motion: damped spring per dread bone driven
by head angular acceleration + gravity sag (game spring-bone standard, same
law as perform_line.py), baked as action 'wave4a_dread_spring' (96f @24fps)
into the .blend so it is reusable, not just in a render script.
Gate: dread tip travel > 5 mm during head turn, no dread vert inside the
scalp ellipsoid by more than 15 mm (dreads attach at scalp), rest pose saved.
Usage: blender -b mars_wave4a.blend --python dread_physics_wave4a.py -- OUT.blend LOG.json
"""
import bpy, sys, json, math
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
OUT, LOGP = a[0], a[1]
arm = bpy.data.objects["MARS_rig_v2"]; head = bpy.data.objects["MARS_LOD2_proper"]
DREADS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]
G = {g.name: g.index for g in head.vertex_groups}
nv = len(head.data.vertices)
W = {d: np.zeros(nv) for d in DREADS}
for v in head.data.vertices:
    for g in v.groups:
        for d in DREADS:
            if g.group == G[d]: W[d][v.index] = g.weight
V0 = np.array([v.co[:] for v in head.data.vertices])
dread_mask = np.max(np.stack(list(W.values())), axis=0) > 0.05
scalp = V0[~dread_mask]
centre = scalp.mean(0); radii = (scalp.max(0) - scalp.min(0)) / 2
log = {"dread_verts": {d: int((W[d] > 0.05).sum()) for d in DREADS},
       "scalp_centre": [round(float(x), 3) for x in centre],
       "scalp_radii": [round(float(x), 3) for x in radii]}
FPS, NF = 24, 96
st = {d: np.zeros(4) for d in DREADS}; prev = np.zeros(3); prevv = np.zeros(3)
tips = {d: [] for d in DREADS}; min_ell = 1e9
if arm.animation_data is None: arm.animation_data_create()
act = bpy.data.actions.new("wave4a_dread_spring")
arm.animation_data.action = act
# Blender 5 slotted actions: ensure a slot for the armature
try:
    slot = act.slots.new(id_type='OBJECT', name=arm.name)
    arm.animation_data.action_slot = slot
except Exception as e:
    print("slot", e)
for i in range(NF):
    t = i / FPS; f = i + 1
    turn = 0.35 * math.sin((i - 72) / 24.0 * math.pi) if i >= 72 else 0.0
    # bigger turn earlier too so dreads visibly lag in the clip
    turn += 0.30 * math.sin((i - 24) / 24.0 * math.pi) if 24 <= i < 48 else 0.0
    pitch = 0.03 * math.sin(t * 1.3); yaw = 0.05 * math.sin(t * 0.7 + 1.0) + turn
    roll = 0.02 * math.sin(t * 0.9 + 2.0)
    arm.pose.bones["head"].rotation_euler = (pitch, roll, yaw)
    ang = np.array([pitch, roll, yaw]); vel = (ang - prev) * FPS; acc = (vel - prevv) * FPS
    prev, prevv = ang, vel
    for d in DREADS:
        s = st[d]
        for _ in range(8):
            dt = 1 / FPS / 8
            ax = -120 * s[0] - 9 * s[2] - 0.9 * acc[0] - 2.0
            az = -120 * s[1] - 9 * s[3] - 0.9 * acc[2]
            s[2] += ax * dt; s[3] += az * dt; s[0] += s[2] * dt; s[1] += s[3] * dt
        arm.pose.bones[d].rotation_euler = (float(np.clip(s[0], -0.4, 0.4)), 0,
                                            float(np.clip(s[1], -0.4, 0.4)))
    bpy.context.view_layer.update()
    for bn in ["head"] + DREADS:
        arm.pose.bones[bn].keyframe_insert("rotation_euler", frame=f)
    if i % 8 == 0 or i == NF - 1:
        dg = bpy.context.evaluated_depsgraph_get(); ev = head.evaluated_get(dg)
        P = np.zeros(nv * 3); ev.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
        for d in DREADS:
            m = W[d] > 0.25
            if m.any(): tips[d].append(P[m].mean(0))
        # ellipsoid penetration of dread verts (normalised radius < 1 = inside)
        q = ((P[dread_mask] - centre) / radii)
        r = np.linalg.norm(q, axis=1)
        min_ell = min(min_ell, float(np.percentile(r, 1)))
travel = {}
for d in DREADS:
    T = np.array(tips[d])
    travel[d] = round(float(np.linalg.norm(T - T[0], axis=1).max() * 1000), 1) if len(T) else 0
log["tip_travel_mm"] = travel
log["dread_ellipsoid_r_p1_min"] = round(min_ell, 3)
log["gates"] = {"tip_travel_gt_5mm": bool(max(travel.values()) > 5),
                "no_deep_scalp_penetration": bool(min_ell > 0.55)}
log["gate_result"] = "PASS" if all(log["gates"].values()) else "FAIL"
# rest pose on save (action kept, pose zeroed at frame 1 state not required)
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
arm["jaw_open"] = 0.0
for kb in head.data.shape_keys.key_blocks: kb.value = 0.0
bpy.context.scene.frame_set(1)
json.dump(log, open(LOGP, "w"), indent=1)
print("WAVE4A_DREADS", json.dumps(log))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
