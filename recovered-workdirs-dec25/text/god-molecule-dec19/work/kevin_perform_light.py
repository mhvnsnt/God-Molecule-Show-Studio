"""Kevin line performance (Dec 18 round 3): talking, blinking, full-body idle.

Face: Rhubarb Lip Sync 1.14 cues (dialog-hinted) -> Kevin viseme keys + jaw bone,
60 ms coarticulation (same cue table as Mars's perform_line.py, Kevin-scaled jaw).
Blinks: seeded 2.6-4.8 s intervals plus one in a speech pause; 70 ms close, 160 ms open.
Body (industry idle layering, all procedural, no hand keys):
  - T-pose statue -> relaxed stance: upper arms down ~72 deg, elbows bent 14 deg,
    hands slightly forward (posed in world space about each joint's head).
  - breathing 0.24 Hz: Spine1/Spine2 extension, shoulders rise, arms follow.
  - weight shift 0.11 Hz: hips sway and roll, spine counter-rotates so the head stays level.
  - head: slow float + nods on loud syllables (RMS peaks), split 40/60 Neck/Head.
  - speech gesture: right forearm lifts a little on emphasis peaks, with lag.
Poses are applied with the mesh deform switched off (cheap), then the
deform is switched back on for each render.
"""
import bpy, sys, json, math, os, wave
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
BLEND, WAV, RJ, OUTD = a[:4]; NMAX = int(a[4]) if len(a) > 4 else 99999
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene; FPS = 24
rig = bpy.data.objects["KEVIN_rig"]; head = bpy.data.objects["KEVIN_head"]; KB = head.data.shape_keys.key_blocks
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.lower().startswith("icosphere"): o.hide_render = True
cues = json.load(open(RJ))["mouthCues"]
w = wave.open(WAV); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; dur = len(x) / sr
NF = min(int(math.ceil(dur * FPS)) + 8, NMAX)
P = {"X": ({}, 0.0), "A": ({"MM": 0.8}, 0.0), "B": ({"EE": 0.45}, 0.10),
     "C": ({"EE": 0.35, "AA": 0.3}, 0.30), "D": ({"AA": 0.8}, 0.60),
     "E": ({"OH": 0.7}, 0.30), "F": ({"OH": 0.9, "FV": 0.0}, 0.10),
     "G": ({"FV": 0.8}, 0.05), "H": ({"EE": 0.3, "AA": 0.25}, 0.25)}
def cue_at(t):
    for c in cues:
        if c["start"] <= t < c["end"]: return c
    return {"value": "X", "start": dur, "end": dur + 1}
def target(t):
    c = cue_at(t); k, j = P[c["value"]]
    i = cues.index(c) if c in cues else len(cues) - 1
    if i > 0 and t - c["start"] < 0.06:
        pk, pj = P[cues[i - 1]["value"]]; f = (t - c["start"]) / 0.06; f = f * f * (3 - 2 * f)
        return {n: (1 - f) * pk.get(n, 0) + f * k.get(n, 0) for n in set(pk) | set(k)}, (1 - f) * pj + f * j
    return dict(k), j
hop = sr // FPS; rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0 for i in range(NF + 10)])
rms = rms / max(rms.max(), 1e-6)
peaks = [i for i in range(2, len(rms) - 2) if rms[i] > 0.6 and rms[i] == rms[i - 2:i + 3].max()]
rng = np.random.default_rng(11); blinks = []; tb = 0.5
while tb < dur + 0.5: blinks.append(tb); tb += rng.uniform(2.6, 4.8)
gaps = [c["start"] for c in cues if c["value"] == "X" and c["end"] - c["start"] > 0.15 and 0.5 < c["start"] < dur - 0.3]
blinks += gaps[:1]
def blink_amt(t):
    v = 0
    for b in blinks:
        d = t - b
        if 0 <= d < 0.07: v = max(v, d / 0.07)
        elif 0.07 <= d < 0.11: v = 1
        elif 0.11 <= d < 0.27: v = max(v, 1 - (d - 0.11) / 0.16)
    return v
# ---------- posing in world space about joint heads ----------
AW = rig.matrix_world.to_3x3(); AWi = AW.inverted()
PB = rig.pose.bones; hips_loc = PB["Hips"].location.copy()
BODY = [b for b in PB if b.name != "Jaw"]
for b in BODY: b.rotation_mode = 'QUATERNION'
def rot(bn, axis_world, ang):
    if abs(ang) < 1e-7: return
    pb = PB[bn]; M = pb.matrix.copy(); p = M.translation.copy()
    ax = (AWi @ Vector(axis_world)).normalized()
    pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-p) @ M
    bpy.context.view_layer.update()
