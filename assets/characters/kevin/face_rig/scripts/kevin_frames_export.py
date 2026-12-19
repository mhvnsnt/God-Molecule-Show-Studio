import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
BLEND, WAV, RJ, OUTD = a[:4]
bpy.ops.wm.open_mainfile(filepath=BLEND)
# delete heavy body + all modifiers so pose evaluation is bone-only
for o in list(bpy.data.objects):
    if o.name == "KEVIN_body":
        bpy.data.objects.remove(o)
    elif o.type == 'MESH':
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.hide_viewport = True
for im in list(bpy.data.images):
    bpy.data.images.remove(im)
src = open(os.path.join(os.path.dirname(BLEND), "scripts", "kevin_perform.py")).read()
src = src.split("# ---------- camera")[0]
src = src.replace('BLEND, WAV, RJ, OUTD = a[:4]; NMAX = int(a[4]) if len(a) > 4 else 99999',
                  'NMAX = 99999')
src = src.replace('bpy.ops.wm.open_mainfile(filepath=BLEND)', 'pass  # already open, body deleted')
g = {"__name__": "perform", "BLEND": BLEND, "WAV": WAV, "RJ": RJ, "OUTD": OUTD, "a": a}
exec(compile(src, "kevin_perform_head", "exec"), g)
rig = bpy.data.objects["KEVIN_rig"]; head = bpy.data.objects["KEVIN_head"]
KB = head.data.shape_keys.key_blocks; PB = rig.pose.bones
bones = [b.name for b in rig.data.bones]; sknames = [kb.name for kb in KB]
NF, FPS = g["NF"], g["FPS"]
frames_bone = np.zeros((NF, len(bones), 4, 4), np.float32)
frames_sk = np.zeros((NF, len(sknames)), np.float32)
for f in range(NF):
    t = f / FPS
    g["pose_body"](t, f)
    keys, jaw = g["target"](t)
    rig["jaw_open"] = jaw
    for kb in KB[1:]: kb.value = 0.0
    for nm, v in keys.items():
        if nm in KB: KB[nm].value = v
    b = g["blink_amt"](t); KB["blink_L"].value = b; KB["blink_R"].value = b
    bpy.context.view_layer.update()
    for i, nm in enumerate(bones):
        frames_bone[f, i] = np.array(rig.matrix_world @ PB[nm].matrix)
    for j, nm in enumerate(sknames):
        frames_sk[f, j] = KB[nm].value
    if f % 10 == 0: print("POSE", f, NF, flush=True)
np.savez_compressed(OUTD + "/kevin_frames.npz", bone=frames_bone, sk=frames_sk, fps=FPS)
print("FRAMES", NF, flush=True)
