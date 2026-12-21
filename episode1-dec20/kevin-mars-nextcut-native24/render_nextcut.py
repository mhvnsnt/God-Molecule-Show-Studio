"""God Molecule NEXT-CUT native-24 Kevin+Mars proof, Dec 20 (owner verdict pending).
Episode 1 posted stays unchanged; this is for next cuts/next episode.
Kevin: static_v6_approved ONLY (owner PERFECT Dec 20 19:20 CST, only rig).
Fixes vs previous native24 proof:
 (1) environment updates EVERY frame: plate temporally interpolated between
     its 4fps source frames + depth-layer parallax warp driven by camera
     traversal (mountains far = least shift, never cover Mars; same plate,
     same color/atmosphere, no flattening).
 (2) contact shadows under Kevin feet/body + Mars, sole grounded (model z
     set from measured sole offset), sole clearance measured per frame.
 (3) anatomical legs via leg_anatomy gait (knee flexion only 5..62deg,
     ROM clamped, autocorrect asserted clean), side legs inset during walk.
Mars floating head only, silent, never TTS. No GTA/NMS material claimed.
"""
import json, math, os, subprocess, sys, time
import numpy as np
D = "/home/hatch/workspace/god-molecule-nextcut-native24-dec20"
sys.path.insert(0, D)  # turn_chain stub (old_pose only; swept original)
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/controllers")
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance
from rig import Rz
from leg_anatomy import gait_leg, autocorrect_pose
from PIL import Image, ImageDraw, ImageFilter

assert "static_v6_approved" in STATIC, STATIC
FPS, DUR = 24, 14.0
W, H = 854, 480
bg = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")  # 61 frames, 4fps source
cues = json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))["mouthCues"]
POSE = {"A": {"MM": .8, "jaw": .05}, "B": {"EE": .45, "jaw": .08}, "C": {"EE": .35, "AA": .3, "jaw": .25},
        "D": {"AA": .8, "jaw": .5}, "E": {"OH": .7, "jaw": .25}, "F": {"OH": 1., "jaw": .08},
        "G": {"MM": .35, "EE": .3, "jaw": .05}, "H": {"EE": .3, "AA": .25, "jaw": .2}, "X": {"jaw": 0}}
TALK0 = 1.2
X0, X1 = 0.10, 1.45
SOLE_Z = 0.766          # measured: basis sole -0.8944*0.85 = -0.760 -> sole at ~0
ANKLE_TO_SOLE = 0.102   # (foot joint -0.774 - sole -0.894)*0.85