def deform(on):
    for o in MESHES:
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.show_viewport = on; m.show_render = on
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def pose_body(t, f):
    for b in BODY: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    PB["Hips"].location = hips_loc
    bpy.context.view_layer.update()
    br = math.sin(2 * math.pi * 0.24 * t)                      # breath
    ws = math.sin(2 * math.pi * 0.11 * t + 0.6)                # weight shift
    nod = sum(0.05 * math.exp(-((f - p) / 2.5) ** 2) for p in peaks)
    gest = sum(math.exp(-((f - p - 3) / 5.0) ** 2) for p in peaks); gest = min(gest, 1.2)
    PB["Hips"].location = hips_loc + AWi @ Vector((0, 0.010 * ws, 0)); bpy.context.view_layer.update()
    rot("Hips", X, 0.020 * ws)
    rot("Spine", X, -0.012 * ws); rot("Spine1", X, -0.008 * ws)
    rot("Spine1", Y, -0.010 * br); rot("Spine2", Y, -0.012 * br)
    rot("Neck", Y, 0.4 * (0.02 * math.sin(t * 1.3) + nod) + 0.008 * br)
    rot("Neck", Z, 0.4 * 0.05 * math.sin(t * 0.7 + 1.0)); rot("Neck", X, -0.010 * ws)
    rot("Head", Y, 0.6 * (0.02 * math.sin(t * 1.3) + nod)); rot("Head", Z, 0.6 * 0.05 * math.sin(t * 0.7 + 1.0))
    rot("Head", X, 0.018 * math.sin(t * 0.9 + 2.0))
    for side, sg in (("Left", 1), ("Right", -1)):
        rot(side + "Shoulder", X, sg * (-0.03 * br - 0.05))                     # rise with breath, relaxed down
        rot(side + "Arm", X, sg * (0.62 + 0.015 * br))                          # T-pose -> arms down
        rot(side + "Arm", Z, sg * 0.12)                                         # slightly forward
        bend = 0.25 + (0.35 * gest if side == "Right" else 0.04 * gest)
        rot(side + "ForeArm", Y, -bend)                                         # elbow bend forward
        rot(side + "Hand", Y, -0.10 - 0.05 * br)
        for fg in ("Index", "Middle", "Ring", "Pinky"):
            for k in (1, 2, 3):
                if side + "Hand" + fg + str(k) in PB: rot(side + "Hand" + fg + str(k), Y, -0.18)
    return nod, gest
# ---------- camera, lights, world ----------
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
def light(name, loc, energy, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = col
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.45)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light("KEY", (1.6, -1.0, 2.2), 260, 1.2, (1.0, 0.95, 0.9)); light("FILL", (1.5, 1.4, 1.5), 70, 2.0, (0.85, 0.9, 1.0))
light("RIM", (-1.2, 0.6, 2.1), 220, 1.0, (0.7, 0.8, 1.0))
cd = bpy.data.cameras.new("CAM"); cd.lens = 85; cam = bpy.data.objects.new("CAM", cd); sc.collection.objects.link(cam)
cam.location = (1.45, -0.38, 1.68); cam.rotation_euler = (Vector((0, 0.0, 1.645)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
wd = sc.world or bpy.data.worlds.new("W"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.012, 0.014, 0.022, 1); bg.inputs[1].default_value = 1.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.05; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=4; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 512, 384; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'

# Dec19 render-lightening (render copy only, source blend untouched): body is
# 647k polys mostly out of the head framing; decimate + drop corrective smooth
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in list(o.modifiers):
            if m.type=='CORRECTIVE_SMOOTH': o.modifiers.remove(m)
        if o.name=='KEVIN_body':
            dm=o.modifiers.new('dec','DECIMATE'); dm.ratio=0.15
        elif o.name=='KEVIN_head':
            dm=o.modifiers.new('dec','DECIMATE'); dm.ratio=0.5
sc.cycles.use_light_tree=False

os.makedirs(OUTD, exist_ok=True); log = []
for f in range(NF):
    t = f / FPS
    deform(False)
    nod, gest = pose_body(t, f)
    keys, jaw = target(t)
    rig["jaw_open"] = jaw
    for kb in KB[1:]: kb.value = 0.0
    for n, v in keys.items():
        if n in KB: KB[n].value = v
    b = blink_amt(t); KB["blink_L"].value = b; KB["blink_R"].value = b
    deform(True); rig.update_tag(); bpy.context.view_layer.update()
    sc.render.filepath = f"{OUTD}/f{f + 1:04d}.png"; bpy.ops.render.render(write_still=True)
    log.append(dict(f=f + 1, cue=cue_at(t)["value"], jaw=round(jaw, 3), blink=round(b, 2), nod=round(nod, 3), gest=round(gest, 2)))
    print("FRAME", f + 1, NF, cue_at(t)["value"], round(jaw, 2), round(b, 2), flush=True)
json.dump(dict(wav=WAV, cues=len(cues), frames=NF, blinks=blinks, peaks=peaks, log=log), open(OUTD + "/perform_log.json", "w"), indent=1)
