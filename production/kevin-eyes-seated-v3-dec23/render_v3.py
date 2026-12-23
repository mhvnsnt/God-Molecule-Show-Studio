"""Software proof renderer (no Blender on VM): painter z-sort, lambert+vertex
color, supersampled stills. Candidate v3 NOT APPROVED."""
import numpy as np, json, os, math
from PIL import Image, ImageDraw
W = "/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23"
V2 = "/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
meta = json.loads(str(d["meta"])); bones = meta["bones"]
add = np.load(f"{W}/kevin_v3_additions.npz")
org = np.load(f"{V2}/kevin_v2_organs.npz")
head = d["p1_basis"].astype(float); lv = d["p1_lv"]; cols = d["p1_cols"].astype(float)
vc = np.zeros((len(head), 3)); cnt = np.zeros(len(head))
np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1); vc /= cnt[:, None]
tri = d["p1_tri"]; V = lv[tri]; cut = set(add["head_aperture_cut_tris"].tolist())
head_faces = np.array([V[i] for i in range(len(tri)) if i not in cut])
jaw_w = d["p1_weights"][:, bones.index("Jaw")].astype(float)
pivot = d["bone_rest"][bones.index("Jaw")][:3, 3].astype(float)

def jaw_rot(p, ang, w=None):
    q = p - pivot; ct, st = np.cos(ang), np.sin(ang); r = q.copy()
    r[:, 0] = ct * q[:, 0] + st * q[:, 2]; r[:, 2] = -st * q[:, 0] + ct * q[:, 2]
    if w is not None: r = q * (1 - w[:, None]) + r * w[:, None]
    return r + pivot

def key_delta(name):
    ki = meta["parts"][1]["keys"].index(name); delta = np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]] = d[f"p1_key{ki}_delta"]; return delta

def expr(p, name, amt):
    if amt: p[add[f"expr_{name}_idx"]] += amt * add[f"expr_{name}_delta"].astype(float)
    return p

def head_pose(blink=0, aa=0, oh=0, ee=0, mm=0, smile=0, jaw=0, brow=0, furrow=0,
              squint=0, cheek=0, nostril=0, jawline=0, seal=0, wrinkle=0):
    p = head.copy()
    p[add["lid_drape_idx"]] += add["lid_drape_delta"].astype(float)
    p[add["mouth_loop_idx"]] += add["mouth_loop_smooth_delta"].astype(float)
    if blink:
        for s in "LR": p[add[f"blink_whole_{s}_idx"]] += blink * add[f"blink_whole_{s}_delta"].astype(float)
    for name, amt in [("AA", aa), ("OH", oh), ("EE", ee), ("MM", mm), ("smile", smile)]:
        if amt: p += amt * key_delta(name)
    for s in "LR":
        p = expr(p, f"brow_raise_{s}", brow); p = expr(p, f"brow_furrow_{s}", furrow)
        p = expr(p, f"squint_{s}", squint)
    p = expr(p, "nose_wrinkle", wrinkle); p = expr(p, "mouth_seal", seal)
    for k, amt in [("cheek_raise", cheek), ("nostril_flare", nostril), ("jawline_tense", jawline)]:
        if amt: p[add[f"wf_{k}_idx"]] += amt * add[f"wf_{k}_delta"].astype(float)
    if jaw: p = jaw_rot(p, jaw, jaw_w)
    return p

def part_data(i, jaw=0, tongue_key=None):
    p = d[f"p{i}_basis"].astype(float); l = d[f"p{i}_lv"]; t = d[f"p{i}_tri"]
    cc = add[f"part{i}_cols_smooth"].astype(float) if f"part{i}_cols_smooth" in add.files else None
    if cc is None:
        c = d[f"p{i}_cols"].astype(float); cc = np.zeros((len(p), 3)); n = np.zeros(len(p))
        np.add.at(cc, l, c); np.add.at(n, l, 1); cc /= n[:, None]
    if tongue_key and meta["parts"][i]["name"] == "KEVIN_TONGUE":
        p = p + add[tongue_key + "_delta"].astype(float)
    if jaw and meta["parts"][i]["name"] in ("KEVIN_TEETH_LOWER", "KEVIN_GUMS_LOWER", "KEVIN_TONGUE"):
        p = jaw_rot(p, jaw)
    return p, l[t], cc

