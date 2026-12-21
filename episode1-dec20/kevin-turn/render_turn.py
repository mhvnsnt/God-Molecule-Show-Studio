import json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-turn-dec20")
from rig import Rig, Rz
from turn_chain import apply_turn, apply_turn_before
W = "/home/hatch/workspace/god-molecule-promo-redo/work"
D = "/home/hatch/workspace/god-molecule-kevin-turn-dec20"
CH = "/home/hatch/workspace/god-molecule-charfix-dec20"
STATIC = "/home/hatch/workspace/god-molecule-kevin-trap-dec20/static_v4"
mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
kposes = json.loads(open(os.path.join(W, "kevin_poses.json")).read()[6:])
bgcache = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
FPS = 24; DUR = 8.0
def smooth(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def yaw_at(t):
    # turn right, back, left, back
    return 0.9 * (smooth((t - 0.8) / 1.2) - smooth((t - 2.8) / 1.2)
                  - smooth((t - 4.8) / 1.2) + smooth((t - 6.8) / 1.0))
def render(name, fn):
    NF = int(DUR * FPS); raw = f"{D}/{name}.mp4"
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC],
        env={**os.environ, "OMP_NUM_THREADS": "2"},
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "854x480", "-r", str(FPS), "-i", "-",
        "-vf", "scale=640:360", "-c:v", "libx264", "-crf", "18",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    gm, ga, sat, tint = (0.9, 1, 1.05), (0, 0.002, 0.004), 1.1, (0.95, 1.02, 1.05)
    down = {kk: tuple(v) for kk, v in kposes["down"].items()}
    for i in range(NF):
        t = i / FPS
        C = np.array([0., 0., 0.18]); d = 2.6
        cam = C + np.array([0., -d, 0.35])
        hdr = np.array([*cam, *C, 50, *tint, *gm, *ga, sat, 0.55, 0.92, 1.0], np.float32)
        bg = np.ascontiguousarray(bgcache[min(int(t * 4), len(bgcache) - 1)])
        rots = {"head": (0, 0, 0), "neck": (0, 0, 0), "jaw": (0, 0, 0),
                "eye.L": (0, 0.38, 0), "eye.R": (0, 0.38, 0)}
        pose = mars.pose_matrices(rots).copy(); pose[:, :3, 3] += np.array([0., 6., 6.])
        kp = fn(down, yaw_at(t)); kp["Jaw"] = (0.02, 0, 0)
        kpose = kev.pose_matrices(kp)
        model = np.eye(4); model[:3, :3] = Rz(-math.pi / 2) * 0.85
        keyvals = np.zeros(25, np.float32); keyvals[24] = 0.3
        allpose = np.vstack([pose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(854 * 480 * 3)
        if len(frame) < 854 * 480 * 3: raise RuntimeError(f"raster died {name} {i}")
        ff.stdin.write(frame)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print("WROTE", raw, flush=True)
if __name__ == "__main__":
    render("turn-before", apply_turn_before)
    render("turn-after", apply_turn)
