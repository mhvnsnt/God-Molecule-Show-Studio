"""Mars hair: build 2-segment dread chains + graded weights.

Why not cloth: the dreads are part of the single 161k-vert statue mesh,
fused to the scalp/face. Cloth on that mesh would need the whole head
simulated (face, mouth/eye cuts would deform with it) or the dreads cut
out into their own object (face-delete cuts - not allowed here). The
industry-standard fit for mesh hair fused to a head is spring-bone
secondary motion: a bone chain per dread region, weights graded along
each strand, driven by a spring-damper simulation (baked in the next
script). This script only builds the chains + weights; it does NOT
change the rest pose, mouth, eyes, jaw or any other bone.

Per region: keep the existing dread bone as the root segment; add one
child tip bone (dread_X_tip) pointing along the strand fall direction F
(toward the hanging tips - lowest verts of the group; for the top cap,
toward the far top edge). Weights per dread vert, t = projection along
F / L95: root zone keeps the v2 weights (head 0.6 / root 0.4), tips go
to 100% tip bone, smooth blend between. Sum normalised to 1.
"""
import bpy, math, json
from mathutils import Vector

SRC = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
DST = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair.blend"
REGIONS = ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["MARS_rig_v2"]
obj = bpy.data.objects["MARS_LOD2_proper"]
mesh = obj.data

def sstep(a, b, x):
    u = max(0.0, min(1.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)

# ---- sanity: no dread vert may also carry jaw weight (mouth safety) ----
jaw_g = obj.vertex_groups["jaw"]
overlap = 0
for v in mesh.vertices:
    groups = {g.group for g in v.groups}
    if any(obj.vertex_groups[i].name.startswith("dread") for i in groups) and jaw_g.index in groups:
        overlap += 1
print("JAW/DREAD overlap verts (must be 0):", overlap)
assert overlap == 0

info = {}
# ---- add tip bones (edit mode) ----
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name in REGIONS:
    eb = arm.data.edit_bones[name]
    anchor = Vector(eb.head)
    g = obj.vertex_groups[name]
    verts = []
    for v in mesh.vertices:
        for gr in v.groups:
            if gr.group == g.index:
                verts.append(v.co.copy())
                break
    if name == "dread_T":
        # top cap: fall direction = toward far top edge (farthest verts)
        dists = sorted(((c - anchor).length, c) for c in verts)
        far = [c for _, c in dists[int(len(dists) * 0.7):]]
        cent = sum(far, Vector()) / len(far)
        F = (cent - anchor).normalized()
    else:
        # hanging strands: fall direction = toward lowest verts (tips)
        zs = sorted(c.z for c in verts)
        zcut = zs[int(len(zs) * 0.15)]
        low = [c for c in verts if c.z <= zcut]
        cent = sum(low, Vector()) / len(low)
        F = (cent - anchor).normalized()
    projs = sorted((c - anchor).dot(F) for c in verts)
    L95 = projs[int(len(projs) * 0.95)]
    tip_head = anchor + F * (0.45 * L95)
    tip_tail = anchor + F * (0.95 * L95)
    tb = arm.data.edit_bones.new(name + "_tip")
    tb.head = tip_head
    tb.tail = tip_tail
    tb.parent = eb
    tb.use_deform = True
    info[name] = {"anchor": [round(x, 3) for x in anchor],
                  "F": [round(x, 3) for x in F],
                  "L95": round(L95, 3),
                  "tip_head": [round(x, 3) for x in tip_head],
                  "tip_tail": [round(x, 3) for x in tip_tail],
                  "n_verts": len(verts)}
    print(name, "F", info[name]["F"], "L95", info[name]["L95"],
          "tip_head", info[name]["tip_head"], "tip_tail", info[name]["tip_tail"])
bpy.ops.object.mode_set(mode='OBJECT')

# ---- re-weight dread verts (bucketed adds, fast) ----
head_g = obj.vertex_groups["head"]
buckets = {}  # (group_name) -> {weight: [vert indices]}
for name in REGIONS:
    g = obj.vertex_groups[name]
    tip_g = obj.vertex_groups.new(name=name + "_tip")
    F = Vector(info[name]["F"])
    anchor = Vector(info[name]["anchor"])
    L95 = info[name]["L95"]
    idxs = []
    new_w = {}  # vert index -> (w_head, w_root, w_tip)
    for v in mesh.vertices:
        w_old = None
        for gr in v.groups:
            if gr.group == g.index:
                w_old = gr.weight
                break
        if w_old is None:
            continue
        idxs.append(v.index)
        t = max(0.0, min(1.0, (v.co - anchor).dot(F) / L95))
        wh = 0.6 * (1 - sstep(0.0, 0.55, t))
        wr = 0.4 * (1 - sstep(0.25, 0.85, t))
        wt = 0.4 * sstep(0.25, 0.85, t)
        s = wh + wr + wt
        new_w[v.index] = (round(wh / s, 3), round(wr / s, 3), round(wt / s, 3))
    g.remove(idxs)
    head_g.remove(idxs)
    for gi, grp in ((0, head_g), (1, g), (2, tip_g)):
        b = {}
        for vi, ws in new_w.items():
            w = ws[gi]
            if w > 0.0:
                b.setdefault(w, []).append(vi)
        for w, lst in b.items():
            grp.add(lst, w, 'REPLACE')
    info[name]["reweighted"] = len(idxs)
    # spot check: tip verts and root verts
    tip_vs = [vi for vi, ws in new_w.items() if ws[2] > 0.9]
    root_vs = [vi for vi, ws in new_w.items() if ws[0] == 0.6]
    print(name, "reweighted", len(idxs), "tip-dominant verts", len(tip_vs),
          "root (v2-weight) verts", len(root_vs))

bpy.context.view_layer.update()
print("bones now:", [b.name for b in arm.data.bones])
print("vertex groups now:", [g.name for g in obj.vertex_groups])
bpy.ops.wm.save_as_mainfile(filepath=DST)
with open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_hair_log.json", "w") as f:
    json.dump(info, f, indent=2)
print("SAVED", DST)