body = d["p0_basis"].astype(float); blv = d["p0_lv"]; bcols = d["p0_cols"].astype(float)
bvc = np.zeros((len(body), 3)); n = np.zeros(len(body))
np.add.at(bvc, blv, bcols); np.add.at(n, blv, 1); bvc /= n[:, None]
body_faces = blv[d["p0_tri"]]
Wm = d["p0_weights"].astype(float)

def rot_about(p, c, ang):
    q = p - c; ct, st = np.cos(ang), np.sin(ang); r = q.copy()
    r[:, 0] = ct * q[:, 0] + st * q[:, 2]; r[:, 2] = -st * q[:, 0] + ct * q[:, 2]
    return r + c

def body_pose(ph=0, breathe=0, gesture=0, walk_amt=1.0):
    """Walk cycle + breathing + gesture on approved weights (candidate proof).
    Facing = +x velocity direction; legs anatomical swing, arms counter-swing
    with clearance, chest breathing via spine weights."""
    p = body.copy()
    s, c = math.sin(ph), math.cos(ph)
    for leg, sgn in [("Left", 1), ("Right", -1)]:
        hip = d["bone_rest"][bones.index(leg + "UpLeg")][:3, 3].astype(float)
        knee = d["bone_rest"][bones.index(leg + "Leg")][:3, 3].astype(float)
        w = np.clip(Wm[:, bones.index(leg + "UpLeg")] + Wm[:, bones.index(leg + "Leg")]
                    + Wm[:, bones.index(leg + "Foot")] + Wm[:, bones.index(leg + "ToeBase")], 0, 1)
        ang = sgn * 0.48 * s * walk_amt
        p = p * (1 - w[:, None]) + rot_about(p, hip, ang) * w[:, None]
        # knee flexion only in swing (never hyperextend): bend when leg moving fwd
        wk = np.clip(Wm[:, bones.index(leg + "Leg")] + Wm[:, bones.index(leg + "Foot")], 0, 1)
        kang = -0.65 * max(0.0, -sgn * c) * walk_amt
        p = p * (1 - wk[:, None]) + rot_about(p, knee, kang) * wk[:, None]
    for arm, sgn in [("Left", -1), ("Right", 1)]:
        sh = d["bone_rest"][bones.index(arm + "Arm")][:3, 3].astype(float)
        w = np.clip(Wm[:, bones.index(arm + "Arm")] + Wm[:, bones.index(arm + "ForeArm")]
                    + Wm[:, bones.index(arm + "Hand")], 0, 1)
        ang = sgn * 0.34 * s * walk_amt + (0.35 * gesture if arm == "Right" else 0)
        p = p * (1 - w[:, None]) + rot_about(p, sh, ang) * w[:, None]
    if breathe:
        wch = np.clip(Wm[:, bones.index("Spine1")] + Wm[:, bones.index("Spine2")], 0, 1)
        p[:, 2] += breathe * 0.006 * wch
        p[:, 0] += breathe * 0.004 * wch * np.sign(p[:, 0])
    p[:, 2] += 0.012 * abs(c) * walk_amt  # hip bob
    return p

