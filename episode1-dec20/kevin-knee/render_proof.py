"""Kevin knee anatomical proof: BEFORE v5 + old walk code (knee z negative =
hyperextension, goat leg) vs AFTER v6 + leg_anatomy gait (knee flexion
only, ROM clamped, ankle sagittal local X). Side leg closeup 0-4s, side
full body 4-8s, native 24fps. Talk/blink safeguard exercised.
Not an Episode 1 fix: rig upgrade for next cuts/episode."""
import json, math, os, subprocess
import numpy as np
from rig import Rig, Rz
from leg_anatomy import walk_pose, autocorrect_pose
from PIL import Image, ImageDraw

D = "/home/hatch/workspace/god-molecule-kevin-knee-dec20"
CH = "/home/hatch/workspace/god-molecule-charfix-dec20"
W = "/home/hatch/workspace/god-molecule-promo-redo/work"
kev = Rig(f"{W}/kevin_rig.npz"); mars = Rig(f"{W}/mars_rig.npz")
poses = json.loads(open(f"{W}/kevin_poses.json").read()[6:])
bg = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
FPS, DUR = 24, 8.0

def base_pose(t):
    p = {k: list(v) for k, v in poses["relaxed"].items()}
    def add(b, i, v):
        e = list(p.get(b, [0, 0, 0])); e[i] += v; p[b] = e
    for side, sgn in (("Left", 1), ("Right", -1)):  # approved arm clearance
        add(side+"Arm", 0, 0.20); add(side+"Arm", 2, sgn*0.07)
        add(side+"ForeArm", 0, 0.11); add(side+"ForeArm", 2, sgn*0.05)
        add(side+"Shoulder", 0, -0.04)
        add(side+"Arm", 2, 0.18*math.sin(t*2*math.pi*1.55))
    breathe = math.sin(t*2*math.pi/3.6)
    add("Spine1", 0, .018*breathe); add("Spine2", 0, .022*breathe)
    p["Jaw"] = [0.06+0.05*math.sin(t*7), 0, 0]
    return p, add

def pose_old(t):
    p, add = base_pose(t)
    ph = t*2*math.pi*1.55; s, c = math.sin(ph), math.cos(ph)
    add("LeftUpLeg", 2, .55*s); add("RightUpLeg", 2, -.55*s)
    add("LeftLeg", 2, -.7*max(0, -c)); add("RightLeg", 2, -.7*max(0, c))  # goat
    add("LeftFoot", 2, .25*c); add("RightFoot", 2, -.25*c)
    add("Hips", 2, .05*s); add("Spine2", 1, .08*s)
    return {k: tuple(v) for k, v in p.items()}

def pose_new(t):
    p, add = base_pose(t)
    legs, fixes = walk_pose(t)
    assert not fixes, fixes
    for b, e in legs.items():
        if b == "Hips":
            add("Hips", 1, e[1])
        else:
            p[b] = list(e)
    add("Spine2", 1, .08*math.sin(t*2*math.pi*1.55))
    pose = {k: tuple(v) for k, v in p.items()}
    pose, fixes = autocorrect_pose(pose)
    assert not fixes, fixes
    return pose

def frame(t, pose, view):
    kpose = kev.pose_matrices(pose)
    mpose = mars.pose_matrices({"head": (0,0,0), "neck": (0,0,0), "jaw": (0,0,0),
                                "eye.L": (0,.38,0), "eye.R": (0,.38,0)}).copy()
    mpose[:, :3, 3] += np.array([0., 6., 6.])
    bob = .02*abs(math.sin(t*2*math.pi*1.55*2))
    model = np.eye(4); model[:3, :3] = Rz(0)*.85; model[:3, 3] = [0, 0, .78+bob]
    kv = np.zeros(25, np.float32); kv[24] = .3
    bl = max(0, 1-abs((t+.4) % 3.1-.12)/.09) if (t+.4) % 3.1 < .25 else 0
    kv[17] = kv[18] = bl; kv[19] = .3+.3*math.sin(t*7)
    if view == "legs":
        C = np.array([0.0, 0., 0.34]); cam = C + np.array([0., -2.15, .04])
    else:
        C = np.array([0.0, 0., 0.68]); cam = C + np.array([0., -3.4, .06])
    hdr = np.array([*cam, *C, 50, .95, 1.02, 1.05, .9, 1, 1.05, 0, .002, .004, 1.1, .55, .92, 2.], np.float32)
    bgf = np.ascontiguousarray(bg[min(int(t*4), len(bg)-1)])
    allpose = np.vstack([mpose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
    return hdr, bgf, allpose, kv, model.astype(np.float32)

def render(static, pose_fn, ts):
    r = subprocess.Popen([f"{CH}/raster_omp", static], env={**os.environ, "OMP_NUM_THREADS": "3"},
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    frames = []
    for i, t in enumerate(ts):
        view = "legs" if i < 96 else "full"
        hdr, bgf, allpose, kv, model = frame(t, pose_fn(t), view)
        r.stdin.write(hdr.tobytes()); r.stdin.write(bgf.tobytes())
        r.stdin.write(allpose.tobytes()); r.stdin.write(kv.tobytes())
        r.stdin.write(model.tobytes()); r.stdin.flush()
        buf = r.stdout.read(854*480*3)
        if len(buf) < 854*480*3:
            raise RuntimeError("raster died")
        frames.append(np.frombuffer(buf, np.uint8).reshape(480, 854, 3).copy())
    r.stdin.close(); r.wait()
    return frames

if __name__ == "__main__":
    ts = [i/FPS for i in range(int(DUR*FPS))]
    before = render("/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20/static_v5", pose_old, ts)
    print("before done", flush=True)
    after = render(f"{D}/static_v6", pose_new, ts)
    print("after done", flush=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", "854x480", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", f"{D}/knee-proof-raw.mp4"], stdin=subprocess.PIPE)
    sheet = {}
    for i in range(len(ts)):
        a = Image.fromarray(before[i]).crop((227, 0, 627, 480)).resize((427, 480))
        b = Image.fromarray(after[i]).crop((227, 0, 627, 480)).resize((427, 480))
        comp = Image.new("RGB", (854, 480)); comp.paste(a, (0, 0)); comp.paste(b, (427, 0))
        dr = ImageDraw.Draw(comp)
        view = "SIDE legs" if i < 96 else "SIDE full"
        dr.rectangle([0, 0, 300, 26], fill=(0, 0, 0)); dr.rectangle([427, 0, 727, 26], fill=(0, 0, 0))
        dr.text((8, 6), f"BEFORE goat knee {view}", fill=(255, 255, 255))
        dr.text((435, 6), f"AFTER anatomical {view}", fill=(255, 255, 255))
        if i in (6, 18, 30, 42, 54, 66, 78, 90, 110, 140, 165, 185):
            sheet[i] = comp.copy()
        ff.stdin.write(np.asarray(comp).tobytes())
    ff.stdin.close(); ff.wait()
    sh = Image.new("RGB", (854, 480*3), (0, 0, 0))
    for n, (i, im) in enumerate(sorted(sheet.items())):
        sh.paste(im.resize((427, 240)), ((n % 2)*427, (n//2)*240))
    sh.save(f"{D}/knee-contact.jpg", quality=90)
    print("WROTE raw + contact")
