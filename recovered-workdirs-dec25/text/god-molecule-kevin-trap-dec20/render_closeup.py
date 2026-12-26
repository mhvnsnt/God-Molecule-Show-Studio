# Closeup side-by-side: TOP of shoulder / above clavicle / trapezius /
# neck-shoulder connection. Left BEFORE (B2 static_v2), right AFTER (static_v4).
# Identical choreo/camera/env/grade both sides. No speech, labels only.
import json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-trap-dec20")
from rig import Rig, Rz
from choreo import pose_at, FPS, DUR
W="/home/hatch/workspace/god-molecule-promo-redo/work"
D="/home/hatch/workspace/god-molecule-kevin-trap-dec20"
CH="/home/hatch/workspace/god-molecule-charfix-dec20"
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
bgcache=np.load(f"{CH}/bg_surface_lush_15.2.npy",mmap_mode="r")
def blink_at(t,off):
    ph=(t+off)%3.4
    return max(0.0,1-abs(ph-0.12)/0.09) if ph<0.25 else 0.0
def render_side(name,static,frames=None):
    NF=int(round(DUR*FPS)) if frames is None else len(frames)
    raw=f"{D}/{name}.mp4"
    raster=subprocess.Popen([f"{CH}/raster_omp",static],env={**os.environ,"OMP_NUM_THREADS":"2"},
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s","854x480","-r",str(FPS),"-i","-","-vf","scale=640:360",
        "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",raw],
        stdin=subprocess.PIPE)
    gm,ga,sat,tint=(0.9,1,1.05),(0,0.002,0.004),1.1,(0.95,1.02,1.05)
    t0=time.time(); stills={}
    idxs=frames if frames is not None else range(NF)
    for n,i in enumerate(idxs):
        t=i/FPS
        # Kevin scale 0.85, centered; neck/trap world z ~0.85*0.55=0.47
        # camera front, slightly above, close on neck-shoulder line
        azr=math.radians(14*math.sin(t*0.35))
        d=1.55
        C=np.array([0.,0.,0.47])
        cam=C+np.array([math.sin(azr)*d,-math.cos(azr)*d,0.16])
        hdr=np.array([*cam,*C,50,*tint,*gm,*ga,sat,0.55,0.92,1.0],np.float32)  # kev=1: Kevin tris only, Mars out of this closeup
        bg=np.ascontiguousarray(bgcache[min(int(t*4),len(bgcache)-1)])
        # Mars parked far off-frame (canon untouched, not in this closeup)
        rots={"head":(0,0,0),"neck":(0,0,0),"jaw":(0,0,0),"eye.L":(0,0.38,0),"eye.R":(0,0.38,0)}
        pose=mars.pose_matrices(rots)
        pose=pose.copy(); pose[:,:3,3]+=np.array([0.,6.,6.])  # park Mars off-frame for this Kevin closeup
        kp=pose_at(t,kposes)
        kpose=kev.pose_matrices(kp)
        model=np.eye(4); model[:3,:3]=Rz(-math.pi/2)*0.85; model[:3,3]=np.array([0,0,0.0])
        keyvals=np.zeros(25,np.float32)
        keyvals[17]=blink_at(t,2.1); keyvals[18]=blink_at(t,2.1); keyvals[24]=0.3
        allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
        raster.stdin.write(hdr.tobytes()); raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes())
        raster.stdin.write(model.astype(np.float32).tobytes()); raster.stdin.flush()
        frame=raster.stdout.read(854*480*3)
        if len(frame)<854*480*3: raise RuntimeError(f"raster died {name} {i}")
        img=np.frombuffer(frame,np.uint8).reshape(480,854,3).copy()
        stills[i]=img
        ff.stdin.write(img.tobytes())
        if n%48==0: print(name,n,"/",NF,round(time.time()-t0,1),"s",flush=True)
    raster.stdin.close(); raster.wait(); ff.stdin.close(); ff.wait()
    print("WROTE",raw,round(time.time()-t0,1),"s",flush=True)
    return stills
if __name__=="__main__":
    sel=sys.argv[1]
    if sel=="test":
        from PIL import Image
        for nm,st in [("before","/home/hatch/workspace/god-molecule-upgradeB2-dec20/static_v2"),
                      ("after",f"{D}/static_v4")]:
            s=render_side(f"test-{nm}",st,frames=[12,60,84,132,168,204])
            for i,img in s.items(): Image.fromarray(img).save(f"{D}/test-{nm}-{i}.jpg",quality=88)
    elif sel=="before": render_side("trap-before","/home/hatch/workspace/god-molecule-upgradeB2-dec20/static_v2")
    elif sel=="after": render_side("trap-after",f"{D}/static_v4")
