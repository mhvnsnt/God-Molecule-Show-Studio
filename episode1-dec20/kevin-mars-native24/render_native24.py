"""God Molecule native-24 Kevin full animation + Mars matching performance.
Dec20 owner-authorized wave. Kevin static_v4 approved only, clean-turn pose,
breathing/blink/talk (locked Kokoro am_michael line, first sentence),
walk facing==velocity, turn and walk back. Mars floating head canon (no body),
silent blink/look/breathing float/dread sway, no TTS. Same lush surface
environment and grade family as the 12fps Kevin proof (no flattening).
Native 24 = 288 individually posed/rendered frames, no duplication.
"""
import json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-clean-turn-dec20")
from clean_turn import clean_pose, kev, mars, CH, STATIC, clearance
from rig import Rz
from PIL import Image, ImageDraw

FPS, DUR = 24, 12.0
D = "/home/hatch/workspace/god-molecule-native24-kevin-mars-dec20"
bg = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
cues = json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))["mouthCues"]
POSE = {"A": {"MM": .8, "jaw": .05}, "B": {"EE": .45, "jaw": .08}, "C": {"EE": .35, "AA": .3, "jaw": .25},
        "D": {"AA": .8, "jaw": .5}, "E": {"OH": .7, "jaw": .25}, "F": {"OH": 1., "jaw": .08},
        "G": {"MM": .35, "EE": .3, "jaw": .05}, "H": {"EE": .3, "AA": .25, "jaw": .2}, "X": {"jaw": 0}}
TALK0 = 1.2  # Kevin line first sentence (0-4.63s in wav, silence-checked) starts here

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

# Timeline 12s: 0-1.2 breathe idle, 1.2-5.85 talk+gesture, 5.85-6.35 turn to +x,
# 6.2-8.6 walk +x facing +x, 8.6-9.3 turn to -x, 9.15-11.35 walk back facing -x,
# 11.35-12 turn to front, settle breathing.
def state(t):
    face, x, walk = -math.pi / 2, 0.15, 0.
    if 5.85 <= t < 8.6:
        face = -math.pi / 2 + sm((t - 5.85) / .5) * math.pi / 2
        x = 0.15 + 1.5 * sm((t - 6.2) / 2.4)
        walk = sm((t - 6.2) / .45) * (1 - sm((t - 8.25) / .45))
    elif 8.6 <= t < 11.35:
        face = 0 + sm((t - 8.6) / .7) * math.pi
        x = 1.65 - 1.5 * sm((t - 9.15) / 2.2)
        walk = sm((t - 9.15) / .45) * (1 - sm((t - 11.0) / .45))
    elif t >= 11.35:
        face = math.pi + sm((t - 11.35) / .65) * math.pi / 2  # pi -> 3pi/2 == front
        x = 0.15
    return x, face, walk

def pose_at(t):
    x, face, walk = state(t)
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
    if walk > 0:
        # stride phase tied to distance travelled (foot-plant cadence)
        dist = abs(x - 0.15) if t < 8.6 else 1.5 + abs(1.65 - x)
        ph = dist * 2 * math.pi / 0.62
        s, c = math.sin(ph), math.cos(ph)
        add("LeftUpLeg", 2, .55 * s * walk); add("RightUpLeg", 2, -.55 * s * walk)
        add("LeftLeg", 2, -.7 * max(0, -c) * walk); add("RightLeg", 2, -.7 * max(0, c) * walk)
        add("LeftFoot", 2, .25 * c * walk); add("RightFoot", 2, -.25 * c * walk)
        add("LeftArm", 2, .18 * s * walk); add("RightArm", 2, .18 * s * walk)
        add("Hips", 2, .05 * s * walk); add("Spine2", 1, .08 * s * walk)
    return p, x, face, walk

