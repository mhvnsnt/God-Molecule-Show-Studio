"""God Molecule STATIC + HAIR small finished cuts, Dec 20.
Live 3D terrain environment (heightfield mesh rendered per frame by
terrain_live, CC0 Poly Haven textures/plants) replacing plate parallax.
Kevin static_v6_approved ONLY, locked Kokoro am_michael, Rhubarb lip-sync.
Mars floating head only, silent (owner voice only, never TTS).
Native 24fps, 854x480. Episode 1 posted unchanged.
"""
import json, math, os, subprocess, sys, time
import numpy as np
D = "/home/hatch/workspace/god-molecule-static-hair-dec20"
sys.path.insert(0, "/home/hatch/workspace/god-molecule-nextcut-native24-dec20")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/controllers")
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance
from rig import Rz
from leg_anatomy import gait_leg, autocorrect_pose
from PIL import Image, ImageDraw, ImageFilter, ImageFont

assert "static_v6_approved" in STATIC, STATIC
FPS, DUR, W, H = 24, 12.0, 854, 480
POSE = {"A": {"MM": .8, "jaw": .05}, "B": {"EE": .45, "jaw": .08}, "C": {"EE": .35, "AA": .3, "jaw": .25},
        "D": {"AA": .8, "jaw": .5}, "E": {"OH": .7, "jaw": .25}, "F": {"OH": 1., "jaw": .08},
        "G": {"MM": .35, "EE": .3, "jaw": .05}, "H": {"EE": .3, "AA": .25, "jaw": .2}, "X": {"jaw": 0}}
SOLE_Z, ANKLE_TO_SOLE = 0.766, 0.102
X0, X1 = 0.10, 1.30
CUTS = {
    "static": dict(talk0=2.6, talk_dur=5.01, dread=1.0, tilt=0.08, grain=True,
                   line="Do you hear that? That is not silence. That is the universe clearing its throat."),
    "hair": dict(talk0=2.2, talk_dur=3.84, dread=2.6, tilt=0.05, grain=False,
                 line="Your hair is thinking again. I can hear it deciding things."),
}
for c in CUTS.values():
    c["cues"] = json.load(open(f"{D}/out/{'static' if c['grain'] else 'hair'}_rhubarb.json"))["mouthCues"]

