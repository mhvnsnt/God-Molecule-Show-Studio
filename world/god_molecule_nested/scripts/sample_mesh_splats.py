"""Turn a textured, evaluated mesh into surface Gaussian splats (3DGS-style).

Area-weighted surface sampling; each splat is a flat disc (two equal scales
along the surface, a thin third scale along the normal), oriented by the face
normal, coloured from the material's base-colour texture at that UV
(sRGB texels converted to linear), opacity 0.95.
Output .npz: pos (N,3) world, col (N,3) linear, scale (N,3), quat (N,4) wxyz, opa (N,).
Args: <blend|glb> <out.npz> <N> [kevin_pose]
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, N = a[0], a[1], int(a[2]); POSE = len(a) > 3 and a[3] == "kevin_pose"
if SRC.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=SRC)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC)
if POSE:  # Kevin: arms lowered the same way as kevin_perform.py (relaxed stance)
    rig = bpy.data.objects["KEVIN_rig"]; PB = rig.pose.bones; AWi = rig.matrix_world.to_3x3().inverted()
    def rot(bn, axis, ang):
        pb = PB[bn]; M = pb.matrix.copy(); p = M.translation.copy(); ax = (AWi @ Vector(axis)).normalized()
        pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-p) @ M; bpy.context.view_layer.update()
    for side, sg in (("Left", 1), ("Right", -1)):
        rot(side + "Arm", (1, 0, 0), sg * 0.62); rot(side + "Arm", (0, 0, 1), sg * 0.12); rot(side + "ForeArm", (0, 1, 0), -0.25)
dg = bpy.context.evaluated_depsgraph_get()
objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.name.lower().startswith("icosphere")]
def tex_of(mat):
    if not mat or not mat.use_nodes: return None
    def dfs(node, seen):
        if node in seen: return None
        seen.add(node)
        if node.type == 'TEX_IMAGE' and node.image: return node.image
        for i in node.inputs:
            if i.name.lower() in ("fac", "factor") or not i.links: continue
            r = dfs(i.links[0].from_node, seen)
            if r: return r
        return None
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].links:
            return dfs(n.inputs["Base Color"].links[0].from_node, set())
    return None
def base_rgb(mat):
    try:
        for n in mat.node_tree.nodes:  # emissive materials (Mars's canon white eyes) keep their light
            if n.type == 'EMISSION' and n.inputs["Strength"].default_value > 0: return np.array(n.inputs["Color"].default_value[:3]) * min(n.inputs["Strength"].default_value, 4)
            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Emission Strength"].default_value > 0.5: return np.array(n.inputs["Emission Color"].default_value[:3]) * min(n.inputs["Emission Strength"].default_value, 4)
        b = [n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; return np.array(b.inputs["Base Color"].default_value[:3])
    except Exception: return np.array([0.5, 0.5, 0.5])
TRI = []  # per object arrays
for o in objs:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    if nt == 0: ev.to_mesh_clear(); continue
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    V = (np.array(ev.matrix_world) @ np.c_[V, np.ones(len(V))].T).T[:, :3]
    T = np.zeros(nt * 3, int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
    L = np.zeros(nt * 3, int); me.loop_triangles.foreach_get("loops", L); L = L.reshape(-1, 3)
    MI = np.zeros(nt, int); me.loop_triangles.foreach_get("material_index", MI)
    uvl = me.uv_layers.active
    UV = np.zeros(len(me.loops) * 2);
    if uvl: uvl.data.foreach_get("uv", UV)
    UV = UV.reshape(-1, 2)
    mats = [ms.material for ms in ev.material_slots] or [None]
    TRI.append((o.name, V, T, L, MI, UV, mats)); ev.to_mesh_clear()
areas = []
for (_, V, T, *_r) in TRI:
    areas.append(0.5 * np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1))
A = np.concatenate(areas); tot = A.sum(); rng = np.random.default_rng(3)
pick = rng.choice(len(A), size=N, p=A / tot)
off = np.cumsum([0] + [len(x) for x in areas])
P_all, C_all, Nn_all = [], [], []
img_cache = {}
for k, (name, V, T, L, MI, UV, mats) in enumerate(TRI):
    sel = pick[(pick >= off[k]) & (pick < off[k + 1])] - off[k]
    if len(sel) == 0: continue
    r1 = np.sqrt(rng.random(len(sel))); r2 = rng.random(len(sel))
    w = np.c_[1 - r1, r1 * (1 - r2), r1 * r2]
    t = T[sel]; P = (V[t] * w[:, :, None]).sum(1)
    nrm = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    uv = (UV[L[sel]] * w[:, :, None]).sum(1)
    C = np.zeros((len(sel), 3))
    for mi in np.unique(MI[sel]):
        m = MI[sel] == mi; mat = mats[mi] if mi < len(mats) else None
        im = tex_of(mat)
        if im is None: C[m] = base_rgb(mat); continue
        if im.name not in img_cache:
            px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], im.channels)[:, :, :3]
            if im.colorspace_settings.name.lower().startswith("srgb"):
                px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
            img_cache[im.name] = px
        px = img_cache[im.name]; H, W = px.shape[:2]
        x = (np.mod(uv[m, 0], 1) * (W - 1)).astype(int); y = (np.mod(uv[m, 1], 1) * (H - 1)).astype(int)
        C[m] = px[y, x]
    P_all.append(P); C_all.append(C); Nn_all.append(nrm)
P = np.concatenate(P_all); C = np.concatenate(C_all); Nn = np.concatenate(Nn_all)
r = math.sqrt(tot / N) * 0.75
scale = np.c_[np.full(len(P), r), np.full(len(P), r), np.full(len(P), r * 0.15)]
# quaternion rotating +Z to the normal
z = np.array([0, 0, 1.0]); ax = np.cross(np.broadcast_to(z, Nn.shape), Nn); s = np.linalg.norm(ax, axis=1); c = Nn[:, 2]
ang = np.arctan2(s, c); ax = ax / (s[:, None] + 1e-12)
quat = np.c_[np.cos(ang / 2), ax * np.sin(ang / 2)[:, None]]
np.savez_compressed(OUT, pos=P.astype(np.float32), col=C.astype(np.float32), scale=scale.astype(np.float32), quat=quat.astype(np.float32), opa=np.full(len(P), 0.95, np.float32))
print("SPLATS", OUT, len(P), "bbox", P.min(0).round(3).tolist(), P.max(0).round(3).tolist(), "r_mm", round(r * 1000, 2), "imgs", list(img_cache))
