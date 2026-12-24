import sys, os, math, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23")
import render_v5 as R
os.makedirs("/tmp/kev5frames", exist_ok=True)
N = 48
for i in range(N):
    t = i / N
    blink = max(0, math.sin(t * math.pi * 4)) ** 8 if t < 0.5 else 0
    talk = 0.5 + 0.5 * math.sin(t * math.pi * 10) if t >= 0.5 else 0
    hp = R.head_pose(blink=blink, seal=0.4, aa=0.7 * talk, jaw=0.18 * talk,
                     squint=0.3 * talk, cheek=0.4 * talk)
    img, _ = R.render_z(R.face_objects(hp, blink=blink, jaw=0.18 * talk,
                                       tongue_key="tongue_up" if talk > 0.5 else None),
                        [0.58, -0.004, 0.785], [0.04, -0.004, 0.765], (640, 460), 30)
    img.save(f"/tmp/kev5frames/f{i:03d}.png"); print(i, flush=True)
print("frames done")