def mars_pose(t, kev_x):
    """Floating head only: breathing float, look tracks Kevin, blink, dread sway."""
    breathe = math.sin(t * 2 * math.pi / 4.4)
    look = max(0.0, min(0.38, (kev_x - (-1.02)) * 0.14))  # yaw toward Kevin
    head = (0.045 * math.sin(t * 1.3) + 0.02 * breathe,
            0.02 + look + 0.05 * math.sin(t * .45),
            0.04 * math.sin(t * 1.1 + 2))
    rots = {"head": head, "neck": tuple(h * 0.35 for h in head),
            "jaw": (0.01 + 0.008 * breathe, 0, 0),
            "eye.L": (0, 0.18 + look * 0.5, 0), "eye.R": (0, 0.18 + look * 0.5, 0)}
    for dd, nm in enumerate(["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]):
        rots[nm] = (0.07 * math.sin(t * 1.15 + dd) + 0.02 * breathe,
                    0.05 * math.sin(t * 0.95 + dd * 1.7), 0.03 * math.sin(t * 0.8 + dd))
    locs = {"root": (-1.02 + 0.05 * math.sin(t * .5), 0.75, 0.34 + 0.045 * breathe),
            "jaw": (0, 0, -0.004)}
    return mars.pose_matrices(rots, locs)

def frame_inputs(t):
    kp, x, face, walk = pose_at(t)
    v = vis(t)
    kp["Jaw"] = (v.get("jaw", .02) * .20, 0, 0)
    kpose = kev.pose_matrices(kp)
    mpose = mars_pose(t, x)
    bob = .035 * abs(math.sin(abs(x - 0.15) * 2 * math.pi / 0.62)) * walk if walk > 0 else .008 * math.sin(t * 2 * math.pi / 3.6)
    model = np.eye(4); model[:3, :3] = Rz(face) * .85
    model[:3, 3] = np.array([x, 0., .78 + bob])
    kv = np.zeros(25, np.float32)
    mb = blink(t, off=1.3, period=3.4)
    kv[0] = kv[1] = mb          # Mars blink_L/R
    kv[6] = 0.15                # Mars slight smile
    kv[24] = .3                 # Kevin smile
    for j, kk in enumerate(["blink_R", "blink_L", "AA", "OH", "EE", "MM", "FV", "smile"]):
        kv[17 + j] = blink(t) if "blink" in kk else (.3 if kk == "smile" else v.get(kk, 0))
    # slow gentle camera drift, same grade as 12fps proof (no flattening)
    C = np.array([0.05 * math.sin(t * .35), 0., .74 + .02 * math.sin(t * .5)])
    cam = C + np.array([0.18 * math.sin(t * .3), -6.0, .16])
    hdr = np.array([*cam, *C, 50, .95, 1.02, 1.05, .9, 1, 1.05, 0, .002, .004, 1.1, .55, .92, 2.], np.float32)
    bgf = np.ascontiguousarray(bg[min(int(t * 4), len(bg) - 1)])
    allpose = np.vstack([mpose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
    return hdr, bgf, allpose, kv, model.astype(np.float32)

def gate():
    g = {"clearance_mm": {}, "facing_dot_velocity": [], "fps": FPS, "frames": int(DUR * FPS)}
    for t in np.arange(0, DUR, .5):
        p, _, _, _ = pose_at(float(t))
        g["clearance_mm"][str(round(float(t), 1))] = round(
            float(min(clearance(p, "Left").min(), clearance(p, "Right").min())) * 1000, 1)
    for t in (6.8, 7.4, 8.0, 9.7, 10.3, 10.9):
        x1, f1, _ = state(t); x2, _, _ = state(t + .1)
        vel = np.array([x2 - x1, 0.]); vel /= (np.linalg.norm(vel) + 1e-9)
        a = f1 + math.pi / 2; fv = np.array([math.sin(a), -math.cos(a)])
        g["facing_dot_velocity"].append(round(float(fv @ vel), 3))
    json.dump(g, open(f"{D}/gate.json", "w"), indent=1)
    print("GATE", g, flush=True)
    return g

def render(times=None, out_mp4=None):
    """times: list of t for stills mode; else full 288-frame native render."""
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
                              env={**os.environ, "OMP_NUM_THREADS": "3"},
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = None
    if out_mp4:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", "854x480", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                               "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out_mp4],
                              stdin=subprocess.PIPE)
    ts = times if times is not None else [i / FPS for i in range(int(DUR * FPS))]
    stills = {}
    want = {12: "start", 60: "talk", 96: "talk2", 144: "walk", 180: "walk2",
            216: "turnback", 252: "walkback", 282: "end"}
    t0 = time.time()
    for i, t in enumerate(ts):
        hdr, bgf, allpose, kv, model = frame_inputs(t)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bgf.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(kv.tobytes())
        raster.stdin.write(model.tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(854 * 480 * 3)
        if len(frame) < 854 * 480 * 3:
            raise RuntimeError(f"raster died frame {i}")
        if times is not None:
            stills[i] = np.frombuffer(frame, np.uint8).reshape(480, 854, 3).copy()
        else:
            if i in want:
                stills[i] = np.frombuffer(frame, np.uint8).reshape(480, 854, 3).copy()
            ff.stdin.write(frame)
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
        ts = [0.5, 3.0, 4.0, 7.2, 8.0, 9.0, 10.2, 11.8]
        st = render(times=ts)
        sheet = Image.new("RGB", (854, 240 * 4), (0, 0, 0))
        for n, (i, im) in enumerate(sorted(st.items())):
            sheet.paste(Image.fromarray(im).resize((427, 240)), ((n % 2) * 427, (n // 2) * 240))
        sheet.save(f"{D}/out/test-stills.jpg", quality=88)
        print("WROTE test-stills")
    else:
        st = render(out_mp4=f"{D}/out/native24-raw.mp4")
        labels = [(12, "0.5s breathe"), (60, "2.5s talk"), (96, "4.0s talk"),
                  (144, "6.0s turn"), (180, "7.5s walk"), (216, "9.0s turn back"),
                  (252, "10.5s walk back"), (282, "11.75s settle")]
        sheet = Image.new("RGB", (854, 268 * 4), (10, 10, 14))
        dr = ImageDraw.Draw(sheet)
        for n, (i, lab) in enumerate(labels):
            im = Image.fromarray(st[i]).resize((427, 240))
            x0, y0 = (n % 2) * 427, (n // 2) * 268
            sheet.paste(im, (x0, y0)); dr.text((x0 + 8, y0 + 246), lab, fill=(255, 255, 255))
        sheet.save(f"{D}/out/contact.jpg", quality=90)
        print("WROTE raw + contact")
