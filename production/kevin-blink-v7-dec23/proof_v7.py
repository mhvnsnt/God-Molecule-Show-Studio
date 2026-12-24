import sys, numpy as np, subprocess, os
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23")
import render_v7 as R
import render_v6 as R6
from PIL import Image, ImageDraw
W = "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23/proof"
CAM = [0.55, -0.004, 0.785]; CTR = [0.05, -0.004, 0.77]
def shot(name, objs, cam=CAM, ctr=CTR, size=(480, 330), fov=26):
    img, _ = R.render_z(objs, cam, ctr, size, fov); img.save(f"{W}/{name}")
    print(name, flush=True); return img
panels = []
# before: v6 blink flat cap
img6, _ = R6.render_z(R6.face_objects(R6.head_pose(blink=1, seal=0.4), blink=1), CAM, CTR, (480, 330), 26)
img6.save(f"{W}/v7_00_before_v6_blink.png")
panels.append(("0 BEFORE v6 blink glitchy cap pop flat", img6))
for t in [0, 0.35, 0.7, 1.0]:
    panels.append((f"V7 blink {t} smooth lid sheet",
                   shot(f"v7_blink_{int(t*100):03d}.png",
                        R.face_objects(R.head_pose(blink=t, seal=0.4), blink=t))))
panels.append(("V7 face blink closed smooth skin",
               shot("v7_face_blink.png", R.face_objects(R.head_pose(blink=1, seal=0.4), blink=1),
                    [0.62, -0.004, 0.78], [0.02, -0.004, 0.75], (440, 330), 36)))
panels.append(("V7 side blink lid on globe no clip",
               shot("v7_side_blink.png", R.face_objects(R.head_pose(blink=1, seal=0.4), blink=1),
                    [0.30, 0.52, 0.81], [0.03, -0.01, 0.76], (440, 330), 34)))
rows = [panels[:3], panels[3:]]
Wd = max(sum(p[1].width for p in r) for r in rows)
Ht = sum(max(p[1].height for p in r) + 30 for r in rows)
contact = Image.new("RGB", (Wd, Ht), (10, 12, 20)); dr = ImageDraw.Draw(contact); y = 0
for r in rows:
    x = 0
    for name, img in r:
        dr.text((x + 8, y + 8), name + "  NOT APPROVED", fill=(255, 230, 120))
        contact.paste(img, (x, y + 30)); x += img.width
    y += max(p[1].height for p in r) + 30
contact.save("/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23-contact.jpg", quality=90)
contact.save(f"{W}/contact_v7.jpg", quality=90)
print("contact", contact.size)

# eased blink video: rest, close ease-in, hold, open ease-out, rest. 24fps.
frames = []
def ease(t): return t * t * t * (t * (t * 6 - 15) + 10)
seq = [0]*6 + [ease(i/7) for i in range(1, 8)] + [1]*5 + [1-ease(i/9) for i in range(1, 10)] + [0]*8
os.makedirs(f"{W}/frames", exist_ok=True)
for i, t in enumerate(seq):
    img, _ = R.render_z(R.face_objects(R.head_pose(blink=float(t), seal=0.4), blink=float(t)),
                        CAM, CTR, (384, 264), 26)
    img.save(f"{W}/frames/f{i:03d}.png"); print("frame", i, round(float(t), 3), flush=True)
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", f"{W}/frames/f%03d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23.mp4"],
               check=True, capture_output=True)
print("video done", len(seq), "frames")
