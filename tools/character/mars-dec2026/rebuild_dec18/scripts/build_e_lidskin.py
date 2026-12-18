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
hsv = cv2.cvtColor(tex, cv2.COLOR_BGR2HSV)
reg = mask_reg > 0
sat, val = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
skin_sat = np.median(sat[reg]); print("region texels", int(reg.sum()), "median sat", skin_sat, "median val", np.median(val[reg]))
white = reg & (sat < max(70, skin_sat * 0.55)) & (val > 130)
white = cv2.dilate(white.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)) > 0
white &= cv2.dilate(mask_reg, np.ones((9, 9), np.uint8)) > 0
print("white lid texels repainted:", int(white.sum()))
fixed = cv2.inpaint(tex, white.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
out = S2 + "proper_v1/proper_basecolor_2048_lidfix.png"; cv2.imwrite(out, fixed)
cv2.imwrite(S2 + "proper_v2/renders_dec18/lidfix_mask.png", (white * 255).astype(np.uint8))
if img.packed_file: img.unpack(method='REMOVE')   # Dec 6 file packed the texture: a new file on disk was ignored
img.filepath = out; img.source = 'FILE'; img.reload(); img.pack()
json.dump(dict(region_texels=int(reg.sum()), repainted_texels=int(white.sum()), median_skin_sat=float(skin_sat), texture=out),
          open(S2 + "proper_v2/scripts/build_e_lidskin_log.json", "w"), indent=2)
bpy.ops.wm.save_mainfile(); print("SAVED", F)
