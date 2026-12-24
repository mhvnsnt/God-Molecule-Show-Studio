import sys, os, math, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23")
import render_v6 as R
os.makedirs("/tmp/kev6frames", exist_ok=True)
# video camera is face-only: crop head tris below chin/behind for render speed, same geometry in frame
_c = R.head[R.R3.head_faces].mean(1)
R.R3.head_faces = R.R3.head_faces[(_c[:,2] > 0.62) & (_c[:,0] > -0.02)]
print("head tris in frame", len(R.R3.head_faces), flush=True)
N = 16
for i in range(N):
    t = i / N
    blink = max(0, math.sin(t * math.pi * 4)) ** 8 if t < 0.5 else 0
    talk = 0.5 + 0.5 * math.sin(t * math.pi * 10) if t >= 0.5 else 0
    hp = R.head_pose(blink=blink, seal=0.4, aa=0.7 * talk, jaw=0.18 * talk,
                     squint=0.3 * talk, cheek=0.4 * talk)
    img, _ = R.render_z(R.face_objects(hp, blink=blink, jaw=0.18 * talk,
                                       tongue_key="tongue_up" if talk > 0.5 else None),
                        [0.58, -0.004, 0.785], [0.04, -0.004, 0.765], (512, 368), 30)
    img.save(f"/tmp/kev6frames/f{i:03d}.png"); print(i, flush=True)
print("frames done")
