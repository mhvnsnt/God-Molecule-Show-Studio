# Safeguard proof: NEW Kevin static_v4 talk/blink/lip-sync/dials all present.
import json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-trap-dec20")
from rig import Rig, Rz
from choreo import pose_at
from PIL import Image, ImageDraw
W = "/home/hatch/workspace/god-molecule-promo-redo/work"
D = "/home/hatch/workspace/god-molecule-kevin-trap-dec20"
CH = "/home/hatch/workspace/god-molecule-charfix-dec20"
mars = Rig(os.path.join(W, "mars_rig.npz")); kev = Rig(os.path.join(W, "kevin_rig.npz"))
kposes = json.loads(open(os.path.join(W, "kevin_poses.json")).read()[6:])
bgcache = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
FPS, DUR = 12, 6.0
NF = int(FPS * DUR)
# keyval indices (skin.json): 17 blink_R 18 blink_L 19 AA 20 OH 21 EE 22 MM 23 FV 24 smile
SEQ = [(0.3, "REST + smile", {24: 0.5}), (1.1, "AA + jaw (talk)", {19: 1.0}),
       (1.9, "OH + jaw", {20: 1.0}), (2.7, "EE", {21: 1.0}),
       (3.5, "MM (lips closed)", {22: 1.0}), (4.3, "FV", {23: 1.0}),
       (5.1, "BLINK + smile", {24: 0.6})]
def label(t):
    cur = SEQ[0]
    for s in SEQ:
        if t >= s[0]: cur = s
    return cur
raster = subprocess.Popen([f"{CH}/raster_omp", f"{D}/static_v4"],
    env={**os.environ, "OMP_NUM_THREADS": "2"}, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
out = f"{D}/kevin-v4-safeguard-proof-dec20.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", "854x480", "-r", str(FPS), "-i", "-", "-vf", "scale=640:360",
    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
    "-movflags", "+faststart", out], stdin=subprocess.PIPE)
gm, ga, sat, tint = (0.9, 1, 1.05), (0, 0.002, 0.004), 1.1, (0.95, 1.02, 1.05)
stills = {}
for i in range(NF):
    t = i / FPS
    azr = math.radians(10 * math.sin(t * 0.5))
    C = np.array([0., 0., 0.60]); d = 1.25
    cam = C + np.array([math.sin(azr) * d, -math.cos(azr) * d, 0.10])
    hdr = np.array([*cam, *C, 50, *tint, *gm, *ga, sat, 0.55, 0.92, 1.0], np.float32)
    bg = np.ascontiguousarray(bgcache[min(int(t * 4), len(bgcache) - 1)])
    rots = {"head": (0, 0, 0), "neck": (0, 0, 0), "jaw": (0, 0, 0),
            "eye.L": (0, 0.38, 0), "eye.R": (0, 0.38, 0)}
    pose = mars.pose_matrices(rots).copy(); pose[:, :3, 3] += np.array([0., 6., 6.])
    kp = pose_at(min(t, 5.9), kposes)
    # jaw talk bob during viseme segments
    jaw = 0.35 + 0.3 * math.sin(t * 9) if 1.1 <= t < 3.5 else 0.05
    if isinstance(kp, dict): kp = dict(kp); kp["jaw"] = (jaw * 0.26, 0, 0)
    kpose = kev.pose_matrices(kp)
    model = np.eye(4); model[:3, :3] = Rz(-math.pi / 2) * 0.85
    keyvals = np.zeros(25, np.float32)
    t0, lab, kv = label(t)
    env = min(1.0, (t - t0) / 0.18 + 0.2)
    for k, v in kv.items(): keyvals[k] = v * env
    if t >= 5.1:
        ph = (t - 5.1) % 0.9
        b = max(0.0, 1 - abs(ph - 0.15) / 0.12) if ph < 0.3 else 0.0
        keyvals[17] = keyvals[18] = b
    allpose = np.vstack([pose.reshape(-1, 16), kpose.reshape(-1, 16)]).astype(np.float32)
    raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
    raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
    raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
    frame = raster.stdout.read(854 * 480 * 3)
    if len(frame) < 854 * 480 * 3: raise RuntimeError(f"raster died {i}")
    img = Image.fromarray(np.frombuffer(frame, np.uint8).reshape(480, 854, 3).copy())
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 440, 854, 480], fill=(0, 0, 0))
    dr.text((16, 452), f"NEW KEVIN static_v4 safeguard: {lab}", fill=(255, 255, 120))
    if i in (18, 36, 55, 74, 93, 112, 130): stills[i] = img.resize((427, 240))
    ff.stdin.write(np.asarray(img, np.uint8).tobytes())
raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
sheet = Image.new("RGB", (427 * 4, 240 * 2), (0, 0, 0))
for j, (i, im) in enumerate(sorted(stills.items())):
    sheet.paste(im, ((j % 4) * 427, (j // 4) * 240))
sheet.save(f"{D}/kevin-v4-safeguard-sheet-dec20.jpg", quality=88)
print("WROTE", out)
