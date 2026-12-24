import sys, subprocess, os, shutil
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23")
import render_v7 as R
W = "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23/proof"
CAM = [0.55, -0.004, 0.785]; CTR = [0.05, -0.004, 0.77]
def ease(t): return t * t * t * (t * (t * 6 - 15) + 10)
seq = [0]*6 + [ease(i/7) for i in range(1, 8)] + [1]*5 + [1-ease(i/9) for i in range(1, 10)] + [0]*8
os.makedirs(f"{W}/frames", exist_ok=True)
cache = {}
for i, t in enumerate(seq):
    key = round(float(t), 4)
    dst = f"{W}/frames/f{i:03d}.png"
    if key in cache:
        shutil.copy(cache[key], dst); print("frame", i, key, "cached", flush=True); continue
    img, _ = R.render_z(R.face_objects(R.head_pose(blink=float(t), seal=0.4), blink=float(t)),
                        CAM, CTR, (384, 264), 26)
    img.save(dst); cache[key] = dst; print("frame", i, key, flush=True)
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", f"{W}/frames/f%03d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23.mp4"],
               check=True, capture_output=True)
shutil.copy("/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23.mp4",
            f"{W}/kevin_blink_v7_proof.mp4")
print("video done", len(seq), "frames unique", len(cache))