def sm(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def blink(t, off=0.4, period=3.1):
    ph = (t + off) % period
    return max(0, 1 - abs(ph - .12) / .09) if ph < .25 else 0

# Timeline 12s: 0-1 title over live terrain, 1-2.2 breathe/listen,
# talk window, turn+walk, turn back, settle.
def state(t, cut):
    face, x, walk, dist = -math.pi / 2, X0, 0., 0.
    w0 = cut["talk0"] + cut["talk_dur"] + 0.35
    if w0 <= t < w0 + 2.9:
        face = -math.pi / 2 + sm((t - w0) / .5) * math.pi / 2
        x = X0 + (X1 - X0) * sm((t - w0 - .5) / 2.0)
        walk = sm((t - w0 - .5) / .4) * (1 - sm((t - w0 - 2.1) / .4))
        dist = x - X0
    elif t >= w0 + 2.9:
        face = 0 + sm((t - w0 - 2.9) / .7) * math.pi * 0.75
        x = X1; dist = X1 - X0
    return x, face, walk, dist

def vis(t, cut):
    lt = t - cut["talk0"]
    for q in cut["cues"]:
        if q["start"] <= lt < q["end"]:
            return POSE.get(q["value"], POSE["X"])
    return {"jaw": .02}

def pose_at(t, cut):
    x, face, walk, dist = state(t, cut)
    breathe = math.sin(t * 2 * math.pi / 3.6)
    p = dict(clean_pose(0, .30, .30))
    def add(b, i, v):
        e = list(p.get(b, (0, 0, 0))); e[i] += v; p[b] = tuple(e)
    add("Spine1", 0, .018 * breathe); add("Spine2", 0, .022 * breathe)
    add("LeftShoulder", 0, -.02 * breathe); add("RightShoulder", 0, -.02 * breathe)
    # Kevin looks up toward Mars while listening / talking
    look_up = sm((t - 1.2) / .6) * (1 - sm((t - cut["talk0"] - cut["talk_dur"]) / .6))
    add("Head", 0, .012 * breathe - .14 * look_up)
    add("Head", 1, .05 * math.sin(t * .7) - .18 * look_up)
    g = sm((t - cut["talk0"]) / .5) * (1 - sm((t - cut["talk0"] - cut["talk_dur"] + .4) / .5))
    if g > 0:
        # gesture up toward Mars (HAIR: point at dreads; STATIC: open hand listen)
        add("RightForeArm", 1, -.22 * g * (0.6 + 0.4 * math.sin(t * 5)))
        add("RightForeArm", 2, -.25 * g); add("RightHand", 2, -.3 * g * math.sin(t * 5 + 1))
        add("LeftForeArm", 1, .12 * g * math.sin(t * 3))
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for j in (1, 2, 3):
                add(f"RightHand{f}{j}", 2, -.12 * g)
    knee_deg = []
    if walk > 0:
        ph = dist / 0.90
        for side, off in (("Left", 0.0), ("Right", 0.5)):
            lp, fx = gait_leg(side, ph + off)
            assert not fx, fx
            knee_deg.append(math.degrees(lp[side + "Leg"][2]))
            for b, e in lp.items():
                neutral = p.get(b, (0, 0, 0))
                p[b] = tuple(neutral[i] * (1 - walk) + e[i] * walk for i in range(3))
        s = math.sin(2 * math.pi * ph)
        add("LeftArm", 2, .16 * s * walk); add("RightArm", 2, .16 * s * walk)
        add("Hips", 1, math.radians(4.0) * s * walk)
        add("Hips", 2, .04 * s * walk); add("Spine2", 1, .07 * s * walk)
    p, fixes = autocorrect_pose(p)
    assert not fixes, fixes
    return p, x, face, walk, dist, knee_deg

def mars_pose(t, kev_x, cut):
    breathe = math.sin(t * 2 * math.pi / 4.4)
    mars_x = -1.02 + 0.55 * (kev_x - X0)
    look = max(0.0, min(0.38, (kev_x - mars_x) * 0.14))
    tilt = cut["tilt"] * sm((t - 1.2) / .8) * (1 - sm((t - 10.2) / .8))
    head = (0.045 * math.sin(t * 1.3) + 0.02 * breathe,
            0.02 + look + 0.05 * math.sin(t * .45), tilt + 0.04 * math.sin(t * 1.1 + 2))
    rots = {"head": head, "neck": tuple(h * 0.35 for h in head),
            "jaw": (0.01 + 0.008 * breathe, 0, 0),
            "eye.L": (0, 0.18 + look * 0.5, 0), "eye.R": (0, 0.18 + look * 0.5, 0)}
    amp = cut["dread"] * (0.55 + 0.45 * sm((t - 1.0) / 1.2))
    for dd, nm in enumerate(["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]):
        rots[nm] = (0.07 * amp * math.sin(t * 1.15 + dd) + 0.02 * breathe,
                    0.05 * amp * math.sin(t * 0.95 + dd * 1.7), 0.03 * amp * math.sin(t * 0.8 + dd))
    locs = {"root": (mars_x + 0.05 * math.sin(t * .5), 0.75, 0.34 + 0.045 * breathe),
            "jaw": (0, 0, -0.004)}
    return mars.pose_matrices(rots, locs)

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

def bob_at(t, walk, cut):
    if walk > 0:
        _, _, _, dist = state(t, cut)
        return 0.012 * abs(math.sin(dist / 0.90 * 2 * math.pi)) * walk
    return 0.006 * math.sin(t * 2 * math.pi / 3.6)

def add_contact_shadow(frame, t, x, face, walk, kp, cam, C, cut):
    model = np.eye(4); model[:3, :3] = Rz(face) * .85
    model[:3, 3] = [x, 0., SOLE_Z + bob_at(t, walk, cut)]
    pm = kev.pose_matrices(kp)
    sh = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(sh)
    for side in ("Left", "Right"):
        fj = pm[kev.bidx[side + "Foot"]][:3, 3]
        fw_ = model[:3, :3] @ fj + model[:3, 3]
        sole = fw_[2] - ANKLE_TO_SOLE
        gx, gy = project([fw_[0], fw_[1], 0.0], cam, C)
        hgt = max(0.0, sole)
        alpha = int(205 * max(0.25, 1.0 - hgt * 4.5))
        rx = 42 + hgt * 90; ry = 11 + hgt * 22
        dr.ellipse([gx - rx, gy - ry, gx + rx, gy + ry], fill=alpha)
    gx, gy = project([x, 0, 0.0], cam, C)
    dr.ellipse([gx - 70, gy - 15, gx + 70, gy + 15], fill=92)
    mx, my = project([-1.02 + 0.55 * (x - X0) + 0.05 * math.sin(t * .5), 0.75, 0.0], cam, C)
    dr.ellipse([mx - 78, my - 15, mx + 78, my + 15], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    a = np.asarray(sh, np.float32) / 255.0
    return np.clip(frame.astype(np.float32) * (1.0 - 0.60 * a[:, :, None]), 0, 255).astype(np.uint8)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def title_overlay(frame, t):
    if t >= 1.6:
        return frame
    a = sm(t / .35) * (1 - sm((t - 1.05) / .5))
    im = Image.fromarray(frame); dr = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, 54)
    txt = "God Molecule"
    bb = dr.textbbox((0, 0), txt, font=f)
    dr.text(((W - (bb[2] - bb[0])) / 2, 386), txt, font=f,
            fill=(255, 255, 255, int(255 * a)), stroke_width=2, stroke_fill=(0, 0, 0, int(200 * a)))
    return np.asarray(im)

def grain_overlay(frame, t, rng):
    # STATIC only: brief static bursts (universe clearing its throat)
    burst = max(sm((t - .9) / .15) * (1 - sm((t - 2.4) / .3)),
                sm((t - 7.9) / .15) * (1 - sm((t - 8.6) / .3))) * 0.16
    if burst <= 0.01:
        return frame
    noise = rng.integers(0, 255, (H // 2, W // 2, 1)).astype(np.float32)
    noise = np.repeat(np.repeat(noise, 2, 0), 2, 1)
    return np.clip(frame.astype(np.float32) * (1 - burst) + noise * burst, 0, 255).astype(np.uint8)

class Terrain:
    """Live 3D terrain: heightfield mesh rasterized per frame, camera-driven."""
    def __init__(self):
        self.p = subprocess.Popen([f"{D}/terrain_live",
                                   "/home/hatch/workspace/god-molecule-mountain-depth-dec20/scene.bin"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL)
    def frame(self, t, track, x):
        camx = -6.0 + track * 26.0 + 1.6 * math.sin(t * .22)
        camy = 8.0 + 0.7 * math.sin(t * .3)
        camz = -38.0 + 5.0 * sm(t / DUR) + 2.0 * (x - X0)
        yaw = 0.015 * math.sin(t * .25) - track * 0.05
        pitch = 0.02 + 0.008 * math.sin(t * .4)
        self.p.stdin.write(f"{t:.4f} {camx:.3f} {camy:.3f} {camz:.3f} {yaw:.4f} {pitch:.4f}\n".encode())
        self.p.stdin.flush()
        raw = self.p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            raise RuntimeError("terrain_live died")
        return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    def close(self):
        self.p.stdin.close(); self.p.wait()

def render_cut(name, stills_only=False, seg=None):
    cut = CUTS[name]
    terrain = Terrain()
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
                              env={**os.environ, "OMP_NUM_THREADS": "3"},
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = None
    if not stills_only:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                               "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                               f"{D}/out/{name}-seg{seg[0]}.mp4" if seg else f"{D}/out/{name}-raw.mp4"], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    ts = [0.7, 1.8, 3.4, 5.2, 8.8, 10.6, 11.6] if stills_only else [i / FPS for i in range(seg[0], seg[1])] if seg else [i / FPS for i in range(int(DUR * FPS))]
    want = {17: "title", 43: "listen", 82: "talk", 125: "talk2", 211: "walk", 254: "turn", 278: "settle"}
    stills, knees, clears, bg_diffs, prev_bg = {}, [], [], [], None
    t0 = time.time()
    for ii, t in enumerate(ts):
        i = int(round(t * FPS)) if seg else ii
        kp, x, face, walk, dist, kd = pose_at(t, cut)
        knees += kd
        if i % 12 == 0:
            clears.append(float(min(clearance(kp, "Left").min(), clearance(kp, "Right").min())) * 1000)
        v = vis(t, cut)
        kp["Jaw"] = (v.get("jaw", .02) * .20, 0, 0)
        kpose = kev.pose_matrices(kp)
        cam, C, track = camera(t, x)
        bgf = terrain.frame(t, track, x)
        if prev_bg is not None and not stills_only:
            bg_diffs.append(float(np.abs(bgf.astype(np.int16) - prev_bg).mean()))
        prev_bg = bgf.astype(np.int16)
        model = np.eye(4); model[:3, :3] = Rz(face) * .85
        model[:3, 3] = np.array([x, 0., SOLE_Z + bob_at(t, walk, cut)])
        kv = np.zeros(25, np.float32)
        kv[0] = kv[1] = blink(t, off=1.3, period=3.4); kv[6] = 0.15; kv[24] = .3
        for j, kk in enumerate(["blink_R", "blink_L", "AA", "OH", "EE", "MM", "FV", "smile"]):
            kv[17 + j] = blink(t) if "blink" in kk else (.3 if kk == "smile" else v.get(kk, 0))
        hdr = np.array([*cam, *C, 50, .95, 1.02, 1.05, .9, 1, 1.05, 0, .002, .004, 1.1, .55, .92, 2.], np.float32)
        allpose = np.vstack([mars_pose(t, x, cut).reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bgf.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(kv.tobytes())
        raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
        raw = raster.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            raise RuntimeError("raster died")
        frame = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        frame = add_contact_shadow(frame, t, x, face, walk, kp, cam, C, cut)
        if cut["grain"]:
            frame = grain_overlay(frame, t, np.random.default_rng(7 + i))
        frame = title_overlay(frame, t)
        if stills_only:
            stills[i] = frame
        else:
            if i in want:
                stills[i] = frame.copy()
            ff.stdin.write(frame.tobytes())
            if i % 48 == 0:
                print(name, i, "/", len(ts), round(time.time() - t0, 1), "s", flush=True)
    raster.stdin.close(); raster.wait(); terrain.close()
    if ff:
        ff.stdin.close(); ff.wait()
    gate = {"cut": name, "rig": "static_v6_approved", "fps": FPS, "frames": int(DUR * FPS),
            "environment": "live 3D heightfield terrain rendered per frame (terrain_live), no plate/parallax",
            "clearance_min_mm": round(min(clears), 1) if clears else None,
            "knee_deg": {"min": round(min(knees), 1), "max": round(max(knees), 1),
                         "hyperextension_frames": int(sum(1 for k in knees if k < 0))} if knees else None,
            "bg_consecutive_diff": {"min_mean_abs": round(min(bg_diffs), 3),
                                    "held_frames": int(sum(1 for d in bg_diffs if d == 0))} if bg_diffs else None,
            "line": cut["line"], "voice": "Kokoro am_michael 0.95 locked", "mars": "floating head, silent"}
    json.dump(gate, open(f"{D}/out/{name}-gate.json", "w"), indent=1)
    print("GATE", name, json.dumps(gate), flush=True)
    # contact sheet
    labels = [(i, want.get(i, f"{i/FPS:.1f}s")) for i in sorted(stills)]
    sheet = Image.new("RGB", (854, 268 * math.ceil(len(labels) / 2)), (10, 10, 14))
    dr = ImageDraw.Draw(sheet)
    for n, (i, lab) in enumerate(labels):
        im = Image.fromarray(stills[i]).resize((427, 240))
        x0, y0 = (n % 2) * 427, (n // 2) * 268
        sheet.paste(im, (x0, y0)); dr.text((x0 + 8, y0 + 246), f"{name.upper()} {lab}", fill=(255, 255, 255))
    sheet.save(f"{D}/out/{name}-contact.jpg", quality=90)
    print("WROTE", name, "secs", round(time.time() - t0, 1), flush=True)
    return gate

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    names = [sys.argv[2]] if len(sys.argv) > 2 else ["static", "hair"]
    for name in names:
        if mode == "segment":
            render_cut(name, seg=(int(sys.argv[3]), int(sys.argv[4])))
        else:
            render_cut(name, stills_only=(mode == "stills"))
