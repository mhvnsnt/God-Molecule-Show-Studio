"""Kevin hip shelf closeup proof: v4 (before) vs v5 (after), same walk cycle.
Side profile hip closeup 0-4s, back 3/4 hip closeup 4-8s, native 24fps.
Kevin talk/blink safeguard: jaw viseme + blink + locked voice muxed in assemble.
Not an Episode 1 fix: rig upgrade for next cuts/episode."""
import json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20/src")
from rig import Rig, Rz
from PIL import Image, ImageDraw
D = "/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20"
CH = "/home/hatch/workspace/god-molecule-charfix-dec20"
W = "/home/hatch/workspace/god-molecule-promo-redo/work"
kev = Rig(f"{W}/kevin_rig.npz"); mars = Rig(f"{W}/mars_rig.npz")
poses = json.loads(open(f"{W}/kevin_poses.json").read()[6:])
bg = np.load(f"{CH}/bg_surface_lush_15.2.npy", mmap_mode="r")
FPS, DUR = 24, 8.0

def pose_at(t):
    p = {k: list(v) for k, v in poses["relaxed"].items()}
    def add(b, i, v):
        e = list(p.get(b, [0,0,0])); e[i] += v; p[b] = e
    # clean-turn arm clearance delta (approved) so arms do not crush torso
    for side, sgn in (("Left",1),("Right",-1)):
        add(side+"Arm", 0, 0.20); add(side+"Arm", 2, sgn*0.07)
        add(side+"ForeArm", 0, 0.11); add(side+"ForeArm", 2, sgn*0.05)
        add(side+"Shoulder", 0, -0.04)
    breathe = math.sin(t*2*math.pi/3.6)
    add("Spine1",0,.018*breathe); add("Spine2",0,.022*breathe)
    # walk cycle in place, same amplitudes as native24 proof
    ph = t*2*math.pi*1.55; s, c = math.sin(ph), math.cos(ph)
    add("LeftUpLeg",2,.55*s); add("RightUpLeg",2,-.55*s)
    add("LeftLeg",2,-.7*max(0,-c)); add("RightLeg",2,-.7*max(0,c))
    add("LeftFoot",2,.25*c); add("RightFoot",2,-.25*c)
    add("LeftArm",2,.18*s); add("RightArm",2,.18*s)
    add("Hips",2,.05*s); add("Spine2",1,.08*s)
    # talk safeguard: jaw oscillation + blink via keyvals in frame()
    p["Jaw"] = [0.06+0.05*math.sin(t*7), 0, 0]
    return {k: tuple(v) for k,v in p.items()}, ph

def frame(t, static, view):
    kp, ph = pose_at(t)
    kpose = kev.pose_matrices(kp)
    mpose = mars.pose_matrices({"head":(0,0,0),"neck":(0,0,0),"jaw":(0,0,0),
                                "eye.L":(0,.38,0),"eye.R":(0,.38,0)}).copy()
    mpose[:,:3,3] += np.array([0.,6.,6.])  # Mars out of frame, Kevin proof only
    bob = .035*abs(math.sin(ph))
    model = np.eye(4); model[:3,:3] = Rz(0)*.85; model[:3,3] = [0,0,.78+bob]
    kv = np.zeros(25, np.float32); kv[24] = .3
    bl = max(0, 1-abs((t+.4)%3.1-.12)/.09) if (t+.4)%3.1 < .25 else 0
    kv[17] = kv[18] = bl; kv[19] = .3+.3*math.sin(t*7)  # AA viseme safeguard
    if view == "side":   # hip closeup profile, front (+x) to the right
        C = np.array([0.0,0.,0.70]); cam = C + np.array([0.,-2.35,.06])
    else:                # back 3/4 hip closeup
        C = np.array([0.0,0.,0.72]); cam = C + np.array([-1.9,-1.55,.28])
    hdr = np.array([*cam,*C,50,.95,1.02,1.05,.9,1,1.05,0,.002,.004,1.1,.55,.92,2.],np.float32)
    bgf = np.ascontiguousarray(bg[min(int(t*4),len(bg)-1)])
    allpose = np.vstack([mpose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
    return hdr,bgf,allpose,kv,model.astype(np.float32)

def render(static, view, ts):
    r = subprocess.Popen([f"{CH}/raster_omp",static],env={**os.environ,"OMP_NUM_THREADS":"3"},
                         stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    frames=[]
    for t in ts:
        hdr,bgf,allpose,kv,model = frame(t,static,view)
        r.stdin.write(hdr.tobytes()); r.stdin.write(bgf.tobytes())
        r.stdin.write(allpose.tobytes()); r.stdin.write(kv.tobytes())
        r.stdin.write(model.tobytes()); r.stdin.flush()
        buf = r.stdout.read(854*480*3)
        if len(buf) < 854*480*3: raise RuntimeError("raster died")
        frames.append(np.frombuffer(buf,np.uint8).reshape(480,854,3).copy())
    r.stdin.close(); r.wait()
    return frames

if __name__ == "__main__":
    ts = [i/FPS for i in range(int(DUR*FPS))]
    statics = {"v4":"/home/hatch/workspace/god-molecule-kevin-trap-dec20/static_v4",
               "v5":f"{D}/static_v5"}
    out = {}
    for nm, st in statics.items():
        side = render(st, "side", ts[:96])
        back = render(st, "back", ts[96:])
        out[nm] = side+back
        print(nm, "rendered", len(out[nm]), flush=True)
    ff = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s","854x480","-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-preset","veryfast",
        "-pix_fmt","yuv420p",f"{D}/hip-closeup-raw.mp4"],stdin=subprocess.PIPE)
    sheet_frames = {}
    for i in range(len(ts)):
        a = Image.fromarray(out["v4"][i]).crop((227,0,627,480)).resize((427,480))
        b = Image.fromarray(out["v5"][i]).crop((227,0,627,480)).resize((427,480))
        comp = Image.new("RGB",(854,480)); comp.paste(a,(0,0)); comp.paste(b,(427,0))
        dr = ImageDraw.Draw(comp)
        view = "SIDE hip" if i < 96 else "BACK hip"
        dr.rectangle([0,0,300,26],fill=(0,0,0)); dr.rectangle([427,0,727,26],fill=(0,0,0))
        dr.text((8,6),f"BEFORE v4 {view}",fill=(255,255,255))
        dr.text((435,6),f"AFTER v5 {view}",fill=(255,255,255))
        if i in (8,24,40,56,104,120,136,152): sheet_frames[i]=comp.copy()
        ff.stdin.write(np.asarray(comp).tobytes())
    ff.stdin.close(); ff.wait()
    sheet = Image.new("RGB",(854,480*2),(0,0,0))
    for n,(i,im) in enumerate(sorted(sheet_frames.items())):
        sheet.paste(im.resize((427,240)),((n%4)*214 if False else (n%2)*427,(n//2)*240))
    sheet = sheet.resize((854,960))
    sheet.save(f"{D}/hip-closeup-contact.jpg",quality=90)
    print("WROTE raw + contact")
