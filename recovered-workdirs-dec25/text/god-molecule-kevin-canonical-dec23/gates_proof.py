"""Kevin canonical gates + proof from KEVIN_CANONICAL.npz only.
Muse Fringe. Proves baked model blinks (v7) + talks, no broken parts."""
import numpy as np, json, hashlib, sys, os
sys.path.insert(0, os.path.expanduser(
    "~/workspace/god-molecule-kevin-skinfix-dec23"))
from render_zbuffer import render_z
from PIL import Image, ImageDraw

W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
d = np.load(f"{W}/KEVIN_CANONICAL.npz")
man = json.loads(str(d["manifest_json"]))
parts = {p["name"]: p for p in man["parts"]}
gates = {}
def gate(name, ok, detail=""):
    gates[name] = {"pass": bool(ok), "detail": str(detail)}
    print(("PASS" if ok else "FAIL"), name, detail)

names = [p["name"] for p in man["parts"]]
gate("no_lid_cap_broken", not any("CAP" in n for n in names), names[:3])
gate("no_old_sock", "KEVIN_MOUTH_SOCK" not in names
     and "KEVIN_GNM_MOUTH_SOCK" in names)
gate("blink_v7_lid_sheets", all(
    parts[f"KEVIN_LID_{k}_{s}"]["verts"] == 3977
    for k in ["UPPER", "LOWER"] for s in "LR"))
head = parts["KEVIN_head"]
gate("head_talk_keys", all(k in head["morphs"] for k in
     ["AA", "OH", "EE", "MM", "FV", "smile", "blink_L", "blink_R"]))
gate("head_expr_keys", all(k in head["morphs"] for k in
     ["brow_raise_L", "squint_R", "cheek_raise", "nostril_flare",
      "jawline_tense", "mouth_seal"]))
gate("bones_53_jaw", len(man["bones"]) == 53 and "Jaw" in man["bones"])
bw = d["part0_weights"]
gate("body_weights_sum", abs(bw.sum(1) - 1).max() < 0.01,
     float(abs(bw.sum(1) - 1).max()))
knee = np.load(os.path.expanduser(
    "~/workspace/god-molecule-kevin-approved-rig-dec20/"
    "kevin_body_weights_v6_knee.npy"))
gate("body_weights_v6_knee_exact", np.array_equal(bw, knee))
gate("interior_present", sum(1 for n in names
     if n.startswith("KEVIN_INTERIOR")) == 9)
gate("eyes_cornea_tearline", all(
    f"KEVIN_{t}_{s}" in names for t in
    ["EYE", "CORNEA", "TEARLINE", "SOCKET", "LID_RIM"] for s in "LR"))
# blink morph travel measured
for s in "LR":
    i = parts[f"KEVIN_LID_UPPER_{s}"]["index"]
    delta = d[f"part{i}_morph_blink_{s}"]
    gate(f"lid_travel_{s}", np.linalg.norm(delta, axis=1).max() > 0.005,
         f"{np.linalg.norm(delta, axis=1).max()*1000:.1f}mm")
hi = head["index"]
gate("blink_skin_travel_small",
     np.linalg.norm(d[f"part{hi}_morph_blink_L"], axis=1).max() < 0.006,
     f"{np.linalg.norm(d[f'part{hi}_morph_blink_L'],axis=1).max()*1000:.1f}mm")

def smootherstep(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)

def face_objects(blink=0.0, aa=0.0, jaw=0.0):
    objs = []
    jaw_pivot = d["bone_rest"][man["bones"].index("Jaw")][:3, 3].astype(float)
    def jaw_rot(p, ang):
        q = p - jaw_pivot; ct, st = np.cos(ang), np.sin(ang)
        r = q.copy(); r[:, 0] = ct * q[:, 0] + st * q[:, 2]
        r[:, 2] = -st * q[:, 0] + ct * q[:, 2]
        return r + jaw_pivot
    for p in man["parts"]:
        if p["hidden"] or p["name"] in ("KEVIN_body","KEVIN_PHARYNX","KEVIN_SOFT_PALATE"):
            continue
        i = p["index"]
        v = d[f"part{i}_verts"].astype(float).copy()
        f = d[f"part{i}_faces"]; c = d[f"part{i}_cols"].astype(float)
        e = smootherstep(blink)
        for s in "LR":
            mk = f"part{i}_morph_blink_{s}"
            if mk in d.files:
                v = v + e * d[mk].astype(float)
        if p["name"] == "KEVIN_head":
            if aa:
                v = v + aa * d[f"part{i}_morph_AA"].astype(float)
                v = v + 0.5 * d[f"part{i}_morph_cheek_raise"].astype(float)
            # crop proof only
            cen = v[f].mean(1)
            f = f[(cen[:, 0] > 0.02) & (cen[:, 2] > 0.66)]
            if jaw:
                jw = d[f"part{i}_weights"][:, man["bones"].index("Jaw")]
                v = v * (1 - jw[:, None]) + jaw_rot(v, jaw) * jw[:, None]
        if jaw and p["bone"] == "Jaw":
            v = jaw_rot(v, jaw)
        objs.append((v, f, c))
    return objs

shots = [("REST", dict(), [0.62, -0.004, 0.775]),
         ("BLINK v7 APPROVED", dict(blink=1.0), [0.62, -0.004, 0.775]),
         ("TALK AA+JAW", dict(aa=0.85, jaw=0.22), [0.62, -0.004, 0.755]),
         ("SIDE", dict(), [0.28, 0.52, 0.80])]
panels = []
for label, kw, cam in shots:
    img, _ = render_z(face_objects(**kw), cam, [0.02, -0.004, 0.74],
                      (640, 512), 36)
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, 640, 34], fill=(0, 0, 0))
    dr.text((12, 10), f"KEVIN CANONICAL - {label}", fill=(255, 255, 255))
    panels.append(img); print(label)
contact = Image.new("RGB", (1280, 1024))
for j, img in enumerate(panels):
    contact.paste(img, ((j % 2) * 640, (j // 2) * 512))
contact.save(f"{W}/proof/contact_canonical.jpg", quality=88)
# blink+talk video frames
frames = []
seq = [(0, 0, 0)] * 4 + [(t / 6, 0, 0) for t in range(7)] + \
      [(1, 0, 0)] * 3 + [(1 - t / 6, 0, 0) for t in range(7)] + \
      [(0, 0, 0)] * 2 + [(0, a, 0.22 * a) for a in
                         [0.3, 0.6, 0.85, 0.6, 0.3, 0.7, 0.9, 0.4, 0.0]]
for blink, aa, jaw in seq:
    img, _ = render_z(face_objects(blink=blink, aa=aa, jaw=jaw),
                      [0.62, -0.004, 0.765], [0.02, -0.004, 0.735],
                      (640, 512), 36)
    frames.append(img)
frames[0].save(f"{W}/proof/canonical_blink_talk.gif", save_all=True,
               append_images=frames[1:], duration=83, loop=0)
json.dump(gates, open(f"{W}/gates_canonical.json", "w"), indent=1)
print("gates", sum(g["pass"] for g in gates.values()), "/", len(gates))
assert all(g["pass"] for g in gates.values())