LIGHT = np.array([0.55, -0.35, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
LIGHT2 = np.array([-0.4, 0.5, 0.3]); LIGHT2 /= np.linalg.norm(LIGHT2)

def render(objects, cam_pos, center, size=(900, 700), fov_deg=38, bg=(38, 42, 54)):
    """objects: list of (verts, faces, cols). Kevin frame x fwd, y lat, z up."""
    Wd, Ht = size
    cam = np.array(cam_pos, float); ctr = np.array(center, float)
    fwd = ctr - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    if np.linalg.norm(right) < 1e-6: right = np.array([0, 1.0, 0])
    right /= np.linalg.norm(right); up = np.cross(right, fwd)
    focal = (Ht / 2) / math.tan(math.radians(fov_deg / 2))
    img = Image.new("RGB", size, bg); dr = ImageDraw.Draw(img)
    all_tris = []
    for obj in objects:
        verts, faces, c = obj[:3]; double = len(obj) > 3 and obj[3]
        rel = verts - cam
        depth = rel @ fwd; sx = Wd / 2 + focal * (rel @ right) / np.maximum(depth, 1e-6)
        sy = Ht / 2 - focal * (rel @ up) / np.maximum(depth, 1e-6)
        tri_v = verts[faces]
        nrm = np.cross(tri_v[:, 1] - tri_v[:, 0], tri_v[:, 2] - tri_v[:, 0])
        ln = np.linalg.norm(nrm, axis=1, keepdims=True); nrm = nrm / np.maximum(ln, 1e-12)
        view = cam - tri_v.mean(1); view /= np.linalg.norm(view, axis=1, keepdims=True)
        facing = np.einsum("ij,ij->i", nrm, view)
        shade = 0.34 + 0.78 * np.clip(nrm @ LIGHT, 0, 1) + 0.22 * np.clip(nrm @ LIGHT2, 0, 1)
        tc = c[faces].mean(1)
        col = np.clip((tc ** 0.48) * shade[:, None], 0, 1)
        dmean = depth[faces].mean(1)
        keep = ((facing > -0.15) | double) & (dmean > 0.02)
        idx = np.where(keep)[0]
        for i in idx:
            f = faces[i]
            all_tris.append((dmean[i], [(sx[f[0]], sy[f[0]]), (sx[f[1]], sy[f[1]]), (sx[f[2]], sy[f[2]])],
                             tuple((col[i] * 255).astype(int))))
    all_tris.sort(key=lambda t: -t[0])
    for _, pts, col in all_tris:
        dr.polygon(pts, fill=col)
    return img

def face_objects(hp, jaw=0, tongue_key=None, rim=True, blink=0):
    objs = [(hp, head_faces, vc)]
    for s in "LR":
        objs.append((add[f"eye_{s}_verts"].astype(float), add[f"eye_{s}_faces"], add[f"eye_{s}_cols"].astype(float)))
        if blink > 0.02:
            cen = add[f"eye_{s}_center"].astype(float); cv_ = add[f"lid_cap_{s}_verts"].astype(float)
            q = cv_ - cen; th = 0.58 - 0.78 * blink; ct, st = np.cos(th), np.sin(th); rr = q.copy()
            rr[:, 0] = ct*q[:,0] - st*q[:,2]; rr[:, 2] = st*q[:,0] + ct*q[:,2]
            objs.append((cen + rr, add[f"lid_cap_{s}_faces"], add[f"lid_cap_{s}_cols"].astype(float), True))
        objs.append((add[f"socket_{s}_verts"].astype(float), add[f"socket_{s}_faces"], add[f"socket_{s}_cols"].astype(float), True))
        if rim:
            rv = add[f"lid_rim_{s}_verts"].astype(float)
            if blink:  # rim follows lid rotation about globe center
                cen = add[f"eye_{s}_center"].astype(float); q = rv - cen
                th = -1.08 * blink; ct, st = np.cos(th), np.sin(th); r = q.copy()
                upper = rv[:, 2] > cen[2] - 0.0015
                r[upper, 0] = ct * q[upper, 0] - st * q[upper, 2]
                r[upper, 2] = st * q[upper, 0] + ct * q[upper, 2]
                rv = cen + r
            objs.append((rv, add[f"lid_rim_{s}_faces"], add[f"lid_rim_{s}_cols"].astype(float)))
    for i in range(2, 7):
        objs.append(part_data(i, jaw, tongue_key))
    objs.append((add["gnm_sock_verts"].astype(float), add["gnm_sock_faces"], add["gnm_sock_cols"].astype(float)))
    for name in ["soft_palate", "uvula", "pharynx"]:
        if f"{name}_verts" in org.files:
            objs.append((org[f"{name}_verts"].astype(float), org[f"{name}_faces"], org[f"{name}_cols"].astype(float)))
    return objs

os.makedirs(f"{W}/proof", exist_ok=True)
if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        shots = [
            ("v3_01_rest.png", head_pose(seal=0.4), {}, [0.62, -0.004, 0.775], [0.02, -0.004, 0.745], 36),
            ("v3_02_blink.png", head_pose(blink=1, seal=0.4), {"blink": 1}, [0.62, -0.004, 0.775], [0.02, -0.004, 0.745], 36),
            ("v3_03_talk.png", head_pose(aa=0.85, jaw=0.22, squint=0.35, cheek=0.5, nostril=0.5, jawline=0.5),
             {"jaw": 0.22, "tongue_key": "tongue_up"}, [0.62, -0.004, 0.755], [0.02, -0.004, 0.725], 36),
            ("v3_04_expr.png", head_pose(brow=1, smile=0.7, cheek=0.7, seal=0.2), {},
             [0.62, -0.004, 0.775], [0.02, -0.004, 0.745], 36),
            ("v3_05_furrow.png", head_pose(furrow=1, squint=0.6, wrinkle=0.7, seal=0.6), {},
             [0.62, -0.004, 0.775], [0.02, -0.004, 0.745], 36),
            ("v3_06_eye_close.png", head_pose(seal=0.4), {}, [0.40, 0.10, 0.795], [0.09, 0.005, 0.762], 30),
            ("v3_07_side.png", head_pose(seal=0.4), {}, [0.28, 0.52, 0.80], [0.03, -0.01, 0.75], 34),
            ("v3_08_mouth_close.png", head_pose(aa=0.6, jaw=0.16, squint=0.3),
             {"jaw": 0.16, "tongue_key": "tongue_up"}, [0.44, 0.06, 0.72], [0.08, -0.004, 0.695], 30),
            ("v3_09_mouth_seal.png", head_pose(mm=1, seal=1), {}, [0.44, 0.06, 0.72], [0.08, -0.004, 0.695], 30),
        ]
        for name, hp, kw, cam, ctr, fov in shots:
            img = render(face_objects(hp, **kw), cam, ctr, (1000, 800), fov)
            img.save(f"{W}/proof/{name}"); print(name)
        # mouth interior
        objs = [part_data(i, 0.30, "tongue_up") for i in range(2, 7)]
        for nm in ["soft_palate", "uvula", "pharynx"]:
            if f"{nm}_verts" in org.files:
                objs.append((org[f"{nm}_verts"].astype(float), org[f"{nm}_faces"], org[f"{nm}_cols"].astype(float)))
        render(objs, [0.46, 0.30, 0.74], [0.06, 0, 0.69], (1000, 800), 34).save(f"{W}/proof/v3_10_mouth_interior.png")
        print("v3_10_mouth_interior.png")
        # cutaway skull/brain/eye
        skv = org["skull_verts"].astype(float); skf = org["skull_faces"]
        half = np.array([f for f in skf if skv[f].mean(0)[1] < 0.002])
        hh = np.array([f for f in head_faces if head[f].mean(0)[1] < 0.004])
        objs = [(head_pose(), hh, vc), (skv, half, org["skull_cols"].astype(float)),
                (org["brain_verts"].astype(float), org["brain_faces"], org["brain_cols"].astype(float)),
                (add["eye_L_verts"].astype(float), add["eye_L_faces"], add["eye_L_cols"].astype(float))]
        render(objs, [0.60, 0.55, 0.90], [0, 0, 0.76], (1000, 800), 36).save(f"{W}/proof/v3_11_cutaway.png")
        print("v3_11_cutaway.png")
        # full body walk front 3/4, head+eyes on body (head part sits in body frame)
        bp = body_pose(ph=1.1, breathe=0.6, gesture=0.4)
        objs = [(bp, body_faces[::2], bvc)] + face_objects(head_pose(seal=0.4))[:5]
        render(objs, [3.4, 0.9, 0.15], [0, 0, 0.02], (800, 1000), 40).save(f"{W}/proof/v3_12_walk.png")
        print("v3_12_walk.png")
