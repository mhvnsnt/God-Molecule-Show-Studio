"""Export Kevin head/upper-body for software raster render (VM has no GPU,
Cycles OOMs under shared memory). Real rig/shape-keys/voice cues from
kevin_perform.py logic; only the renderer changes.
Outputs: kevin_mesh.npz (pos,uv,tri,weights,bone names,shape deltas,texture)
         kevin_frames.npz (bone matrices per frame, shape-key values)
"""
import bpy, sys, json, math, wave, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
BLEND, WAV, RJ, OUTD = a[:4]
bpy.ops.wm.open_mainfile(filepath=BLEND)
rig = bpy.data.objects["KEVIN_rig"]; head = bpy.data.objects["KEVIN_head"]
KB = head.data.shape_keys.key_blocks
# free memory: drop images after saving color texture, drop normal/orm
for im in list(bpy.data.images):
    if im.name.startswith("Color"):
        im.filepath_raw = OUTD + "/kevin_color.png"; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)
bones = [b.name for b in rig.data.bones]
bidx = {n: i for i, n in enumerate(bones)}
KEEP = {"KEVIN_head", "KEVIN_TEETH_UPPER", "KEVIN_TEETH_LOWER", "KEVIN_GUMS_UPPER",
        "KEVIN_GUMS_LOWER", "KEVIN_TONGUE", "KEVIN_MOUTH_SOCK", "KEVIN_body"}
import os as _os
SKIPMESH=_os.path.exists(OUTD+"/kevin_mesh.npz") and len(a)>4
allpos, alluv, alltri, allw, allb, allsk = [], [], [], [], [], []
sknames = [kb.name for kb in KB]
voff = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name not in KEEP:
        continue
    me = o.data
    me.calc_loop_triangles()
    n = len(me.vertices)
    pos = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", pos); pos = pos.reshape(-1, 3)
    # world transform (rig at identity-ish; apply object matrix)
    M = np.array(o.matrix_world)
    posw = pos @ M[:3, :3].T + M[:3, 3]
    if o.name == "KEVIN_body":
        keepv = posw[:, 2] > 0.52  # upper chest/shoulders/neck in head framing
    else:
        keepv = np.ones(n, bool)
    tris = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tris); tris = tris.reshape(-1, 3)
    loops = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", loops)
    uv = np.zeros((n, 2), np.float32)
    if me.uv_layers:
        luv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", luv); luv = luv.reshape(-1, 2)
        uv[tris.ravel()] = luv[loops]
    w = np.zeros((n, 2), np.float32); bi = np.zeros((n, 2), np.int32)
    vg = {g.index: g.name for g in o.vertex_groups}
    for i, v in enumerate(me.vertices):
        gs = sorted(((g.weight, vg.get(g.group, "")) for g in v.groups if vg.get(g.group) in bidx),
                    reverse=True)[:2]
        for j, (wt, nm) in enumerate(gs):
            w[i, j] = wt; bi[i, j] = bidx[nm]
        s = w[i].sum()
        if s > 0: w[i] /= s
        else: w[i, 0] = 1; bi[i, 0] = bidx.get("Head", 0)
    sk = np.zeros((n, len(sknames), 3), np.float32)
    if o.name == "KEVIN_head":
        basis = np.array([v.co[:] for v in KB[0].data], np.float32)
        for j, kb in enumerate(KB):
            sk[:, j] = np.array([v.co[:] for v in kb.data], np.float32) - basis
        sk = sk @ M[:3, :3].T
    tri_ok = keepv[tris].all(1)
    tris = tris[tri_ok]; loops_ok = loops.reshape(-1,3)[tri_ok]
    # loop-split vertices so UV seams keep their own island UVs (no seam lines)
    flat = tris.ravel()
    allpos.append(posw[flat]); alluv.append(luv[loops_ok.ravel()] if me.uv_layers else uv[flat])
    alltri.append(np.arange(len(flat), dtype=np.int32).reshape(-1,3) + voff)
    allw.append(w[flat]); allb.append(bi[flat]); allsk.append(sk[flat])
    voff += len(flat)
    print("EXPORT", o.name, len(flat), len(tris), flush=True)
pos = np.concatenate(allpos); uv = np.concatenate(alluv); tri = np.concatenate(alltri)
w = np.concatenate(allw); bi = np.concatenate(allb); sk = np.concatenate(allsk)
# rest bone matrices (armature space -> world via rig matrix)
rest = np.array([np.array(rig.matrix_world @ b.matrix_local) for b in rig.data.bones], np.float32)
np.savez_compressed(OUTD + "/kevin_mesh.npz", pos=pos, uv=uv, tri=tri, w=w, bi=bi,
                    sk=sk, sknames=np.array(sknames), bones=np.array(bones), rest=rest)
print("MESH", pos.shape, tri.shape, "rigM", [list(r) for r in rig.matrix_world], "headM", [list(r) for r in head.matrix_world], flush=True)

# ---- per-frame pose: reuse kevin_perform.py by exec with render stubbed ----
src = open(os.path.join(os.path.dirname(BLEND), "scripts", "kevin_perform.py")).read()
# cut everything from camera section; keep cue/blink/pose_body definitions
src = src.split("# ---------- camera")[0]
src = src.replace('BLEND, WAV, RJ, OUTD = a[:4]; NMAX = int(a[4]) if len(a) > 4 else 99999',
                  'NMAX = 99999')
g = {"__name__": "perform", "BLEND": BLEND, "WAV": WAV, "RJ": RJ, "OUTD": OUTD, "a": a}
exec(compile(src, "kevin_perform_head", "exec"), g)
NF, FPS = g["NF"], g["FPS"]
frames_bone = np.zeros((NF, len(bones), 4, 4), np.float32)
frames_sk = np.zeros((NF, len(sknames)), np.float32)
rig = bpy.data.objects["KEVIN_rig"]; head = bpy.data.objects["KEVIN_head"]; KB = head.data.shape_keys.key_blocks; PB = rig.pose.bones
for f in range(NF):
    t = f / FPS
    g["deform"](False)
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
    if f % 20 == 0: print("POSE", f, NF, flush=True)
np.savez_compressed(OUTD + "/kevin_frames.npz", bone=frames_bone, sk=frames_sk, fps=FPS)
print("FRAMES", NF, flush=True)
