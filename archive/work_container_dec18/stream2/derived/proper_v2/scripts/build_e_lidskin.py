"""STEP 5 (Dec 18) — lid skin repaint, found by the blink render check.
Finding: with the eyeballs hidden, the CLOSED blink still showed a white
almond. The Tripo scan painted the eye whites onto the eyelid skin and the
aperture rim/wall; when the lids close, those painted texels meet in the
middle and read as an open white eye (the Dec 6 'closed blink still shows
white' flaw). Fix, automatic: rasterise the UV islands of the faces around
each measured eye aperture, find the low-saturation bright texels (paint
white, not Mars's blue skin), inpaint them from the surrounding lid skin
(OpenCV Telea), save a new basecolor and point the head material at it.
Gate: closed-eye render with eyeballs hidden shows no white in the eye boxes."""
import bpy, json, numpy as np, cv2
S2 = "/home/user/work/stream2/derived/"
F = S2 + "proper_v2/MARS_proper_v2_auto.blend"
alog = json.load(open(S2 + "proper_v2/scripts/build_a_log.json"))
bpy.ops.wm.open_mainfile(filepath=F)
h = bpy.data.objects["MARS_LOD2_proper"]; me = h.data
img_node = [n for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name][0]
img = img_node.image; src = S2 + "proper_v1/proper_basecolor_2048.png"   # the baked (D2) texture, never the repaint
tex = cv2.imread(src, cv2.IMREAD_COLOR); H, W = tex.shape[:2]
V = np.array([v.co[:] for v in me.vertices]); uvl = me.uv_layers.active.data
mask_reg = np.zeros((H, W), np.uint8)
for key in ("eye_negX", "eye_posX"):
    ef = alog[key]; c = np.array(ef["centre"]); ex, ez, gy = (np.array(ef[k]) for k in ("ex", "ez_up", "ey_gaze"))
    rel = V - c; px, pz, py = rel @ ex, rel @ ez, rel @ gy
    inr = (np.abs(px) < ef["fissure"] * 0.62) & (pz > -0.035) & (pz < 0.06) & (np.abs(py) < 0.06)
    for p in me.polygons:
        if all(inr[i] for i in p.vertices):
            pts = np.array([[uvl[li].uv[0] * W, (1 - uvl[li].uv[1]) * H] for li in p.loop_indices], np.int32)
            cv2.fillPoly(mask_reg, [pts], 255)
# Round 3 (Dec 18): the closed-lid render still showed white/grey slivers along the
# lid line. Those texels sit on faces the blink keys MOVE, outside the first region.
# Add every face whose verts the blink_L/blink_R keys move by more than 0.3 mm.
KBs = me.shape_keys.key_blocks; basis = np.array([v.co[:] for v in KBs["Basis"].data])
moved = np.zeros(len(V), bool)
for kn in ("blink_L", "blink_R"):
    if kn in KBs:
        d = np.linalg.norm(np.array([v.co[:] for v in KBs[kn].data]) - basis, axis=1); moved |= d > 0.0003
mask_mov = np.zeros((H, W), np.uint8)
for p in me.polygons:
    if any(moved[i] for i in p.vertices):
        pts = np.array([[uvl[li].uv[0] * W, (1 - uvl[li].uv[1]) * H] for li in p.loop_indices], np.int32)
        cv2.fillPoly(mask_mov, [pts], 255)
print("moved verts", int(moved.sum()), "moved texels", int((mask_mov > 0).sum()))
mask_reg = np.maximum(mask_reg, mask_mov)
hsv = cv2.cvtColor(tex, cv2.COLOR_BGR2HSV)
reg = mask_reg > 0
sat, val = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
skin_sat = np.median(sat[reg]); print("region texels", int(reg.sum()), "median sat", skin_sat, "median val", np.median(val[reg]))
white = reg & (sat < max(70, skin_sat * 0.55)) & (val > 130)
white = cv2.dilate(white.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
white &= cv2.dilate(mask_reg, np.ones((9, 9), np.uint8)) > 0
print("white lid texels repainted:", int(white.sum()))
fixed = cv2.inpaint(tex, white.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
# pass 2: outliers against the local skin tone (Lab distance to a 41 px median of the
# repainted texture) inside the moved/eye region catch the grey and white specks the
# saturation test misses. Two iterations.
for it in range(2):
    lab = cv2.cvtColor(fixed, cv2.COLOR_BGR2LAB).astype(np.float32)
    ref = cv2.cvtColor(cv2.medianBlur(fixed, 41), cv2.COLOR_BGR2LAB).astype(np.float32)
    dist = np.linalg.norm(lab - ref, axis=2)
    out2 = reg & (dist > 28)
    out2 = cv2.dilate(out2.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
    print("pass2 iter", it, "outlier texels", int(out2.sum()))
    white |= out2
    fixed = cv2.inpaint(fixed, out2.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
# pass 3 (round 3): UV edge padding. With flat colour the closed lids render clean,
# so the remaining sawtooth slivers are texture seams: lid faces near UV island
# borders sample texels OUTSIDE every island (atlas background). Standard fix
# (texture bakers' "margin"/edge padding): fill every texel not covered by any
# face's UV with the colour of the nearest covered texel.
cover = np.zeros((H, W), np.uint8)
for p in me.polygons:
    pts = np.array([[uvl[li].uv[0] * W, (1 - uvl[li].uv[1]) * H] for li in p.loop_indices], np.int32)
    cv2.fillPoly(cover, [pts], 255)
cover = cv2.erode(cover, np.ones((2, 2), np.uint8))   # drop the 1 px rim that already mixes background
_, lab_idx = cv2.distanceTransformWithLabels((cover == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(cover)
lut = np.zeros((lab_idx.max() + 1, 3), np.uint8)
zero_lab = lab_idx[cover > 0]; lut[zero_lab] = fixed[ys, xs]
padded = fixed.copy(); unc = cover == 0; padded[unc] = lut[lab_idx[unc]]
print("UV coverage", round(float((cover > 0).mean()), 4), "padded texels", int(unc.sum()))
fixed = padded
out = S2 + "proper_v1/proper_basecolor_2048_lidfix.png"; cv2.imwrite(out, fixed)
cv2.imwrite(S2 + "proper_v2/renders_dec18/lidfix_mask.png", (white * 255).astype(np.uint8))
if img.packed_file: img.unpack(method='REMOVE')   # Dec 6 file packed the texture: a new file on disk was ignored
img.filepath = out; img.source = 'FILE'; img.reload(); img.pack()
json.dump(dict(region_texels=int(reg.sum()), repainted_texels=int(white.sum()), median_skin_sat=float(skin_sat), texture=out),
          open(S2 + "proper_v2/scripts/build_e_lidskin_log.json", "w"), indent=2)
bpy.ops.wm.save_mainfile(); print("SAVED", F)
