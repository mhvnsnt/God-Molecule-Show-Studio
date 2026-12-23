import sys, os, math, numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23")
import render_v4 as R
import render_v3 as R3
os.makedirs("/tmp/kev4frames",exist_ok=True)
N=72
for i in range(N):
    t=i/N
    blink=max(0,math.sin(t*math.pi*4))**8 if t<0.5 else 0
    talk=0.5+0.5*math.sin(t*math.pi*10) if t>=0.5 else 0
    hp=R.head_pose(blink=blink,seal=0.4,aa=0.7*talk,jaw=0.18*talk,squint=0.3*talk,cheek=0.4*talk)
    img=R3.render(R.face_objects(hp,blink=blink,jaw=0.18*talk,tongue_key="tongue_up" if talk>0.5 else None),
                  [0.58,-0.004,0.785],[0.04,-0.004,0.765],(760,540),30)
    img.save(f"/tmp/kev4frames/f{i:03d}.png")
print("frames done")
