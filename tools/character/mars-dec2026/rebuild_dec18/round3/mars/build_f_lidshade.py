"""STEP 6 (Dec 18 round 3) - closed-lid shading.
Finding: with a flat material the closed lids render clean, but with the scan
texture thin white/grey sawtooth slivers show along the lid line. Cause: the
lid margin faces are ~2 texels wide in UV and stretch up to 16 mm when the
blink closes, so single texels (and island borders) are magnified into
slivers. Texture repaint can't fix sampling of 2-texel faces.
Fix (standard for deforming regions): per vertex, weight w = smoothstep of how
far the blink keys move it (0.5 mm -> 3 mm), colour = the scan texture blurred
(sigma 6 px) sampled at that vertex's UV. The shader blends base colour toward
that smooth skin tone and the baked normal toward the geometric normal by w,
so moving lid skin keeps its colour without stretched texel detail.
Gate: closed-lid render: pale-white low-saturation pixels inside the eye boxes
must not exceed the open-eye rest render's lid-skin baseline (checked by
render_dec18 diag)."""
import bpy, numpy as np, cv2
S2 = "/home/user/work/stream2/derived/"
F = S2 + "proper_v2/MARS_proper_v2_auto.blend"
bpy.ops.wm.open_mainfile(filepath=F)
h = bpy.data.objects["MARS_LOD2_proper"]; me = h.data; mat = me.materials[0]; nt = mat.node_tree
KB = me.shape_keys.key_blocks
base = np.array([v.co[:] for v in KB["Basis"].data])
dm = np.zeros(len(base))
for k in ("blink_L", "blink_R"):
    dm = np.maximum(dm, np.linalg.norm(np.array([v.co[:] for v in KB[k].data]) - base, axis=1))
t = np.clip((dm - 0.0005) / (0.003 - 0.0005), 0, 1); w = t * t * (3 - 2 * t)
# round 3b: the same texel stretching shows on the lips when the jaw opens and the
# visemes fire (streaks on the upper lip). Generalise the weight: evaluate the
# head in each talk/blink pose, take each vertex's largest incident edge stretch
# (posed length / rest length); stretch 1.35 -> 2.0 blends to the smooth tone.
arm = bpy.data.objects["MARS_rig_v2"]
E = np.array([ed.vertices[:] for ed in me.edges])
def posed(jaw, **keys):
    arm["jaw_open"] = jaw
    for kb in KB: kb.value = 0.0
    for k_, v_ in keys.items():
        if k_ in KB: KB[k_].value = v_
    arm.update_tag(); bpy.context.view_layer.update()
    ev = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); return np.array([v.co[:] for v in ev.data.vertices])
R0 = posed(0.0); L0 = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
vstr = np.ones(len(base))
for jaw, keys in [(0.55, dict(AA=0.8)), (0.25, dict(OH=1.0)), (0.15, dict(EE=1.0)), (0.0, dict(MM=0.6)), (0.0, dict(blink_L=1, blink_R=1)), (0.0, dict(smile=1.0))]:
    Pp = posed(jaw, **keys); r = np.linalg.norm(Pp[E[:, 0]] - Pp[E[:, 1]], axis=1) / np.maximum(L0, 1e-9)
    np.maximum.at(vstr, E[:, 0], r); np.maximum.at(vstr, E[:, 1], r)
posed(0.0)
ts = np.clip((vstr - 1.35) / (2.0 - 1.35), 0, 1); ws = ts * ts * (3 - 2 * ts)
print("stretch-weighted verts:", int((ws > 0).sum()), "max stretch", round(float(vstr.max()), 2))
w = np.maximum(w, ws)
# skin within a few mm of the mouth cut: the scan baked the dark mouth interior
# and cut debris into these texels (flat-colour render of the open mouth is
# clean, textured one streaks). Blend them to the smooth tone too.
cav = [i for i, m_ in enumerate(me.materials) if m_ and "CAVITY" in m_.name.upper()]
rimv = sorted(set(v for p_ in me.polygons if p_.material_index in cav for v in p_.vertices))
from mathutils.kdtree import KDTree
kd = KDTree(len(rimv))
for j, vi in enumerate(rimv): kd.insert(base[vi], j)
kd.balance()
dist = np.array([kd.find(base[i])[2] for i in range(len(base))])
tr = np.clip((dist - 0.006) / (0.015 - 0.006), 0, 1); wr = 1 - tr * tr * (3 - 2 * tr)
print("mouth-rim weighted verts:", int((wr > 0).sum()))
w = np.maximum(w, wr)
tex = cv2.imread(S2 + "proper_v1/proper_basecolor_2048_lidfix.png").astype(np.float32) / 255
blur = cv2.GaussianBlur(tex, (0, 0), 6); H, W = blur.shape[:2]
uvl = me.uv_layers.active.data
acc = np.zeros((len(base), 3)); cnt = np.zeros(len(base))
for li, l in enumerate(me.loops):
    u, v = uvl[li].uv; x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int((1 - v) * H)))
    acc[l.vertex_index] += blur[y, x][::-1]; cnt[l.vertex_index] += 1
col = acc / np.maximum(cnt, 1)[:, None]
lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)   # sRGB -> linear
for nm in ("lid_tint", "lid_w"):
    if nm in me.color_attributes: me.color_attributes.remove(me.color_attributes[nm])
ca = me.color_attributes.new("lid_tint", 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set("color", np.c_[lin, np.ones(len(lin))].ravel().astype(np.float32))
cw = me.color_attributes.new("lid_w", 'FLOAT_COLOR', 'POINT')
cw.data.foreach_set("color", np.repeat(w[:, None], 4, axis=1).ravel().astype(np.float32))
print("lid verts weighted >0:", int((w > 0).sum()), "full:", int((w >= 0.999).sum()))
# shader: base colour mix + normal mix
bsdf = nt.nodes["Principled BSDF"]; img = nt.nodes["Image Texture"]; nmap = nt.nodes["Normal Map"]
for n in [n for n in nt.nodes if n.name.startswith("LID_")]: nt.nodes.remove(n)
a_t = nt.nodes.new("ShaderNodeAttribute"); a_t.name = "LID_tint"; a_t.attribute_name = "lid_tint"
a_w = nt.nodes.new("ShaderNodeAttribute"); a_w.name = "LID_w"; a_w.attribute_name = "lid_w"
mix = nt.nodes.new("ShaderNodeMix"); mix.name = "LID_mixcol"; mix.data_type = 'RGBA'
nt.links.new(a_w.outputs["Fac"], mix.inputs["Factor"]); nt.links.new(img.outputs["Color"], mix.inputs[6]); nt.links.new(a_t.outputs["Color"], mix.inputs[7])
nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
geo = nt.nodes.new("ShaderNodeNewGeometry"); geo.name = "LID_geo"
mixn = nt.nodes.new("ShaderNodeMix"); mixn.name = "LID_mixnrm"; mixn.data_type = 'VECTOR'
nt.links.new(a_w.outputs["Fac"], mixn.inputs["Factor"]); nt.links.new(nmap.outputs["Normal"], mixn.inputs[4]); nt.links.new(geo.outputs["Normal"], mixn.inputs[5])
nt.links.new(mixn.outputs[1], bsdf.inputs["Normal"])
bpy.ops.wm.save_mainfile(); print("SAVED", F)