def sm(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def vis(t):
    lt = t - TALK0
    for q in cues:
        if q["start"] <= lt < q["end"] and lt < 4.75:
            return POSE.get(q["value"], POSE["X"])
    return {"jaw": .02}

def blink(t, off=0.4, period=3.1):
    ph = (t + off) % period
    return max(0, 1 - abs(ph - .12) / .09) if ph < .25 else 0

# Timeline 14s: 0-1.2 breathe, 1.2-5.85 talk, 5.85-6.35 turn +x,
# 6.35-8.75 walk +x, 8.75-9.45 turn, 9.45-11.85 walk back -x,
# 11.85-12.5 turn front, 12.5-14 settle breathe (Mars look, Kevin smile).
def state(t):
    face, x, walk, dist = -math.pi / 2, X0, 0., 0.
    if 5.85 <= t < 8.75:
        face = -math.pi / 2 + sm((t - 5.85) / .5) * math.pi / 2
        x = X0 + (X1 - X0) * sm((t - 6.35) / 2.4)
        walk = sm((t - 6.35) / .4) * (1 - sm((t - 8.35) / .4))
        dist = x - X0
    elif 8.75 <= t < 11.85:
        face = 0 + sm((t - 8.75) / .7) * math.pi
        x = X1 - (X1 - X0) * sm((t - 9.45) / 2.4)
        walk = sm((t - 9.45) / .4) * (1 - sm((t - 11.45) / .4))
        dist = (X1 - X0) + (X1 - x)
    elif t >= 11.85:
        face = math.pi + sm((t - 11.85) / .65) * math.pi / 2
        x = X0; dist = 2 * (X1 - X0)
    return x, face, walk, dist

def pose_at(t):
    x, face, walk, dist = state(t)
    breathe = math.sin(t * 2 * math.pi / 3.6)
    p = dict(clean_pose(0, .30, .30))
    def add(b, i, v):
        e = list(p.get(b, (0, 0, 0))); e[i] += v; p[b] = tuple(e)
    add("Spine1", 0, .018 * breathe); add("Spine2", 0, .022 * breathe)
    add("LeftShoulder", 0, -.02 * breathe); add("RightShoulder", 0, -.02 * breathe)
    add("Head", 0, .012 * breathe); add("Head", 1, .05 * math.sin(t * .7))
    g = sm((t - TALK0) / .5) * (1 - sm((t - 5.5) / .5))
    if g > 0:
        add("RightForeArm", 1, -.22 * g * (0.6 + 0.4 * math.sin(t * 5))); add("RightForeArm", 2, -.25 * g)
        add("RightHand", 2, -.3 * g * math.sin(t * 5 + 1)); add("LeftForeArm", 1, .12 * g * math.sin(t * 3))
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for j in (1, 2, 3):
                add(f"RightHand{f}{j}", 2, -.12 * g)
    knee_deg = []
    if walk > 0:
        ph = dist / 0.90  # gait cycles, phase tied to distance travelled
        for side, off in (("Left", 0.0), ("Right", 0.5)):
            lp, fx = gait_leg(side, ph + off)
            assert not fx, fx
            knee_deg.append(math.degrees(lp[side + "Leg"][2]))
            for b, e in lp.items():
                neutral = p.get(b, (0, 0, 0))
                p[b] = tuple(neutral[i] * (1 - walk) + e[i] * walk for i in range(3))
        s = math.sin(2 * math.pi * ph)
        add("LeftArm", 2, .16 * s * walk); add("RightArm", 2, .16 * s * walk)
        add("Hips", 1, math.radians(4.0) * s * walk)   # pelvis roll
        add("Hips", 2, .04 * s * walk); add("Spine2", 1, .07 * s * walk)
    p, fixes = autocorrect_pose(p)
    assert not fixes, fixes
    return p, x, face, walk, dist, knee_deg

def mars_pose(t, kev_x):
    breathe = math.sin(t * 2 * math.pi / 4.4)
    mars_x = -1.02 + 0.62 * (kev_x - X0)  # Mars floats along with Kevin, stays framed
    look = max(0.0, min(0.38, (kev_x - mars_x) * 0.14))
    head = (0.045 * math.sin(t * 1.3) + 0.02 * breathe,
            0.02 + look + 0.05 * math.sin(t * .45),
            0.04 * math.sin(t * 1.1 + 2))
    rots = {"head": head, "neck": tuple(h * 0.35 for h in head),
            "jaw": (0.01 + 0.008 * breathe, 0, 0),
            "eye.L": (0, 0.18 + look * 0.5, 0), "eye.R": (0, 0.18 + look * 0.5, 0)}
    for dd, nm in enumerate(["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]):
        rots[nm] = (0.07 * math.sin(t * 1.15 + dd) + 0.02 * breathe,
                    0.05 * math.sin(t * 0.95 + dd * 1.7), 0.03 * math.sin(t * 0.8 + dd))
    locs = {"root": (mars_x + 0.05 * math.sin(t * .5), 0.75, 0.34 + 0.045 * breathe),
            "jaw": (0, 0, -0.004)}
    return mars.pose_matrices(rots, locs)

# --- environment: every-frame update (temporal interp + parallax traversal) ---
_rows = np.arange(H)
_depth = np.interp(_rows, [0, 120, 170, 260, 480], [0.10, 0.13, 0.22, 0.45, 1.0])
_depth = np.convolve(np.pad(_depth, 12, mode="edge"), np.ones(25) / 25, mode="valid")
_cols = np.arange(W)

def bg_frame(t, track):
    """Plate interpolated between source frames, depth-layer parallax warp.
    track = camera traversal (world units); far layers shift least."""
    f = min(t * 4.0, len(bg) - 1.001)
    i0, frac = int(f), f - int(f)
    a = bg[i0].astype(np.float32); b = bg[min(i0 + 1, len(bg) - 1)].astype(np.float32)
    img = a * (1 - frac) + b * frac
    shift = np.round(-track * 165.0 * _depth).astype(int)  # px per row
    if np.any(shift):
        pad = np.pad(img, ((0, 0), (170, 170), (0, 0)), mode="reflect")
        idx = _cols[None, :] + 170 - shift[:, None]
        img = pad[_rows[:, None], idx]
    return np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))

def camera(t, x):
    track = 0.38 * (x - X0)
    C = np.array([0.22 + track + 0.03 * math.sin(t * .35), 0., .72 + .015 * math.sin(t * .5)])
    cam = C + np.array([0.10 * math.sin(t * .3), -6.0, .16])
    return cam, C, track

def project(p, cam, C):
    fw = C - cam; fw = fw / np.linalg.norm(fw)
    rt = np.cross(fw, [0, 0, 1]); rt = rt / np.linalg.norm(rt)
    up2 = np.cross(rt, fw)
    d = np.asarray(p, float) - cam
    z = d @ fw
    focal = W * 0.5 / (18.0 / 50.0)
    return (W / 2 + focal * (d @ rt) / z, H / 2 - focal * (d @ up2) / z)

def add_contact_shadow(frame, t, x, face, walk, kp, cam, C):
    """Soft contact shadows: Kevin feet (alpha by foot height) + body + Mars."""
    model = np.eye(4); model[:3, :3] = Rz(face) * .85
    bob = bob_at(t, walk)
    model[:3, 3] = [x, 0., SOLE_Z + bob]
    pm = kev.pose_matrices(kp)
    sh = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(sh)
    sole_clear = []
    for side in ("Left", "Right"):
        fj = pm[kev.bidx[side + "Foot"]][:3, 3]
        fw_ = model[:3, :3] @ fj + model[:3, 3]
        sole = fw_[2] - ANKLE_TO_SOLE
        sole_clear.append(sole)
        gx, gy = project([fw_[0], fw_[1], 0.0], cam, C)
        hgt = max(0.0, sole)
        alpha = int(205 * max(0.25, 1.0 - hgt * 4.5))
        rx = 42 + hgt * 90; ry = 11 + hgt * 22
        dr.ellipse([gx - rx, gy - ry, gx + rx, gy + ry], fill=alpha)
    gx, gy = project([x, 0, 0.0], cam, C)   # body blob
    dr.ellipse([gx - 70, gy - 15, gx + 70, gy + 15], fill=92)
    mx, my = project([-1.02 + 0.62 * (x - X0) + 0.05 * math.sin(t * .5), 0.75, 0.0], cam, C)  # Mars float shadow
    dr.ellipse([mx - 78, my - 15, mx + 78, my + 15], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    a = np.asarray(sh, np.float32) / 255.0
    out = frame.astype(np.float32) * (1.0 - 0.60 * a[:, :, None])
    return np.clip(out, 0, 255).astype(np.uint8), sole_clear

def bob_at(t, walk):
    if walk > 0:
        _, _, _, dist = state(t)
        return 0.012 * abs(math.sin(dist / 0.90 * 2 * math.pi)) * walk
    return 0.006 * math.sin(t * 2 * math.pi / 3.6)

def frame_inputs(t, inset=False):
    kp, x, face, walk, dist, _ = pose_at(t)
    v = vis(t)
    kp["Jaw"] = (v.get("jaw", .02) * .20, 0, 0)
    kpose = kev.pose_matrices(kp)
    cam, C, track = camera(t, x)
    if inset:
        mpose = mars_pose(t, x).copy(); mpose[:, :3, 3] += np.array([0., 6., 6.])
        C = np.array([x, 0., 0.36]); cam = C + np.array([0., -2.35, .05])
    else:
        mpose = mars_pose(t, x)
    model = np.eye(4); model[:3, :3] = Rz(face) * .85
    model[:3, 3] = np.array([x, 0., SOLE_Z + bob_at(t, walk)])
    kv = np.zeros(25, np.float32)
    kv[0] = kv[1] = blink(t, off=1.3, period=3.4)
    kv[6] = 0.15
    kv[24] = .3
    for j, kk in enumerate(["blink_R", "blink_L", "AA", "OH", "EE", "MM", "FV", "smile"]):
        kv[17 + j] = blink(t) if "blink" in kk else (.3 if kk == "smile" else v.get(kk, 0))
    hdr = np.array([*cam, *C, 50, .95, 1.02, 1.05, .9, 1, 1.05, 0, .002, .004, 1.1, .55, .92, 2.], np.float32)
    bgf = bg_frame(t, track)
    allpose = np.vstack([mpose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
    return hdr, bgf, allpose, kv, model.astype(np.float32), (kp, x, face, walk, cam, C)

def gate():
    g = {"rig": "static_v6_approved", "fps": FPS, "frames": int(DUR * FPS),
         "clearance_mm": {}, "facing_dot_velocity": [], "knee_deg": None,
         "sole_clearance_m": None, "bg_consecutive_diff": None}
    knees = []
    for t in np.arange(0, DUR, .25):
        p, *_ , kd = pose_at(float(t))
        knees += kd
        g["clearance_mm"][str(round(float(t), 2))] = round(
            float(min(clearance(p, "Left").min(), clearance(p, "Right").min())) * 1000, 1)
    g["clearance_min_mm"] = min(g["clearance_mm"].values())
    for t in (6.9, 7.5, 8.1, 9.9, 10.5, 11.1):
        x1, f1, _, _ = state(t); x2, _, _, _ = state(t + .1)
        vel = np.array([x2 - x1, 0.]); vel /= (np.linalg.norm(vel) + 1e-9)
        a = f1 + math.pi / 2; fv = np.array([math.sin(a), -math.cos(a)])
        g["facing_dot_velocity"].append(round(float(fv @ vel), 3))
    if knees:
        g["knee_deg"] = {"min": round(min(knees), 1), "max": round(max(knees), 1),
                         "hyperextension_frames": int(sum(1 for k in knees if k < 0))}
    # sole clearance + bg diff over all frames (cheap, no raster)
    soles, diffs, prev = [], [], None
    for i in range(int(DUR * FPS)):
        t = i / FPS
        kp, x, face, walk, dist, _ = pose_at(t)
        model = np.eye(4); model[:3, :3] = Rz(face) * .85
        model[:3, 3] = [x, 0., SOLE_Z + bob_at(t, walk)]
        pm = kev.pose_matrices(kp)
        for side in ("Left", "Right"):
            fj = pm[kev.bidx[side + "Foot"]][:3, 3]
            soles.append(float((model[:3, :3] @ fj + model[:3, 3])[2] - ANKLE_TO_SOLE))
        _, _, track = camera(t, x)
        bf = bg_frame(t, track).astype(np.int16)
        if prev is not None:
            diffs.append(float(np.abs(bf - prev).mean()))
        prev = bf
    g["sole_clearance_m"] = {"min": round(min(soles), 4),
                             "stance_p5": round(float(np.percentile(soles, 5)), 4),
                             "max_swing": round(max(soles), 4)}
    g["bg_consecutive_diff"] = {"min_mean_abs": round(min(diffs), 3),
                                "held_frames": int(sum(1 for d in diffs if d == 0))}
    json.dump(g, open(f"{D}/gate.json", "w"), indent=1)
    print("GATE", json.dumps(g), flush=True)
    return g

def render(times=None, out_mp4=None):
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
                              env={**os.environ, "OMP_NUM_THREADS": "3"},
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def one(t, inset=False):
        hdr, bgf, allpose, kv, model, meta = frame_inputs(t, inset)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bgf.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(kv.tobytes())
        raster.stdin.write(model.tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(W * H * 3)
        if len(frame) < W * H * 3:
            raise RuntimeError("raster died")
        return np.frombuffer(frame, np.uint8).reshape(H, W, 3).copy(), meta
    ff = None
    if out_mp4:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                               "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out_mp4],
                              stdin=subprocess.PIPE)
    ts = times if times is not None else [i / FPS for i in range(int(DUR * FPS))]
    stills = {}
    want = {12: "breathe", 72: "talk", 120: "talk2", 168: "walk", 198: "walk2",
            216: "turnback", 252: "walkback", 282: "walkback2", 324: "settle"}
    t0 = time.time()
    for i, t in enumerate(ts):
        frame, (kp, x, face, walk, cam, C) = one(t)
        frame, _ = add_contact_shadow(frame, t, x, face, walk, kp, cam, C)
        if 6.2 <= t < 12.0:  # side legs/hip inset proof during walk
            ins, _ = one(t, inset=True)
            crop = Image.fromarray(ins).crop((237, 90, 617, 470)).resize((266, 266))
            im = Image.fromarray(frame)
            im.paste(crop, (W - 282, H - 282))
            ImageDraw.Draw(im).rectangle([W - 282, H - 282, W - 17, H - 17],
                                         outline=(255, 255, 255), width=2)
            frame = np.asarray(im)
        if times is not None:
            stills[i] = frame
        else:
            if i in want:
                stills[i] = frame.copy()
            ff.stdin.write(frame.tobytes())
            if i % 48 == 0:
                print(i, "/", len(ts), round(time.time() - t0, 1), "s", flush=True)
    raster.stdin.close(); raster.wait()
    if ff:
        ff.stdin.close(); ff.wait()
    print("render secs", round(time.time() - t0, 1), "frames", len(ts), flush=True)
    return stills

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    gate()
    if mode == "stills":
        ts = [0.5, 3.0, 5.0, 7.0, 8.2, 9.1, 10.5, 13.5]
        st = render(times=ts)
        sheet = Image.new("RGB", (854, 240 * 4), (0, 0, 0))
        for n, (i, im) in enumerate(sorted(st.items())):
            sheet.paste(Image.fromarray(im).resize((427, 240)), ((n % 2) * 427, (n // 2) * 240))
        sheet.save(f"{D}/out/test-stills.jpg", quality=88)
        print("WROTE test-stills")
    else:
        st = render(out_mp4=f"{D}/out/nextcut-raw.mp4")
        labels = [(12, "0.5s breathe"), (72, "3.0s talk"), (120, "5.0s talk"),
                  (168, "7.0s walk + legs inset"), (198, "8.25s walk"),
                  (216, "9.0s turn back"), (252, "10.5s walk back"),
                  (282, "11.75s walk back"), (324, "13.5s settle")]
        sheet = Image.new("RGB", (854, 268 * 5), (10, 10, 14))
        dr = ImageDraw.Draw(sheet)
        for n, (i, lab) in enumerate(labels):
            im = Image.fromarray(st[i]).resize((427, 240))
            x0, y0 = (n % 2) * 427, (n // 2) * 268
            sheet.paste(im, (x0, y0)); dr.text((x0 + 8, y0 + 246), lab, fill=(255, 255, 255))
        sheet.save(f"{D}/out/contact.jpg", quality=90)
        for i, lab in labels:
            Image.fromarray(st[i]).save(f"{D}/out/frame-{lab.split()[0]}.jpg", quality=92)
        print("WROTE raw + contact")
