import json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-clean-turn-dec20")
from clean_turn import clean_pose, old_pose, kev, mars, W, D, CH, STATIC
from rig import Rz
from PIL import Image, ImageDraw
FPS, DUR = 12, 8.0
bgcache = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
cues = json.load(open("/home/hatch/workspace/god-molecule-wave4c/work/kevin_line01_rhubarb_fresh.json"))["mouthCues"]
POSE = {"A":{"MM":0.8,"jaw":0.05},"B":{"EE":0.45,"jaw":0.08},"C":{"EE":0.35,"AA":0.3,"jaw":0.25},
"D":{"AA":0.8,"jaw":0.5},"E":{"OH":0.7,"jaw":0.25},"F":{"OH":1.0,"jaw":0.08},
"G":{"MM":0.35,"EE":0.3,"jaw":0.05},"H":{"EE":0.3,"AA":0.25,"jaw":0.2},"X":{"jaw":0.0}}
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def yaw_at(t):
    return 0.9*(smooth((t-0.8)/1.2)-smooth((t-2.8)/1.2)-smooth((t-4.8)/1.2)+smooth((t-6.8)/1.0))
def viseme(t):
    out = {"jaw":0.02}
    for q in cues:
        if 0.8+q["start"] <= t < 0.8+q["end"]:
            out = POSE.get(q["value"], POSE["X"]); break
    return out
def blink(t):
    ph = (t+0.4) % 3.1
    return max(0.0, 1-abs(ph-0.12)/0.09) if ph < 0.25 else 0.0

def render(name, fn):
    NF = int(DUR*FPS); raw = f"{D}/{name}.mp4"; stills = {}
    raster = subprocess.Popen([f"{CH}/raster_omp", STATIC], env={**os.environ,"OMP_NUM_THREADS":"3"},
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s","854x480","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-preset","veryfast",
        "-pix_fmt","yuv420p",raw], stdin=subprocess.PIPE)
    gm,ga,sat,tint = (0.9,1,1.05),(0,0.002,0.004),1.1,(0.95,1.02,1.05)
    for i in range(NF):
        t = i/FPS
        C = np.array([0.,0.,0.74]); d = 5.4
        cam = C + np.array([0.,-d,0.10])
        hdr = np.array([*cam,*C,50,*tint,*gm,*ga,sat,0.55,0.92,2.0], np.float32)
        bg = np.ascontiguousarray(bgcache[min(int(t*4), len(bgcache)-1)])
        rots = {"head":(0,0,0),"neck":(0,0,0),"jaw":(0,0,0),"eye.L":(0,0.38,0),"eye.R":(0,0.38,0)}
        pose = mars.pose_matrices(rots).copy(); pose[:,:3,3] += np.array([0.,6.,6.])
        kp = dict(fn(yaw_at(t))); v = viseme(t)
        kp["Jaw"] = (v.get("jaw",0.02)*0.20, 0, 0)
        kpose = kev.pose_matrices(kp)
        model = np.eye(4); model[:3,:3] = Rz(-math.pi/2)*0.85
        model[:3,3] = np.array([0.,0.,0.78])  # feet on ground, legs present
        keyvals = np.zeros(25, np.float32); keyvals[24] = 0.3
        for j,kk in enumerate(["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]):
            keyvals[17+j] = blink(t) if "blink" in kk else (0.3 if kk=="smile" else v.get(kk,0.0))
        allpose = np.vstack([pose.reshape(-1,16), kpose.reshape(-1,16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
        frame = raster.stdout.read(854*480*3)
        if len(frame) < 854*480*3: raise RuntimeError(f"raster died {name} {i}")
        if i in (12,36,60,84): stills[i] = np.frombuffer(frame,np.uint8).reshape(480,854,3).copy()
        ff.stdin.write(frame)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    np.savez(f"{D}/{name}-stills.npz", **{str(k):v for k,v in stills.items()})
    print("WROTE", raw, flush=True)

if __name__ == "__main__":
    render("clean-before", old_pose)
    render("clean-after", lambda y: clean_pose(y, 0.20, 0.20))
