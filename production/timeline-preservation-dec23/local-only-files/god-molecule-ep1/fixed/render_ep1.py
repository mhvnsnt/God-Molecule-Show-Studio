import numpy as np, os, sys, json, subprocess, math, time
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig, Rz
W="/home/hatch/workspace/god-molecule-promo-redo/work"; F=os.path.dirname(__file__); FPS=12
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
cur=np.load(os.path.join(F,"curves_trim.npz"))
KEYS=["blink_L","blink_R","AA","OH","EE","MM","smile","tongue_up"]
DREADS=["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
dive=np.load(os.path.join(W,"dive.npy"),mmap_mode="r")
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
def lerp_pose(a,b,u):
    out={}
    for k in set(a)|set(b):
        va=np.array(a.get(k,[0,0,0]),float); vb=np.array(b.get(k,[0,0,0]),float)
        out[k]=tuple(va+(vb-va)*u)
    return out
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def frame_data(i):
    t=i/FPS
    kv={k:float(cur["keys"][i,j]) for j,k in enumerate(KEYS)}
    jaw=float(cur["keys"][i,-1]); head=cur["head"][i]
    rots={"head":tuple(head),"neck":tuple(head*0.35),
          "jaw":(jaw*0.261799,0,0),
          "eye.L":(float(cur["eye"][i,0]),float(cur["eye"][i,1]),0),
          "eye.R":(float(cur["eye"][i,0]),float(cur["eye"][i,1]),0)}
    for d,name in enumerate(DREADS):
        rots[name]=(float(cur["dread"][i,d,0]),float(cur["dread"][i,d,1]),0)
    pose=mars.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
    hdr=cur["hdr"][i].copy(); mode=int(cur["kev_mode"][i])
    kpose=np.array([np.eye(4)]*len(kev.bones)); model=np.eye(4)
    kkv={}
    if mode:
        hdr[19]=1.0 if mode==2 else 2.0  # loom=torso tris, small=full
        if mode==1:
            u=smooth((t-30.0)/1.2)
            gest=0.5+0.5*math.sin(t*1.7)
            kp=lerp_pose(kposes["relaxed"],kposes["gesture"],gest*0.8)
            scale=0.68; pos=np.array([1.75-0.83*u,0.45,0.02+0.03*math.sin(t*1.3)])
            kkv={"blink_L":float(cur["kev_blink"][i]),"blink_R":float(cur["kev_blink"][i]),
                 "AA":0.25+0.2*math.sin(t*2.3),"smile":0.3}
        else:
            u=smooth((t-44.5)/1.4)
            kp=dict(kposes["loom"])
            scale=1.35; pos=np.array([1.30-0.85*u,0.85,-0.72+0.32*u+0.015*math.sin(t*0.9)])
            kkv={"blink_L":float(cur["kev_blink"][i]),"blink_R":float(cur["kev_blink"][i]),
                 "AA":0.08,"smile":0.0}
        # head sway
        he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8); he[0]+=0.03*math.sin(t*1.1+1)
        kp["Head"]=tuple(he)
        kp["Jaw"]=(0.3*kkv.get("AA",0)*0.6,0,0)
        kpose=kev.pose_matrices(kp)
        model=np.eye(4); model[:3,:3]=Rz(-math.pi/2)*scale; model[:3,3]=pos
    keyvals=np.zeros(25,np.float32)
    for j,k in enumerate(KEYS): keyvals[j]=kv[k]  # mars keyvals order matches skin.json (tongue extras 0)
    kev_order=["blink_R","blink_L","AA","OH","EE","MM","FV","smile"]
    for j,k in enumerate(kev_order): keyvals[17+j]=kkv.get(k,0.0)
    allpose=np.vstack([pose.reshape(-1,16),kpose.reshape(-1,16)]).astype(np.float32)
    return hdr,np.ascontiguousarray(dive[cur["bgidx"][i]]),allpose,keyvals,model.astype(np.float32)
def run(frames,out_png_dir=None,segment=None):
    raster=subprocess.Popen(["/home/hatch/workspace/god-molecule-ep1/fixed/raster3fast",os.path.join(W,"static")],
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    ff=None
    if segment:
        ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
            "-s","854x480","-r","12","-i","-","-c:v","libx264","-crf","17","-preset","ultrafast",
            "-pix_fmt","yuv420p",segment],stdin=subprocess.PIPE)
    from PIL import Image
    t0=time.time()
    for n,i in enumerate(frames):
        hdr,bg,allpose,keyvals,model=frame_data(i)
        raster.stdin.write(hdr.astype(np.float32).tobytes())
        raster.stdin.write(bg.tobytes())
        raster.stdin.write(allpose.tobytes()); raster.stdin.write(keyvals.tobytes()); raster.stdin.write(model.tobytes())
        raster.stdin.flush()
        raw=raster.stdout.read(854*480*3)
        if len(raw)<854*480*3: raise RuntimeError(f"raster died frame {i} got {len(raw)}")
        if ff: ff.stdin.write(raw)
        if out_png_dir:
            Image.frombytes("RGB",(854,480),raw).save(os.path.join(out_png_dir,f"f{i:04d}.png"))
        if n%48==0: print(f"frame {i} ({n+1}/{len(frames)}) {time.time()-t0:.1f}s",flush=True)
    raster.stdin.close(); raster.wait()
    if ff: ff.stdin.close(); ff.wait()
    print("done",len(frames),"frames",round(time.time()-t0,1),"s")
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="png":
        os.makedirs(sys.argv[2],exist_ok=True)
        run([int(x) for x in sys.argv[3].split(",")],out_png_dir=sys.argv[2])
    elif mode=="segment":
        a,b=int(sys.argv[2]),int(sys.argv[3])
        run(list(range(a,b)),segment=sys.argv[4])
