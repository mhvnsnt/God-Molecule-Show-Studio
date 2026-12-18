"""Mars line performance from a voice track (Dec 18 round 3).
Lip sync: Rhubarb Lip Sync 1.14 (phonetic recognizer with the line's text as a
dialog hint) gives timed Preston Blair mouth cues A-H/X from the WAV. Each cue
maps to a weighted mix of Mars's viseme keys + jaw + tongue; cues blend with a
60 ms attack and coarticulation (each pose eases into the next, never snaps).
Face: blinks on a seeded 2.6-4.8 s interval (plus one on the sentence break),
head floats (slow two-frequency sway) and nods on loudness peaks (RMS envelope).
Dreads: secondary motion, a damped spring per dread bone driven by the head's
angular acceleration (spring/jiggle bones, the game-industry standard for
hair chunks), 8 substeps per frame.
Usage: perform_line.py <wav> <rhubarb.json> <outdir> [camera]"""
import bpy, sys, json, math, wave, os
import numpy as np
from mathutils import Euler
a = sys.argv[sys.argv.index("--") + 1:]
WAV, RJ, OUTD = a[0], a[1], a[2]; CAMN = a[3] if len(a) > 3 else "front"
sys.argv = [sys.argv[0], "--", "none"]
import runpy
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="perf")
sc = bpy.context.scene; FPS = 24
arm = bpy.data.objects["MARS_rig_v2"]; head = bpy.data.objects["MARS_LOD2_proper"]
KB = head.data.shape_keys.key_blocks; TKB = bpy.data.objects["MARS_TONGUE"].data.shape_keys.key_blocks
cams = {"front": g["FRONT"], "tq": g["TQ"], "mouth": g["MOUTH"], "eyes": g["EYES"]}; sc.camera = cams[CAMN]
cues = json.load(open(RJ))["mouthCues"]
w = wave.open(WAV); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; dur = len(x) / sr
NF = int(math.ceil(dur * FPS)) + 6
# cue -> pose (keys, jaw, tongue)
P = {"X": ({}, 0.0, 0.0), "A": ({"MM": 0.8}, 0.0, 0.0), "B": ({"EE": 0.45}, 0.08, 0.0),
     "C": ({"EE": 0.35, "AA": 0.3}, 0.25, 0.0), "D": ({"AA": 0.8}, 0.5, 0.0),
     "E": ({"OH": 0.7}, 0.25, 0.0), "F": ({"OH": 1.0}, 0.08, 0.0),
     "G": ({"MM": 0.35, "EE": 0.3}, 0.04, 0.0), "H": ({"EE": 0.3, "AA": 0.25}, 0.2, 0.8)}
def cue_at(t):
    for c in cues:
        if c["start"] <= t < c["end"]: return c
    return {"value": "X", "start": dur, "end": dur + 1}
def target(t):
    c = cue_at(t); k, j, tg = P[c["value"]]
    # coarticulation: ease from previous cue over the first 60 ms of this one
    i = cues.index(c) if c in cues else len(cues) - 1
    if i > 0 and t - c["start"] < 0.06:
        pk, pj, pt = P[cues[i - 1]["value"]]; f = (t - c["start"]) / 0.06; f = f * f * (3 - 2 * f)
        keys = {n: (1 - f) * pk.get(n, 0) + f * k.get(n, 0) for n in set(pk) | set(k)}
        return keys, (1 - f) * pj + f * j, (1 - f) * pt + f * tg
    return dict(k), j, tg
# RMS envelope for nods
hop = sr // FPS; rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0 for i in range(NF)])
rms = rms / max(rms.max(), 1e-6)
peaks = [i for i in range(2, NF - 2) if rms[i] > 0.6 and rms[i] == rms[i - 2:i + 3].max()]
rng = np.random.default_rng(7); blinks = []; tb = 0.4
while tb < dur + 0.5: blinks.append(tb); tb += rng.uniform(2.6, 4.8)
gaps = [c["start"] for c in cues if c["value"] == "X" and c["end"] - c["start"] > 0.15 and 0.5 < c["start"] < dur - 0.3]
blinks += gaps[:1]
def blink_amt(t):
    v = 0
    for b in blinks:
        d = t - b
        if 0 <= d < 0.07: v = max(v, d / 0.07)            # close fast
        elif 0.07 <= d < 0.11: v = 1
        elif 0.11 <= d < 0.27: v = max(v, 1 - (d - 0.11) / 0.16)   # open slower
    return v
DREADS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]
st = {d: np.zeros(4) for d in DREADS}   # (x angle, z angle, x vel, z vel)
K, C, GAIN = 120.0, 9.0, 0.9
prev = np.zeros(3); prevv = np.zeros(3)
os.makedirs(OUTD, exist_ok=True)
for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
log = []
for f in range(NF):
    t = f / FPS
    keys, jaw, tg = target(t)
    arm["jaw_open"] = jaw
    for kb in KB: kb.value = 0.0
    for n, v in keys.items():
        if n in KB: KB[n].value = v
    b = blink_amt(t); KB["blink_L"].value = b; KB["blink_R"].value = b
    TKB["tongue_up"].value = tg
    # head: float + nods
    nod = sum(0.06 * math.exp(-((f - p) / 2.5) ** 2) for p in peaks)
    pitch = 0.025 * math.sin(t * 1.3) + nod; yaw = 0.04 * math.sin(t * 0.7 + 1.0); roll = 0.015 * math.sin(t * 0.9 + 2.0)
    arm.pose.bones["head"].rotation_euler = (pitch, roll, yaw)
    arm.pose.bones["root"].location = (0, 0.006 * math.sin(t * 1.1), 0)
    ang = np.array([pitch, roll, yaw]); vel = (ang - prev) * FPS; acc = (vel - prevv) * FPS; prev, prevv = ang, vel
    for d in DREADS:
        s = st[d]
        for _ in range(8):
            dt = 1 / FPS / 8
            ax = -K * s[0] - C * s[2] - GAIN * acc[0]; az = -K * s[1] - C * s[3] - GAIN * acc[2]
            s[2] += ax * dt; s[3] += az * dt; s[0] += s[2] * dt; s[1] += s[3] * dt
        arm.pose.bones[d].rotation_euler = (float(np.clip(s[0], -0.35, 0.35)), 0, float(np.clip(s[1], -0.35, 0.35)))
    arm.update_tag(); bpy.context.view_layer.update()
    sc.render.filepath = f"{OUTD}/f{f + 1:04d}.png"; bpy.ops.render.render(write_still=True)
    log.append(dict(f=f + 1, cue=cue_at(t)["value"], jaw=round(jaw, 3), blink=round(b, 2), nod=round(nod, 3)))
    print("FRAME", f + 1, NF, cue_at(t)["value"], round(jaw, 2), round(b, 2), flush=True)
json.dump(dict(wav=WAV, cues=len(cues), frames=NF, blinks=blinks, peaks=peaks, log=log), open(OUTD + "/perform_log.json", "w"), indent=1)
